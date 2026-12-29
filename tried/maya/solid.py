"""What check.py measures with nothing but Python, so that the tests can do it too: is the robot whole, and which cans fell."""

import math

ROBOT = ("robot", "body", "head", "hand")  # it is one thing, or still in parts


def read(path):
    """The points in an OBJ file, and for each thing in it its faces, each as the numbers of its corners."""
    points, things, faces = [], {}, []
    with open(path) as lines:
        for line in lines:
            if line.startswith("v "):
                x, height, y = map(float, line.split()[1:4])  # OBJ has the height in the middle
                points.append((x, -y, height))
            elif line.startswith("o "):
                faces = things[line[2:].strip()] = []
            elif line.startswith("f "):
                faces.append([int(corner.split("/")[0]) - 1 for corner in line.split()[1:]])
    return points, things


def pieces(faces):
    """The faces, sorted into the pieces they make. Faces that share a point are one piece."""
    over, found = {}, {}

    def top(point):
        while over.setdefault(point, point) != point:
            over[point] = point = over[over[point]]
        return point

    for face in faces:
        first = top(face[0])
        for point in face[1:]:
            over[top(point)] = first
    for face in faces:
        found.setdefault(top(face[0]), []).append(face)
    return list(found.values())


def holes(faces):
    """How many holes go through a closed piece. It follows from how many points, edges and faces it has."""
    points = {point for face in faces for point in face}
    edges = {frozenset(edge) for face in faces for edge in zip(face, face[1:] + face[:1])}
    return (2 - len(points) + len(edges) - len(faces)) // 2


def box(points, faces):
    """The lowest and the highest corner of the box around some faces."""
    sides = list(zip(*(points[one] for face in faces for one in face)))
    return [min(side) for side in sides], [max(side) for side in sides]


def front(points, faces, x, height):
    """Where a straight line from the front first meets these faces."""
    met = []
    for face in faces:
        corners, inside = [points[one] for one in face], False
        for (ax, _, az), (bx, _, bz) in zip(corners, corners[1:] + corners[:1]):
            if (az > height) != (bz > height) and x < ax + (height - az) / (bz - az) * (bx - ax):
                inside = not inside
        if inside:
            met.append(sum(corner[1] for corner in corners) / len(corners))
    return min(met)


def robot(path):
    """How many holes go through the robot's body, how deep its mouth is, and how many of its two claws are open. It has to look to the front."""
    points, things = read(path)
    parts = []
    for name, some in things.items():
        for faces in pieces(some) if name.startswith(ROBOT) else ():
            low, high = box(points, faces)
            parts.append((math.prod(b - a for a, b in zip(low, high)), low, [(a + b) / 2 for a, b in zip(low, high)], faces))
    parts.sort(key=lambda part: part[0])
    (_, low, face, head), (_, _, middle, body) = parts[-2:]
    mouth = min(front(points, head, face[0] + aside, low[2] + 0.1) for aside in (-0.101, -0.043, 0.007, 0.052, 0.103)) - low[1]
    # The hands are the lowest of all that is far out at its sides
    sides = sorted((part for part in parts if math.dist(part[2][:2], middle[:2]) > 0.42), key=lambda part: part[2][2])
    return holes(body), mouth, sum(holes(faces) == 0 for *_, faces in sides[:2])


def whole(path):
    """The same in words, and whether all of it is there. What cuts the holes was left behind once, when the robot was moved."""
    through, mouth, claws = robot(path)
    said = f"the robot: {through} holes go through its body, its mouth is {mouth * 100:.1f} cm deep, and {claws} of its 2 claws are open"
    return said, through == 10 and mouth > 0.03 and claws == 2


def cans(before, after):
    """How many cans fell, how many still stand upright at their height, and how many of those were pushed by more than 5 cm."""
    (start, things), (end, later) = read(before), read(after)
    fell = stand = pushed = 0
    for name in things:
        if not name.startswith("can"):
            continue
        old, new = ([points[one] for one in sorted({one for face in faces for one in face})] for points, faces in ((start, things[name]), (end, later[name])))
        was, now = middle(old), middle(new)
        up, down = (middle([to for at, to in zip(old, new) if (at[2] > was[2]) == upper]) for upper in (True, False))
        lean = math.degrees(math.acos(max(-1, min(1, (up[2] - down[2]) / math.dist(up, down)))))
        if abs(now[2] - was[2]) < 0.05 and lean < 5:
            stand += 1
            pushed += math.dist(was[:2], now[:2]) > 0.05
        else:
            fell += 1
    return fell, stand, pushed


def middle(points):
    return [sum(side) / len(points) for side in zip(*points)]
