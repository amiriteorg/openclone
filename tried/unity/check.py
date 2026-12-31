"""Runs in the VM. Measures what the program saved, with other software than the program itself.

    /opt/check/bin/python3 /opt/check.py typed      is every place and size that was typed into the program in what it saved
    /opt/check/bin/python3 /opt/check.py robot      are all 47 parts there, and is each one still where it was in the file
    /opt/check/bin/python3 /opt/check.py moves      does a foot slide on the ground, does a part of the body jump
    /opt/check/bin/python3 /opt/check.py land       how high are the hills, how high does the robot get
    /opt/check/bin/python3 /opt/check.py steer      does the robot go through a wall, is the camera in one, is the robot always in sight
    /opt/check/bin/python3 /opt/check.py ways       does the map of ways go through the middle of the maze
    /opt/check/bin/python3 /opt/check.py chase      does the rusty robot go through a wall, does it ever stand still, where does it turn around
    /opt/check/bin/python3 /opt/check.py bridge     how far do the hinges open, how low does the bridge hang, when is it still again
    /opt/check/bin/python3 /opt/check.py weather    how much does the light of the fire change, how high do the sparks fly, is it dry below the roof
    /opt/check/bin/python3 /opt/check.py light      how much of the room is black, before and after, and is there grain
    /opt/check/bin/python3 /opt/check.py rules      when is each cog touched, when does the door open, is there any code
    /opt/check/bin/python3 /opt/check.py game       the same for the whole game, its sound, and the size of the two finished games

Godot's scenes are plain text. The logs come from watch.gd, which writes down where things are, at each step of the physics.
"""

import collections
import json
import math
import pathlib
import re
import struct
import sys

import cv2
import numpy

GAME, OUT = pathlib.Path.home() / "three-cogs", pathlib.Path.home() / "work/out"
COGS = {"Rules": [(-2.95, 2.4), (-0.4, 1.6), (0.8, 0.1)], "Game": [(0, -5), (0, -35.8), (4.7, -51)]}


def scene(name):
    """The nodes of a scene: for each its path, its kind, its settings, and where it is, with all that its parents add."""
    nodes, now = {}, None
    for line in (GAME / f"{name}.tscn").read_text().splitlines():
        if line.startswith("["):
            now = None
            if head := re.match(r'\[node name="([^"]+)"(?: type="(\w+)")?(?: parent="([^"]+)")?', line):
                parent = head[3]
                path = head[1] if parent in (None, ".") else f"{parent}/{head[1]}"
                now = {"kind": head[2] or "", "parent": None if parent in (None, ".") else parent, "own": numpy.eye(4)}
                nodes["." if parent is None else path] = now
        elif now is not None and " = " in line:
            key, value = line.split(" = ", 1)
            if key == "transform":
                numbers = numpy.array(value[12:-1].split(","), float)
                now["own"][:3, :3], now["own"][:3, 3] = numbers[:9].reshape(3, 3), numbers[9:]
            else:
                now[key] = value
    for node in nodes.values():
        node["at"], up = node["own"], node["parent"]
        while up in nodes:
            node["at"], up = nodes[up]["own"] @ node["at"], nodes[up]["parent"]
    return nodes


def log(name):
    """What watch.gd wrote: for each thing its steps, its three directions, and where it is."""
    rows = collections.defaultdict(dict)
    for line in (OUT / f"{name}.txt").read_text().splitlines():
        step, thing, rest = (line + "  ").split(" ", 2)
        numbers = re.findall(r"-?\d[\d.]*(?:e-?\d+)?", rest)
        if len(numbers) == 12:  # the last line can be cut off in the middle, and the last step too
            rows[thing][int(step)] = [float(number) for number in numbers]
    steps = sorted(set.intersection(*map(set, rows.values())))
    found = {}
    for thing, lines in rows.items():
        lines = numpy.array([lines[step] for step in steps])
        found[thing] = numpy.array(steps), lines[:, :9].reshape(-1, 3, 3), lines[:, 9:]
    return found


def blocks(nodes, *names):
    """The solid blocks with these names: where they are, and half their size."""
    return [(nodes[path]["at"], numpy.array(nodes[path]["size"][8:-1].split(","), float) / 2) for path in nodes
            if nodes[path]["kind"] == "CSGBox3D" and path.split("/")[-1] in names]


WALLS = ("Left", "Right", "FrontL", "FrontR", "BackL", "BackR", "MiddleL", "MiddleR")


def away(points, blocks, flat=False):
    """How far each point is from the nearest block. Less than nothing: it is inside."""
    nearest = numpy.full(len(points), numpy.inf)
    for at, half in blocks:
        there = numpy.abs((points - at[:3, 3]) @ at[:3, :3]) - half
        if flat:
            there = there[:, [0, 2]]
        nearest = numpy.minimum(nearest, numpy.linalg.norm(numpy.maximum(there, 0), axis=1) + numpy.minimum(there.max(1), 0))
    return nearest


def speed(steps, at, per_second):
    """How fast it goes, over a tenth of a second."""
    much = per_second // 10
    return numpy.linalg.norm(at[much:] - at[:-much], axis=1) * 10


def turned(one, two):
    """By how many degrees something turned."""
    size = numpy.linalg.norm(one, axis=2, keepdims=True), numpy.linalg.norm(two, axis=2, keepdims=True)
    return numpy.degrees(numpy.arccos(numpy.clip((numpy.einsum("nij,nij->n", one / size[0], two / size[1]) - 1) / 2, -1, 1)))


def light(picture):
    """A picture as the amount of light in each point, from 0 to 1."""
    picture = picture / 255.0
    return numpy.where(picture > 0.04045, ((picture + 0.055) / 1.055) ** 2.4, picture / 12.92)


def film(name):
    return [cv2.imread(str(path)) for path in sorted((OUT / name).glob("*.png"))]


def typed():
    """Every place and size that was typed into the program: is it in a saved scene? A letter that got lost on its way moved a camera once."""
    there = set()
    for path in GAME.glob("*.tscn"):
        for kind, numbers in re.findall(r"\b(Transform3D|Vector3)\(([^)]*)\)", path.read_text()):
            there.add(tuple(round(float(number), 3) + 0.0 for number in numbers.split(",")[-3:]))
        for numbers in re.findall(r"PackedVector3Array\(([^)]*)\)", path.read_text()):
            values = [round(float(number), 3) + 0.0 for number in numbers.split(",") if number.strip()]
            there.update(zip(values[::3], values[1::3], values[2::3]))
    asked = [line.split() for line in (pathlib.Path.home() / "typed.txt").read_text().splitlines()]
    lost = {" ".join(line) for line in asked if tuple(round(float(number), 3) + 0.0 for number in line[1:]) not in there | {(0.0, 0.0, 0.0)}}
    print(f"places and sizes that were typed: {len(asked)}, not in any scene: {', '.join(sorted(lost)) or 'none'}")
    sys.exit(1 if lost else 0)


def robot():
    data = (pathlib.Path.home() / "work/in/robot/robot.glb").read_bytes()
    said = json.loads(data[20: 20 + struct.unpack_from("<I", data, 12)[0]])
    parts, low, high = {}, numpy.full(3, 9.0), numpy.full(3, -9.0)
    for node in said["nodes"]:
        if "mesh" in node:
            at = numpy.eye(4)
            if "rotation" in node:
                x, y, z, w = node["rotation"]
                at[:3, :3] = [[1 - 2 * (y * y + z * z), 2 * (x * y - z * w), 2 * (x * z + y * w)],
                              [2 * (x * y + z * w), 1 - 2 * (x * x + z * z), 2 * (y * z - x * w)],
                              [2 * (x * z - y * w), 2 * (y * z + x * w), 1 - 2 * (x * x + y * y)]]
            at[:3, :3] *= node.get("scale", [1, 1, 1])
            at[:3, 3] = node.get("translation", [0, 0, 0])
            parts[re.sub(r"[.:@/\"%]", "_", node["name"])] = at
            for piece in said["meshes"][node["mesh"]]["primitives"]:
                box = said["accessors"][piece["attributes"]["POSITION"]]
                corners = numpy.array([[box[pick]["xyz".index(axis)] for axis, pick in zip("xyz", which)] + [1] for which in
                                       [(a, b, c) for a in ("min", "max") for b in ("min", "max") for c in ("min", "max")]]) @ at.T
                low, high = numpy.minimum(low, corners[:, :3].min(0)), numpy.maximum(high, corners[:, :3].max(0))
    print(f"the file: {len(parts)} parts, {high[1] - low[1]:.3f} m high and {high[0] - low[0]:.3f} m wide")
    there = {path.split("/")[-1]: node for path, node in scene("robot").items() if node["kind"] == "MeshInstance3D"}
    missing = parts.keys() - there.keys()
    if missing:
        sys.exit(f"In Godot these are missing: {', '.join(sorted(missing))}")
    moved, name = max((numpy.abs(there[name]["at"] - at).max(), name) for name, at in parts.items())
    print(f"in Godot: {len(there)} parts. The one that moved most is {name}, {moved * 1000:.3f} mm from where it was in the file")
    for path, node in (scene("night") | scene("lantern")).items():
        if "Light" in node["kind"]:
            print(f"{path}: {node['kind']}, colour {node.get('light_color', 'white')}, throws shadows: {node.get('shadow_enabled', 'false')}")


def moves():
    rows = log("Moves")
    last = 24
    steps, _, road = rows["Track/Road"]
    turn = scene("moves")["Track"]["at"][:3, :3]
    # The animations go on once per picture, the physics more often. So take the last step before each new picture
    arm = rows["Track/Robot/Model/Hips/Torso/Arm_L"][1]
    new = numpy.flatnonzero((numpy.diff(road, axis=0) != 0).any(1) | (numpy.diff(arm, axis=0) != 0).any((1, 2)))
    again = numpy.flatnonzero(numpy.diff((road @ turn)[new, 0]) > 1)  # after eight metres the film starts again
    new = new[: again[0] + 1] if len(again) else new
    print(f"{len(steps)} steps, {len(new)} pictures in which something moves")
    way = (road @ turn)[new, 0]
    pace = -numpy.diff(way) * last
    print(f"speed: from {pace.min():.2f} to {pace.max():.2f} metres a second")
    worst = 0
    for side in "LR":
        foot = rows[f"Track/Robot/Model/Foot_{side}"][2][new]
        down = foot[:, 1] < 0.2 + 0.004
        on = foot @ turn - numpy.outer(way, [1, 0, 0])  # as the road sees it
        start = None
        for number in range(len(new)):
            if down[number] and start is None:
                start = number
            if start is not None and (not down[number] or number == len(new) - 1):
                if number - start > 2 and pace[start: number - 1].min() > 0.3:
                    slid, step = numpy.linalg.norm((on[number - 1] - on[start])[[0, 2]]), pace[start: number - 1].mean() * 0.35
                    worst = max(worst, slid / step)
                    print(f"  foot {side}, pictures {start} to {number - 1}: it slides {slid * 100:.1f} cm, a step is {step * 100:.0f} cm")
                start = None
    print(f"a foot on the ground slides by at most {worst * 100:.1f} hundredths of a step")
    running = pace > pace.max() - 0.05
    for part in ("Head", "Arm_L", "Arm_R", "Leg_L", "Leg_R"):
        path = next(path for path in rows if path.endswith("/" + part))
        change = turned(rows[path][1][new][1:], rows[path][1][new][:-1])
        print(f"  {part}: from one picture to the next it turns by at most {change.max():.1f} degrees, while it runs evenly by at most {change[running].max():.1f}")


def land():
    nodes = scene("land")
    hills = {path: node["at"][1, 3] + float(node["radius"]) for path, node in nodes.items() if node["kind"] == "CSGSphere3D"}
    print(f"hills: {', '.join(f'{path} {high:.2f} m' for path, high in hills.items())}. Spots of the path: {sum(node['kind'] == 'Decal' for node in nodes.values())}")
    _, _, at = log("Hills")["Hero"]
    print(f"the robot starts at height {at[60, 1]:.2f}, gets to {at[:, 1].max():.2f} and ends at {at[-1, 1]:.2f}, {numpy.linalg.norm(at[-1] - at[0]):.1f} m from its start")


def inside(rows, walls, names):
    for name in names:
        _, _, at = rows[name]
        near = away(at + [0, 1, 0], walls, flat=True)
        print(f"{name}: its middle is never nearer than {near.min() * 100:.1f} cm to a wall. It is 40 cm thick to each side")


def steer():
    rows, walls = log("Steer"), blocks(scene("maze"), *WALLS)
    inside(rows, walls, ["Hero"])
    _, _, at = rows["Hero"]
    _, _, eye = rows[next(name for name in rows if "Camera3D" in name)]
    print(f"it goes up to {at[:, 1].max():.2f} m and down again to {at[-1, 1]:.2f} m")
    print(f"the camera: never nearer than {away(eye, walls).min() * 100:.1f} cm to a wall, {numpy.linalg.norm(eye - at - [0, 1.5, 0], axis=1).min():.2f} to {numpy.linalg.norm(eye - at - [0, 1.5, 0], axis=1).max():.2f} m from the robot")
    for what, high in (("head", 1.42), ("chest", 0.95)):
        clear = numpy.min([away(eye + (at + [0, high, 0] - eye) * part, walls) for part in numpy.linspace(0, 1, 60)], 0)
        print(f"between the camera and the {what} there is a wall in {(clear < 0).sum()} of {len(at)} steps")


def ways():
    """The map is made of flat pieces with corners. A point is inside a piece if it is on the same side of all its edges."""
    text = (GAME / "maze.tscn").read_text()
    corners = re.search(r"^vertices = PackedVector3Array\((.+)\)", text, re.M)
    if not corners:
        sys.exit("there is no map of ways")
    corners = numpy.array(corners[1].split(","), float).reshape(-1, 3)[:, ::2]
    pieces = [corners[[int(number) for number in piece.split(",")]] for piece in re.findall(r"PackedInt32Array\(([\d, ]+)\)", re.search(r"^polygons = (.+)", text, re.M)[1])]
    def inside(point, piece):
        edges, to = numpy.roll(piece, -1, axis=0) - piece, point - piece
        side = edges[:, 0] * to[:, 1] - edges[:, 1] * to[:, 0]
        return (side >= 0).all() or (side <= 0).all()
    shut = [step / 10 for step in range(-40, 41) if not any(inside(numpy.array([0.01, step / 10]), piece) for piece in pieces)]
    print(f"the map of ways has {len(pieces)} pieces. {'It goes through the middle of the maze' if not shut else f'In the middle it is shut from {shut[0]} to {shut[-1]}'}")
    sys.exit(1 if shut else 0)


def chase():
    rows, walls = log("Chase"), blocks(scene("maze"), *WALLS)
    inside(rows, walls, ["Hero", "Rusty"])
    steps, _, at = rows["Rusty"]
    _, _, prey = rows["Hero"]
    _, _, gate = rows["Maze/Floor/Gate"]
    each = 120 if "physics_ticks_per_second=120" in (GAME / "project.godot").read_text() else 60
    shut = numpy.flatnonzero(gate[:, 1] > 1.2)[0]
    print(f"the gate is shut after {shut / each:.1f} s. The rusty robot is {numpy.linalg.norm(at[shut] - gate[shut] * [1, 0, 1]):.1f} m in front of it")
    far = numpy.linalg.norm(at - prey, axis=1)
    pace = speed(steps, at, each)
    slow = longest = 0
    for number in range(each, len(pace)):  # it needs a moment to start
        slow = slow + 1 if pace[number] < 0.2 and far[number] > 1.6 else 0
        longest = max(longest, slow)
    print(f"on its way it is slower than 0.2 m/s for at most {longest / each:.2f} s. It runs {numpy.linalg.norm(numpy.diff(at, axis=0), axis=1).sum():.1f} m, and at the end it is {far[-1]:.1f} m from the other one")
    back = numpy.flatnonzero(numpy.diff(at[shut:, 2]) > 0.002)
    print(f"after {(shut + back[0]) / each:.1f} s it goes back" if len(back) else "it never goes back")


def bridge():
    rows = log("Swing")
    names = [f"Bridge/Plank_{chr(65 + number)}" for number in range(14)]
    count = min(len(rows[name][0]) for name in names)
    at, way = numpy.array([rows[name][2][:count] for name in names]), numpy.array([rows[name][1][:count, 2] for name in names])
    front, back = at - 0.225 * way, at + 0.225 * way
    gaps = [numpy.linalg.norm(back[number] - front[number + 1], axis=1) for number in range(13)]
    gaps += [numpy.linalg.norm(front[0] - [0, 0, -3.07], axis=1), numpy.linalg.norm(back[13] - [0, 0, 3.07], axis=1)]
    print(f"{len(names)} planks. A hinge opens by at most {numpy.max(gaps) * 1000:.1f} mm")
    fast = numpy.linalg.norm(at[:, 12:] - at[:, :-12], axis=2).max(0) * 10  # 120 steps a second
    _, _, hero = rows["Hero"]
    low = at[:, :, 1].min(0)
    print(f"alone it hangs {-low[60]:.3f} m deep. With the robot on it at most {-low.min():.3f} m, when the robot is at {hero[low.argmin(), 2]:.2f}. The robot is never lower than {hero[:, 1].min():.2f}")
    still = len(fast) - numpy.argmax(fast[::-1] > 0.02)
    off = numpy.flatnonzero(hero[:, 2] < -3.3)[0]
    print(f"the robot leaves it after {off / 120:.1f} s, and after {still / 120:.1f} s no plank moves faster than 2 cm a second. At the end the fastest has {fast[-1] * 1000:.2f} mm a second")


def see(point, eye, tilt, wide, size):
    """Where in the picture is this point? The camera looks along -z, tilted by so many degrees. The angle is from the top to the bottom of the picture."""
    x, y, z = numpy.array(point) - eye
    angle = math.radians(tilt)
    y, z = y * math.cos(angle) + z * math.sin(angle), z * math.cos(angle) - y * math.sin(angle)
    each = size[0] / 2 / math.tan(math.radians(wide) / 2) / -z
    return size[1] / 2 + x * each, size[0] / 2 - y * each


def weather():
    pictures = film("weather")[12:]
    size = pictures[0].shape[:2]
    spot = lambda x, y, z: tuple(round(number) for number in see((x, y, z), (0.2, 1.75, 5.4), -5, 42, size))
    left, right, near, far = spot(-0.6, 0, 2.2)[0], spot(0.7, 0, 2.2)[0], spot(0, 0, 2.2)[1], spot(0, 0, 1.4)[1]
    ground = numpy.array([light(picture[far:near, left:right]).mean() for picture in pictures])
    print(f"{len(pictures)} pictures. The ground next to the fire gets {ground.max() / ground.min():.1f} times as much light in the brightest picture as in the darkest")
    counts = []
    for low, high in ((1.0, 1.5), (1.5, 2.0), (2.0, 2.5), (2.5, 3.0)):
        (left, bottom), (right, top) = spot(0.6, low, 0.8), spot(2.4, high, 0.8)
        found = 0
        for picture in pictures:
            part = picture[max(top, 0):bottom, left:right].astype(int)
            hot = (part[:, :, 2] > 170) & (part[:, :, 2] - part[:, :, 0] > 90)
            found += cv2.connectedComponents(hot.astype(numpy.uint8))[0] - 1
        counts.append(found / len(pictures))
    print(f"bright orange spots above the fire, in each half metre from 1 m upwards: {', '.join(f'{count:.1f}' for count in counts)}")
    grey = numpy.array([cv2.cvtColor(picture, cv2.COLOR_BGR2GRAY) for picture in pictures]).astype(float)
    usual, splashes = numpy.median(grey, axis=0), []
    for near, far in ((0.3, -0.2), (1.75, 1.2)):  # a piece of ground below the roof, and one in front of it
        place = numpy.zeros(size, numpy.uint8)
        cv2.fillPoly(place, [numpy.array([spot(-2.2, 0, far), spot(-0.9, 0, far), spot(-0.9, 0, near), spot(-2.2, 0, near)])], 1)
        found = 0
        for picture in grey:
            _, _, spots, middles = cv2.connectedComponentsWithStats((picture - usual > 18).astype(numpy.uint8))
            found += sum(1 for (_, _, wide, high, area), (x, y) in zip(spots[1:], middles[1:]) if area >= 12 and high <= 1.8 * wide and place[int(y), int(x)])  # a drop that still falls is long
        splashes.append(found / len(pictures))
    print(f"splashes on the ground in each picture: {splashes[0]:.2f} below the roof, {splashes[1]:.2f} in front of it")


def room():
    before, after = film("light-before")[-1], film("light")[-1]
    for name, picture in (("before", before), ("after", after)):
        much = light(picture).mean(2)
        print(f"{name}: {(much < 0.005).mean() * 100:.0f} of 100 points are almost black, and half of the picture is darker than {numpy.median(much):.4f}")
    wide = after.shape[1]
    top = light(after[20:120].astype(float))
    red = [top[:, part, 2].mean() / top[:, part, 0].mean() for part in (slice(wide // 5, wide * 2 // 5), slice(wide * 3 // 5, wide * 4 // 5))]
    print(f"the ceiling is white. Near the red wall it is {red[0]:.2f} times as red as blue, and on the other side {red[1]:.2f} times")
    grey = cv2.cvtColor(after, cv2.COLOR_BGR2GRAY).astype(float)
    rough = numpy.abs(grey - cv2.GaussianBlur(grey, (0, 0), 3))
    print(f"grain: on the ceiling a point differs from those around it by {rough[20:120, wide // 5: wide * 4 // 5].mean():.2f} of 255")
    stored = [f"{path.name} {path.stat().st_size / 1e6:.1f} MB" for path in sorted(GAME.glob("room.*")) if path.suffix in (".exr", ".lmbake")]
    print(f"the light is stored in {', '.join(stored)}")


def sound(path):
    """A sound file as numbers from -1 to 1, and how many there are in a second. Godot leaves the length out when a film is stopped, so read it by hand."""
    data = path.read_bytes()
    at = data.index(b"fmt ") + 8
    _, channels, rate, _, _, bits = struct.unpack_from("<HHIIHH", data, at)
    body = data[data.index(b"data", at) + 8:]
    body = body[: len(body) // (channels * bits // 8) * (channels * bits // 8)]
    return numpy.frombuffer(body, {16: "<i2", 32: "<i4"}[bits]).reshape(-1, channels).mean(1) / 2 ** (bits - 1), rate


def heard(tones, rate, name, times):
    """Where in a long sound is this short one, and how much of what sounds there is it?"""
    short, other = sound(GAME / f"sounds/{name}.wav")
    short = numpy.interp(numpy.arange(int(len(short) * rate / other)) * other / rate, numpy.arange(len(short)), short)
    size = 2 ** math.ceil(math.log2(len(tones) + len(short)))
    same = numpy.fft.irfft(numpy.fft.rfft(tones, size) * numpy.conj(numpy.fft.rfft(short, size)), size)[: len(tones)]
    loud = numpy.concatenate([[0], numpy.cumsum(tones ** 2)])
    there = loud[numpy.minimum(numpy.arange(len(tones)) + len(short), len(tones))] - loud[:-1]
    same /= numpy.sqrt(numpy.maximum(there, 1e-6) * (short ** 2).sum())
    found = []
    for _ in range(times):
        best = int(same.argmax())
        found.append((best / rate, same[best]))
        same[max(0, best - rate // 2): best + rate // 2] = -1
    return sorted(found)


def play(name, cogs, door, per_second):
    rows = log(name)
    steps, _, at = rows["Hero"]
    began = steps[0]
    for number, (x, z) in enumerate(cogs, 1):
        near = numpy.flatnonzero(numpy.hypot(at[:, 0] - x, at[:, 2] - z) < 0.9)  # the cog's zone and the robot itself
        print(f"cog {number}: touched after {(steps[near[0]] - began) / per_second:.2f} s" if len(near) else f"cog {number}: never touched")
    angle = turned(rows[door][1], numpy.repeat(rows[door][1][:1], len(rows[door][1]), 0))
    opens = numpy.flatnonzero(angle > 0.5)
    print(f"the door starts to open after {(rows[door][0][opens[0]] - began) / per_second:.2f} s, and turns by {angle.max():.0f} degrees" if len(opens) else "the door stays shut")
    return rows


def rules():
    play("Rules", COGS["Rules"], "House/Door", 120)
    text = "".join((GAME / f"{name}.tscn").read_text() for name in ("house", "cog"))
    boxes, arrows = (text.count(f'type="AnimationNode{kind}"') for kind in ("Animation", "StateMachineTransition"))
    print(f"scripts in the house and the cog: {text.count('script = ')}. Boxes with an animation: {boxes}, arrows between them: {arrows}")
    links = re.findall(r'\[connection signal="(\w+)" from="([^"]+)" to="([^"]+)" method="(\w+)"', text + (GAME / "rules.tscn").read_text())
    print("who touches what: " + ", ".join(f"{one}.{signal} > {two}.{what}" for signal, one, two, what in links))


def game():
    rows = play("Game", COGS["Game"], "House/Door", 120)
    _, _, hero = rows["Hero"]
    _, _, rusty = rows["Rusty"]
    awake = numpy.flatnonzero(numpy.linalg.norm(rusty - rusty[0], axis=1) > 0.05)
    print(f"the rusty robot starts to run after {awake[0] / 120:.1f} s. It never gets nearer than {numpy.linalg.norm(hero - rusty, axis=1).min():.2f} m. The way is {numpy.linalg.norm(numpy.diff(hero, axis=0), axis=1).sum():.0f} m long")
    tones, rate = sound(OUT / "game/all.wav")
    print(f"its sound lasts {len(tones) / rate:.1f} s")
    for name, times in (("step", 1), ("cog", 3), ("door", 1), ("won", 1)):
        print(f"  {name}.wav is in it: {', '.join(f'after {at:.1f} s ({same:.0%} the same)' for at, same in heard(tones, rate, name, times))}")
    for folder in ("linux", "web"):
        files = [path for path in sorted((OUT / folder).glob("*")) if path.is_file()]
        print(f"{folder}: {sum(path.stat().st_size for path in files) / 1e6:.1f} MB in {len(files)} files")


if __name__ == "__main__":
    {"light": room}.get(sys.argv[1], globals().get(sys.argv[1]))()
