"""Runs in the VM. Measures what the program saved in ~/work/out, with other software than the program itself.

    /opt/check/bin/python3 /opt/check.py build      the robot: is every part closed, how many holes and rivets, how round are its edges
    /opt/check/bin/python3 /opt/check.py sculpt     the toad: is it one closed skin, are both sides alike, does a harder press go deeper
    /opt/check/bin/python3 /opt/check.py cloth      the blanket: does it lie still, does it go through the robot, the ground or itself
    /opt/check/bin/python3 /opt/check.py water      the glass: how much water is in it and next to it, how flat and how still is it, is the robot whole
    /opt/check/bin/python3 /opt/check.py fire       the campfire: does it move, how much light does it give, where does the smoke go
    /opt/check/bin/python3 /opt/check.py fur        the fox: how many hairs, how long are they, where do they start
    /opt/check/bin/python3 /opt/check.py plants     the forest: how many of each kind, do they stand on the ground, do they leave the path free
    /opt/check/bin/python3 /opt/check.py walk       the walking robot: does a foot slide or sink in, does the end meet the beginning, are the hoses crushed
    /opt/check/bin/python3 /opt/check.py fall       the cans: how many fell, do they lie still, is one stuck in another, is the robot whole
    /opt/check/bin/python3 /opt/check.py picture    the last picture: how large it is, is there grain, is the robot sharper than the background

Each job has its own folder there. The shapes are OBJ and USD files, which are plain text.
"""

import collections
import gzip
import pathlib
import re
import struct
import sys

import cv2
import numpy

import solid

OUT = pathlib.Path.home() / "work/out"


def shapes(path):
    """The things in an OBJ file: for each its name, its points, its faces as triangles, and its real faces, each as the row of its corners."""
    points, found, name, faces = [], [], None, []
    with open(path) as lines:
        for line in lines:
            if line.startswith("v "):
                points.append(line[2:])
            elif line.startswith("f "):
                faces.append(line[2:])
            elif line.startswith("o "):
                if name:
                    found.append((name, faces))
                name, faces = line[2:].strip(), []
    found.append((name, faces))
    points = numpy.array(" ".join(points).split(), float).reshape(-1, 3)
    points = numpy.stack([points[:, 0], -points[:, 2], points[:, 1]], 1)  # OBJ has the height in the middle
    for name, faces in found:
        real = [[int(corner.split("/")[0]) - 1 for corner in face.split()] for face in faces]
        used = numpy.unique(numpy.concatenate(real))
        real = [numpy.searchsorted(used, face) for face in real]
        yield name, points[used], numpy.array([(face[0], one, two) for face in real for one, two in zip(face[1:], face[2:])]), real


def things(path):
    """Everything in a USD file that has a shape: its kind, the names it is under, its lists of numbers, and where its parents put it."""
    where, now, moves = [], None, []
    with open(path) as lines:
        for line in lines:
            line = line.strip()
            if new := re.match(r'(?:def|over) (\w+) "([^"]+)"', line):
                now = (new[1], new[2], {})
            elif line == "{":
                where.append(now if now else ("", "", {}))
                now = None
            elif line == "}" and where:
                kind, name, lists = where.pop()
                if lists.keys() - {"way"}:
                    yield kind, [one[1] for one in where] + [name], lists, sum(one[2].get("way", numpy.zeros(3)) for one in where)
            elif where and (put := re.match(r"\S+ xformOp:translate = \((.*)\)", line)):
                where[-1][2]["way"] = numpy.array(put[1].split(","), float)
            elif where and (some := re.match(r"(?:custom )?(\w+)\[\] ([\w:]+) = \[(.*)\]", line)):
                if some[1] in ("point3f", "float3", "quath", "quatf", "int", "half3", "vector3f") and "primvars" not in some[2]:
                    each = {"int": 1, "quath": 4, "quatf": 4}.get(some[1], 3)
                    flat = numpy.array(some[3].replace("(", "").replace(")", "").split(","), float) if some[3] else numpy.zeros(0)
                    where[-1][2][some[2]] = flat.reshape(-1, each) if each > 1 else flat.astype(int)


def pieces(points, faces):
    """Which piece each point belongs to. Points that share a face are one piece."""
    piece = numpy.arange(len(points))
    while True:
        lowest = piece[faces].min(1)
        new = piece.copy()
        for corner in range(3):
            numpy.minimum.at(new, faces[:, corner], lowest)
        new = new[new]
        if (new == piece).all():
            return piece
        piece = new


def edges(faces):
    """Every edge once, and how often it is walked in one direction and in the other."""
    walked = numpy.concatenate([numpy.stack([face, numpy.roll(face, -1)], 1) for face in faces])
    way = walked[:, 0] < walked[:, 1]
    each, where = numpy.unique(numpy.sort(walked, 1), axis=0, return_inverse=True)
    where = where.reshape(-1)
    return each, numpy.bincount(where, way, len(each)), numpy.bincount(where, ~way, len(each))


def volume(points, faces):
    one, two, three = (points[faces[:, corner]] for corner in range(3))
    return numpy.einsum("ij,ij->i", one, numpy.cross(two, three)) / 6


def whole(points, faces, real):
    """For each piece: is it closed, how much room is in it, which is less than nothing when its faces look inwards, and how many holes go through it."""
    piece = pieces(points, faces)
    each, there, back = edges(real)
    good = numpy.ones(len(points), bool)
    numpy.logical_and.at(good, piece[each[:, 0]], (there == 1) & (back == 1))
    inside = numpy.bincount(piece[faces[:, 0]], volume(points, faces), len(points))
    count = (numpy.bincount(piece, minlength=len(points)) - numpy.bincount(piece[each[:, 0]], minlength=len(points))
             + numpy.bincount(piece[[face[0] for face in real]], minlength=len(points)))
    return [(bool(good[one]), inside[one], int(2 - count[one]) // 2) for one in numpy.unique(piece)]


def robot(path):
    said, whole = solid.whole(path)
    print(said)
    if not whole:
        sys.exit("The robot isn't whole: ten holes, a mouth and two open claws belong to it.")


def build():
    parts, sharper = ({name: rest for name, *rest in shapes(OUT / f"build/{file}.obj")} for file in ("robot", "robot-sharper"))
    left = [name for name in parts if name.startswith("a-")]
    if left:
        sys.exit(f"What cuts the holes is still there: {', '.join(left)}")
    count = rivets = 0
    wrong = []
    for name, part in parts.items():
        found = whole(*part)
        count += len(found)
        rivets += len(found) if "rivets" in name else 0
        wrong += [name for closed, size, _ in found if not closed or size <= 0]
    print(f"{len(parts)} things in {count} pieces, {rivets} rivets. Open, or a face that looks inwards: {', '.join(wrong) or 'none'}")
    print(f"holes that go through the body: {[holes for _, _, holes in whole(*parts['body'])]}")
    for name in ("body", "head", "foot.L", "foot.R"):
        print(f"{name}: its edges are round by {rounding(parts[name][0]):.3f}, and by {rounding(sharper[name][0]):.3f} after changing one number")


def rounding(points):
    """How round the upright edges of a box are: the radius that fits between the box around it and its nearest point."""
    low, high = points.min(0), points.max(0)
    return numpy.hypot(high[0] - points[:, 0], high[1] - points[:, 1]).min() / (2 ** 0.5 - 1)


def near(points, targets, size):
    """How far each point is from the nearest target, if that is less than "size"."""
    cell = {}
    for number, key in enumerate(map(tuple, numpy.floor(targets / size).astype(int))):
        cell.setdefault(key, []).append(number)
    away = numpy.full(len(points), numpy.inf)
    around = [(x, y, z) for x in (-1, 0, 1) for y in (-1, 0, 1) for z in (-1, 0, 1)]
    for number, (point, key) in enumerate(zip(points, numpy.floor(points / size).astype(int))):
        some = [one for step in around for one in cell.get(tuple(key + step), ())]
        if some:
            away[number] = numpy.linalg.norm(targets[some] - point, axis=1).min()
    return away


def sculpt():
    _, points, faces, real = next(shapes(OUT / "sculpt/toad.obj"))
    print(f"the toad: {len(real)} faces, {[f'closed: {closed}, holes: {holes}' for closed, _, holes in whole(points, faces, real)]}")
    some = numpy.random.default_rng(1).choice(len(points), 20000, replace=False)
    away = near(points[some] * [-1, 1, 1], points, 0.05)
    print(f"both sides: a point is {numpy.median(away):.4f} from its twin, at most {away.max():.4f}. The toad is {numpy.ptp(points[:, 1]):.2f} long")
    _, points, _, _ = next(shapes(OUT / "sculpt/press.obj"))
    high = numpy.linalg.norm(points, axis=1) - 1
    for side, name in ((points[:, 1] < 0, "light"), (points[:, 1] > 0, "three times as hard")):
        print(f"a {name} press: {high[side].max():.4f}")


def through(points, lines, others, faces, own=False):
    """Which lines go through which faces. Only what is in the same small box is compared. Its own faces that share a point don't count."""
    size, boxes, found = 0.04, collections.defaultdict(lambda: ([], [])), set()
    for part, (corners, of) in enumerate(((lines, points), (faces, others))):
        low, high = (numpy.floor(edge / size).astype(int) for edge in (of[corners].min(1), of[corners].max(1)))
        for number, (one, two) in enumerate(zip(low, high)):
            if (two - one).max() > 60:
                continue  # the ground, which is looked at in another way
            for box in numpy.ndindex(*(two - one + 1)):
                boxes[tuple(one + box)][part].append(number)
    for some, three in boxes.values():
        if not some or not three:
            continue
        some, three = numpy.array(some), numpy.array(three)
        start, way = points[lines[some, 0]][:, None], (points[lines[some, 1]] - points[lines[some, 0]])[:, None]
        first, one, two = (others[faces[three, corner]][None] for corner in range(3))
        one, two = one - first, two - first
        cross = numpy.cross(way, two)
        flat = (one * cross).sum(-1)
        with numpy.errstate(all="ignore"):
            a = ((start - first) * cross).sum(-1) / flat
            turned = numpy.cross(start - first, one)
            b, along = (way * turned).sum(-1) / flat, (two * turned).sum(-1) / flat
            hit = (abs(flat) > 1e-14) & (a > 0) & (b > 0) & (a + b < 1) & (along > 0) & (along < 1)
        if own:
            hit &= (lines[some][:, None, :, None] != faces[three][None, :, None, :]).all((2, 3))
        found |= {(int(some[line]), int(three[face])) for line, face in zip(*numpy.nonzero(hit))}
    return found


def cloth():
    start = {name: (points, faces) for name, points, faces, _ in shapes(OUT / "cloth/almost.obj")}
    end = {name: (points, faces) for name, points, faces, _ in shapes(OUT / "cloth/end.obj")}
    points, faces = end["blanket"]
    crept = numpy.linalg.norm(points - start['blanket'][0], axis=1)
    print(f"the blanket: {len(points)} points. In the last ten pictures one of them moved by at most {crept.max():.4f}, and 99 of 100 by less than {numpy.percentile(crept, 99):.4f}")
    print(f"it is {numpy.ptp(points[:, 0]):.2f} by {numpy.ptp(points[:, 1]):.2f} wide, and between {points[:, 2].min():.4f} and {points[:, 2].max():.4f} above the ground")
    lines = edges(faces)[0]
    print(f"threads that go through the blanket itself: {len(through(points, lines, points, faces, own=True))}")
    for name, (other, skin) in end.items():
        if name not in ("blanket", "floor", "shell"):
            hits = through(points, lines, other, skin) | {(two, one) for one, two in through(other, edges(skin)[0], points, faces)}
            if hits:
                print(f"  {name} and the blanket go through each other in {len(hits)} places")


def bobj(path, long, middle):
    """The skin of the water as Blender's liquid solver keeps it: points in a box of size 1, their directions, and triangles."""
    data = gzip.open(path).read()
    count = struct.unpack_from("i", data)[0]
    points = numpy.frombuffer(data, "f4", count * 3, 4).reshape(-1, 3) * long + middle
    after = 8 + 24 * count
    return points, numpy.frombuffer(data, "i4", 3 * struct.unpack_from("i", data, after)[0], after + 4).reshape(-1, 3)


def water():
    folder = pathlib.Path.home() / "work/cache/water/mesh"
    poured = 96 / 2 * numpy.sin(2 * numpy.pi / 96) * 0.51 ** 2 * 0.52  # the round block of water in the tank
    print(f"poured: {poured:.4f}")
    old = None
    for at in (1, 3, 6, 10, 15, 20, 40, 80, 120, 160, 170):
        points, faces = bobj(folder / f"fluid_mesh_{at:04d}.bobj.gz", 2.52, [0, 0, 1.24])
        piece = pieces(points, faces)[faces[:, 0]]
        each, where = numpy.unique(piece, return_inverse=True)
        size, middle = numpy.bincount(where, volume(points, faces)), points[faces].mean(1)
        away = numpy.bincount(where, numpy.hypot(middle[:, 0], middle[:, 1])) / numpy.bincount(where)
        top = numpy.full(len(each), -9.0)
        numpy.maximum.at(top, where, middle[:, 2])
        out = size[(top < 1.83) & ((away > 0.45) | (top < 0.1))].sum()  # drops next to the glass, or under it
        flat = points[(numpy.hypot(points[:, 0], points[:, 1]) < 0.38) & (points[:, 2] > 0.3) & (points[:, 2] < 1.4)][:, 2]
        top = numpy.sort(flat)[-len(flat) // 3:] if len(flat) else numpy.zeros(1)
        print(f"picture {at}: {size.sum():.4f} in all, {size.sum() / poured * 100 - 100:+.1f}%, {out:.5f} of it next to the glass. Its surface is between {top.min():.3f} and {top.max():.3f}")
        old = top if at == 160 else old
    print(f"from picture 160 to 170 the middle of the surface moved by {abs(numpy.median(top) - numpy.median(old)):.4f}. The inside of the glass goes from 0.15 to 1.37")
    robot(OUT / "water/scene.obj")


def light(path):
    """A picture as the amount of light in each point, from 0 to 1."""
    grey = cv2.imread(str(path), cv2.IMREAD_GRAYSCALE) / 255.0
    return numpy.where(grey > 0.04045, ((grey + 0.055) / 1.055) ** 2.4, grey / 12.92)


def fire():
    film = [cv2.imread(str(path)).astype(float) for path in sorted(OUT.glob("fire/0*.png"))]
    change = [abs(two - one).mean() for one, two in zip(film, film[1:])]
    print(f"{len(film)} pictures, {len(film) / 24:.1f} seconds. From one to the next a point changes by {min(change):.2f} to {max(change):.2f} of 255")
    lit, dark = light(OUT / "fire-still/0100.png"), light(OUT / "fire-out/0100.png")
    high, wide = lit.shape
    for name, part in (("the stones and the ground", numpy.s_[high * 3 // 4:, wide // 4: wide * 3 // 4]), ("the left edge", numpy.s_[high // 2:, : wide // 8])):
        print(f"{name}: {lit[part].mean() / dark[part].mean():.1f} times as much light as in the same picture without the fire")
    # Where flames and smoke are: all that is different above the logs, and its middle in each band
    other = cv2.GaussianBlur(abs(lit - dark), (0, 0), 5)[: high // 2]
    other[other < 0.004] = 0
    bands = [(top, other[top: top + high // 10]) for top in range(0, high // 2, high // 10)]
    print("the middle of the flames and the smoke, from the top down: " + ", ".join(f"{(band.sum(0) @ numpy.arange(wide)) / band.sum() / wide:.2f}" if band.sum() else "none" for _, band in bands) + " of the way from left to right")


def fur():
    hair = skin = None
    for kind, names, lists, way in things(OUT / "fur/fox.usda"):
        if kind == "BasisCurves" and (hair is None or len(lists["points"]) > len(hair["points"])):
            hair = lists
        if kind == "Mesh" and names[-2:-1] == ["fox"] or names[-1] == "fox" and "faceVertexIndices" in lists:
            skin = lists
        if kind == "Mesh" and names[-2].startswith(("eye", "nose")):
            print(names[-2], "middle", (lists["points"].mean(0) + way).round(3))
    count = hair["curveVertexCounts"]
    first = numpy.concatenate([[0], numpy.cumsum(count)[:-1]])
    points, roots = hair["points"], hair["points"][first]
    steps = numpy.linalg.norm(numpy.diff(points, axis=0), axis=1)
    whose = numpy.repeat(numpy.arange(len(count)), count)
    long = numpy.bincount(whose[1:][whose[1:] == whose[:-1]], steps[whose[1:] == whose[:-1]], len(count))
    print(f"{len(count)} hairs")
    some = numpy.random.default_rng(1).choice(len(count), 20000, replace=False)
    away = near(roots[some], skin["points"], 0.03)
    boxes = numpy.unique(numpy.floor(skin["points"] / 0.02).astype(int), axis=0)
    boxes = {tuple(box) for step in numpy.ndindex(3, 3, 3) for box in (boxes + step - 1).tolist()}
    lost = sum(tuple(one) not in boxes for one in numpy.floor(roots / 0.02).astype(int).tolist())
    print(f"a root is {numpy.median(away) * 1000:.1f} mm from the nearest point of the skin, those points are about 14 mm apart. {lost} hairs start further than 2 cm away from any of them")
    x, y, z = roots.T
    for name, there in (("face", (y < -0.2) & (z > 0.85)), ("front legs", (y < -0.05) & (z < 0.35) & (abs(x) < 0.16)), ("chest", (y < -0.1) & (z > 0.45) & (z < 0.75)),
                        ("back", (y > 0.1) & (z > 0.35)), ("tail", (x > 0.33) & (z < 0.3))):
        print(f"{name}: {there.sum()} hairs, half of them longer than {numpy.median(long[there]) * 1000:.0f} mm")


def plants():
    found = {}
    for when in ("before", "after"):
        kinds, hill, path = {}, None, None
        for kind, names, lists, way in things(OUT / f"plants/{when}.usda"):
            if kind == "PointInstancer":
                name = next(one for one in names if one.startswith("field"))
                kinds.setdefault(name, []).append(lists)
            elif "faceVertexIndices" in lists and "hill" in names:
                hill = lists["points"] + way
            elif "faceVertexIndices" in lists and "path" in names:
                path = lists["points"] + way
        found[when] = kinds, hill, path
        side = round(len(hill) ** 0.5)
        order = numpy.lexsort((hill[:, 0].round(3), hill[:, 1].round(3)))
        height, low, wide = hill[order][:, 2].reshape(side, side), hill.min(0)[:2], numpy.ptp(hill[:, 0]) / (side - 1)
        total = 0
        rows = path[numpy.argsort(path[:, 1])]
        along = numpy.unique(rows[:, 1].round(2))
        left, right = (numpy.array([edge(rows[abs(rows[:, 1] - y) < 0.02][:, 0]) for y in along]) for edge in (numpy.min, numpy.max))
        print(f"{when}: the ground goes up and down by {numpy.ptp(hill[:, 2]):.2f} on {numpy.ptp(hill[:, 0]):.0f} metres")
        for name, parts in sorted(kinds.items()):
            places, sizes, turns = (numpy.concatenate([part[one] for part in parts]) for one in ("positions", "scales", "orientations"))
            total += len(places)
            spot = (places[:, :2] - low) / wide
            cell = numpy.clip(spot.astype(int), 0, side - 2)
            fx, fy = (spot - cell).T
            ground = ((height[cell[:, 1], cell[:, 0]] * (1 - fx) + height[cell[:, 1], cell[:, 0] + 1] * fx) * (1 - fy)
                      + (height[cell[:, 1] + 1, cell[:, 0]] * (1 - fx) + height[cell[:, 1] + 1, cell[:, 0] + 1] * fx) * fy)
            gap = places[:, 2] - ground
            turned = numpy.degrees(2 * numpy.arctan2(turns[:, 3], turns[:, 0])) % 360
            line = numpy.interp(places[:, 1], along, left), numpy.interp(places[:, 1], along, right)
            on = ((places[:, 0] > line[0]) & (places[:, 0] < line[1])).sum()
            print(f"  {name}: {len(places)}, sizes from {sizes.min():.2f} to {sizes.max():.2f}, turned by {turned.min():.0f} to {turned.max():.0f} degrees, "
                  f"at most {abs(gap).max() * 1000:.0f} mm above or below the ground, {on} on the path")
        print(f"  {total} plants")
    kinds, _, _ = found["after"]
    path = found["before"][2]
    rows = path[numpy.argsort(path[:, 1])]
    along = numpy.unique(rows[:, 1].round(2))
    left, right = (numpy.array([edge(rows[abs(rows[:, 1] - y) < 0.02][:, 0]) for y in along]) for edge in (numpy.min, numpy.max))
    places = numpy.concatenate([part["positions"] for parts in kinds.values() for part in parts])
    now = ((places[:, 0] > numpy.interp(places[:, 1], along, left)) & (places[:, 0] < numpy.interp(places[:, 1], along, right))).sum()
    print(f"where the path was before, {now} plants stand now")


def moved(before, after):
    """How a stiff thing got from one place to the other: a turn and a way, so that after = before @ turn + way."""
    one, two = before.mean(0), after.mean(0)
    left, _, right = numpy.linalg.svd((before - one).T @ (after - two))
    turn = left @ numpy.diag([1, 1, numpy.sign(numpy.linalg.det(left @ right))]) @ right
    return turn, two - one @ turn


def fall():
    start, almost, end = ({name: points for name, points, _, _ in shapes(OUT / f"fall/{one}.obj") if name.startswith(("can", "ball"))}
                          for one in ("start", "almost", "end"))
    cans = [name for name in start if name.startswith("can")]
    fell, stand, pushed = solid.cans(OUT / "fall/start.obj", OUT / "fall/end.obj")
    print(f"{len(cans)} cans: {fell} fell, and {stand} still stand upright at their height. {pushed} of those were pushed by more than 5 cm")
    print(f"in the last ten pictures a can moved by at most {max(numpy.linalg.norm(end[name] - almost[name], axis=1).max() for name in cans):.4f}, "
          f"the ball by {numpy.linalg.norm(end['ball'] - almost['ball'], axis=1).max():.4f}")
    # Points all over the skin of a can, 5 mm apart, and how deep each of them is inside another can, the ball or the ground.
    wide, high = numpy.ptp(start[cans[0]][:, 0]) / 2, numpy.ptp(start[cans[0]][:, 2]) / 2
    around = numpy.linspace(0, 2 * numpy.pi, 120, endpoint=False)
    skin = [(wide * numpy.cos(a), wide * numpy.sin(a), z) for a in around for z in numpy.linspace(-high + 0.01, high - 0.01, 45)]
    skin += [(r * numpy.cos(a), r * numpy.sin(a), z) for a in around for r in numpy.linspace(0.005, wide - 0.01, 18) for z in (-high, high)]
    skin = numpy.array(skin)
    for name, places in (("before", start), ("at the end", end)):
        where = {}
        for can in cans:
            turn, way = moved(start[can], places[can])
            where[can] = turn, start[can].mean(0) @ turn + way
        ball = (places["ball"].max(0) + places["ball"].min(0)) / 2
        size = numpy.linalg.norm(places["ball"] - ball, axis=1).max()
        worst = {"the ground": 0.0, "the ball": 0.0, "another can": 0.0}
        for one in cans:
            points = skin @ where[one][0] + where[one][1]
            worst["the ground"] = max(worst["the ground"], -points[:, 2].min())
            worst["the ball"] = max(worst["the ball"], size - numpy.linalg.norm(points - ball, axis=1).min())
            for two in cans:
                if one != two and numpy.linalg.norm(where[one][1] - where[two][1]) < 2 * numpy.hypot(wide, high):
                    local = (points - where[two][1]) @ where[two][0].T
                    deep = numpy.minimum(wide - numpy.hypot(local[:, 0], local[:, 1]), high - abs(local[:, 2])).max()
                    worst["another can"] = max(worst["another can"], deep)
        print(f"{name}, a can of {2 * wide:.3f} is stuck by at most: " + ", ".join(f"{deep:.4f} in {what}" for what, deep in worst.items()))
    robot(OUT / "fall/end.obj")


def walk():
    steps = {}
    for path in OUT.glob("walk/step-*.obj"):
        steps[int(path.stem.split("-")[1])] = {name: (points, faces) for name, points, faces, _ in shapes(path)}
    steps = dict(sorted(steps.items()))
    first, last = steps[min(steps)], steps[max(steps)]
    high = max(points[:, 2].max() for points, _ in first.values()) - min(points[:, 2].min() for points, _ in first.values())
    print(f"pictures {list(steps)}, the robot is {high:.3f} high, a hundredth of it is {high / 100:.4f}")
    for foot, stands in (("tin-foot.L", range(1, 18)), ("tin-foot.R", range(17, 34))):
        down = [steps[at][foot][0] for at in steps if at in stands]
        slides = max(numpy.linalg.norm((points - down[0])[:, :2], axis=1).max() for points in down)
        sinks = max(-points[0][:, 2].min() for points in (step[foot] for step in steps.values()))
        lifted = max(step[foot][0][:, 2].min() for step in steps.values())
        print(f"{foot}: on the ground it slides by at most {slides:.4f}, it sinks in by at most {sinks:.4f}, and is lifted by {lifted:.3f}")
    way = last["tin-body"][0].mean(0) - first["tin-body"][0].mean(0)
    print(f"from the first to the last picture it goes {-way[1]:.3f}. Moved back by that, every point is at most "
          f"{max(numpy.linalg.norm(last[name][0] - way - first[name][0], axis=1).max() for name in first if name.startswith(('tin-body', 'tin-head', 'tin-foot', 'tin-hand', 'arm', 'leg'))):.4f} from where it began")
    # A hose is a row of rings. How far its middle is out of the line from its first ring to its last one, and how much a ring loses its shape.
    straight = {name: (points, faces) for name, points, faces, _ in shapes(OUT / "walk/straight.obj")}
    for hose in ("arm.L", "arm.R", "leg.L", "leg.R"):
        points, faces = straight[hose]
        piece = pieces(points, faces)
        rings = [piece == one for one in numpy.unique(piece)]
        size = [numpy.linalg.svd(points[ring] - points[ring].mean(0), compute_uv=False) for ring in rings]
        bent, thin, wide = [], [], []
        for step in steps.values():
            now = step[hose][0]
            middle = numpy.array([now[ring].mean(0) for ring in rings])
            line = (middle[-1] - middle[0]) / numpy.linalg.norm(middle[-1] - middle[0])
            bent.append(numpy.linalg.norm(numpy.cross(middle - middle[0], line), axis=1).max())
            change = [numpy.linalg.svd(now[ring] - now[ring].mean(0), compute_uv=False) / old for ring, old in zip(rings, size)]
            thin.append(numpy.min(change))
            wide.append(numpy.max(change))
        print(f"{hose}: its middle is between {min(bent):.3f} and {max(bent):.3f} out of the straight line. A ring gets at most {100 - 100 * min(thin):.0f}% flatter and {100 * max(wide) - 100:.0f}% wider")


PARTS = {"the robot": (200, 380, 720, 1240), "the forest next to it": (760, 60, 1500, 760)}  # left, top, right and bottom


def picture():
    seen = cv2.imread(str(OUT / "picture/0100.png")).astype(float)
    grey = seen.mean(2)
    print(f"{seen.shape[1]} by {seen.shape[0]} points")
    # Grain: what is left of the smoothest places when their slow changes are taken away
    fine = grey - cv2.GaussianBlur(grey, (0, 0), 2)
    size = 40
    tiles = numpy.array([(fine[y: y + size, x: x + size].std(), y, x) for y in range(0, grey.shape[0] - size, size) for x in range(0, grey.shape[1] - size, size)])
    order = tiles[tiles[:, 0].argsort()]
    print(f"in the smoothest tenth of the picture the points differ by {order[: len(order) // 10, 0].max():.2f} of 255 from those around them, in the smoothest half by {order[len(order) // 2, 0]:.2f}")
    # Sharpness: the steepest change from one point to the next, as a part of all the change in a small tile
    for name, (left, top, right, low) in PARTS.items():
        steep = []
        for y in range(top, low, size):
            for x in range(left, right, size):
                tile = grey[y: y + size, x: x + size]
                reach = tile.max() - tile.min()
                if reach > 25:
                    steep.append(max(abs(numpy.diff(tile, axis=0)).max(), abs(numpy.diff(tile, axis=1)).max()) / reach)
        print(f"{name}: an edge needs about {1 / numpy.median(steep):.1f} points to go from dark to light ({len(steep)} places)" if steep else f"{name}: no edges")


if __name__ == "__main__":
    globals()[sys.argv[1]]()
