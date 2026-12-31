"""The numbers of the steam engine, written down before FreeCAD was started. check.py measures against them.

It is a wobbler, the simplest steam engine there is. A cylinder hangs on a pin and swings. When it leans to one side, its
hole meets the one that brings the steam. When it leans to the other side, it meets the one that lets the steam out.

All lengths are in millimetres. x goes to the right, y to the back and z up, and the top of the wooden base is z = 0.
"""
import math

CRANK = 8           # from the middle of the shaft to the crank pin. The piston moves twice as far
REACH = 40          # from the shaft up to the pin on which the cylinder swings
SHAFT = 34          # how high the shaft lies
PORT = 15           # from the swing pin up to the hole of the cylinder
CROWN = 13          # how far the piston reaches above the swing pin when it is all the way up
WHEEL = 60          # how wide the flywheel is
BORE = 10           # the hole in the cylinder
END = 17            # how far above the swing pin that hole ends
PLAY = 0.1          # every pin is this much thinner than its hole

# Two of them are wrong at first, on purpose.
WRONG_WHEEL = 72    # cuts into the base
WRONG_CROWN = 19    # hits the end of the cylinder, but only near the top of its way

LONGER = 10         # the crank of a stronger engine: the last change

BASE = (100, 64, 10)            # width, depth, height. The middle is 6 behind the front of the frame. Corners of 8
FRAME = (40, 8, 94)             # a plate with a round top. Its holes: the shaft (6), the swing pin (5) and two for steam (2.5)
DISC, DISC_WIDE = 5, 5          # the crank disc: its thickness, and how far it reaches past the crank pin
RIM, WIDTH = 7, 10              # the flywheel's rim, and how wide it is from front to back
CYLINDER = (16, 16, 44)         # as high above the swing pin as below it, with a round front
HEAD = 14                       # the thick part of the piston


def lean(crank=CRANK):
    """How far the cylinder leans to each side, in degrees."""
    return math.degrees(math.asin(crank / REACH))


def ports(crank=CRANK):
    """Where the two steam holes in the frame are: so far to each side, and so high above the base."""
    return PORT * crank / REACH, SHAFT + REACH + PORT * math.cos(math.radians(lean(crank)))


def far(turn, crank=CRANK):
    """From the swing pin down to the crank pin, when the crank has turned so many degrees from the top."""
    return math.sqrt(crank ** 2 + REACH ** 2 - 2 * crank * REACH * math.cos(math.radians(turn)))


def piston(crank=CRANK, crown=CROWN):
    """How long the piston is, from the crank pin to its top."""
    return REACH - crank + crown


def wheel_in_base(wide=WRONG_WHEEL):
    """How much of the flywheel is inside the base, in cubic millimetres."""
    r = wide / 2
    deep = r - SHAFT
    return 0 if deep <= 0 else (r * r * math.acos(SHAFT / r) - SHAFT * math.sqrt(r * r - SHAFT * SHAFT)) * WIDTH


def piston_in_end(crown=WRONG_CROWN):
    """How much of the piston is inside the end of the cylinder, at the top of its way."""
    return max(0, crown - END) * math.pi * ((BORE - PLAY) / 2) ** 2


def hits_until(crown=WRONG_CROWN):
    """How many degrees from the top it stops touching the end."""
    near = piston(crown=crown) - END
    return math.degrees(math.acos((CRANK ** 2 + REACH ** 2 - near ** 2) / (2 * CRANK * REACH)))


FORCE, STIFF = 100, 70_000      # newtons against the swing pin's hole, and how stiff aluminium is


def bends():
    """The school formula for a bar that is held at one end: how far the frame bends at the swing pin."""
    wide, thick, high = FRAME[0], FRAME[1], SHAFT + REACH
    return FORCE * high ** 3 / (3 * STIFF * wide * thick ** 3 / 12)


CUTTER, THROUGH = 6, 0.5        # the milling cutter, and how far it goes below the plate


if __name__ == "__main__":
    print(f"lean {lean():.2f} degrees, ports {ports()[0]:.2f} to each side at {ports()[1]:.2f}, piston {piston()} long")
    print(f"with a crank of {LONGER}: lean {lean(LONGER):.2f}, ports {ports(LONGER)[0]:.2f} at {ports(LONGER)[1]:.2f}, piston {piston(LONGER)}")
    print(f"wheel in base {wheel_in_base():.1f} mm3, piston in end {piston_in_end():.1f} mm3 until {hits_until():.1f} degrees from the top")
    print(f"the frame bends {bends():.4f} mm")
