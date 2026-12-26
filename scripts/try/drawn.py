"""Inside the VM: waits until the window in front has drawn new pictures, and can type with that wait after each letter.

    drawn.py 4              wait for four new pictures
    drawn.py 4 "some words" type them, with four pictures after each letter

Some programs look at the mouse and the keyboard once for each picture. What happened and was over before that never happened for
them. Count one more than the pictures that the program can have ready and waiting, because those are older than your key.

It ends with 0 when they are drawn, 3 when the window closed, and 1 when anything else went wrong.
"""

import ctypes
import os
import select
import subprocess
import sys
import time

LONGEST = 300  # seconds. It draws nothing while it reads or writes something large


def closed():
    print("The window closed.", flush=True)
    os._exit(3)


class Error(ctypes.Structure):
    _fields_ = [("type", ctypes.c_int), ("display", ctypes.c_void_p), ("about", ctypes.c_ulong), ("serial", ctypes.c_ulong), ("code", ctypes.c_ubyte)]


@ctypes.CFUNCTYPE(ctypes.c_int, ctypes.c_void_p, ctypes.POINTER(Error))
def failed(display, error):  # what the screen answers when we ask for something that it can't do
    code = error.contents.code
    if code in (3, 9, errors.value):  # there is no such window, or nothing to watch in it any more
        closed()
    print(f"The screen answered with error {code}.", flush=True)
    os._exit(1)


x11, damage = ctypes.CDLL("libX11.so.6"), ctypes.CDLL("libXdamage.so.1")
x11.XOpenDisplay.restype = ctypes.c_void_p
display = ctypes.c_void_p(x11.XOpenDisplay(None))
if not display:
    sys.exit("There is no screen.")
window, other, first, errors = ctypes.c_ulong(), ctypes.c_int(), ctypes.c_int(), ctypes.c_int()
x11.XSetErrorHandler(failed)
x11.XGetInputFocus(display, ctypes.byref(window), ctypes.byref(other))
if not damage.XDamageQueryExtension(display, ctypes.byref(first), ctypes.byref(errors)):
    sys.exit("This screen can't tell what is drawn.")
damage.XDamageCreate.restype = ctypes.c_ulong
changes = ctypes.c_ulong(damage.XDamageCreate(display, window, 3))  # 3: tell once, until we have taken note
x11.XSelectInput(display, window, 1 << 17)  # and when it closes
x11.XSync(display, 0)
event = (ctypes.c_long * 24)()


def happened():
    """What the screen tells next. True for a new picture."""
    x11.XNextEvent(display, event)
    kind = ctypes.c_int.from_buffer(event).value
    if kind == 17:
        closed()
    return kind == first.value


def noted():
    damage.XDamageSubtract(display, changes, ctypes.c_ulong(0), ctypes.c_ulong(0))
    x11.XSync(display, 0)


def drawn(count):
    end = time.monotonic() + LONGEST
    noted()
    for _ in range(x11.XPending(display)):  # these pictures were drawn before
        if happened():
            noted()
    while count:
        left = end - time.monotonic()
        if left <= 0 or not x11.XPending(display) and not select.select([x11.XConnectionNumber(display)], [], [], left)[0]:
            sys.exit(f"It has drawn nothing for {LONGEST // 60} minutes.")
        if x11.XPending(display) and happened():
            time.sleep(0.004)  # a large picture can come in several parts
            noted()
            count -= 1


for letter in " ".join(sys.argv[2:]):
    subprocess.run(["xdotool", "type", "--clearmodifiers", "--", letter], check=True)
    drawn(int(sys.argv[1]))
if not sys.argv[2:]:
    drawn(int(sys.argv[1]))
