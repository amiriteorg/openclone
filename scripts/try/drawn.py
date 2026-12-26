"""Inside the VM: waits until the window in front has drawn new pictures, and can type with that wait after each letter.

    drawn.py 4              wait for four new pictures
    drawn.py 4 "some words" type them, with four pictures after each letter

Some programs look at the mouse and the keyboard once for each picture. What happened and was over before that never happened for
them. Count one more than the pictures that the program can have ready and waiting, because those are older than your key.
"""

import ctypes
import select
import subprocess
import sys
import time

x11, damage = ctypes.CDLL("libX11.so.6"), ctypes.CDLL("libXdamage.so.1")
x11.XOpenDisplay.restype = ctypes.c_void_p
display = ctypes.c_void_p(x11.XOpenDisplay(None))
window, other, first = ctypes.c_ulong(), ctypes.c_int(), ctypes.c_int()
x11.XGetInputFocus(display, ctypes.byref(window), ctypes.byref(other))
damage.XDamageQueryExtension(display, ctypes.byref(first), ctypes.byref(other))
damage.XDamageCreate.restype = ctypes.c_ulong
changes = ctypes.c_ulong(damage.XDamageCreate(display, window, 3))  # 3: tell once, until we have taken note
x11.XSelectInput(display, window, 1 << 17)  # and when it closes
x11.XSync(display, 0)
event = (ctypes.c_long * 24)()


def drawn(count):
    end = time.monotonic() + 120  # it draws nothing while it reads or writes something large
    while count:
        if not x11.XPending(display) and not select.select([x11.XConnectionNumber(display)], [], [], max(0, end - time.monotonic()))[0]:
            print("It has drawn nothing for two minutes.")
            sys.exit(1)
        x11.XNextEvent(display, event)
        kind = ctypes.c_int.from_buffer(event).value
        if kind == 17:
            print("The window closed.")
            sys.exit(1)
        if kind == first.value:
            time.sleep(0.004)  # a large picture can come in several parts
            damage.XDamageSubtract(display, changes, ctypes.c_ulong(0), ctypes.c_ulong(0))
            x11.XSync(display, 0)
            count -= 1


for letter in " ".join(sys.argv[2:]):
    subprocess.run(["xdotool", "type", "--clearmodifiers", "--", letter], check=True)
    drawn(int(sys.argv[1]))
if not sys.argv[2:]:
    drawn(int(sys.argv[1]))
