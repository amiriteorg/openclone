"""The plan of the badge, in millimetres on a page of 100 by 100. sketch.py draws it in pencil, and check.py measures against it."""

INKS = {"dark": "#10332b", "mint": "#5db597", "red": "#e5532d"}
PAPER = "#f4ecd8"

# name: middle x, middle y, radius
CIRCLES = {
    "ring": (50, 50, 48), "line": (50, 50, 46), "inside": (50, 50, 35),
    "antenna-ball": (50, 22.5, 2.6), "ear-ball-left": (28, 44, 2), "ear-ball-right": (72, 44, 2),
    "eye-left": (42, 42, 5), "eye-right": (58, 42, 5), "pupil-left": (43, 42.6, 2.2), "pupil-right": (59, 42.6, 2.2),
    "dial": (38, 76, 4), "button-1": (50, 73.5, 1.6), "button-2": (55.5, 73.5, 1.6), "button-3": (61, 73.5, 1.6),
    "dot-left": (9, 50, 1.5), "dot-right": (91, 50, 1.5),
}
# name: left, top, width, height, roundness of the corners
RECTANGLES = {
    "antenna": (49.4, 24.5, 1.2, 8, 0), "ear-left": (29, 40, 4.5, 8, 1), "ear-right": (66.5, 40, 4.5, 8, 1),
    "neck-1": (44, 57, 12, 2.6, 1.3), "neck-2": (45, 60, 10, 2.6, 1.3), "neck-3": (44, 63, 12, 2.6, 1.3),
    "body": (27, 66, 46, 30, 6), "head": (33, 32, 34, 25, 5), "mouth": (41, 50, 18, 4.4, 1.2),
    "vent-1": (48, 78, 15, 1.4, 0.7), "vent-2": (48, 80.6, 13, 1.4, 0.7),
}
BARS = [(42.6 + 3.1 * n, 51, 1.9, 2.4, 0.5) for n in range(5)]  # the holes in the mouth
RAYS = 12
