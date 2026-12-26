"""Runs in the VM. Measures what the program saved in ~/work/out, with other software than the program itself.

    /opt/check/bin/python3 /opt/check.py psd | cut-out | light | raw | paint | web | print
"""

import pathlib
import sys

import cv2
import numpy
from PIL import Image, ImageCms

Image.MAX_IMAGE_PIXELS = None
IN, OUT = pathlib.Path.home() / "work/in", pathlib.Path.home() / "work/out"


def rgb(path):
    """Straight colours from 0 to 1. Transparent parts turn white."""
    picture = Image.open(path)
    if picture.mode.startswith("I;16") or cv2.imread(str(path), cv2.IMREAD_UNCHANGED) is not None:
        data = cv2.imread(str(path), cv2.IMREAD_UNCHANGED)
        data = data.astype(numpy.float32) / (65535 if data.dtype == numpy.uint16 else 255)
        if data.ndim == 2:
            data = numpy.dstack([data] * 3)
        colour = data[..., 2::-1]
        return colour * data[..., 3:] + 1 - data[..., 3:] if data.shape[2] == 4 else colour
    return numpy.asarray(picture.convert("RGB"), numpy.float32) / 255


def lab(colours):
    return cv2.cvtColor(colours.astype(numpy.float32), cv2.COLOR_RGB2LAB)


def apart(one, two):
    """How far apart two pictures look, for each point. 1 is hardly visible, 10 is another colour."""
    return numpy.linalg.norm(lab(one) - lab(two), axis=2)


def psd():
    from psd_tools import PSDImage
    for name in ("layer-types", "layer-comps"):
        file = OUT / f"{name}.png"
        if not file.exists():
            print(name, "was not exported")
            continue
        ours, theirs = rgb(file), rgb(IN / f"{name}-by-photoshop.png")
        if ours.shape != theirs.shape:
            print(name, "has another size:", ours.shape[1::-1], "instead of", theirs.shape[1::-1])
            continue
        away = apart(ours, theirs)
        words = numpy.zeros(away.shape, bool)
        for layer in PSDImage.open(IN / f"{name}.psd").descendants():
            if layer.kind == "type":
                left, top, right, bottom = layer.bbox
                words[max(top - 12, 0):bottom + 12, max(left - 12, 0):right + 12] = True
        print(f"{name}: average distance from Photoshop's picture {away.mean():.2f}, clearly different {(away > 10).mean():.1%}; "
              f"without the text {away[~words].mean():.2f} and {(away[~words] > 10).mean():.1%}")
    for file in [IN / "layer-types.psd", IN / "layer-comps.psd", *sorted(OUT.glob("*.psd"))]:
        print(f"\n{file.relative_to(IN.parent)}")
        for layer in PSDImage.open(file).descendants():
            words = f' "{layer.text}"' if layer.kind == "type" else ""
            effects = [type(effect).__name__ for effect in layer.effects] if layer.has_effects() else []
            depth, parent = 0, layer.parent
            while parent is not None and parent.kind != "psdimage":
                depth, parent = depth + 1, parent.parent
            print("  " * (depth + 1) + f"{layer.kind}: {layer.name}{words}", layer.blend_mode.name.lower(), f"{layer.opacity / 2.55:.0f}%",
                  "mask" if layer.has_mask() else "", " ".join(effects), "" if layer.visible else "hidden")


def cut_out():
    data = cv2.imread(str(OUT / "cut-out.png"), cv2.IMREAD_UNCHANGED)
    if data.ndim != 3 or data.shape[2] != 4:
        print("There is no transparency in cut-out.png.")
        return
    data = data.astype(numpy.float32) / (65535 if data.dtype == numpy.uint16 else 255)
    alpha, colour = data[..., 3], data[..., 2::-1]
    edge = (alpha > 0.1) & (alpha < 0.9)
    print(f"size {alpha.shape[1]}x{alpha.shape[0]}, empty {(alpha < 0.02).mean():.1%}, solid {(alpha > 0.98).mean():.1%}, soft edge {edge.mean():.2%}")
    print(f"soft edge points that are blue like the old background: {(lab(colour)[..., 2][edge] < -5).mean():.0%}")
    for name, back in {"white": (1, 1, 1), "green": (0.1, 0.45, 0.25), "black": (0, 0, 0)}.items():
        flat = colour * alpha[..., None] + numpy.array(back, numpy.float32) * (1 - alpha[..., None])
        cv2.imwrite(str(OUT / f"cut-out-on-{name}.jpg"), (flat[..., ::-1] * 255).round(), [cv2.IMWRITE_JPEG_QUALITY, 92])


def light():
    start = rgb(IN / "three-horses.jpg")
    for name in ("light-hidden", "light-1", "light-2"):
        file = OUT / f"{name}.png"
        if not file.exists():
            print(name, "was not exported")
            continue
        now = rgb(file)
        if now.shape != start.shape:
            print(name, "has another size")
            continue
        away, colours = apart(now, start), lab(now).reshape(-1, 3).mean(0)
        print(f"{name}: brightness {colours[0]:.1f}, warmth {colours[2]:.1f}, furthest point from the photo {away.max():.1f}, average {away.mean():.2f}")
    colours = lab(start).reshape(-1, 3).mean(0)
    print(f"the photo: brightness {colours[0]:.1f}, warmth {colours[2]:.1f}")


def raw():
    # The grey squares E2 to E5 of the chart, as parts of the picture's width and height. A cast under 3 counts as grey.
    for file in sorted(OUT.glob("raw*")):
        picture = Image.open(file)
        deep = cv2.imread(str(file), cv2.IMREAD_UNCHANGED)
        print(file.name, picture.size, "16 bits" if deep is not None and deep.dtype == numpy.uint16 else picture.mode)
        if "canon-5d" not in file.name:
            continue
        colours, high, wide = rgb(file), *picture.size[::-1]
        for row in GREY:
            x, y = round(row[0] * wide), round(row[1] * high)
            patch = colours[y - 12:y + 12, x - 12:x + 12].reshape(1, -1, 3).mean(1, keepdims=True)
            l, a, b = lab(patch)[0, 0]
            print(f"   grey square: light {l:.0f}, colour cast {numpy.hypot(a, b):.1f}")


GREY = [(0.7280, 0.5377), (0.7293, 0.6018), (0.7306, 0.6659), (0.7319, 0.7301)]


def paint():
    ink = 1 - rgb(OUT / "paint-pressure.png").mean(2)
    ys, xs = numpy.nonzero(ink > 0.5)
    left, right = xs.min(), xs.max()
    for part in (0.1, 0.3, 0.5, 0.7, 0.9):
        x = round(left + (right - left) * part)
        print(f"at {part:.0%} of the stroke it is {(ink[:, x] > 0.5).sum()} points wide")


def web():
    file = OUT / "web.jpg"
    picture = Image.open(file)
    print(f"{picture.format} {picture.size}, {file.stat().st_size / 1000:.0f} KB")
    seen = cv2.imread(str(file), 0)
    level = cv2.imread("/opt/material/horse.jpg", 0)
    level = cv2.resize(level, None, fx=1800 / level.shape[1], fy=1800 / level.shape[1], interpolation=cv2.INTER_AREA)
    find = cv2.SIFT_create(8000)
    (a, b), (c, d) = find.detectAndCompute(level, None), find.detectAndCompute(seen, None)
    pairs = [m for m, n in cv2.BFMatcher().knnMatch(d, b, 2) if m.distance < 0.75 * n.distance]
    turn, good = cv2.estimateAffinePartial2D(numpy.float32([c[m.queryIdx].pt for m in pairs]),
                                             numpy.float32([a[m.trainIdx].pt for m in pairs]), ransacReprojThreshold=2)
    print(f"still turned by {numpy.degrees(numpy.arctan2(turn[1, 0], turn[0, 0])):.2f} degrees ({int(good.sum())} matching points)")


def printing():
    for file in sorted(OUT.glob("print.*")):
        picture = Image.open(file)
        print(f"{file.name}: {picture.format} {picture.mode} {picture.size}")
        profile = picture.info.get("icc_profile")
        if profile:
            import io
            print("  profile:", ImageCms.getProfileDescription(ImageCms.ImageCmsProfile(io.BytesIO(profile))).strip())
        else:
            print("  no profile")
        if picture.mode == "CMYK":
            inks = numpy.asarray(picture, numpy.float32).sum(2) / 2.55
            print(f"  most ink on one point {inks.max():.0f}%, average {inks.mean():.0f}%")


if __name__ == "__main__":
    {"psd": psd, "cut-out": cut_out, "light": light, "raw": raw, "paint": paint, "web": web, "print": printing}[sys.argv[1]]()
