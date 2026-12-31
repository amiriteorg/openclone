"""Measures whether what was planned in after-effects.toml came out: in the scene as Blender has it, and in the finished film.

    blender -b --factory-startup --python-exit-code 1 -P check.py -- WORK scene|film

`scene` looks at the shapes and at where everything is in all 360 pictures. `film` only looks at WORK/film.mp4, with FFmpeg and with the
text recognition of macOS (read.swift), and at WORK/best, five pictures that were drawn with eight times as much work."""

import json
import math
import pathlib
import subprocess
import sys

import numpy

sys.path.insert(0, str(pathlib.Path(__file__).resolve().parent))
import plan  # noqa: E402

RATE = 48000
LIT = 2  # millimetres over the shoulder


# ---- the scene

def open_edges(mesh):
    """How many edges don't have exactly two faces: none, when a surface is closed."""
    count = numpy.zeros(len(mesh.edges), int)
    for face in mesh.polygons:
        for key in face.edge_keys:
            count[edge_numbers(mesh)[key]] += 1
    return int((count != 2).sum())


def edge_numbers(mesh, known={}):  # noqa: B006
    if mesh.name not in known:
        known[mesh.name] = {tuple(sorted(edge.vertices)): edge.index for edge in mesh.edges}
    return known[mesh.name]


def holds(trees, mm, high):
    """How many millilitres fit in: from the axis, look in all directions at every height until there is a wall."""
    from mathutils import Vector
    total, slice_ = 0.0, 0.25
    for step in range(int(high / slice_)):
        z = (step + 0.5) * slice_
        ways = [2 * math.pi * k / 36 for k in range(36)]
        walls = []
        for way in ways:
            hits = [tree.ray_cast(Vector((0, 0, z * mm)), Vector((math.cos(way), math.sin(way), 0))) for tree in trees]
            near = [hit[3] / mm for hit in hits if hit[0]]
            walls.append(min(near) if near else math.nan)
        floor = min((hit[3] for tree in trees if (hit := tree.ray_cast(Vector((0, 0, z * mm)), Vector((0, 0, -1))))[0]), default=None)
        if floor is None or math.isnan(sum(walls)):
            continue
        total += sum(math.pi * wall ** 2 for wall in walls) / len(walls) * slice_ / 1000
    return total


def scene(work):
    import bpy
    import scene as made
    from bpy_extras.object_utils import world_to_camera_view
    from mathutils import Vector
    from mathutils.bvhtree import BVHTree
    bpy.ops.wm.read_factory_settings(use_empty=True)
    w = made.Workshop(work)
    w.build()
    made.lights(w)
    camera = bpy.data.objects.new("camera", bpy.data.cameras.new("camera"))
    bpy.context.collection.objects.link(camera)
    bpy.context.scene.camera = camera
    bpy.context.scene.render.resolution_x, bpy.context.scene.render.resolution_y = plan.SIZE
    said = {}

    # the can
    things = bpy.data.objects
    solid = [things[name] for name in ("can-body", "can-lid", "can-spout", "can-rim-0", "can-rim-1", "drop")]
    said["open_edges"] = {thing.name: open_edges(thing.data) for thing in solid}
    trees = [BVHTree.FromPolygons([v.co for v in thing.data.vertices], [face.vertices for face in thing.data.polygons]) for thing in solid[:3]]
    said["holds_ml"] = round(holds(trees, made.MM, 112 + made.SPOUT), 1)
    label = things["can-label"].data
    half = len(label.vertices) // 2
    said["label_ends_apart_mm"] = round((label.vertices[0].co - label.vertices[half - 1].co).length / made.MM, 4)
    corners = [label.vertices[n].co for n in range(half)]
    said["label_mm"] = [round(sum((a - b).length for a, b in zip(corners, corners[1:])) / made.MM, 2), round((label.vertices[half].co - corners[0]).length / made.MM, 2)]

    # where everything is in every picture
    def tree(names):
        points, faces = [], []
        for name in names:
            thing = things[name]
            start = len(points)
            points += [thing.matrix_world @ v.co for v in thing.data.vertices]
            faces += [[start + n for n in face.vertices] for face in thing.data.polygons]
        return BVHTree.FromPolygons(points, faces)
    arms = {side: [f"arm.{side}", f"hand-cuff.{side}", f"hand.{side}"] for side in "LR"}
    # the arm begins inside the ball of the shoulder, so that ball isn't in this list
    others = ["body", "body-belt", "neck", "head", "head-ear.L", "head-ear.R", "head-ear-pin.L", "head-ear-pin.R", "leg.L", "leg.R", "foot.L", "foot.R", *(f"plank-{n}" for n in range(5)),
              "can-body", "can-lid", "can-spout", "can-label"]
    touched, angles, hand, soles, drops, deep, astray = {}, [], [], [], {}, 0.0, 0.0
    for picture in range(1, plan.LAST + 1):
        name = next(name for name, (first, last) in plan.SCENES.items() if first <= picture <= last)
        made.light(w, 0)
        made.ACT[name](w, picture, camera)
        bpy.context.view_layer.update()
        rest = tree(others)
        for side, names in arms.items():
            if rest.overlap(arm := tree(names)):
                for other in others:
                    if tree([other]).overlap(arm):
                        touched.setdefault(f"{side} through {other}", []).append(picture)
        torso = w.torso.matrix_world.inverted()
        grip = torso @ (things["hand.R"].matrix_world @ (sum((Vector(c) for c in things["hand.R"].bound_box), Vector()) / 8))
        reach = grip - (torso @ things["body-shoulder.R"].matrix_world @ (sum((Vector(c) for c in things["body-shoulder.R"].bound_box), Vector()) / 8))
        angles.append(math.degrees(math.atan2(-reach.x, -reach.z)))
        tops = [max((things[one].matrix_world @ v.co).z for v in things[one].data.vertices) for one in ("hand.R", "head", "body-shoulder.R")]
        hand.append(tops)
        soles.append(min((things[one].matrix_world @ v.co).z for one in ("foot.L", "foot.R") for v in things[one].data.vertices) / made.MM)
        if plan.DROP["falls"] <= picture < plan.lands():  # how deep it is in the ball of the shoulder, before it is there
            bpy.context.view_layer.update()
            shape = things["drop"].evaluated_get(bpy.context.evaluated_depsgraph_get())
            near = min((shape.matrix_world @ v.co - Vector(plan.SHOULDER)).length for v in shape.data.vertices)
            deep = max(deep, (made.BALL - near) / made.MM)
            low = plan.SPOUT_ABOVE * 10 - (min((shape.matrix_world @ v.co).z for v in shape.data.vertices) - made.TOP.z) / made.MM
            astray = max(astray, abs(low - plan.hangs() - plan.fallen(picture)))
        if plan.DROP["falls"] <= picture < plan.lands():
            tip = made.TOP + Vector((0, 0, plan.SPOUT_ABOVE * made.CM))
            top, low = (world_to_camera_view(bpy.context.scene, camera, point) for point in (tip, made.TOP))
            drops[picture] = [top.x * plan.SIZE[0], (1 - top.y) * plan.SIZE[1], low.x * plan.SIZE[0], (1 - low.y) * plan.SIZE[1]]
    angles = numpy.array(angles)
    moves = numpy.abs(numpy.diff(angles[:84])) > 0.35
    said["jerks"] = int((moves[1:64] & ~moves[:63]).sum())
    said["stuck_at_degrees"] = round(float(angles[64] - angles[0]), 1)
    first, last = plan.UP[0]
    said["up_in_one_go"] = bool((numpy.diff(angles[first - 1:last]) > 0).all())
    said["hand_over_the_head_mm"] = round((hand[last - 1][0] - hand[last - 1][1]) / made.MM, 1)
    said["hand_below_the_shoulder_when_stuck_mm"] = round((hand[70][2] - hand[70][0]) / made.MM, 1)
    said["an_arm_goes_through"] = touched
    said["drop_in_the_shoulder_mm"], said["drop_from_gravity_mm"] = round(deep, 2), round(astray, 3)
    said["lower_foot_over_the_bench_mm"] = [round(min(soles), 2), round(max(soles), 2)]
    said["drop_line"] = drops
    return said


# ---- the film

def run(*words):
    return subprocess.run([str(word) for word in words], check=True, capture_output=True).stdout


def frames(file, wide=plan.SIZE[0], high=plan.SIZE[1], first=1, last=plan.LAST):
    """The pictures of a film, one after the other, as numbers from 0 to 255."""
    size = wide * high * 3
    with subprocess.Popen(["ffmpeg", "-v", "error", "-i", str(file), "-vf", f"trim=start_frame={first - 1}:end_frame={last},scale={wide}:{high}:flags=area", "-f", "rawvideo", "-pix_fmt", "rgb24", "-"],
                          stdout=subprocess.PIPE) as made:
        while len(data := made.stdout.read(size)) == size:
            yield numpy.frombuffer(data, numpy.uint8).reshape(high, wide, 3)


def read(work, picture, film):
    """All words that macOS finds in one picture of the film, and where."""
    file = work / f"out/read-{picture}.png"
    run("ffmpeg", "-v", "error", "-y", "-i", film, "-vf", f"select=eq(n\\,{picture - 1})", "-frames:v", 1, file)
    return json.loads(run("swift", pathlib.Path(__file__).with_name("read.swift"), file))


def starts(sound, about, low, high, window=0.09):
    """When a sound begins: the first moment near `about` at which the part between two pitches is clearly louder than just before."""
    first = int((about - window) * RATE)
    piece = sound[max(0, first):int((about + window) * RATE)]
    spectrum = numpy.fft.rfft(piece)
    pitch = numpy.fft.rfftfreq(len(piece), 1 / RATE)
    spectrum[(pitch < low) | (pitch > high)] = 0
    wave = numpy.abs(numpy.fft.irfft(spectrum, len(piece)))
    step = RATE // 500
    loud = numpy.array([wave[n:n + step * 2].max() for n in range(0, len(wave) - step * 2, step)])
    before = loud[:len(loud) // 3].max()
    return max(0, first) / RATE + int((loud > before + 0.2 * (loud.max() - before)).argmax()) * step / RATE


def film(work):
    file = work / "film.mp4"
    said = {}
    facts = json.loads(run("ffprobe", "-v", "error", "-count_frames", "-show_streams", "-show_format", "-of", "json", file))
    picture, sound = (next(one for one in facts["streams"] if one["codec_type"] == kind) for kind in ("video", "audio"))
    said["film"] = {"pictures": int(picture["nb_read_frames"]), "size": [picture["width"], picture["height"]], "rate": picture["r_frame_rate"], "codecs": [picture["codec_name"], sound["codec_name"]],
                    "seconds": float(picture["duration"]), "megabytes": round(int(facts["format"]["size"]) / 1e6, 2)}

    # cuts and light, from small pictures
    small = numpy.array(list(frames(file, 480, 270)), float)
    change = numpy.abs(numpy.diff(small, axis=0)).mean(axis=(1, 2, 3))
    said["cuts"] = sorted(int(n) + 2 for n in change.argsort()[-len(plan.CUTS):])
    said["cut_changes"] = [round(float(change[n - 2]), 1) for n in said["cuts"]]
    said["largest_other_change"] = round(float(numpy.sort(change)[-len(plan.CUTS) - 1]), 1)
    red, blue = small[..., 0].mean(axis=(1, 2)), small[..., 2].mean(axis=(1, 2))
    before, after = slice(0, plan.lands() - 1), slice(plan.LAMP + 5, plan.LAST)
    said["blue_to_red_before"] = [round(float(value), 2) for value in ((blue / red)[before].min(), blue[before].mean() / red[before].mean())]
    said["red_to_blue_after"] = [round(float(value), 2) for value in ((red / blue)[after].min(), red[after].mean() / blue[after].mean())]
    white = black = 0.0
    line = json.loads((work / "out/scene.json").read_text())["drop_line"]
    off, still, stands = {}, [], None
    for number, full in enumerate(frames(file), 1):
        white, black = max(white, float((full.min(axis=2) >= 254).mean() * 100)), max(black, float((full.max(axis=2) <= 1).mean() * 100))
        if str(number) in line:  # until it touches the shoulder
            off[number] = drop_off(full.astype(float), line[str(number)], number)
        if number >= plan.WORDS_STAND:  # the edges of the big words: they are where they were
            words = full[int(0.2 * 1080):int(0.5 * 1080), int(0.65 * 1920):, :].astype(float).max(axis=2) > 190
            stands = words if stands is None else stands
            still.append(float((words ^ stands).sum() / stands.sum() * 100))
    said["white_of_100_at_most"], said["black_of_100_at_most"] = round(white, 3), round(black, 3)
    said["drop_off_mm"] = off
    # Just over the shoulder, the light that falls through the drop lies on the rust right below it, and hides where the drop ends
    lit = [number for number in off if plan.SPOUT_ABOVE * 10 - plan.hangs() - plan.fallen(number) < LIT]
    said["drop_off_mm_at_most"] = max(abs(value) for number, value in off.items() if value is not None and number not in lit)
    said["drop_ends_in_its_light"] = {number: off[number] for number in lit}
    said["drop_not_found"] = [number for number, value in off.items() if value is None]
    said["words_changed_of_100_at_most"] = round(max(still), 2)
    said["read_at_the_end"], said["read_when_they_stand"] = read(work, plan.LAST, file), read(work, plan.WORDS_STAND, file)

    # sound
    raw = numpy.frombuffer(run("ffmpeg", "-v", "error", "-i", file, "-ac", 1, "-ar", RATE, "-f", "f32le", "-"), numpy.float32)
    seen = {f"squeak {n + 1}": (first, 1500, 9000) for n, ((first, _), _) in enumerate(plan.JERKS)}
    seen |= {"drop": (plan.lands(), 40, 160), "lamp": (plan.LAMP, 1500, 9000), "tune": (plan.UP[0][1], 300, 3000), "last squeak": (plan.OTHER[0][0], 1500, 9000)}
    said["sound_late_in_pictures"] = {name: round((starts(raw, (first - 1) / plan.RATE, low, high) - (first - 1) / plan.RATE) * plan.RATE, 2) for name, (first, low, high) in seen.items()}
    loud = subprocess.run(["ffmpeg", "-hide_banner", "-i", str(file), "-af", "ebur128=peak=true", "-f", "null", "-"], capture_output=True, text=True, check=True).stderr.split("Summary:")[1]
    said["loudness_lufs"], said["peak_db"] = float(loud.split("I:")[1].split()[0]), float(loud.split("Peak:")[1].split()[0])

    # against pictures with eight times as much work
    said["like_the_best_db"] = {}
    for best in sorted((work / "best").glob("*.png")):
        number = int(best.stem)
        one, two = next(frames(best, last=1)).astype(float), next(frames(file, first=number, last=number)).astype(float)
        if number >= plan.WORDS_STAND - 30:  # there are no words in the best one
            one, two = one[:, :int(0.62 * 1920)], two[:, :int(0.62 * 1920)]
        said["like_the_best_db"][number] = round(10 * math.log10(255 ** 2 / ((one - two) ** 2).mean()), 1)
    return said


def drop_off(full, line, number):
    """How far the drop is from where gravity puts it, in millimetres along its way. It is the only thing in the picture that is this yellow.

    Its lowest point is where the red is half as strong as in the drop. Counting yellow points isn't enough for that: the shine at the
    bottom of the glass is white, and while it moves its edge is a slope 20 points long."""
    x0, y0, x1, y1 = line
    left, right, top, low = int(min(x0, x1) - 60), int(max(x0, x1) + 60), int(y0 - 10), int(y1 + 30)
    piece = full[top:low, left:right]
    amber = (piece[..., 0] > 150) & (piece[..., 0] - piece[..., 2] > 95) & (piece[..., 0] > 1.25 * piece[..., 1])
    if amber.sum() < 150:
        return None
    across, down = numpy.nonzero(amber.sum(axis=0) > 6)[0], numpy.nonzero(amber.sum(axis=1) > 6)[0]
    middle, near = left + round((across.min() + across.max()) / 2), top + down.max()
    edges = []
    for column in range(middle - 6, middle + 7):
        red = full[near - 14:near + 32, column, 0]
        half = (red[:12].max() + numpy.median(red[-8:])) / 2
        last = numpy.nonzero(red[:-1] > half)[0].max()
        edges.append(near - 14 + last + 0.5 + (red[last] - half) / max(red[last] - red[last + 1], 1))
    mm = (numpy.median(edges) - y0) / (y1 - y0) * plan.SPOUT_ABOVE * 10
    return round(float(mm - plan.hangs() - plan.fallen(number)), 2)


if __name__ == "__main__":
    place, what = pathlib.Path(sys.argv[-2]), sys.argv[-1]
    (place / "out").mkdir(exist_ok=True)
    result = {"scene": scene, "film": film}[what](place)
    (place / f"out/{what}.json").write_text(json.dumps(result, indent=1))
    print(json.dumps({key: value for key, value in result.items() if key != "drop_line"}))
