"""Writes the label as a drawing for Inkscape: label.py FILE. All text in it is still text, in Bebas Neue."""

import pathlib
import sys

GREEN, CREAM, RED, MINT = "#10332b", "#f4ecd8", "#e5532d", "#5db597"
WIDE, HIGH = 207.35, 96
MIDDLE = WIDE / 2  # what is in the middle of the label is on the front of the can


def text(x, y, size, words, colour=GREEN, middle=True, space=0):
    return (f'<text x="{x:.2f}" y="{y:.2f}" style="font-family:\'Bebas Neue\';font-size:{size}px;letter-spacing:{space}px;fill:{colour};'
            f'text-anchor:{"middle" if middle else "start"}">{words}</text>')


def box(x, y, wide, high, colour, round_=0):
    return f'<rect x="{x:.3f}" y="{y:.3f}" width="{wide:.3f}" height="{high:.3f}" rx="{round_}" style="fill:{colour}"/>'


def ball(x, y, radius, colour, ring=None):
    return f'<circle cx="{x:.3f}" cy="{y:.3f}" r="{radius}" style="fill:{colour}{f";stroke:{ring[0]};stroke-width:{ring[1]}" if ring else ""}"/>'


def head(x, y, size, face=MINT, line=GREEN):
    """The robot's head from the badge, as simple shapes."""
    s = size / 20
    return (f'<g transform="translate({x:.3f} {y:.3f}) scale({s:.4f})">' + box(-0.6, -12, 1.2, 5, line) + ball(0, -12.5, 1.7, RED) + box(-12, -3, 2.6, 6, line, 0.6) + box(9.4, -3, 2.6, 6, line, 0.6)
            + box(-10, -8, 20, 16, line, 2.4) + box(-9.2, -7.2, 18.4, 14.4, face, 1.8) + ball(-4.2, -1.6, 3.2, CREAM, (line, 0.9)) + ball(4.2, -1.6, 3.2, CREAM, (line, 0.9)) + ball(-4.2, -1.6, 1, line) + ball(4.2, -1.6, 1, line)
            + box(-5, 3.6, 10, 2.4, line, 0.5) + "".join(box(-4.2 + 2.2 * n, 3.6, 0.6, 2.4, face) for n in range(5)) + "</g>")


def drop(x, y, size, colour):
    return f'<path transform="translate({x:.3f} {y:.3f}) scale({size})" style="fill:{colour}" d="M 0 -1.7 C 0.35 -0.9 1 -0.3 1 0.4 A 1 1 0 0 1 -1 0.4 C -1 -0.3 -0.35 -0.9 0 -1.7 Z"/>'


def label():
    out = [box(0, 0, WIDE, HIGH, CREAM), box(0, 0, WIDE, 17, GREEN), box(0, 18.2, WIDE, 0.8, RED), box(0, 80, WIDE, 16, MINT), box(0, 78, WIDE, 0.8, GREEN)]
    # the front
    out += [text(MIDDLE, 12.1, 9.6, "Tin Robot Repair", CREAM, space=0.55),
            text(MIDDLE, 45.4, 31, "Joint", space=0.4), text(MIDDLE - 9.6, 73.2, 35, "Oil", space=0.4),
            ball(MIDDLE + 17.8, 60.8, 11, RED), ball(MIDDLE + 17.8, 60.8, 9.7, RED, (CREAM, 0.6)), text(MIDDLE + 17.8, 55.9, 5.2, "No.", CREAM), text(MIDDLE + 17.8, 68.9, 17, "3", CREAM),
            text(MIDDLE, 90.6, 7.4, "One drop. Not two.", space=0.3)]
    # the sides, where a hand would hold it
    for x in (MIDDLE - 47, MIDDLE + 47):
        out += [head(x, 45, 19), text(x, 65, 5.4, "Open all night", space=0.3), drop(x, 71.6, 1.7, RED)]
    # the back, over the seam: what it is for on the left of it, and what is in it on the right
    lines = ["For shoulders and knees.", "One drop on the joint.", "Wait. Then dance."]
    out += [text(5, 32, 8.2, "How to use it", middle=False)] + [text(5, 40.5 + 6.2 * n, 4.3, line, middle=False, space=0.1) for n, line in enumerate(lines)]
    lines = ["Do not drink, unless", "you are a robot."]
    out += [text(WIDE - 40, 32, 8.2, "350 ml", middle=False)] + [text(WIDE - 40, 40.5 + 6.2 * n, 4.3, line, middle=False, space=0.1) for n, line in enumerate(lines)]
    return (f'<svg xmlns="http://www.w3.org/2000/svg" width="{WIDE}mm" height="{HIGH}mm" viewBox="0 0 {WIDE} {HIGH}">\n' + "\n".join(out) + "\n</svg>\n")


if __name__ == "__main__":
    pathlib.Path(sys.argv[1]).write_text(label(), encoding="utf-8")
