"""Makes the pictures of the article from what the programs saved.

    pictures.py IN KILLERPDF STIRLING PDFCRAFT PDFCRAFT-TEST STUDIO

IN is the folder that papers.py wrote, and the others are ~/work/out from each program's second run. It needs Poppler, pikepdf, PyMuPDF,
Pillow, NumPy, OpenCV, cwebp and webpmux. Nothing is corrected, only cut out, made smaller, and set next to each other.
"""

import io
import pathlib
import subprocess
import sys
import tempfile

import pikepdf
import pymupdf
from PIL import Image, ImageDraw, ImageFont

sys.path.insert(0, str(pathlib.Path(__file__).resolve().parent))
import check  # noqa: E402
import plan  # noqa: E402

ROOT = pathlib.Path(__file__).resolve().parent.parent.parent
PAGE, RAISED, LINE, INK, QUIET, LAMP = "#0b0b0c", "#121214", "#212124", "#f0f0ee", "#a3a3a9", "#86f7c5"  # the site's colours
TELLS = "#ff9a3d"  # the word is still there. Orange, like the thing in the jar
TO = ROOT / "site/public/blog/adobe-acrobat"


def letters(size, weight=400):
    font = ImageFont.truetype(str(ROOT / "site/public/fonts/host-grotesk.woff2"), size)
    font.set_variation_by_axes([weight])
    return font


def save(picture, name, quality=86):
    with tempfile.NamedTemporaryFile(suffix=".png") as file:
        picture.convert("RGB").save(file.name)
        subprocess.run(["cwebp", "-quiet", "-q", str(quality), "-m", "6", "-sharp_yuv", file.name, "-o", str(TO / f"{name}.webp")], check=True)


def moving(frames, name, quality=82):
    """frames: (picture, milliseconds). Each is a whole picture, one after the other, and then from the start again."""
    with tempfile.TemporaryDirectory() as there:
        words = []
        for number, (picture, long) in enumerate(frames):
            png, webp = pathlib.Path(there, f"{number}.png"), pathlib.Path(there, f"{number}.webp")
            picture.convert("RGB").save(png)
            subprocess.run(["cwebp", "-quiet", "-q", str(quality), "-m", "6", "-sharp_yuv", str(png), "-o", str(webp)], check=True)
            words += ["-frame", str(webp), f"+{long}+0+0+0-b"]
        subprocess.run(["webpmux", *words, "-loop", "0", "-o", str(TO / f"{name}.webp")], check=True, capture_output=True)


def without_boxes(data):
    """The same file, without anything that is filled with pure black. In our sheets, only the bars are."""
    with pikepdf.open(io.BytesIO(data)) as pdf:
        def strip(thing):
            kept, black = [], True
            for step in pikepdf.parse_content_stream(thing):
                sign = str(step.operator)
                if sign in ("g", "rg", "sc", "scn"):
                    black = all(float(value) == 0 for value in step.operands if not isinstance(value, pikepdf.Name))
                elif sign == "k":
                    black = float(step.operands[3]) == 1
                if black and sign in ("f", "f*", "F", "B", "B*"):
                    step = pikepdf.ContentStreamInstruction([], pikepdf.Operator("n"))
                kept.append(step)
            new = pikepdf.unparse_content_stream(kept)
            if isinstance(thing, pikepdf.Stream):
                thing.write(new)
            else:
                thing.Contents = pdf.make_stream(new)
        for page in pdf.pages:
            page.contents_coalesce()
            strip(page.obj)
            for form in page.obj.Resources.get("/XObject", {}).values():
                if form.get("/Subtype") == "/Form":
                    strip(form)
        out = io.BytesIO()
        pdf.save(out)
        return out.getvalue()


def sheet(data, page, box=None, wide=1280):
    """A sheet, or the part of it in box, in points from the top left."""
    with pymupdf.open(stream=data, filetype="pdf") as pdf:
        box = pymupdf.Rect(*box) if box else pdf[page].rect
        big = pdf[page].get_pixmap(clip=box, matrix=pymupdf.Matrix(2 * wide / box.width, 2 * wide / box.width))
        picture = Image.frombytes("RGB", (big.width, big.height), big.samples)
        return picture.resize((wide, round(picture.height * wide / picture.width)), Image.LANCZOS)


def bars(data, page, box, wide=1280):
    """Where the black bars are in that part, in points of the picture."""
    scale = wide / (box[2] - box[0])
    with pymupdf.open(stream=data, filetype="pdf") as pdf:
        found = [pymupdf.Rect(thing["rect"]) for thing in pdf[page].get_drawings() if thing.get("fill") == (0.0, 0.0, 0.0)]
    inside = [bar for bar in found if bar.intersects(pymupdf.Rect(*box))]
    return [tuple(round(value * scale) for value in (bar.x0 - box[0], bar.y0 - box[1], bar.x1 - box[0], bar.y1 - box[1])) for bar in inside]


def titled(picture, left, right, colour, side=28):
    """The picture, with a line of words over it."""
    whole = Image.new("RGB", (picture.width, picture.height + 88), RAISED)
    whole.paste(picture, (0, 88))
    pen = ImageDraw.Draw(whole)
    pen.text((side, 43), left, INK, letters(40, 600), anchor="lm")
    pen.text((picture.width - side, 43), right, colour, letters(40, 600), anchor="rm")
    return whole


def lifted(data, left, right, colour, box=(40, 463, 555, 752), wide=1280, side=28):
    """The bars are halfway up. For a page that must not move, and for the card."""
    now = sheet(without_boxes(data), 2, box, wide)
    pen = ImageDraw.Draw(now)
    for x0, y0, x1, y1 in bars(data, 2, box, wide):
        pen.rectangle((x0, y0 - (y1 - y0) * 0.86, x1, y1 - (y1 - y0) * 0.86), (0, 0, 0))
    return titled(now, left, right, colour, side)


def lift(data, left, right, colour):
    """The bars go up, and show what is under them."""
    box = (40, 463, 555, 752)
    under, places = sheet(without_boxes(data), 2, box), bars(data, 2, box)
    steps = 9
    for step in range(steps + 1):
        part = step / steps
        part = part * part * (3 - 2 * part)
        now = under.convert("RGBA")
        over = Image.new("RGBA", now.size)
        pen = ImageDraw.Draw(over)
        for x0, y0, x1, y1 in places:
            pen.rectangle((x0, y0 - 46 * part, x1, y1 - 46 * part), (0, 0, 0, round(255 * (1 - part))))
        now.alpha_composite(over)
        yield titled(now.convert("RGB"), left, right, colour), 1900 if step == 0 else 3200 if step == steps else 60


def four(data, name, wide=1600, between=22):
    """All four sheets next to each other."""
    each = (wide - 5 * between) // 4
    all_four = [sheet(data, page, wide=each) for page in range(4)]
    whole = Image.new("RGB", (wide, all_four[0].height + 2 * between), RAISED)
    for number, one in enumerate(all_four):
        whole.paste(one, (between + number * (each + between), between))
    save(whole, name, 88)


def chart(folder, rows, name="places"):
    """One square for each of the 19 places. rows: (program, [(what was done, file)]). The letters are large, because a phone makes them small."""
    wide, side, step, aside = 1680, 62, 76, 44
    seen = sum(kind == "seen" for kind, _ in plan.PLACES.values())
    whole = Image.new("RGB", (wide, 76 + sum(96 + 142 * len(lines) + 14 for _, lines in rows)), PAGE)
    pen = ImageDraw.Draw(whole)
    start = lambda number: number * step + (aside if number >= seen else 0)  # noqa: E731
    for number, words in ((0, f"{seen} on the page"), (seen, f"{len(plan.PLACES) - seen} hidden")):
        pen.text((start(number), 30), words, QUIET, letters(40), anchor="lm")
    top = 72
    for program, lines in rows:
        pen.line((0, top, wide, top), LINE, 3)
        pen.text((0, top + 54), program, INK, letters(50, 600), anchor="lm")
        top += 96
        for done, file in lines:
            left_over = [bool(proof) for proof in check.places(folder, file.read_bytes())[0].values()]
            pen.text((0, top + 18), done, QUIET, letters(40), anchor="lm")
            for number, still in enumerate(left_over):
                box = (start(number), top + 56, start(number) + side, top + 56 + side)
                pen.rounded_rectangle(box, 10, TELLS if still else RAISED, None if still else "#34343a", 3)
            pen.text((wide - 2, top + 56 + side / 2), str(sum(left_over)), TELLS if any(left_over) else LAMP, letters(60, 600), anchor="rm")
            print(program, done, sum(left_over))
            top += 142
        top += 14
    save(whole, name, 92)


def part(file, name, box=None, wide=None, quality=86):
    """A piece of a screen."""
    picture = Image.open(file).convert("RGB")
    picture = picture.crop(box) if box else picture
    save(picture.resize((wide, round(picture.height * wide / picture.width)), Image.LANCZOS) if wide else picture, name, quality)


def main():
    given, killer, stirling, craft, test, studio = map(pathlib.Path, sys.argv[1:])
    TO.mkdir(parents=True, exist_ok=True)
    wrong, signed = (killer / "wrong.pdf").read_bytes(), (killer / "signed.pdf").read_bytes()
    first = list(lift(wrong, "Black boxes, drawn on top", "19 of 19 still there", TELLS))
    second = list(lift(signed, "Blacked out in KillerPDF", "0 of 19 still there", LAMP))
    moving(first + second, "boxes")
    save(lifted(wrong, "Black boxes, drawn on top", "19 of 19 still there", TELLS), "boxes-still")
    four(signed, "final")
    for name, file in (("scan-before", given / "scans.pdf"), ("scan-after", killer / "scans.pdf")):
        save(sheet(file.read_bytes(), 0, (0, 0, 595, 420), 1536), name)  # the upper half of the letter
    part(killer / "shots/same-found.jpg", "found")
    part(killer / "shots/same-warning.jpg", "warning", (600, 130, 1200, 640))
    part(killer / "shots/first-boxes.jpg", "first", (560, 84, 1590, 724))
    part(killer / "shots/compare.jpg", "compare", (184, 84, 1584, 724))
    part(killer / "shots/all-refused.jpg", "refused", (0, 730, 900, 1000))
    save(sheet((test / "clean.pdf").read_bytes(), 2, (40, 205, 555, 444), 1280), "label")
    part(craft / "shots/applied.jpg", "white", (275, 80, 1550, 1000), 1100)
    chart(given, [
        ("Black boxes, drawn on top", [("In KillerPDF, with the tool for shapes", killer / "wrong.pdf")]),
        ("KillerPDF", [("Blacked out", killer / "same-bars.pdf"), ("And cleaned", killer / "same-most.pdf")]),
        ("Stirling PDF", [("Blacked out", stirling / "bars.pdf"), ("And sanitized", stirling / "sanitized.pdf"), ("And three more tools", stirling / "clean.pdf")]),
        ("PdfCraft", [("Blacked out", craft / "bars.pdf"), ("And cleaned. Both scans are gone too", craft / "clean.pdf"),
                      ("The same in the test version of 31 December. The scans stay", test / "clean.pdf")]),
        ("Open PDF Studio", [("Blacked out", studio / "bars.pdf"), ("And cleaned", studio / "clean.pdf"), ("And flattened. Every page is a picture now", studio / "flat.pdf")]),
    ])
    card = lifted(wrong, "Black boxes, drawn on top", "19 of 19 still there", TELLS, (40, 526, 555, 760), 1200, 40)
    card.crop((0, 0, 1200, 630)).save(TO / "card.png", optimize=True)
    for name, data in (("secret.pdf", (given / "before.pdf").read_bytes()), ("boxes.pdf", wrong)):
        (TO / name).write_bytes(data)
    print("\n".join(f"{file.stat().st_size / 1000:8.0f} kB  {file.name}" for file in sorted(TO.iterdir())))


if __name__ == "__main__":
    main()
