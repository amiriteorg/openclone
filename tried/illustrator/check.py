"""Runs in the VM. Measures what the programs saved in ~/work/out, with other software than the programs themselves.

    python3 /opt/check.py trace | badge | lettering | pattern | sizes | print
    python3 /opt/check.py pictures    draws the pictures of the article from the same files. pictures.sh does the rest
"""

import math
import pathlib
import re
import subprocess
import sys
import xml.etree.ElementTree as xml

import cv2
import numpy as np

import badge as plan
import sketch

PERIOD = 25, 25  # the size of a tile of the pattern, in millimetres
OUT, MM = pathlib.Path.home() / "work/out", 24  # points of our pictures in a millimetre
SVG = "{http://www.w3.org/2000/svg}"
LINK = "{http://www.w3.org/1999/xlink}href"


def picture(name, page=1):
    """The file as a picture of 24 points a millimetre, drawn by librsvg or Poppler. Transparent parts turn white."""
    file, dpi = OUT / name, str(MM * 25.4)
    if file.suffix == ".svg":
        data = subprocess.run(["rsvg-convert", "-d", dpi, "-p", dpi, "-b", "white", file], check=True, capture_output=True).stdout
    else:
        data = subprocess.run(["pdftoppm", "-png", "-r", dpi, "-f", str(page), "-l", str(page), file], check=True, capture_output=True).stdout
    return cv2.imdecode(np.frombuffer(data, np.uint8), cv2.IMREAD_COLOR)[..., ::-1]


def colour(text):
    return np.array([int(text[i:i + 2], 16) for i in (1, 3, 5)])


def like(image, text, away=40):
    """Which points have this colour, more or less?"""
    return np.abs(image.astype(int) - colour(text)).sum(axis=-1) <= away


# --- What is in an SVG file ---

def matrix(text):
    """An SVG transform as a matrix of 3 by 3."""
    whole = np.eye(3)
    for name, numbers in re.findall(r"(\w+)\(([^)]*)\)", text or ""):
        n = [float(v) for v in re.split(r"[\s,]+", numbers.strip())]
        if name == "matrix":
            one = [[n[0], n[2], n[4]], [n[1], n[3], n[5]]]
        elif name == "translate":
            one = [[1, 0, n[0]], [0, 1, n[1] if len(n) > 1 else 0]]
        elif name == "scale":
            one = [[n[0], 0, 0], [0, n[-1], 0]]
        elif name == "rotate":
            c, s = math.cos(math.radians(n[0])), math.sin(math.radians(n[0]))
            x, y = n[1:] or (0, 0)
            one = [[c, -s, x - c * x + s * y], [s, c, y - s * x - c * y]]
        else:
            raise ValueError(f"unknown transform {name}")
        whole = whole @ np.array([*one, [0, 0, 1]])
    return whole


def shapes(name):
    """Every element that is drawn, with its place on the page in millimetres."""
    root = xml.parse(OUT / name).getroot()
    left, top, width, _ = map(float, root.get("viewBox").split())
    scale = float(root.get("width").removesuffix("mm")) / width
    page = np.array([[scale, 0, -left * scale], [0, scale, -top * scale], [0, 0, 1]])

    def walk(item, place):
        for part in item:
            if part.tag in (SVG + "defs", SVG + "clipPath") or not part.tag.startswith(SVG):
                continue
            here = place @ matrix(part.get("transform"))
            yield part, here
            yield from walk(part, here)
    return list(walk(root, page))


def number(part, *names):
    return next((float(part.get(n)) for n in names if part.get(n) is not None), 0.0)


def ovals(items):
    """Middle x, middle y, and half the width and the height of each circle and ellipse."""
    for part, place in items:
        if part.tag in (SVG + "circle", SVG + "ellipse"):
            x, y, _ = place @ [number(part, "cx"), number(part, "cy"), 1]
            sizes = np.hypot(place[0, :2], place[1, :2])
            yield part, (x, y, number(part, "rx", "r") * sizes[0], number(part, "ry", "r") * sizes[1])


def boxes(items):
    """Left, top, width, height and roundness of each rectangle."""
    for part, place in items:
        if part.tag == SVG + "rect":
            x, y, _ = place @ [number(part, "x"), number(part, "y"), 1]
            sizes = np.hypot(place[0, :2], place[1, :2])
            yield part, (x, y, number(part, "width") * sizes[0], number(part, "height") * sizes[1], number(part, "rx", "ry") * sizes[0])


def nearest(wanted, found):
    """The shape that fits best, and its largest difference in millimetres."""
    away, best = min(((max(abs(a - b) for a, b in zip(wanted, have)), part) for part, have in found), key=lambda pair: pair[0], default=(math.inf, None))
    return away, best


# --- One function for each job ---

def trace():
    drawn = picture("trace.svg").min(axis=2) < 128
    lines = [sketch.circle(*c) for c in plan.CIRCLES.values()] + [sketch.rectangle(*r) for r in [*plan.RECTANGLES.values(), *plan.BARS]]
    exact = np.zeros(drawn.shape, np.uint8)
    for line in lines:
        cv2.polylines(exact, [np.round(line * MM * 16).astype(np.int32).reshape(-1, 1, 2)], True, 1, 1, shift=4)
    from_plan = cv2.distanceTransform(1 - exact, cv2.DIST_L2, 5)[drawn] / MM
    from_trace = cv2.distanceTransform(1 - drawn.astype(np.uint8), cv2.DIST_L2, 5)[exact > 0] / MM
    text = (OUT / "trace.svg").read_text()
    paths = re.findall(r'\sd="([^"]*)"', text)
    print(f"farthest traced point from the plan: {from_plan.max():.2f} mm, 99 of 100 within {np.percentile(from_plan, 99):.2f} mm")
    print(f"farthest planned point from the trace: {from_trace.max():.2f} mm, 99 of 100 within {np.percentile(from_trace, 99):.2f} mm")
    print(f"ink on {drawn.mean():.1%} of the page, pictures in the file: {text.count('<image')}")
    print(f"paths: {len(paths)}, closed outlines: {sum(p.lower().count('z') for p in paths)}, corners and curves: {sum(nodes(p) for p in paths)}")


def nodes(path):
    """How many points a path has."""
    needs = {"m": 2, "l": 2, "h": 1, "v": 1, "c": 6, "s": 4, "q": 4, "t": 2, "a": 7}
    return sum(len(re.findall(r"-?(?:\d+\.?\d*|\.\d+)(?:e-?\d+)?", numbers)) // needs[letter.lower()]
               for letter, numbers in re.findall(r"([mlhvcsqtaMLHVCSQTA])([^a-df-zA-DF-Z]*)", path))


def badge():
    items = shapes("badge.svg")
    print("Farthest from the plan, in millimetres:")
    round_, square = list(ovals(items)), list(boxes(items))
    for name, (x, y, r) in plan.CIRCLES.items():
        print(f"  {name}: {nearest((x, y, r, r), round_)[0]:.3f}")
    for name, wanted in plan.RECTANGLES.items():
        if name not in ("body", "mouth"):  # those two are cut, so they are measured in the picture below
            print(f"  {name}: {nearest(wanted, square)[0]:.3f}")
    image = picture("badge.svg")
    at = lambda x, y: image[round(y * MM), round(x * MM)]
    print("behind the bars of the mouth:", ", ".join("#%02x%02x%02x" % tuple(at(x + w / 2, y + h / 2)) for x, y, w, h, _ in plan.BARS),
          "and the head is", "#%02x%02x%02x" % tuple(at(50, 35)))
    print("the mouth itself:", "#%02x%02x%02x" % tuple(at(41.7, 52.2)))
    turn = np.radians(np.arange(0, 360, .1))
    ray = like(np.array([at(50 + 33 * math.cos(a), 50 + 33 * math.sin(a)) for a in turn]), plan.INKS["mint"])
    print("rays that begin on the upper half of the rim:", int((~ray[1800:-1] & ray[1801:]).sum()))
    clones = [part for part, _ in items if part.tag == SVG + "use"]
    print("clones in the file:", len(clones), "of", len({part.get(LINK) for part in clones}), "shape")
    print("points in all paths:", sum(nodes(part.get("d", "")) for part, _ in items if part.tag == SVG + "path"),
          "shapes:", sum(part.tag in {SVG + t for t in ("circle", "ellipse", "rect", "path", "use")} for part, _ in items))


def lettering():
    texts = [part for part, _ in shapes("badge.svg") if part.tag == SVG + "text"]
    print("text in the file:", [" ".join("".join(part.itertext()).split()) for part in texts],
          "on a path:", sum(part.find(f".//{SVG}textPath") is not None for part in texts))
    image = picture("sizes/badge.pdf")  # librsvg can't set text on a path, so this looks at the PDF
    y, x = np.mgrid[0:image.shape[0], 0:image.shape[1]] / MM - 50
    away, turn = np.hypot(x, y), np.degrees(np.arctan2(y, x))  # 0 is right, 90 is down
    letters = like(image, plan.PAPER, 60) & (away > 35.6) & (away < 45.4)
    for name, half, middle in (("upper", turn < 0, -90), ("lower", turn > 0, 90)):
        found = letters & half
        print(f"{name} half: from {turn[found].min():.2f} to {turn[found].max():.2f} degrees, "
              f"so {(turn[found].min() + turn[found].max()) / 2 - middle:+.2f} from the middle; "
              f"{away[found].min():.2f} to {away[found].max():.2f} mm from the middle of the badge")


def pattern():
    items = shapes("pattern.svg")
    clones = [part for part, _ in items if part.tag == SVG + "use"]
    print("clones:", len(clones), "of", len({part.get(LINK) for part in clones}), "shapes")
    one, two = picture("pattern.svg"), picture("pattern-changed.svg")
    across, down = round(PERIOD[0] * MM), round(PERIOD[1] * MM)
    for way, a, b in (("across", one[:, :-across], one[:, across:]), ("down", one[:-down], one[down:])):
        print(f"one tile further {way}: {(np.abs(a.astype(int) - b).sum(axis=2) > 60).mean():.2%} of the points differ")
    for name, image in (("before", one), ("after one change", two)):
        print(name, {ink: f"{like(image, value).mean():.2%}" for ink, value in plan.INKS.items()})


def sizes():
    for file in sorted(OUT.glob("sizes/*")):
        kind = file.suffix[1:]
        if kind == "png":
            size = "%d x %d points" % cv2.imread(str(file)).shape[1::-1]
        elif kind == "svg":
            root = xml.parse(file).getroot()
            size = f"{root.get('width')} x {root.get('height')}"
        else:
            size = re.search(r"Page size: +([\d.]+) x ([\d.]+)", say("pdfinfo", file))
            size = " x ".join(f"{float(v) / 72 * 25.4:.2f}" for v in size.groups()) + " mm"
        print(f"{file.name}: {size}, {file.stat().st_size / 1000:.0f} kB")


def say(*words):
    return subprocess.run([str(word) for word in words], check=True, capture_output=True, text=True).stdout


def plates(name):
    """Ghostscript makes a picture of each printing plate, as a print shop would see them."""
    folder = OUT / f"plates-{name}"
    folder.mkdir(exist_ok=True)
    say("gs", "-q", "-dNOPAUSE", "-dBATCH", "-dSAFER", "-sDEVICE=tiffsep", f"-r{MM * 25.4}", f"-sOutputFile={folder}/plate.tif", OUT / f"{name}.pdf")
    for plate in sorted(folder.glob("plate*(*).tif")):
        ink = 255 - cv2.imread(str(plate), cv2.IMREAD_GRAYSCALE)
        edge = (ink.shape[0] - round(106 * MM)) // 2  # the marks stand outside the page and its spare edge
        page = ink[edge:-edge, edge:-edge] if edge > 1 else ink
        on = (page > 25).sum()
        print(f"  {plate.stem[6:-1]}: ink on {on / page.size:.2%} of the page ({on / MM ** 2:.2f} mm2, at most {page.max() / 2.55:.0f}%), and on {((ink > 25).sum() - on) / MM ** 2:.1f} mm2 around it")


def print_():
    print("\n".join(line for line in say("pdfinfo", "-box", OUT / "print.pdf").splitlines() if "Box" in line or "Pages" in line or "PDF version" in line))
    print("fonts:", len(say("pdffonts", OUT / "print.pdf").splitlines()) - 2, "pictures:", len(say("pdfimages", "-list", OUT / "print.pdf").splitlines()) - 2)
    print("plates, saved for a printer:")
    plates("print")
    print("plates, saved with the settings as they were:")
    plates("print-web")


# --- The pictures of the article ---

def points(path, place):
    """Every point that a person would have to move by hand to change this path, in millimetres."""
    x = y = left = top = 0
    for letter, numbers in re.findall(r"([mlhvcaz])([^a-df-z]*)", path, re.I):
        n = [float(v) for v in re.findall(r"-?(?:\d+\.?\d*|\.\d+)(?:e-?\d+)?", numbers)]
        kind, far = letter.lower(), letter.islower()
        if kind == "z":
            x, y = left, top
        step = {"m": 2, "l": 2, "h": 1, "v": 1, "c": 6, "a": 7}.get(kind, 1)
        for at in range(0, len(n), step):
            to = n[at:at + step]
            if kind == "h":
                x = to[0] + x * far
            elif kind == "v":
                y = to[0] + y * far
            else:
                x, y = to[-2] + x * far, to[-1] + y * far
            if kind == "m" and at == 0:
                left, top = x, y
            yield (place @ [x, y, 1])[:2]


def corners(part, place):
    """The points of a shape, as Inkscape shows them after Path, Object to Path."""
    if part.tag == SVG + "path":
        yield from points(part.get("d"), place)
    elif part.tag == SVG + "circle" and "fill:none" not in part.get("style"):
        x, y, r = (number(part, name) for name in ("cx", "cy", "r"))
        yield from ((place @ [*p, 1])[:2] for p in ((x + r, y), (x, y + r), (x - r, y), (x, y - r)))
    elif part.tag == SVG + "rect":
        x, y, w, h, r = (number(part, name) for name in ("x", "y", "width", "height", "rx"))
        ends = [(x + a * w + (r if a == 0 else -r) * (not up), y + b * h + (r if b == 0 else -r) * up) for a in (0, 1) for b in (0, 1) for up in (0, 1)]
        yield from ((place @ [*p, 1])[:2] for p in dict.fromkeys(ends))


def pictures():
    """Larger than the page shows them, as PNG."""
    folder = OUT / "pictures"
    folder.mkdir(exist_ok=True)

    def save(name, image):
        cv2.imwrite(str(folder / f"{name}.png"), np.clip(image, 0, 255).astype(np.uint8)[..., ::-1])

    save("trace", picture("trace.svg"))
    for name, file in (("before", "pattern.svg"), ("after", "pattern-changed.svg")):
        save(f"pattern-{name}", cv2.resize(picture(file), None, fx=1 / 3, fy=1 / 3, interpolation=cv2.INTER_AREA))  # the mean of nine points. Leaving out eight of them made the edges jagged
    left, top, right, bottom, big = 26, 19, 74, 59, 2  # the head
    for name in ("trace", "badge"):
        seen = picture(f"{name}.svg")
        seen = cv2.resize(seen, None, fx=big, fy=big, interpolation=cv2.INTER_CUBIC) * .35 + 255 * .65  # pale, so that the points stand out
        seen = np.ascontiguousarray(seen.astype(np.uint8))
        found = [spot for part, place in shapes(f"{name}.svg") for spot in corners(part, place)]
        found = [spot for spot in found if left < spot[0] < right and top < spot[1] < bottom]
        for x, y in found:
            cv2.circle(seen, (round(x * MM * big), round(y * MM * big)), 9, colour(plan.INKS["dark"]).tolist(), -1, cv2.LINE_AA)
        save(f"points-{name}", seen[top * MM * big:bottom * MM * big, left * MM * big:right * MM * big])
        print(f"{name}: {len(found)} points in the picture of the head")
    paper, inks = colour(plan.PAPER) / 255, {"Dark green": "dark", "Mint": "mint", "Red": "red"}
    ink = {name: 1 - cv2.imread(str(OUT / f"plates-print/plate({plate}).tif"), cv2.IMREAD_GRAYSCALE)[..., None] / 255 for plate, name in inks.items()}
    layers = [1 - on * (1 - colour(plan.INKS[name]) / 255 / paper) for name, on in ink.items()]
    for name, layer in zip([*inks.values(), "all"], [*layers, layers[0] * layers[1] * layers[2]]):
        save(f"plate-{name}", 255 * paper * layer)


if __name__ == "__main__":
    globals()[{"print": "print_"}.get(sys.argv[1], sys.argv[1])]()
