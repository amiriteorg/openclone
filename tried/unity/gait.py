# The numbers of a robot's step, which a person then types into Godot. python3 gait.py walk
# A foot on the ground moves back at one speed, so that it doesn't slide when the robot moves on at that speed. A leg goes from the hip
# to its foot: how far does it turn, and how long is it? All three movements last 0.7 seconds, and have their steps at the same moments.
import math
import sys

LONG, HIP, ANKLE = 0.7, 0.64, 0.2
#              step  lift  lean  arms  hips lower, up and down, twist
GAITS = {"stand": (0, 0, 0, 2, 0, 0, 0), "walk": (0.21, 0.1, 3, 24, 0.02, 0.02, 4), "run": (0.42, 0.14, 11, 58, 0.02, -0.03, 8)}


def speed(gait):
    return 4 * GAITS[gait][0] / LONG


def foot(part, step, lift):
    """Height, distance to the front and angle of a foot. On the ground in the first half, in the air in the second."""
    part %= 1
    if part <= 0.5:
        return 0, step * (1 - 4 * part), 0
    way = (part - 0.5) * 2
    return lift * math.sin(math.pi * way) ** 0.8, -step * math.cos(math.pi * way), 100 * lift * (2 - 3.4 * way)


def rows(gait):
    step, lift, lean, arms, lower, bob, twist = GAITS[gait]
    parts = [0, 0.125, 0.25, 0.375, 0.5, 0.625, 0.75, 0.875, 1]
    moving = parts if step else [0]
    out = []

    def row(node, part, kind, *numbers):
        out.append((node, round(part * LONG, 4), kind, *(round(n, 3) + 0.0 for n in numbers)))

    def hips(part):
        return HIP - lower - bob * math.cos(4 * math.pi * part)

    for part in moving:
        row("Hips", part, "position", 0, hips(part), 0)
    for part in moving:
        row("Torso", part, "rotation", lean, -twist * math.cos(2 * math.pi * part), 0.6 * twist * math.sin(2 * math.pi * part))
    for side, late in (("L", 0), ("R", 0.5)):
        x = 0.18 if side == "L" else -0.18
        for part in moving:
            up, ahead, angle = foot(part + late, step, lift)
            row("Foot_" + side, part, "position", x, ANKLE + up, ahead)
            row("Foot_" + side, part, "rotation", angle, 0, 0)
        for part in moving:
            up, ahead, _ = foot(part + late, step, lift)
            down = hips(part) - ANKLE - up
            row("Leg_" + side, part, "rotation", -math.degrees(math.atan2(ahead, down)), 0, 0)
            row("Leg_" + side, part, "scale", 1, math.hypot(ahead, down) / (HIP - ANKLE), 1)
        for part in parts:
            row("Arm_" + side, part, "rotation", arms * math.cos(2 * math.pi * (part + late)), 0, 3 if side == "L" else -3)
    for part in (0, 1):
        row("Key", part, "rotation", 0, 0, 180 * part)
    return out


def road():
    """From standing over walking to running and back: the time, the speed and the way until then. It ends after exactly eight metres."""
    now = way = pace = 0.0
    out = [(now, pace, way)]
    for lasts, then in ((0.4, 0), (0.5, 1.2), (1.4, 1.2), (0.5, 2.4), (49 / 30, 2.4), (1, 0), (26 / 30, 0)):
        parts = 1 if then == pace else round(lasts / 0.1)  # while the speed changes, a new place every tenth of a second
        for part in range(1, parts + 1):
            mean = part / parts
            out.append((round(now + lasts * mean, 4), round(pace + (then - pace) * mean, 3),
                        round(way + lasts * mean * (pace + (then - pace) * mean / 2), 4)))
        now, way, pace = now + lasts, way + lasts * (pace + then) / 2, then
    return out


if __name__ == "__main__":
    for line in road() if sys.argv[1] == "road" else rows(sys.argv[1]):
        print(*line)
