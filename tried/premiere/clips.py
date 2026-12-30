"""Make the raw clips from what NASA's crews filmed, with one colour mistake planted, and a grey ramp in ten bits.

    python3 clips.py folder-with-the-material folder-for-the-editor folder-for-check.py"""

import io
import json
import pathlib
import subprocess
import sys
import tempfile
import zipfile

sys.path.insert(0, str(pathlib.Path(__file__).resolve().parent))
import plan  # noqa: E402

CAMERA = ["-an", "-c:v", "libx264", "-preset", "fast", "-crf", "12", "-g", "12", "-pix_fmt", "yuv420p", "-r", str(plan.RATE),
          "-color_primaries", "bt709", "-color_trc", "bt709", "-colorspace", "bt709"]


def ffmpeg(*words):
    subprocess.run(["ffmpeg", "-v", "error", "-nostdin", "-y", *map(str, words)], check=True)


def clip(name, material, editor, truth):
    source, first, last, *down = plan.RAW[name]
    fit = f"scale=1920:-2:flags=lanczos:out_color_matrix=bt709:out_range=tv,format=yuv420p,crop=1920:1080:0:{down[0] if down else '(ih-1080)/2'},setsar=1"
    new_time = f"setpts=N/{plan.RATE}/TB"
    true = pathlib.Path(truth if name in plan.WRONG else editor, f"{name}.mp4")
    with tempfile.TemporaryDirectory() as folder:
        if source.endswith(".zip"):  # photos in a zip in a zip
            with zipfile.ZipFile(pathlib.Path(material, source)) as outer:
                inner = next(entry for entry in outer.namelist() if entry.endswith("HighRes.zip"))
                with zipfile.ZipFile(io.BytesIO(outer.read(inner))) as photos:
                    for number, entry in enumerate(sorted(e for e in photos.namelist() if e.endswith(".jpg"))):
                        pathlib.Path(folder, f"{number:03}.jpg").write_bytes(photos.read(entry))
            ffmpeg("-framerate", plan.RATE / 2, "-i", f"{folder}/%03d.jpg", "-vf", f"{fit},fps={plan.RATE}", *CAMERA, true)
        else:
            ffmpeg("-i", pathlib.Path(material, source), "-vf", f"trim=start_frame={first}:end_frame={last + 1},{new_time},{fit}", *CAMERA, true)
    if name in plan.WRONG:
        red, green, blue = plan.WRONG[name]
        ffmpeg("-i", true, "-vf", f"scale=in_color_matrix=bt709,format=gbrp,lutrgb=r=val*{red}:g=val*{green}:b=val*{blue},"
               "scale=out_color_matrix=bt709,format=yuv420p", *CAMERA, pathlib.Path(editor, f"{name}.mp4"))


def ramp(file):
    """Four seconds of soft grey, from left to right through 128 neighbouring ten-bit values, saved without any loss."""
    dark, light = plan.RAMP
    row = b"".join((dark + x * (light - dark) // 1920).to_bytes(2, "little") for x in range(1920))
    picture = row * 1080 + (512).to_bytes(2, "little") * (960 * 540 * 2)
    subprocess.run(["ffmpeg", "-v", "error", "-y", "-f", "rawvideo", "-pix_fmt", "yuv420p10le", "-s", "1920x1080", "-r", str(plan.RATE), "-i", "-",
                    "-c:v", "libx265", "-x265-params", "lossless=1:log-level=error", "-pix_fmt", "yuv420p10le", "-tag:v", "hvc1",
                    "-color_primaries", "bt709", "-color_trc", "bt709", "-colorspace", "bt709", "-color_range", "tv", str(file)],
                   input=picture * (4 * plan.RATE), check=True)


def cuts(file, folder):
    """The plan as another editor would hand it over: an OpenTimelineIO file. Soft changes are plain cuts in it."""
    def time(pictures):
        return {"OTIO_SCHEMA": "RationalTime.1", "rate": float(plan.RATE), "value": float(pictures)}

    def span(start, pictures):
        return {"OTIO_SCHEMA": "TimeRange.1", "start_time": time(start), "duration": time(pictures)}

    clips = [{"OTIO_SCHEMA": "Clip.1", "name": cut["clip"], "source_range": span(cut["from"], cut["pictures"]), "media_reference": {
        "OTIO_SCHEMA": "ExternalReference.1", "target_url": str(pathlib.Path(folder, cut["clip"] + ".mp4").resolve()),
        "available_range": span(0, plan.RAW[cut["clip"]][2] - plan.RAW[cut["clip"]][1] + 1)}} for cut in plan.CUTS]
    track = {"OTIO_SCHEMA": "Track.1", "name": "V1", "kind": "Video", "children": clips}
    line = {"OTIO_SCHEMA": "Timeline.1", "name": "One night", "tracks": {"OTIO_SCHEMA": "Stack.1", "name": "tracks", "children": [track]}}
    file.write_text(json.dumps(line, indent=1))


def main(material, editor, truth):
    for name in plan.RAW:
        clip(name, material, editor, truth)
    ramp(pathlib.Path(editor, "ramp.mp4"))
    cuts(pathlib.Path(editor, "cuts.otio"), editor)


if __name__ == "__main__":
    main(*sys.argv[1:])
