"""Draw the plan of the badge in pencil on grey paper, as a phone would photograph it: uneven light, shaky lines, each drawn twice."""

import sys

import cv2
import numpy as np

import badge

SIZE, MM = 2400, 24  # points of the picture, and points in a millimetre
chance = np.random.default_rng(1957)


def shaky(points, close=True):
    """A line through the points as a hand draws it: it drifts a little, and it trembles."""
    points = np.array(points, float)
    steps = np.linspace(0, 6 * np.pi, len(points))
    for axis in (0, 1):
        a, b, c = chance.uniform(0, 2 * np.pi, 3)
        points[:, axis] += .12 * np.sin(steps / 3 + a) + .06 * np.sin(steps + b) + .03 * np.sin(4 * steps + c)
    return np.round(points * MM * 16).astype(np.int32), close


def circle(x, y, r):
    turn = np.linspace(0, 2 * np.pi, 240)
    return np.c_[x + r * np.cos(turn), y + r * np.sin(turn)]


def rectangle(x, y, w, h, r):
    r, parts = max(r, .01), []
    for cx, cy, start in ((x + w - r, y + r, -90), (x + w - r, y + h - r, 0), (x + r, y + h - r, 90), (x + r, y + r, 180)):
        turn = np.radians(np.linspace(start, start + 90, 12))
        parts.append(np.c_[cx + r * np.cos(turn), cy + r * np.sin(turn)])
    corners = np.vstack(parts + [parts[0][:1]])
    way = np.r_[0, np.cumsum(np.hypot(*np.diff(corners, axis=0).T))]
    at = np.linspace(0, way[-1], 240)
    return np.c_[np.interp(at, way, corners[:, 0]), np.interp(at, way, corners[:, 1])]


def main(file):
    lead = np.zeros((SIZE, SIZE), np.float32)
    lines = [circle(*c) for c in badge.CIRCLES.values()] + [rectangle(*r) for r in [*badge.RECTANGLES.values(), *badge.BARS]]
    for line in lines:
        for strength in (1, .55):
            stroke = np.zeros((SIZE, SIZE), np.uint8)
            points, close = shaky(line)
            cv2.polylines(stroke, [points.reshape(-1, 1, 2)], close, 255, 7, cv2.LINE_AA, shift=4)
            lead = np.maximum(lead, strength * stroke / 255)
    grain = cv2.GaussianBlur(chance.normal(0, 1, (SIZE, SIZE)).astype(np.float32), (0, 0), 1.3)
    grain /= grain.std()
    lead = cv2.GaussianBlur(lead, (0, 0), 1.1) * np.clip(.82 + .22 * grain, .2, 1)  # pencil jumps over the holes in the paper
    y, x = np.mgrid[0:SIZE, 0:SIZE] / SIZE
    light = 214 - 46 * x * y - 14 * (1 - x) * y + 2.6 * grain  # the lamp stands at the top left
    grey = light * (1 - .74 * lead)
    picture = np.clip(np.dstack([grey * .93, grey * .985, grey]), 0, 255).astype(np.uint8)
    cv2.imwrite(file, picture, [cv2.IMWRITE_JPEG_QUALITY, 90])


if __name__ == "__main__":
    main(sys.argv[1])
