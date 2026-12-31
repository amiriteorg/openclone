"""Puts the pictures, the words at the end and the sound together in Blender's Video Editing workspace, and saves the film.

    blender -b --factory-startup --python-exit-code 1 -P film.py -- WORK [film.mp4] [frames]"""

import pathlib
import sys

import bpy

sys.path.insert(0, str(pathlib.Path(__file__).resolve().parent))
import plan  # noqa: E402

CREAM, RED, MINT = (0.957, 0.925, 0.847), (0.93, 0.33, 0.17), (0.48, 0.80, 0.68)
# words, size, colour, how far from the left and from the bottom (parts of the picture), and the picture in which they begin to move in
WORDS = [("Joint Oil", 176, CREAM, 0.655, 0.700, 303), ("No. 3", 176, RED, 0.655, 0.540, 305), ("For robots", 96, CREAM, 0.656, 0.430, 308),
         ("of a certain age.", 96, CREAM, 0.656, 0.340, 310), ("Tin Robot Repair", 50, MINT, 0.657, 0.262, 313)]
MOVES = 12  # pictures


def main(work, name="film.mp4", folder="frames"):
    work = pathlib.Path(work)
    bpy.ops.wm.read_factory_settings(use_empty=True)
    scene = bpy.context.scene
    scene.render.resolution_x, scene.render.resolution_y = plan.SIZE
    scene.render.fps, scene.frame_start, scene.frame_end = plan.RATE, 1, plan.LAST
    scene.view_settings.view_transform = "Standard"  # the pictures have their final colours
    strips = scene.sequence_editor_create().strips
    pictures = strips.new_image("pictures", str(work / folder / "0001.png"), 1, 1, fit_method="FIT")
    for number in range(2, plan.LAST + 1):
        pictures.elements.append(f"{number:04}.png")
    strips.new_sound("sound", str(work / "sound.wav"), 2, 1)
    font = bpy.data.fonts.load(str(work / "font/BebasNeue-Regular.ttf"))
    for number, (words, size, colour, x, y, first) in enumerate(WORDS):
        strip = strips.new_effect(name=words, type="TEXT", channel=3 + number, frame_start=first, length=plan.LAST + 1 - first)
        strip.text, strip.font, strip.font_size, strip.color = words, font, size, (*colour, 1)
        strip.anchor_x, strip.anchor_y, strip.alignment_x = "LEFT", "BOTTOM", "LEFT"
        strip.location = (x, y)
        strip.use_shadow, strip.shadow_color, strip.shadow_blur, strip.shadow_offset = True, (0.02, 0.012, 0.008, 0.75), 0.35, 0.02
        for picture in range(first, first + MOVES + 1):  # fast at first, then slower and slower
            left = (1 - (picture - first) / MOVES) ** 3
            strip.transform.offset_x, strip.blend_alpha = 150 * left, 1 - left
            strip.transform.keyframe_insert("offset_x", frame=picture)
            strip.keyframe_insert("blend_alpha", frame=picture)
    assert max(first for *_, first in WORDS) + MOVES <= plan.WORDS_STAND
    image = scene.render.image_settings
    image.media_type, image.file_format = "VIDEO", "FFMPEG"
    film = scene.render.ffmpeg
    film.format, film.codec, film.constant_rate_factor, film.ffmpeg_preset, film.gopsize = "MPEG4", "H264", "HIGH", "BEST", 120
    film.audio_codec, film.audio_bitrate, film.audio_mixrate, film.audio_channels = "AAC", 192, 48000, "STEREO"
    scene.render.filepath, scene.render.use_file_extension = str(work / name), False
    bpy.ops.wm.save_as_mainfile(filepath=str(work / "film.blend"))
    bpy.ops.render.render(animation=True)


if __name__ == "__main__":
    main(*sys.argv[sys.argv.index("--") + 1:])
