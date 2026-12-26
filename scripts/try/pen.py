"""Inside the VM: a drawing tablet that isn't there. Programs see a pen with pressure, and strokes come from a file.

Write lines of "x y pressure" to /run/desk/pen, in screen points and 0 to 1. An empty line lifts the pen, and "x y" moves it
without touching.
"""

import os
import time

from evdev import AbsInfo, UInput, ecodes as e

WIDE, HIGH, FINE = 1600, 1000, 20
pen = UInput({
    e.EV_KEY: [e.BTN_TOOL_PEN, e.BTN_TOUCH, e.BTN_STYLUS],
    e.EV_ABS: [(e.ABS_X, AbsInfo(0, 0, WIDE * FINE - 1, 0, 0, 100)), (e.ABS_Y, AbsInfo(0, 0, HIGH * FINE - 1, 0, 0, 100)),
               (e.ABS_PRESSURE, AbsInfo(0, 0, 8191, 0, 0, 0))],
}, name="Desk pen", input_props=[e.INPUT_PROP_DIRECT])
os.mkfifo("/run/desk/pen")
os.chmod("/run/desk/pen", 0o666)


def at(x, y):
    pen.write(e.EV_ABS, e.ABS_X, round(x * FINE))
    pen.write(e.EV_ABS, e.ABS_Y, round(y * FINE))


def lift():
    pen.write(e.EV_KEY, e.BTN_TOUCH, 0)
    pen.write(e.EV_ABS, e.ABS_PRESSURE, 0)
    pen.syn()


while True:
    down = near = False
    with open("/run/desk/pen") as strokes:
        for row in strokes:
            if not row.strip():
                lift()
                down = False
                time.sleep(0.05)
                continue
            x, y, *press = map(float, row.split())
            if down and not press:
                lift()
                down = False
            at(x, y)
            if not near:
                pen.write(e.EV_KEY, e.BTN_TOOL_PEN, 1)
                near = True
            if press and not down:
                pen.syn()
                time.sleep(0.05)
                pen.write(e.EV_KEY, e.BTN_TOUCH, 1)
                down = True
            pen.write(e.EV_ABS, e.ABS_PRESSURE, round(press[0] * 8191) if press else 0)
            pen.syn()
            time.sleep(0.008)
    pen.write(e.EV_KEY, e.BTN_TOUCH, 0)
    pen.write(e.EV_ABS, e.ABS_PRESSURE, 0)
    pen.write(e.EV_KEY, e.BTN_TOOL_PEN, 0)
    pen.syn()
