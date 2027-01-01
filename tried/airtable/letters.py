#!/usr/bin/env python3
"""The post office of the test: takes every email that a program sends, keeps it, and sends none on.

  letters.py folder            waits on localhost, port 2525

Each email becomes a file, 1.eml, 2.eml and so on. It takes any name and password, because some programs insist on them.
It needs aiosmtpd, which is on the desks.
"""

import pathlib
import sys
import time


class Keep:
    """Writes each email into the folder, with the address that the program gave it."""

    def __init__(self, folder):
        self.folder = pathlib.Path(folder)
        self.folder.mkdir(parents=True, exist_ok=True)

    async def handle_DATA(self, server, session, envelope):
        number = len(list(self.folder.glob("*.eml"))) + 1
        sent_to = f"X-Sent-To: {', '.join(envelope.rcpt_tos)}\r\n"
        (self.folder / f"{number}.eml").write_bytes(sent_to.encode() + envelope.content)
        return "250 Kept"


def wait(folder):
    from aiosmtpd.controller import Controller
    from aiosmtpd.smtp import AuthResult

    Controller(Keep(folder), hostname="127.0.0.1", port=2525, auth_require_tls=False,
               authenticator=lambda *_: AuthResult(success=True)).start()
    while True:
        time.sleep(60)


if __name__ == "__main__":
    if len(sys.argv) != 2:
        sys.exit(__doc__)
    wait(sys.argv[1])
