"""Where the planks of a hanging bridge are: chain.py 14 0.45 6.12

So many planks, each so long, between two ends that are so far apart. Prints "name height distance degrees" for each plank, for the steps
in godot.sh. A chain of equal parts hangs so that the slope grows by the same step from one part to the next.
"""
import math
import sys


def planks(count, length, span):
    """For each plank its height, its distance to the middle and its angle."""
    def slopes(step):
        return [math.atan(step * (n - (count - 1) / 2)) for n in range(count)]

    low, high = 0.0, 1.0  # the right step is where the planks reach exactly from one end to the other
    for _ in range(60):
        middle = (low + high) / 2
        low, high = (middle, high) if sum(length * math.cos(a) for a in slopes(middle)) > span else (low, middle)
    y, z = 0.0, -span / 2
    for angle in slopes(low):
        yield y + math.sin(angle) * length / 2, z + math.cos(angle) * length / 2, -math.degrees(angle)
        y, z = y + math.sin(angle) * length, z + math.cos(angle) * length


if __name__ == "__main__":
    for number, (high, far, angle) in enumerate(planks(int(sys.argv[1]), float(sys.argv[2]), float(sys.argv[3]))):
        print(chr(65 + number), round(high, 3), round(far, 3), round(angle, 1))
