"""Runs in the VM. Finds a name in FreeCAD's list on the left, and prints the point to click on.

    python3 /opt/where.py Piston001

FreeCAD puts the parts of an assembly in another order now and then. So the steps can't say "the fourth row".
"""
import subprocess
import sys

import cv2
import numpy as np
from PIL import Image, ImageDraw, ImageFont

FONT = "/usr/share/fonts/truetype/dejavu/DejaVuSans%s.ttf"
screen = subprocess.run(["import", "-window", "root", "-crop", "262x830+0+115", "+repage", "-depth", "8", "gray:-"], check=True, capture_output=True).stdout
screen = np.frombuffer(screen, np.uint8).reshape(830, 262)


def find(name):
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
            best = max(best, (score, x + min(right, 40) // 2, y + 115 + image.height // 2))
    return best


score, x, y = find(sys.argv[1])
if score < 0.8:
    sys.exit(f"{sys.argv[1]} isn't in the list ({score:.2f})")
print(x, y)
