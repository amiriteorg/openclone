"""Runs in the VM. Finds a name in FreeCAD's list on the left, and prints the point to click on.

    python3 /opt/where.py Piston001

FreeCAD puts the parts of an assembly in another order now and then. So the steps can't say "the fourth row".
It looks for light letters on a dark list, so FreeCAD has to have the dark look, which "begin" in freecad.sh gives it.
"""
import subprocess
import sys

import cv2
import numpy as np
from PIL import Image, ImageDraw, ImageFont

FONT = "/usr/share/fonts/truetype/dejavu/DejaVuSans%s.ttf"
WIDE, TALL, TOP = 262, 830, 115        # where the list is on the screen


def look():
    """The list, as it is on the screen now."""
    said = subprocess.run(["import", "-window", "root", "-crop", f"{WIDE}x{TALL}+0+{TOP}", "+repage", "-depth", "8", "gray:-"], check=True, capture_output=True).stdout
    return np.frombuffer(said, np.uint8).reshape(TALL, WIDE)


def find(name, screen):
    """How sure it is, from 0 to 1, and the point to click on."""
    best = 0, 0, 0
    for bold in "", "-Bold":
        for size in 12, 13, 14:
            font = ImageFont.truetype(FONT % bold, size)
            left, top, right, bottom = font.getbbox(name)
            image = Image.new("L", (right + 8, bottom - top + 4))      # empty at the end, so that "Common" isn't found in "Common001"
            ImageDraw.Draw(image).text((2, 2 - top), name, 255, font)
            match = cv2.matchTemplate(screen, np.array(image), cv2.TM_CCOEFF_NORMED)
            match[:, [i for i in range(match.shape[1]) if min(abs(i + 2 - begin) for begin in (71, 83, 95)) > 3]] = 0     # names begin at three places. Those further right are in the panel below the list
            _, score, _, (x, y) = cv2.minMaxLoc(match)
            best = max(best, (score, x + min(right, 40) // 2, y + TOP + image.height // 2))
    return best


def main(name):
    score, x, y = find(name, look())
    if score < 0.8:
        sys.exit(f"{name} isn't in the list ({score:.2f})")
    print(x, y)


if __name__ == "__main__":
    main(sys.argv[1])
