"""Runs in the VM. Measures what the program saved in ~/work/out, with other software than the program itself.

    /opt/check/bin/python3 /opt/check.py textures folder       what each picture in a folder is, and what its channels hold
    /opt/check/bin/python3 /opt/check.py uv model.glb          is the UV map inside the square, and does it lie on itself
    /opt/check/bin/python3 /opt/check.py stroke shot.jpg x1 y1 x2 y2    how wide a red stroke is, at five places from one point to the other
    /opt/check/bin/python3 /opt/check.py sharp small.png large.png      did a larger size add detail, or only blow it up
    /opt/check/bin/python3 /opt/check.py scratch color.png     is the black scratch of robot-old still there
"""

import json
import pathlib
import struct
import sys

import cv2
import numpy


def load(path):
    data = cv2.imread(str(path), cv2.IMREAD_UNCHANGED)
    if data is None:
        raise SystemExit(f"can't read {path}")
    scale = {numpy.dtype("uint8"): 255, numpy.dtype("uint16"): 65535}.get(data.dtype, 1)
    return data.astype(numpy.float32) / scale, data.dtype


def textures(folder):
    for file in sorted(pathlib.Path(folder).rglob("*")):
        if file.suffix.lower() not in (".png", ".jpg", ".jpeg", ".tga", ".tif", ".tiff", ".exr"):
            continue
        data, kind = load(file)
        data = data[..., None] if data.ndim == 2 else data
        names = "RGBA" if data.shape[2] > 1 else "grey"
        order = [2, 1, 0, 3][: data.shape[2]] if data.shape[2] > 1 else [0]
        print(f"{file.name}: {data.shape[1]}x{data.shape[0]}, {data.shape[2]} channels, {kind}")
        for name, index in zip(names if names != "grey" else ["grey"], order):
            one = data[..., index]
            print(f"   {name}: from {one.min():.2f} to {one.max():.2f}, average {one.mean():.2f}, varies by {one.std():.3f}")


def glb(path):
    """The UV triangles of each material in a GLB file."""
    data = pathlib.Path(path).read_bytes()
    size = struct.unpack("<I", data[12:16])[0]
    head, body = json.loads(data[20:20 + size]), data[28 + size:]

    def read(index):
        item = head["accessors"][index]
        view = head["bufferViews"][item["bufferView"]]
        kind, wide = {5121: "B", 5123: "H", 5125: "I", 5126: "f"}[item["componentType"]], {"SCALAR": 1, "VEC2": 2, "VEC3": 3}[item["type"]]
        start, step = view.get("byteOffset", 0) + item.get("byteOffset", 0), view.get("byteStride")
        one = numpy.dtype(f"<{wide}{kind}")
        return numpy.ndarray((item["count"],), one, body, start, (step or one.itemsize,)).reshape(item["count"], -1)

    for mesh in head["meshes"]:
        for piece in mesh["primitives"]:
            name = head["materials"][piece["material"]]["name"] if "material" in piece else mesh.get("name", "?")
            where = piece["attributes"].get("TEXCOORD_0")
            points = read(where) if where is not None else None
            corners = read(piece["indices"]).ravel() if "indices" in piece else None
            yield name, None if points is None else points[corners if corners is not None else slice(None)].reshape(-1, 3, 2)


def uv(path, size=2048):
    for name, corners in glb(path):
        if corners is None:
            print(f"{name}: no UV map")
            continue
        inside = ((corners > -0.001) & (corners < 1.001)).all()
        count = numpy.zeros((size, size), numpy.uint8)
        for three in corners:
            one = numpy.zeros_like(count)
            left, top = numpy.floor(three.min(0) * size).astype(int).clip(0, size - 1)
            right, bottom = numpy.ceil(three.max(0) * size).astype(int).clip(1, size)
            cv2.fillConvexPoly(one, numpy.round(three * size).astype(numpy.int32), 1)
            count[top:bottom, left:right] += one[top:bottom, left:right]
        inner = cv2.erode((count > 1).astype(numpy.uint8), numpy.ones((3, 3)))  # neighbours share their edge
        print(f"{name}: {len(corners)} triangles, {'inside' if inside else 'NOT inside'} the square, "
              f"fill {(count > 0).mean():.0%} of it, {inner.mean():.1%} lies on itself")


def stroke(path, *points):
    x1, y1, x2, y2 = map(float, points)
    picture = cv2.imread(path).astype(numpy.float32)
    red = (picture[..., 2] > 90) & (picture[..., 2] > 1.8 * picture[..., 1]) & (picture[..., 2] > 1.8 * picture[..., 0])
    along = numpy.array([x2 - x1, y2 - y1]) / numpy.hypot(x2 - x1, y2 - y1)
    across = numpy.array([-along[1], along[0]])
    for part in (0.1, 0.3, 0.5, 0.7, 0.9):
        middle = numpy.array([x1 + (x2 - x1) * part, y1 + (y2 - y1) * part])
        line = [middle + across * step / 2 for step in range(-300, 301)]
        hit = [red[int(y), int(x)] for x, y in line if 0 <= x < red.shape[1] and 0 <= y < red.shape[0]]
        print(f"at {part:.0%} of the stroke it is {sum(hit) / 2:.0f} points wide on the screen")


def sharp(small, large):
    """How steep the steepest edges are, against the small picture blown up to the same size. 1 means no new detail."""
    one, two = load(small)[0][..., :3], load(large)[0][..., :3]
    blown = cv2.resize(one, two.shape[1::-1], interpolation=cv2.INTER_CUBIC)

    def steep(picture):
        grey = picture.mean(2)
        edge = numpy.hypot(cv2.Sobel(grey, cv2.CV_32F, 1, 0), cv2.Sobel(grey, cv2.CV_32F, 0, 1))
        return numpy.percentile(edge[edge > 0.02], 98) if (edge > 0.02).any() else 0
    print(f"{one.shape[1]} and {two.shape[1]} points. The steepest edges are {steep(two) / max(steep(blown), 1e-6):.1f} times as steep as in the small one blown up")


def scratch(path):
    colour = load(path)[0][..., :3]
    dark = (colour.max(2) < 0.18).astype(numpy.uint8)
    count, _, stats, _ = cv2.connectedComponentsWithStats(dark)
    long = [row for row in stats[1:] if max(row[2], row[3]) > colour.shape[1] / 20]
    print(f"{len(long)} long dark marks" + "".join(f", {row[2]}x{row[3]} at {row[0]},{row[1]}" for row in long[:6]))


if __name__ == "__main__":
    {"textures": textures, "uv": uv, "stroke": stroke, "sharp": sharp, "scratch": scratch}[sys.argv[1]](*sys.argv[2:])
