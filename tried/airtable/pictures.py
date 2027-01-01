"""Makes the pictures of the article from what the programs left behind.

    uv run --with pillow python tried/airtable/pictures.py TEABLE GRIST BASEROW APITABLE

Each is the folder "out" from that program's clean run. It needs Pillow, cwebp and img2webp. The screens are only cut out and made smaller. Two
pictures are drawn: "lost" has one square for each cell of the book, and "letters" shows which of the letters left. check.py decides both.
"""

import io
import pathlib
import subprocess
import sys
import tarfile
import tempfile

from PIL import Image, ImageDraw, ImageFont

sys.path.insert(0, str(pathlib.Path(__file__).resolve().parent))
import check  # noqa: E402
import plan  # noqa: E402

HERE = pathlib.Path(__file__).resolve().parent
ROOT = HERE.parent.parent
PAGE, RAISED, LINE, INK, QUIET, LAMP = "#0b0b0c", "#1a1a1d", "#212124", "#f0f0ee", "#a3a3a9", "#86f7c5"  # the site's colours
TELLS = "#ff9a3d"  # something is lost
TO = ROOT / "site/public/blog/airtable"


def letters(size, weight=400):
    font = ImageFont.truetype(str(ROOT / "site/public/fonts/host-grotesk.woff2"), size)
    font.set_variation_by_axes([weight])
    return font


def save(picture, name, quality=86):
    with tempfile.NamedTemporaryFile(suffix=".png") as file:
        picture.convert("RGB").save(file.name)
        subprocess.run(["cwebp", "-quiet", "-q", str(quality), "-m", "6", "-sharp_yuv", file.name, "-o", str(TO / f"{name}.webp")], check=True)


def part(file, box=None, wide=None):
    """A piece of a screen."""
    picture = Image.open(file).convert("RGB")
    picture = picture.crop(box) if box else picture
    return picture.resize((wide, round(picture.height * wide / picture.width)), Image.LANCZOS) if wide else picture


def film(folder, name, box, wide, quality=74):
    """One drag with the mouse. It waits at the start, and longer at the end, where one can see what came of it."""
    files = sorted(folder.glob("*.jpg"))
    with tempfile.TemporaryDirectory() as there:
        words = []
        for number, file in enumerate(files):
            png = pathlib.Path(there, f"{number:02}.png")
            part(file, box, wide).save(png)
            words += ["-d", str(1300 if number == 0 else 2600 if number == len(files) - 1 else 70), str(png)]
        subprocess.run(["img2webp", "-loop", "0", "-kmax", "0", "-lossy", "-q", str(quality), "-m", "6", *words, "-o", str(TO / f"{name}.webp")],
                       check=True, capture_output=True)


def lost(rows):
    """The whole book for each way in, with one square for each of its 640 cells. A repair stands upright, so the book lies on its side: 40
    repairs, 16 columns as lines. rows: (program, how, file)."""
    side, step, aside, head = 16, 20, 880, 148
    wide, tall = 40 * step - (step - side), head + 16 * step + 76
    whole = Image.new("RGB", (aside + wide, (len(rows) + 1) // 2 * tall - 76), PAGE)
    pen = ImageDraw.Draw(whole)
    tickets = [row["Ticket"] for row in plan.rows()]
    for number, (program, how, file) in enumerate(rows):
        gone = {(ticket, name) for ticket, name, _, _ in check.book(check.table(file))["lost"]}
        left, top = number % 2 * aside, number // 2 * tall
        pen.text((left, top + 36), program, INK, letters(60, 600), anchor="lm")
        pen.text((left + wide, top + 36), f"{len(gone)} lost", TELLS if gone else LAMP, letters(60, 600), anchor="rm")
        pen.text((left, top + 100), how, QUIET, letters(40), anchor="lm")
        for x, ticket in enumerate(tickets):
            for y, name in enumerate(plan.COLUMNS):
                box = (left + x * step, top + head + y * step, left + x * step + side, top + head + y * step + side)
                pen.rounded_rectangle(box, 3, TELLS if (ticket, name) in gone else "#2b2b30")
        print(program, how, len(gone))
    save(whole, "lost", 92)


def post(rows):
    """Two robots become ready at the same moment. rows: (program, how, folder, the two robots)."""
    wide, tall, side = 1680, 330, 250
    whole = Image.new("RGB", (wide, tall * len(rows) - 30), PAGE)
    pen = ImageDraw.Draw(whole)
    with tarfile.open(HERE / "robots.tar.xz") as pack:
        faces = {name: Image.open(io.BytesIO(pack.extractfile(f"robots/{name.lower()}.jpg").read())).convert("RGB") for name in {robot for row in rows for robot in row[3]}}
    for number, (program, how, folder, robots) in enumerate(rows):
        top = number * tall
        if number:
            pen.line((0, top - 30, wide, top - 30), LINE, 3)
        pen.text((0, top + 84), program, INK, letters(56, 600), anchor="lm")
        for line, words in enumerate(how.split("\n")):
            pen.text((0, top + 148 + line * 46), words, QUIET, letters(38), anchor="lm")
        for place, robot in enumerate(robots):
            left, came = 660 + place * 520, not check.post(folder, [robot])["every owner got a letter"][1]
            face = faces[robot]
            square = face.crop(((face.width - face.height) // 2, 0, (face.width + face.height) // 2, face.height)).resize((side, side), Image.LANCZOS)
            mask = Image.new("L", (side, side), 0)
            ImageDraw.Draw(mask).rounded_rectangle((0, 0, side - 1, side - 1), 18, 255)
            whole.paste(square, (left, top + 10), mask)
            colour, x, y = LAMP if came else TELLS, left + side + 34, top + 74
            pen.rounded_rectangle((x, y, x + 108, y + 74), 10, None, colour, 5)
            for line in [(6, 8, 54, 44, 102, 8)] if came else [(34, 17, 74, 57), (34, 57, 74, 17)]:  # the flap of the envelope, or a cross
                pen.line([at + (y if axis % 2 else x) for axis, at in enumerate(line)], colour, 5 if came else 7, joint="curve")
            pen.text((x, y + 112), robot, INK, letters(38, 600), anchor="lm")
            print(program, robot, "got a letter" if came else "was forgotten")
    save(whole, "letters", 90)


def main():
    teable, grist, baserow, apitable = map(pathlib.Path, sys.argv[1:])
    TO.mkdir(parents=True, exist_ok=True)
    board = (290, 120, 1410, 985)
    film(teable / "board", "board", board, 900)
    save(part(teable / "board/15.jpg", board, 1120), "board-still")
    for file, name, box in (
        (teable / "shots/gallery-1.jpg", "gallery", None),
        (teable / "shots/warning.jpg", "warning", (400, 170, 1200, 850)),
        (teable / "shots/calendar-after.jpg", "calendar", (290, 110, 1600, 820)),
        (teable / "shots/form-filled.jpg", "form", (400, 40, 1200, 1000)),
        (teable / "shots/smith-lost.jpg", "smith", (290, 110, 1125, 540)),
        (grist / "shots/owed.jpg", "owed", (255, 110, 830, 544)),
        (grist / "shots/ticket-is-a-year.jpg", "year", (262, 368, 1600, 910)),
        (baserow / "shots/simple-live.jpg", "workflow", (240, 70, 1600, 920)),
    ):
        save(part(file, box), name)
    lost([
        ("Grist", "just opened", grist / "offered/grist.csv"),
        ("Baserow", "just opened", baserow / "offered/baserow-inside.csv"),
        ("APITable", "just opened", apitable / "offered/apitable.csv"),
        ("Teable", "just opened", teable / "offered/teable.csv"),
        ("Teable", "with one switch off", teable / "plain/teable.csv"),
        ("Teable", "with the right type for each column", teable / "brought/teable.csv"),
    ])
    post([
        ("Baserow", "The short way,\nas its window leads you", baserow / "simple", ("Moss", "Nib")),
        ("Baserow", "With one more step:\nIterate on items", baserow / "loop", ("Queenie", "Tock")),
        ("APITable", "The short way", apitable / "both", ("Moss", "Nib")),
    ])
    part(teable / "board/15.jpg", (290, 120, 1410, 708), 1200).save(TO / "card.png", optimize=True)
    plan.write(TO)
    print("\n".join(f"{file.stat().st_size / 1000:8.0f} kB  {file.name}" for file in sorted(TO.iterdir())))


if __name__ == "__main__":
    main()
