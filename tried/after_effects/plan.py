"""When and where everything happens in the commercial. scene.py builds it, sounds.py gives it its sounds, and check.py measures whether it came out.

One unit is the 14 centimetres that make the robot 31 centimetres high. A picture is 1/24 of a second, and the first one is number 1."""

import math

CM = 1 / 14            # one centimetre of the real can, in units
SIZE, RATE, LAST = (1920, 1080), 24, 360
SCENES = {"stuck": (1, 84), "can": (85, 156), "drop": (157, 216), "loose": (217, 300), "end": (301, 360)}
CUTS = [first for first, _ in list(SCENES.values())[1:]]

# The label goes once around the can.
CAN = {"across_mm": 66, "label_mm": (207.35, 96), "says_ml": 350}

# The rusty arm. Up in jerks, from picture to picture, and how far it is from hanging down, in degrees
JERKS = [((16, 18), (0, 11)), ((28, 30), (11, 20)), ((40, 42), (20, 29)), ((52, 54), (29, 35)), ((62, 63), (35, 38))]
STUCK = 38
# The oiled arm, in one go
UP = ((224, 241), (STUCK, 164))
WAVES = 7              # degrees to each side, once for each beat, from then on
OTHER = ((342, 345), (20, 34))  # nobody oiled the other arm

# The drop hangs from the spout, lets go, and is shown ten times slower than it falls
DROP = {"grows": 158, "falls": 174, "slower": 10, "radius_mm": 3.6}
GRAVITY = 9810         # millimetres a second, each second
SHOULDER = (-0.40, 0.0, 1.24)
SPOUT_ABOVE = 4.0      # centimetres of air between the end of the spout and the shoulder

CAN_STANDS = 115       # the can has stopped
CAN_GOES = 143         # somebody picks it up, and tips it over the robot
LAMP = 220             # the lamp goes on
LOUD = 2.2             # how loud the sound is made at the end

BEAT = 15              # pictures from one beat of the tune to the next. The first one is when the arm is up, and the fifth is the last cut
CHORD = 6              # on this beat the tune and the dance end
WORDS_STAND = 325      # from here on the words at the end don't move
SHARP = ((336, 342), (352, 358))  # the camera looks at the robot instead of the can, while its other arm squeaks


def soft(part):
    """From 0 to 1, slow at both ends."""
    part = min(1, max(0, part))
    return part * part * (3 - 2 * part)


def ends(picture):
    """From 1 to 0: the dance is over soon after the last chord."""
    return 1 - soft((picture - UP[0][1] - CHORD * BEAT) / 12)


def arm(picture):
    """How far the robot's right arm is up, in degrees."""
    (first, last), (low, high) = UP
    if picture > last:
        return high + WAVES * math.sin(2 * math.pi * (picture - last) / BEAT) * ends(picture)
    if picture >= first:
        return low + (high - low) * soft((picture - first) / (last - first))
    now = 0
    for (first, last), (low, high) in JERKS:
        if picture > first:
            now = low + (high - low) * min(1, (picture - first) / (last - first))
    return now


def fallen(picture):
    """How far the drop has fallen, in millimetres."""
    seconds = max(0, picture - DROP["falls"]) / RATE / DROP["slower"]
    return GRAVITY * seconds ** 2 / 2


def hangs():
    """How far the lowest point of the drop is below the spout when it lets go, in millimetres."""
    return DROP["radius_mm"] * 2.26


def lands():
    """The first picture in which the drop touches the shoulder."""
    return next(picture for picture in range(DROP["falls"], LAST) if hangs() + fallen(picture) >= SPOUT_ABOVE * 10)
