"""Inside the VM: do what comes in over the one line to the outside, and send the answer back.

A message is its length in 8 bytes, then JSON. {"run": "command"} runs it as the person who sits at the desk,
{"put": path, "data": base64} and {"get": path} move files, and {"stop": true} ends the VM. The answer has the "id" of its message.
"""

import base64
import hashlib
import json
import os
import pathlib
import pwd
import subprocess
import time

HOME = "/home/person"
LARGEST = 180_000_000  # host.sh talk stops after 256 MB, and base64 makes a file a third larger
OUT = "/run/desk.out"  # not in /run/desk, where a program could put something else in its place
WHO = pwd.getpwnam("person").pw_uid


def person():
    bus = pathlib.Path("/run/desk/bus")
    return {"HOME": HOME, "USER": "person", "DISPLAY": ":0", "XDG_RUNTIME_DIR": f"/run/user/{WHO}", "LANG": "C.UTF-8",
            "PATH": "/usr/local/bin:/usr/bin:/bin:/opt/check/bin", "XDG_SESSION_TYPE": "x11", "BASH_ENV": "/opt/hand.sh",
            "DBUS_SESSION_BUS_ADDRESS": bus.read_text().strip() if bus.exists() else ""}


def answer(message):
    if "put" in message:
        path = pathlib.Path(message["put"])
        path.parent.mkdir(parents=True, exist_ok=True)
        path.write_bytes(base64.b64decode(message["data"]))
        os.chown(path, WHO, WHO)
        return {"code": 0, "sha256": hashlib.sha256(path.read_bytes()).hexdigest()}
    if "get" in message:
        path = pathlib.Path(message["get"])
        if not path.is_file():
            return {"code": 1, "out": base64.b64encode(b"There is no such file.").decode()}
        if path.stat().st_size > LARGEST:
            return {"code": 1, "out": base64.b64encode(b"That is too large for one piece. Use split.").decode()}
        data = path.read_bytes()
        return {"code": 0, "sha256": hashlib.sha256(data).hexdigest(), "data": base64.b64encode(data).decode()}
    # The output goes to a file, so that a program left running in the background doesn't hold the answer up.
    with open(OUT, "wb") as out:
        try:
            code = subprocess.run(["/bin/bash", "-c", message["run"]], cwd=f"{HOME}/work", env=person(), user=WHO,
                                  group=WHO, extra_groups=[], stdin=subprocess.DEVNULL, stdout=out, stderr=out,
                                  timeout=message.get("seconds", 120)).returncode
        except subprocess.TimeoutExpired:
            code = 124
    with open(OUT, "rb") as out:
        out.seek(max(0, os.fstat(out.fileno()).st_size - 200_000))
        return {"code": code, "out": base64.b64encode(out.read(200_000)).decode()}


def pull(line, count):
    data = b""
    while len(data) < count:
        part = os.read(line, min(count - len(data), 1 << 16))
        data += part
        if not part:  # nobody is on the other end now
            time.sleep(0.02)
    return data


line = os.open("/dev/virtio-ports/desk", os.O_RDWR)
print("desk is ready", flush=True)  # host.sh waits for this in the console. What is sent earlier gets lost
while True:
    message = json.loads(pull(line, int.from_bytes(pull(line, 8), "big")))
    try:
        reply = {"code": 0} if "stop" in message else answer(message)
    except OSError as error:  # a file that can't be written is no reason to end the desk, with everything that was done on it
        reply = {"code": 1, "out": base64.b64encode(str(error).encode(errors="replace")).decode()}
    body = json.dumps(reply | {"id": message.get("id")}).encode()
    body = memoryview(len(body).to_bytes(8, "big") + body)  # a view, because cutting a large answer up copies it each time
    while body:
        body = body[os.write(line, body[:1 << 16]):]
    if "stop" in message:
        break
