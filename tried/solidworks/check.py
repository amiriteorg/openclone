"""Runs in the VM. Measures what FreeCAD and Blender saved in ~/work/out, with other software than the programs themselves.

    python3 /opt/check.py parts | motion | clash | strength | drawing | mill | picture | cuts      # "cuts" only draws, for the article
"""

import base64
import collections
import io
import math
import pathlib
import re
import struct
import subprocess
import sys
import xml.etree.ElementTree as xml
import zipfile
import zlib

import cv2
import numpy as np

import plan

OUT = pathlib.Path.home() / "work/out"


# --- What is in a FreeCAD file: a zip file with a list of objects, and the numbers of each in small files next to it ---

def snapshots(file):
    """The places of all parts in each snapshot: {part: (place, turn)}, with the turn as a matrix."""
    with zipfile.ZipFile(OUT / file) as box:
        tree = xml.fromstring(box.read("Document.xml"))
        found = []
        for thing in tree.iter("Object"):
            props = {p.get("name"): p for p in thing.iter("Property")}
            if "Placements" not in props or "Components" not in props:
                continue
            names = [link.get("value") for link in props["Components"].iter("Link")]
            data = box.read(props["Placements"].find("PlacementList").get("file"))
            count = struct.unpack("<I", data[:4])[0]
            rows = np.frombuffer(data[4:4 + 56 * count], "<f8").reshape(count, 7)
            found.append({name: (row[:3], matrix(row[3:])) for name, row in zip(names, rows)})
    return found


def matrix(q):
    """A turn that is written as four numbers, as a matrix of 3 by 3."""
    x, y, z, w = q / np.linalg.norm(q)
    return np.array([[1 - 2 * (y * y + z * z), 2 * (x * y - z * w), 2 * (x * z + y * w)],
                     [2 * (x * y + z * w), 1 - 2 * (x * x + z * z), 2 * (y * z - x * w)],
                     [2 * (x * z - y * w), 2 * (y * z + x * w), 1 - 2 * (x * x + y * y)]])


def around(angle):
    """A turn around the y axis, the way the hands of a clock go when you look at the front of the engine."""
    c, s = math.cos(math.radians(angle)), math.sin(math.radians(angle))
    return np.array([[c, 0, s], [0, 1, 0], [-s, 0, c]])


def result(file):
    """What the program for strength calculated: {name: numbers}, with a row for each point."""
    with zipfile.ZipFile(OUT / file) as box, zipfile.ZipFile(io.BytesIO(box.read("Data.zip"))) as inner:
        tree = xml.fromstring(inner.read(next(n for n in inner.namelist() if n.endswith("_0.vtu"))))
    found = {}
    for group in ("PointData", "Points"):
        for array in next(tree.iter(group)).iter("DataArray"):
            text, kind = "".join(array.text.split()), {"Float64": "<f8", "Float32": "<f4"}.get(array.get("type"))
            if kind:
                blocks = struct.unpack("<I", base64.b64decode(text[:8])[:4])[0]     # packed in blocks, and first a list of how long each is
                head = -(-4 * (3 + blocks) // 3) * 4
                sizes = struct.unpack(f"<{3 + blocks}I", base64.b64decode(text[:head])[:4 * (3 + blocks)])[3:]
                data, rows, at = base64.b64decode(text[head:]), b"", 0
                for size in sizes:
                    rows, at = rows + zlib.decompress(data[at:at + size]), at + size
                found[array.get("Name")] = np.frombuffer(rows, kind).reshape(-1, int(array.get("NumberOfComponents") or 1))
    return found


# --- What is in a mesh and in a STEP file ---

def mesh(file):
    """The parts in an OBJ or 3MF file: {name: (points, triangles)}."""
    if file.endswith(".3mf"):
        with zipfile.ZipFile(OUT / file) as box:
            tree = xml.fromstring(box.read(next(n for n in box.namelist() if n.endswith(".model"))))
        space = tree.tag[:tree.tag.index("}") + 1]
        return {f"part {n}": (np.array([[float(v.get(k)) for k in "xyz"] for v in thing.iter(space + "vertex")]),
                              np.array([[int(f.get(k)) for k in ("v1", "v2", "v3")] for f in thing.iter(space + "triangle")]))
                for n, thing in enumerate(tree.iter(space + "mesh"))}
    points, faces, name = [], collections.defaultdict(list), "all"
    for line in (OUT / file).read_text().splitlines():
        kind, *rest = line.split() or [""]
        if kind == "v":
            points.append([float(v) for v in rest[:3]])
        elif kind in "go" and rest:
            name = " ".join(rest)
        elif kind == "f":
            corners = [int(v.split("/")[0]) - 1 for v in rest]
            faces[name] += [[corners[0], a, b] for a, b in zip(corners[1:], corners[2:])]
    points = np.array(points)
    parts = {}
    for name, triangles in faces.items():
        used, triangles = np.unique(np.array(triangles), return_inverse=True)
        spots, same = np.unique(points[used].round(6), axis=0, return_inverse=True)     # each corner once
        parts[name] = spots, same.reshape(-1)[triangles.reshape(-1, 3)]
    return parts


def volume(part):
    points, triangles = part
    a, b, c = (points[triangles[:, i]] for i in range(3))
    return float(np.einsum("ij,ij->i", a, np.cross(b, c)).sum() / 6)


def closed(part):
    """Does every edge belong to two triangles that run along it in opposite directions?"""
    edges = collections.Counter(tuple(t[i:i + 2]) if i < 2 else (t[2], t[0]) for t in part[1].tolist() for i in range(3))
    return all(n == 1 and edges.get(edge[::-1]) == 1 for edge, n in edges.items())


def step(file):
    """What a STEP file says about each part: its round faces as (direction, place, diameter), and how many closed solids it is."""
    text = (OUT / file).read_text()
    lines = {int(n): (kind, rest) for n, kind, rest in re.findall(r"#(\d+)\s*=\s*([A-Z_0-9]+)\s*\((.*?)\);", text, re.S)}
    refs = {n: [int(v) for v in re.findall(r"#(\d+)", rest)] for n, (kind, rest) in lines.items()}

    def numbers(n):
        return np.array([float(v) for v in re.search(r"\(([^()]*)\)\s*$", lines[n][1]).group(1).split(",")])

    starts = [(n, re.match(r"\s*'([^']*)'", rest).group(1)) for n, (kind, rest) in sorted(lines.items()) if kind == "PRODUCT"]
    parts = {}
    for (first, name), (after, _) in zip(starts, starts[1:] + [(10 ** 9, "")]):
        inside = [n for n in lines if first <= n < after]
        rounds = set()
        for n in inside:
            if lines[n][0] != "CYLINDRICAL_SURFACE":
                continue
            place, along, _ = refs[refs[n][0]]
            along, place = numbers(along), numbers(place)
            axis = "xyz"[int(np.argmax(abs(along)))]
            keep = [i for i in range(3) if "xyz"[i] != axis]
            rounds.add((axis, *(round(float(place[i]), 4) + 0.0 for i in keep), round(2 * float(lines[n][1].rsplit(",", 1)[1]), 4)))
        parts[name] = rounds, sum(lines[n][0] == "CLOSED_SHELL" for n in inside)
    return parts


def wanted(crank=plan.CRANK, crown=plan.CROWN, wheel=plan.WHEEL):
    """Every part as the plan has it: from where to where it reaches, and its round faces and holes."""
    side, high = plan.ports(crank)
    swing, disc, long = plan.SHAFT + plan.REACH, crank + plan.DISC_WIDE, plan.piston(crank, crown)
    six = [("y", 15.5 * math.sin(math.radians(60 * n)), 15.5 * math.cos(math.radians(60 * n)), 10) for n in range(6)]
    return {
        "Frame": ((-20, 0, 0), (20, 8, swing + 20),
                  [("y", 0, swing, 40), ("y", 0, plan.SHAFT, 6), ("y", 0, swing, 5), ("y", side, high, 2.5), ("y", -side, high, 2.5)]),
        "Base": ((-50, -26, -10), (50, 38, 0), [("z", x, y, 16) for x in (-42, 42) for y in (-18, 30)]
                 + [("x", -24, -2, 4), ("x", 36, -2, 4), ("y", -48, -2, 4), ("y", 48, -2, 4)]),        # the soft edge
        "Crank": ((-disc, -12, -disc), (disc, 26, disc), [("y", 0, 0, 2 * disc), ("y", 0, -crank, 3.9), ("y", 0, 0, 5.9)]),
        "Flywheel": ((-wheel / 2, 14, -wheel / 2), (wheel / 2, 24, wheel / 2),
                     [("y", 0, 0, wheel), ("y", 0, 0, wheel - 14), ("y", 0, 0, 16), ("y", 0, 0, 6), *six]),
        "Cylinder": ((-8, -16, -22), (8, 13, 27),
                     [("z", 0, -8, 16), ("z", 0, -8, 10), ("z", 0, -8, 11), ("z", 0, -8, 6), ("y", 0, 0, 4.9), ("y", 0, plan.PORT, 2.5)]),
        "Piston": ((-4.95, -12.95, -4.5), (4.95, -3.05, long), [("y", 0, 0, 9), ("y", 0, 0, 4), ("z", 0, -8, 3), ("z", 0, -8, 9.9)]),
        "Nut": ((-4, 8.5, -4.6188), (4, 12.5, 4.6188), [("y", 0, 0, 5)]),
    }


# --- Do parts hit each other? ---
# Everything turns around the y axis. So each part is cut into thin slices from front to back once, and a slice only has to be turned and
# moved for each place of the turn. Where two parts of a slice overlap, points of 0.05 mm are counted.

FINE, LEFT, LOW, SIZE = 20, -52, -12, (2100, 2360)      # points in a millimetre, where the picture begins, and its size


def slices(part, at):
    """The outline of a part where y is "at": a list of closed lines of (x, z)."""
    points, triangles = part
    high = points[:, 1][triangles] - at
    ends = []
    for corners, h in zip(triangles[(high.min(1) < 0) & (high.max(1) > 0)], high[(high.min(1) < 0) & (high.max(1) > 0)]):
        ends.append([(points[corners[i]] * h[j] - points[corners[j]] * h[i]) / (h[j] - h[i])
                     for i, j in ((0, 1), (1, 2), (2, 0)) if (h[i] < 0) != (h[j] < 0)])
    return np.array(ends)[:, :, [0, 2]] if ends else np.zeros((0, 2, 2))


def fill(ends):
    """Which points are inside an outline of loose pieces of line? Going up from below, every line that is crossed changes the answer."""
    image = np.zeros(SIZE[::-1], bool)
    a, b = ((ends[:, i] - (LEFT, LOW)) * FINE - 0.5 for i in (0, 1))        # so that whole numbers are the middles of the points
    a, b = np.where(a[:, :1] < b[:, :1], a, b), np.where(a[:, :1] < b[:, :1], b, a)
    first = np.ceil(a[:, 0]).astype(int)
    count = np.maximum(np.ceil(b[:, 0]).astype(int) - first, 0)
    line = np.repeat(np.arange(len(a)), count)
    column = np.repeat(first, count) + np.arange(count.sum()) - np.repeat(np.cumsum(count) - count, count)
    slope = (b[line, 1] - a[line, 1]) / (b[line, 0] - a[line, 0])
    row = np.ceil(a[line, 1] + slope * (column - a[line, 0])).astype(int)
    np.logical_xor.at(image, (row, column), True)
    low, high = row.min(), row.max() + 1
    image[low:high] = np.logical_xor.accumulate(image[low:high], axis=0)
    return image


def overlaps(parts, places, thick=0.25, pairs=None):
    """How much of two parts is in the same place, in mm3, for each place of the turn: [{(one, other): mm3}]. Slivers thinner than 0.1 mm don't count."""
    names = list(places[0])
    found = [collections.Counter() for _ in places]
    front, back = min(p[0][:, 1].min() for p in parts.values()), max(p[0][:, 1].max() for p in parts.values())
    for at in np.arange(front + thick / 2, back, thick):
        cut = {name: slices(parts[name], at) for name in names}
        cut = {name: ends for name, ends in cut.items() if len(ends)}
        for place, count in zip(places, found):
            drawn = {}
            for name, ends in cut.items():
                spot, how = place[name]
                deep = np.insert(ends, 1, at, axis=2)               # the outline has x and z. This is y
                drawn[name] = fill((deep @ how.T + spot)[:, :, [0, 2]])
            for i, one in enumerate(drawn):
                for other in list(drawn)[i + 1:]:
                    both = cv2.morphologyEx((drawn[one] & drawn[other]).astype(np.uint8), cv2.MORPH_OPEN, np.ones((3, 3), np.uint8))
                    if both.any():
                        count[one, other] += both.sum() / FINE ** 2 * thick
    return found


# --- The steps ---

def clash(shapes="parts", file="engine.FCStd", each=1):
    """Which parts are in the same place, and how much of them, in 24 places of one turn?"""
    places = snapshots(file)[-24:]
    chosen = range(0, len(places), int(each))
    for n, found in zip(chosen, overlaps(mesh(f"{shapes}.obj"), [places[i] for i in chosen])):
        print(f"{15 * n:3} degrees from the bottom:", ", ".join(f"{a} in {b} {v:.1f} mm3" for (a, b), v in found.items()) or "nothing")


def parts(name="parts", crank=plan.CRANK, crown=plan.WRONG_CROWN, wheel=plan.WRONG_WHEEL):
    """Has every part the size of the plan, and is each one closed solid?"""
    solid, shape = step(f"{name}.step"), mesh(f"{name}.obj")
    for part, (low, high, rounds) in wanted(float(crank), float(crown), float(wheel)).items():
        points = shape[part][0]
        off = max(abs(points.min(0) - low).max(), abs(points.max(0) - high).max())
        got, shells = solid[part]
        rest, away = set(got), []
        for axis, a, b, wide in rounds:     # the round face of this kind that is nearest
            best = min((r for r in rest if r[0] == axis), key=lambda r: max(abs(r[1] - a), abs(r[2] - b), abs(r[3] - wide)), default=None)
            away.append(max(abs(best[1] - a), abs(best[2] - b), abs(best[3] - wide)) if best else math.inf)
            rest.discard(best)
        print(f"{part}: outside {off:.4f} mm off, {len(rounds)} round faces at most {max(away):.4f} mm off, others {sorted(rest) or 'none'}, "
              f"{shells} closed shell(s) in the STEP file, mesh closed: {closed(shape[part])}, {volume(shape[part]):.1f} mm3")


def motion(file="engine.FCStd", crank=plan.CRANK):
    """Is every part where the plan says, in 24 places of one turn? The crank pin starts at the bottom."""
    crank = float(crank)
    places = snapshots(file)[-24:]
    print(len(places), "places")
    pin, swing = np.array([0, 0, -crank]), np.array([0, 0, plan.SHAFT + plan.REACH])
    shaft, worst, leans, depths, way = np.array([0, 0, plan.SHAFT]), {}, [], [], None
    for step, place in enumerate(places):
        if step == 1:   # which way does it turn?
            way = 1 if (place["Crank"][1] @ pin)[0] < 0 else -1
        turn = around((way or 1) * 15 * step)
        at = shaft + turn @ pin
        down = at - swing
        lean = around(math.degrees(math.atan2(-down[0], -down[2])))
        want = {"Frame": (np.zeros(3), np.eye(3)), "Base": (np.zeros(3), np.eye(3)), "Crank": (shaft, turn), "Flywheel": (shaft, turn),
                "Cylinder": (swing, lean), "Nut": (swing, lean), "Piston": (at, lean)}
        for name, (spot, how) in want.items():
            got, is_turned = place[name]
            # The two ends of the longest line in the part: how far are they from their places?
            off = max(np.linalg.norm(got + is_turned @ p - spot - how @ p) for p in (np.array([0, 0, 0]), np.array([0, 0, 50]), np.array([50, 0, 0])))
            worst[name] = max(worst.get(name, 0), off)
        real = place["Cylinder"][1] @ np.array([0, 0, 1])
        leans.append(math.degrees(math.atan2(real[0], real[2])))
        depths.append(np.linalg.norm(place["Piston"][0] - place["Cylinder"][0]))
    print("farthest from the plan, in mm:", {k: round(float(v), 4) for k, v in worst.items()})
    print(f"the cylinder leans from {min(leans):.2f} to {max(leans):.2f} degrees, planned {plan.lean(crank):.2f}")
    print(f"the piston moves {max(depths) - min(depths):.3f} mm, planned {2 * crank:g}")


def strength(file="strength.FCStd"):
    """How far does the frame bend at the swing pin, next to the school formula?"""
    found = result(file)
    points, moved = found["Points"], found["Displacement"]
    away = np.hypot(points[:, 0], points[:, 2] - plan.SHAFT - plan.REACH)
    hole, foot = away < 2.5 + 0.01, points[:, 2] < 0.01
    print(f"{len(points)} points, from {points.min(0).round(3)} to {points.max(0).round(3)}, moved at most {np.linalg.norm(moved, axis=1).max():.4f}")
    print(f"the lower edge ({foot.sum()} points) moved {np.abs(moved[foot]).max():.4f} mm")
    got = -moved[hole, 1].mean()
    print(f"the hole of the swing pin ({hole.sum()} points) moved {got:.4f} mm to the front, planned {plan.bends():.4f}: {100 * (got / plan.bends() - 1):+.1f} percent")


def drawing(file="frame.pdf"):
    """Are the numbers on the sheet the plan's, and is the frame on the paper as large as the frame itself?"""
    said = subprocess.run(["pdftotext", "-bbox", OUT / file, "-"], capture_output=True, text=True, check=True).stdout
    words = [(float(x), float(y), text) for x, y, text in re.findall(r'<word xMin="([\d.]+)" yMin="([\d.]+)" .*?>(.*?)</word>', said)]
    aside, high = plan.ports()
    want = {"width": 40, "thickness": 8, "height": 94, "shaft": plan.SHAFT, "swing pin": plan.SHAFT + plan.REACH, "steam holes": high, "between them": 2 * aside,
            "shaft hole": "⌀6", "pin hole": "⌀5", "steam hole": "⌀2.5"}
    found = {name: (n if isinstance(n, str) else f"{n:.2f}".rstrip("0").rstrip(".")) for name, n in want.items()}
    texts = [text for x, y, text in words if 260 < x < 590 and 60 < y < 432]        # where the drawing is. The rest is the border and its texts
    print("on the sheet:", texts)
    print("missing:", [f"{name} {n}" for name, n in found.items() if n not in texts] or "none", "| R20:", "R20" in texts or {"R2", "0"} <= set(texts))       # it stands at an angle, and is read in two pieces
    # The paper itself, 1000 points on an inch. The thick lines around the grey faces: from the middle of one to the middle of the next.
    subprocess.run(["pdftoppm", "-r", "1000", "-gray", "-singlefile", OUT / file, "/tmp/sheet"], check=True)
    sheet = cv2.imread("/tmp/sheet.pgm", 0)
    each = 25.4 / 1000
    grey = (np.abs(sheet.astype(int) - 243) < 3).astype(np.uint8)
    count, _, boxes, _ = cv2.connectedComponentsWithStats(grey)
    faces = sorted((b for b in boxes[1:] if b[4] > 100_000), key=lambda b: b[0])
    left, right = min(b[0] for b in faces if b[2] > 1000), max(b[0] + b[2] for b in faces if b[2] > 1000)
    row = sheet[int(np.median([b[1] + b[3] for b in faces])) - 400]
    dark = [(g[0] + g[-1]) / 2 for g in np.split(np.flatnonzero(row < 80), np.flatnonzero(np.diff(np.flatnonzero(row < 80)) > 1) + 1)
            if len(g) > 12]     # only the thick ones
    near = [d for d in dark if left - 60 < d < right + 60]
    print(f"on the paper: the frame is {(near[-1] - near[0]) * each:.2f} mm wide, planned {plan.FRAME[0]}")
    sides = [d for d in dark if right + 60 < d < right + 1500]
    print(f"from the side: {(sides[1] - sides[0]) * each:.2f} mm thick, planned {plan.FRAME[1]}")


def machine(file):
    """Follow the instructions the way the machine would: every line of them as (which tool, how it moves, from, to, the points on the way)."""
    at, mode, tool, moves, holes = np.array([math.nan, math.nan, 50.0]), None, None, [], []
    for text in (OUT / file).read_text().splitlines():
        said = {key: float(n) for key, n in re.findall(r"([A-Z])(-?[\d.]+)", re.sub(r"\(.*?\)", "", text))}
        tool = int(said["T"]) if "T" in said else tool
        code = said.get("G")
        if code in (0, 1, 2, 3, 81):
            to = np.array([said.get(axis, now) for axis, now in zip("XYZ", at)])
            if code == 81:      # a hole: down with the drill, and back up
                holes.append((tool, to))
                continue
            way = [at + (to - at) * t for t in np.linspace(0, 1, 200)]
            if code in (2, 3):  # a part of a circle: clockwise or the other way
                mid = at[:2] + [said["I"], said["J"]]
                size, one, two = math.hypot(*(at[:2] - mid)), math.atan2(*(at[:2] - mid)[::-1]), math.atan2(*(to[:2] - mid)[::-1])
                turn = -((one - two) % math.tau) if code == 2 else (two - one) % math.tau
                way = [np.array([*(mid + size * np.array([math.cos(a), math.sin(a)])), to[2]]) for a in one + turn * np.linspace(0, 1, 800)]
                assert abs(size - math.hypot(*(to[:2] - mid))) < 0.002, text
            moves.append((tool, "fast" if code == 0 else "cut", at, to, np.array(way)))
            at = to
    return moves, holes


def to_outline(points, crank=plan.CRANK):
    """How far each point is from the outline of the frame. Below nothing: inside it."""
    x, y = np.abs(points[:, 0]), points[:, 1]
    top, half = plan.SHAFT + plan.REACH, plan.FRAME[0] / 2
    round_part = np.hypot(x, y - top) - half
    dx, dy = x - half, -y
    flat = np.where((dx > 0) & (dy > 0), np.hypot(dx, dy), np.maximum(dx, dy))
    return np.where(y > top, round_part, flat)


def mill(file="right.nc"):
    """Would the machine cut out the frame of the plan? The plate lies on its back: what was up is y now, and the top of the plate is 0."""
    moves, holes = machine(file)
    drills, thick, (aside, high) = {2: 6, 3: 5, 4: 2.5}, plan.FRAME[1], plan.ports()
    want = [(0, plan.SHAFT, 6), (0, plan.SHAFT + plan.REACH, 5), (-aside, high, 2.5), (aside, high, 2.5)]
    print(len(holes), "holes,", len(moves), "moves")
    for (tool, to), (x, y, wide) in zip(holes, want):
        tip = drills[tool] / 2 / math.tan(math.radians(119 / 2))    # the drill in FreeCAD's box has a tip of 119 degrees
        print(f"hole of {drills[tool]} (planned {wide}) at {to[0]:.3f}, {to[1]:.3f}: {math.hypot(to[0] - x, to[1] - y):.4f} mm off, full width to {-to[2] - tip:.3f} deep")
    fast = [(a, b) for _, how, a, b, _ in moves if how == "fast"]
    up = [a[2] < 0 and np.allclose(a[:2], b[:2]) and b[2] > a[2] for a, b in fast]     # straight out of the slot it has just cut
    print(f"fast moves: {sum(up)} straight up out of its own slot, the lowest of the other {len(up) - sum(up)} is {min(min(a[2], b[2]) for (a, b), out in zip(fast, up) if not out):.1f} mm above the plate")
    cuts = [m for m in moves if m[1] == "cut"]
    print("cutting with tool", {m[0] for m in cuts})
    for level in sorted({round(float(m[3][2]), 3) for m in cuts}, reverse=True):
        way = np.concatenate([m[4] for m in cuts if abs(m[2][2] - level) < 1e-6 and abs(m[3][2] - level) < 1e-6])
        off = to_outline(way)
        print(f"  {-level:4} deep: the cutter's middle is {off.min():.4f} to {off.max():.4f} mm from the outline, the ends of the loop {np.linalg.norm(way[0] - way[-1]):.4f} mm apart")
    print(f"through the plate of {thick}: {-min(m[3][2] for m in cuts) - thick:.2f} mm, planned {plan.THROUGH}")


def middle(part):
    """The middle of a solid's weight."""
    points, triangles = part
    a, b, c = (points[triangles[:, i]] for i in range(3))
    each = np.einsum("ij,ij->i", a, np.cross(b, c))
    return ((a + b + c) / 4 * each[:, None]).sum(0) / each.sum()


def picture(turned="turned.obj", folder="turn"):
    """Are the parts in Blender where the plan has them after a quarter of a turn, and does the film run without a jump?"""
    drawn, now = mesh("right.obj"), mesh(turned)
    turn, shaft, swing = around(90), np.array([0, 0, plan.SHAFT]), np.array([0, 0, plan.SHAFT + plan.REACH])
    at = shaft + turn @ [0, 0, -plan.CRANK]
    down = at - swing
    lean = around(math.degrees(math.atan2(-down[0], -down[2])))
    places = {"Frame": (np.zeros(3), np.eye(3)), "Base": (np.zeros(3), np.eye(3)), "Crank": (shaft, turn), "Flywheel": (shaft, turn),
              "Cylinder": (swing, lean), "Nut": (swing, lean), "Piston": (at, lean)}
    for name, (spot, how) in places.items():
        points, triangles = now[next(n for n in now if n.startswith(name))]
        points = points[:, [0, 2, 1]] * [50, -50, 50]        # Blender's file has y up, and the engine is 50 times as large there
        want = middle(drawn[name]) @ how.T + spot
        corners = drawn[name][0] @ how.T + spot             # the edges are round now, so a corner may be a little away from the nearest point
        far = max(np.linalg.norm(points - c, axis=1).min() for c in corners)
        print(f"{name}: its middle is {np.linalg.norm(middle((points, triangles)) - want):.4f} mm off, no corner is more than {far:.2f} mm from its place")
    files = sorted((OUT / folder).glob("0*.png"))
    shots = [cv2.imread(str(file)).astype(float) for file in files]
    steps = [np.abs(one - two).mean() for one, two in zip(shots, shots[1:] + shots[:1])]
    print(f"{len(files)} pictures. From one to the next, {min(steps[:-1]):.2f} to {max(steps[:-1]):.2f} of 255 change on average, and from the last to the first {steps[-1]:.2f}")


# --- Drawings for the article ---

def cuts():
    """The engine cut open, with the wrong numbers and with the right ones. What two parts share is red."""
    (OUT / "pictures").mkdir(exist_ok=True)
    place = snapshots("engine.FCStd")[-24:][12]         # the crank is at the top
    grey, dark, light = (150, 143, 138), (104, 98, 94), (205, 200, 196)
    for name, file in ("before", "parts.obj"), ("after", "right.obj"):
        both = []
        # Through the middle of the cylinder, and through the middle of the flywheel
        for y, colours, (left, right, low, high) in ((-8.01, {"Cylinder": grey, "Piston": light, "Crank": dark}, (-22, 22, 19, 106)),
                                                    (19, {"Base": grey, "Flywheel": light, "Crank": dark}, (-52, 52, -12, 75))):
            image, masks = np.full((*SIZE[::-1], 3), (20, 18, 18), np.uint8), {}
            for part, colour in colours.items():
                spot, how = place[part]
                ends = slices(mesh(file)[part], y)
                masks[part] = fill((np.insert(ends, 1, y, axis=2) @ how.T + spot)[:, :, [0, 2]])
                image[masks[part]] = colour
            for part, mask in masks.items():
                edge = mask & ~cv2.erode(mask.astype(np.uint8), np.ones((7, 7), np.uint8)).astype(bool)
                image[edge] = (240, 240, 238)
            parts_ = list(masks.values())
            shared = (parts_[0] & parts_[1]).astype(np.uint8)
            image[cv2.morphologyEx(shared, cv2.MORPH_OPEN, np.ones((5, 5), np.uint8)).astype(bool)] = (60, 70, 250)
            box = [int((v - o) * FINE) for v, o in ((left, LEFT), (right, LEFT), (low, LOW), (high, LOW))]
            both.append(image[max(box[2], 0):box[3], max(box[0], 0):box[1]][::-1])
        tall = 1400
        both = [cv2.resize(b, (round(b.shape[1] * tall / b.shape[0]), tall), interpolation=cv2.INTER_AREA) for b in both]
        cv2.imwrite(str(OUT / f"pictures/clash-{name}.png"), np.hstack(both[::-1]))        # the wheel first, so that the line in the middle of the page shows its mistake
        print(name, both[0].shape, both[1].shape)


if __name__ == "__main__":
    globals()[sys.argv[1]](*sys.argv[2:])
