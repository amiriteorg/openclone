"""Draws the secret file: papers.py FOLDER GIVEN

    scans.pdf    sheets 1 and 2 as a scanner saw them: crooked, one upside down, pictures only
    order.pdf    sheets 3 and 4, made on a computer, with everything that hides in them
    before.pdf   all four, straight and searchable, with the secret word in all 19 places of plan.py. Every program gets this same file
    order-2.pdf  sheets 3 and 4 with the four changes of plan.py, for the comparison
    truth.json   where each thing is, so that check.py knows where to look

It needs Pillow, NumPy, ReportLab and pikepdf. None of them is one of the programs that we try.
"""

import io
import json
import math
import pathlib
import re
import sys
import zlib

import numpy as np
import pikepdf
from PIL import Image, ImageChops, ImageDraw, ImageFilter, ImageFont
from pikepdf import Array, Dictionary, Name, String
from reportlab import rl_config
from reportlab.lib.utils import ImageReader
from reportlab.pdfbase import pdfmetrics
from reportlab.pdfbase.ttfonts import TTFont
from reportlab.pdfgen import canvas

import plan

GREEN, CREAM, RED, MINT, INK, BLUE = (16, 51, 43), (244, 236, 216), (229, 83, 45), (93, 181, 151), (38, 34, 32), (38, 62, 138)
WIDE, HIGH = 595.0, 842.0  # A4, in points
DOTS = 200 / 72            # a scanner set to 200 dots per inch
SHEET = (round(WIDE * DOTS), round(HIGH * DOTS))
LUCK = np.random.default_rng(3)
rl_config.useA85 = 0       # a picture goes into the file as a JPEG and nothing more, as scanners do it. ReportLab would pack it a second time
GIVEN = pathlib.Path(sys.argv[2]) if len(sys.argv) > 2 else pathlib.Path(".")  # the letters and the robot


def font(name, size):
    return ImageFont.truetype(str(GIVEN / name), size)


def clouds(size, rough, strength):
    """Soft spots, as old paper and bad light have them. Around 0."""
    small = LUCK.normal(0, 1, (max(2, size[1] // rough), max(2, size[0] // rough)))
    made = Image.fromarray(small.astype("float32"), "F").resize(size, Image.Resampling.BICUBIC)
    return np.asarray(made) * strength


def paper(colour):
    base = np.ones((SHEET[1], SHEET[0], 3), "float32") * np.array(colour, "float32")
    spots = clouds(SHEET, 260, 3.2) + clouds(SHEET, 40, 1.4) + LUCK.normal(0, 1.3, (SHEET[1], SHEET[0]))
    return Image.fromarray(np.clip(base + spots[..., None] * np.array([1, 1.1, 1.5]), 0, 255).astype("uint8"))


def press(page, ink, mask, worn=0.0):
    """Ink on paper: dark things get darker, and worn type has holes."""
    mask = np.asarray(mask, "float32") / 255
    if worn:
        mask = mask * np.clip(1.15 - worn * np.abs(clouds(SHEET, 5, 1.0)), 0, 1)
    under = np.asarray(page, "float32")
    over = under * (np.array(ink, "float32") / 255) ** 0.9 * 0.25 + np.array(ink, "float32") * 0.75
    return Image.fromarray(np.clip(under * (1 - mask[..., None]) + over * mask[..., None], 0, 255).astype("uint8"))


def empty():
    return Image.new("L", SHEET, 0)


def typed(mask, x, y, line, size=33, name="SpecialElite-Regular.ttf"):
    """Types a line, each letter a hair off, and returns the box of each word in points from the top left."""
    draw, letter, boxes, word, start = ImageDraw.Draw(mask), font(name, size), [], "", x
    for sign in line + " ":
        if sign == " ":
            if word:
                boxes.append([word, start / DOTS, (y - size * 0.06) / DOTS, x / DOTS, (y + size * 1.0) / DOTS])
            word, start = "", x + letter.getlength(" ")
        else:
            draw.text((x, y + LUCK.normal(0, 0.7)), sign, fill=int(LUCK.integers(205, 256)), font=letter)
            word += sign
        x += letter.getlength(sign)
    return boxes


def head(draw, x, y, size, face, line, light=CREAM, red=RED):
    """The robot's head from our badge, as simple shapes. draw.box and draw.ball take the middle and the size."""
    s = size / 20
    def box(a, b, w, h, colour, r=0.0):
        draw.rounded_rectangle((x + a * s, y + b * s, x + (a + w) * s, y + (b + h) * s), r * s, fill=colour)
    def ball(a, b, r, colour):
        draw.ellipse((x + (a - r) * s, y + (b - r) * s, x + (a + r) * s, y + (b + r) * s), fill=colour)
    box(-0.6, -12, 1.2, 5, line), ball(0, -12.5, 1.7, red), box(-12, -3, 2.6, 6, line, 0.6), box(9.4, -3, 2.6, 6, line, 0.6)
    box(-10, -8, 20, 16, line, 2.4), box(-9.2, -7.2, 18.4, 14.4, face, 1.8)
    for side in (-4.2, 4.2):
        ball(side, -1.6, 3.65, line), ball(side, -1.6, 2.75, light), ball(side, -1.6, 1, line)
    box(-5, 3.6, 10, 2.4, line, 0.5)
    for n in range(5):
        box(-4.2 + 2.2 * n, 3.6, 0.6, 2.4, face)


def stamp(page, words, x, y, turn, size=120):
    """A rubber stamp that was pressed on in a hurry."""
    mask, letter = Image.new("L", (900, 420), 0), font("BebasNeue-Regular.ttf", size)
    draw, wide = ImageDraw.Draw(mask), letter.getlength(words)
    draw.rounded_rectangle((450 - wide / 2 - 34, 210 - size * 0.62, 450 + wide / 2 + 34, 210 + size * 0.62), 14, outline=255, width=9)
    draw.text((450, 214), words, font=letter, fill=255, anchor="mm")
    whole = empty()
    whole.paste(mask.rotate(turn, Image.Resampling.BICUBIC), (x - 450, y - 210))
    return press(page, (196, 44, 34), ImageChops.multiply(whole, Image.new("L", SHEET, 215)), worn=0.42)


def ring(page, x, y, radius):
    """Somebody put a cup here."""
    down, across = np.mgrid[0:SHEET[1], 0:SHEET[0]].astype("float32")
    far = np.hypot(across - x, down - y)
    around = np.arctan2(down - y, across - x)
    edge = np.exp(-((far - radius) / 5.5) ** 2) * (0.62 + 0.38 * np.sin(around * 2 + 1)) + 0.16 * (far < radius) * (0.6 + 0.4 * far / radius)
    edge = edge * np.clip(1 + clouds(SHEET, 60, 0.35), 0.2, 1.6)
    return Image.fromarray(np.clip(np.asarray(page, "float32") - edge[..., None] * np.array([52, 78, 104], "float32"), 0, 255).astype("uint8"))


def photo(page, x, y, wide, turn):
    """Our tin robot, as a print with a white edge, held by a strip of tape."""
    shot = Image.open(GIVEN / "build-result-blender.webp").convert("RGB").crop((500, 0, 1000, 660))
    shot = shot.resize((wide, round(wide * 660 / 500)), Image.Resampling.LANCZOS)
    grey = np.asarray(shot.convert("L"), "float32")[..., None]
    shot = Image.fromarray(np.clip(np.asarray(shot, "float32") * 0.72 + grey * 0.28 + 14, 0, 255).astype("uint8"))
    print_ = Image.new("RGB", (shot.width + 36, shot.height + 60), (250, 247, 238))
    print_.paste(shot, (18, 18))
    shape = Image.new("L", print_.size, 255).rotate(turn, Image.Resampling.BICUBIC, expand=True)
    print_ = print_.rotate(turn, Image.Resampling.BICUBIC, expand=True)
    shade = empty()
    shade.paste(shape.point(lambda v: v * 0.5), (x + 9, y + 12))
    page = Image.composite(Image.new("RGB", SHEET, (70, 62, 52)), page, shade.filter(ImageFilter.GaussianBlur(9)))
    page.paste(print_, (x, y), shape)
    tape = Image.new("L", (190, 54), 150).rotate(turn - 3, Image.Resampling.BICUBIC, expand=True)
    page.paste(Image.new("RGB", tape.size, (232, 214, 160)), (x + print_.width // 2 - tape.width // 2, y - 22), tape)
    return page


def letterhead(page):
    draw, size = ImageDraw.Draw(page), font("BebasNeue-Regular.ttf", 92)
    head(draw, 218, 232, 104, MINT, GREEN)
    draw.text((312, 178), "Tin Robot Repair", font=size, fill=GREEN)
    draw.text((314, 268), "Open all night", font=font("BebasNeue-Regular.ttf", 42), fill=RED)
    draw.rectangle((150, 346, SHEET[0] - 150, 350), fill=RED)
    draw.rectangle((150, 358, SHEET[0] - 150, 360), fill=GREEN)


def letter():
    """Sheet 1."""
    page, mask, boxes = paper(CREAM), empty(), []
    letterhead(page)
    y = 690
    for number, line in enumerate(plan.LETTER.split("\n")):
        boxes += typed(mask, 166, y, line, 42)
        y += 68 if line else 36
    page = ring(press(page, INK, mask, worn=0.22), 1300, 2050, 168)
    page = photo(page, 1130, 70, 350, -5)
    return stamp(page, "Secret", 520, 2150, 9), boxes


def card():
    """Sheet 2."""
    page, mask, boxes = paper((236, 240, 226)), empty(), []
    draw = ImageDraw.Draw(page)
    draw.rectangle((0, 0, SHEET[0], 330), fill=GREEN), draw.rectangle((0, 344, SHEET[0], 354), fill=RED)
    head(draw, 250, 196, 150, MINT, (8, 30, 25))
    draw.text((410, 82), plan.CARD_TITLE, font=font("BebasNeue-Regular.ttf", 190), fill=CREAM)
    for y in range(470, 1500, 104):
        draw.line((150, y, SHEET[0] - 150, y), fill=(170, 196, 186), width=2)
    boxes += [[word, left, top, right, low] for word, left, top, right, low in headline(410, 82, plan.CARD_TITLE, 190)]
    boxes += typed(mask, 166, 410, plan.CARD_LINE, 42)
    for number, (what, much) in enumerate(plan.CARD):
        boxes += typed(mask, 166, 618 + 104 * number, what, 52)
        boxes += typed(mask, 1180, 618 + 104 * number, much, 52)
    for number, line in enumerate(plan.CARD_BELOW):
        boxes += typed(mask, 166, 1138 + 104 * number, line, 42)
    page = press(page, INK, mask, worn=0.2)
    pen, only, ink = Image.new("L", (1000, 360), 0), Image.new("L", (1000, 360), 0), font("HomemadeApple-Regular.ttf", 62)
    write = ImageDraw.Draw(pen)
    for number, line in enumerate(plan.BY_HAND):
        write.text((20, 40 + 118 * number), line, font=ink, fill=235)
    before, word = plan.BY_HAND[0].split(" ")
    ImageDraw.Draw(only).text((20 + ink.getlength(before + " "), 40), word, font=ink, fill=235)
    write.line((700, 120, 800, 70, 880, 66), fill=235, width=6, joint="curve")
    write.line((842, 40, 884, 66, 850, 100), fill=235, width=6, joint="curve")
    whole, word = empty(), empty()
    whole.paste(pen.rotate(5, Image.Resampling.BICUBIC, expand=True), (330, 1440)), word.paste(only.rotate(5, Image.Resampling.BICUBIC, expand=True), (330, 1440))
    hand = word.getbbox()
    page = press(page, BLUE, whole)
    page = ring(page, 380, 2060, 150)
    return stamp(page, "Secret", 1230, 2040, -9), boxes, [value / DOTS for value in hand]


def headline(x, y, words, size):
    letter, found = font("BebasNeue-Regular.ttf", size), []
    for word in words.split(" "):
        wide = letter.getlength(word)
        found.append([word, x / DOTS, (y + size * 0.18) / DOTS, (x + wide) / DOTS, (y + size * 0.98) / DOTS])
        x += wide + letter.getlength(" ")
    return found


def scanned(page, turn):
    """The sheet on the glass: turned, a little grey, lighter on one side, with the dark of the open lid around it."""
    bed = Image.new("RGB", SHEET, (52, 53, 56))
    shape = Image.new("L", SHEET, 255).rotate(turn, Image.Resampling.BICUBIC)
    bed.paste(page.rotate(turn, Image.Resampling.BICUBIC), (0, 0), shape)
    light = np.linspace(0.90, 1.0, SHEET[0], dtype="float32")[None, :] * np.linspace(1.0, 0.95, SHEET[1], dtype="float32")[:, None]
    seen = np.asarray(bed.filter(ImageFilter.GaussianBlur(0.7)), "float32") * light[..., None] + LUCK.normal(0, 3.2, (SHEET[1], SHEET[0], 1))
    return jpeg(Image.fromarray(np.clip(seen, 0, 255).astype("uint8")), 82)


def jpeg(picture, quality):
    out = io.BytesIO()
    picture.save(out, "JPEG", quality=quality, dpi=(200, 200))
    out.seek(0)
    return out


def old_label():
    """The label that talks too much. It's a photo of it, so its words are only points."""
    size = (1100, 420)
    made = Image.new("RGB", size, CREAM)
    draw = ImageDraw.Draw(made)
    draw.rectangle((0, 0, 1100, 74), fill=GREEN), draw.rectangle((0, 80, 1100, 84), fill=RED), draw.rectangle((0, 350, 1100, 420), fill=MINT)
    draw.text((550, 40), "Tin Robot Repair", font=font("BebasNeue-Regular.ttf", 52), fill=CREAM, anchor="mm")
    draw.text((550, 168), plan.OLD_LABEL[0], font=font("BebasNeue-Regular.ttf", 138), fill=GREEN, anchor="mm")
    draw.text((550, 288), plan.OLD_LABEL[1], font=font("BebasNeue-Regular.ttf", 84), fill=RED, anchor="mm")
    draw.text((550, 388), "One drop. Not two.", font=font("BebasNeue-Regular.ttf", 46), fill=GREEN, anchor="mm")
    for x in (100, 1000):
        head(draw, x, 232, 100, MINT, GREEN)
    bright = np.asarray(made, "float32") * np.linspace(1.0, 0.86, 1100, dtype="float32")[None, :, None] + LUCK.normal(0, 2.5, (420, 1100, 1))
    wide = font("BebasNeue-Regular.ttf", 84).getlength(plan.OLD_LABEL[1])
    word = font("BebasNeue-Regular.ttf", 84).getlength(plan.OLD_LABEL[1].split(" ")[-1])
    return jpeg(Image.fromarray(np.clip(bright, 0, 255).astype("uint8")), 88), [(550 + wide / 2 - word) / 1100, 238 / 420, (550 + wide / 2) / 1100, 336 / 420]


class Sheet:
    """A page of the digital file. Everything is measured from the top left, as people do."""

    def __init__(self, out):
        self.c, self.boxes = out, []

    def colour(self, value):
        self.c.setFillColorRGB(*(part / 255 for part in value))

    def box(self, x, y, wide, high, colour):
        self.colour(colour), self.c.rect(x, HIGH - y - high, wide, high, stroke=0, fill=1)

    def text(self, x, y, words, size, colour=INK, name="Lato", space=0):
        self.colour(colour)
        self.c.setFont(name, size)
        self.c.drawString(x, HIGH - y, words, charSpace=space)
        place = x
        for word in words.split(" "):
            wide = pdfmetrics.stringWidth(word, name, size) + space * len(word)
            self.boxes.append([word, place, y - size * 0.8, place + wide, y + size * 0.25])
            place += wide + pdfmetrics.stringWidth(" ", name, size) + space

    def raw(self, *lines):
        self.c._code.extend(lines)

    # what head() needs
    def rounded_rectangle(self, box, radius, fill):
        self.colour(fill), self.c.roundRect(box[0], HIGH - box[3], box[2] - box[0], box[3] - box[1], radius, stroke=0, fill=1)

    def ellipse(self, box, fill):
        self.colour(fill), self.c.ellipse(box[0], HIGH - box[3], box[2], HIGH - box[1], stroke=0, fill=1)


def new_label(sheet, x, y, wide):
    """The label from our article about After Effects, as lines and letters."""
    s = wide / 207.35
    sheet.c.saveState()
    clip = sheet.c.beginPath(); clip.rect(x, HIGH - y - 96 * s, wide, 96 * s); sheet.c.clipPath(clip, stroke=0)
    for at, high, colour in ((0, 96, CREAM), (0, 17, GREEN), (18.2, 0.8, RED), (80, 16, MINT), (78, 0.8, GREEN)):
        sheet.box(x, y + at * s, wide, high * s, colour)
    def middle(at, down, size, words, colour=GREEN):
        sheet.c.setFont("Bebas", size * s); sheet.colour(colour); sheet.c.drawCentredString(x + at * s, HIGH - y - down * s, words)
    middle(103.7, 12.1, 9.6, "Tin Robot Repair", CREAM), middle(103.7, 45.4, 31, "Joint"), middle(94, 73.2, 35, "Oil")
    sheet.ellipse((x + 110.5 * s, y + 49.8 * s, x + 132.5 * s, y + 71.8 * s), RED)
    middle(121.5, 55.9, 5.2, "No.", CREAM), middle(121.5, 68.9, 17, "3", CREAM), middle(103.7, 90.6, 7.4, "One drop. Not two.")
    for side in (56.7, 150.7):
        head(sheet, x + side * s, y + 45 * s, 19 * s, MINT, GREEN), middle(side, 65, 5.4, "Open all night")
    sheet.c.restoreState()


def band(sheet, title, red=True):
    sheet.box(0, 0, WIDE, 74, GREEN)
    if red:
        sheet.box(0, 79, WIDE, 3, RED)
    head(sheet, 62, 42, 30, MINT, (8, 30, 25))
    sheet.text(92, 51, "Tin Robot Repair", 31, CREAM, "Bebas")
    sheet.text(460, 49, "Open all night", 18, MINT, "Bebas")
    sheet.text(54, 138, title, 42, GREEN, "Bebas")


def order(sheet, second):
    """Sheet 3. Everything that has the secret in it says so here. second is the version for the comparison, with its changes."""
    lines = [line.replace("500", "600").replace("Friday", "Monday") if second else line for line in plan.ORDER]
    band(sheet, plan.ORDER_TITLE, red=not second)
    for number, line in enumerate(lines):
        sheet.text(54, 172 + 18 * number, line, 11.5)
    sheet.text(140, 300, f"Old text: now with {plan.SECRET}", 11.5)  # the label covers this line
    sheet.raw("/Figure <</MCID 0>> BDC"), new_label(sheet, 54, 212, 487), sheet.raw("EMC")
    sheet.raw("/OC /Notes BDC"), sheet.text(330, 460, f"For us: 9 ml of {plan.SECRET} in each can", 10, BLUE), sheet.raw("EMC")
    sheet.raw("/Earlier BMC"), sheet.text(54, 462, f"The secret is {plan.SECRET}.", 11.5), sheet.raw("EMC")
    sheet.boxes = [box for box in sheet.boxes if not box[0].startswith(plan.SECRET)]  # what comes after this is on the page for everybody
    for number, line in enumerate(plan.ORDER_BELOW):
        sheet.text(54, 486 + 18 * number, line, 11.5)
    picture, word = old_label()
    sheet.c.drawImage(ImageReader(picture), 54, HIGH - 556 - 186, 487, 186)
    sheet.text(54, 772, plan.ORDER_LINK, 11.5, (20, 90, 160))
    sheet.text(54, HIGH + 30, f"Cut here. Ask for 12 jars of {plan.SECRET} next time.", 9)
    return [54 + word[0] * 487, 556 + word[1] * 186, 54 + word[2] * 487, 556 + word[3] * 186]


def form(sheet):
    """Sheet 4."""
    band(sheet, plan.FORM_TITLE)
    sheet.text(54, 172, "Fill this in before the file leaves the workshop.", 11.5)
    fields = sheet.c.acroForm
    from reportlab.lib.colors import Color
    grey, soft = Color(0.55, 0.62, 0.6), Color(0.96, 0.95, 0.91)
    for number, (name, words, _) in enumerate(plan.FORM):
        y = 206 + 62 * number
        sheet.text(54, y + 20, words, 13, GREEN, "Bebas")
        fields.textfield(name=name, tooltip=words, x=170, y=HIGH - y - 30, width=371, height=30, borderColor=grey, fillColor=soft, textColor=Color(0.1, 0.1, 0.12),
                         fontName="Helvetica", fontSize=14, borderWidth=0.75, forceBorder=True)
    for number, (name, words) in enumerate(plan.TICKS):
        y = 470 + 34 * number
        fields.checkbox(name=name, tooltip=words, x=54, y=HIGH - y - 20, size=20, borderColor=grey, fillColor=soft, buttonStyle="check", borderWidth=0.75)
        sheet.text(86, y + 15, words, 11.5)
    fields.textfield(name="note", value=plan.SECRET, x=300, y=20, width=100, height=20, fontName="Helvetica", fontSize=10, annotationFlags="hidden")
    sheet.text(54, 618, "Signed", 13, GREEN, "Bebas")
    sheet.c.setStrokeColorRGB(0.55, 0.62, 0.6), sheet.c.setLineWidth(0.75), sheet.c.rect(170, HIGH - 720, 371, 104, stroke=1, fill=0)
    head(sheet, 110, 790, 34, MINT, GREEN)
    sheet.text(140, 795, "One drop. Not two.", 15, GREEN, "Bebas")


def scan_page(out, picture, boxes=()):
    """A scan, and under it the words that a program would have read, which nobody sees."""
    out.drawImage(ImageReader(picture), 0, 0, WIDE, HIGH)
    for word, left, top, right, low in boxes:
        text = out.beginText()
        text.setTextRenderMode(3)
        size = (low - top) / 0.925  # Helvetica reaches 0.718 over the line and 0.207 under it, so that the words are exactly as high as what one sees
        text.setFont("Helvetica", size)
        text.setHorizScale(100 * (right - left) / max(1, pdfmetrics.stringWidth(word, "Helvetica", size)))
        text.setTextOrigin(left, HIGH - low + size * 0.207)
        text.textOut(word + " ")
        out.drawText(text)


def digital(file, scans=(), second=False):
    """Writes the pages, and then what hides in them."""
    drawn, where = io.BytesIO(), {}
    out = canvas.Canvas(drawn, pagesize=(WIDE, HIGH), pageCompression=0, invariant=1)
    marks = [("The letter", 0), ("The recipe", 1)] if scans else []
    for number, (picture, boxes) in enumerate(scans):
        out.bookmarkPage(marks[number][0]), out.addOutlineEntry(marks[number][0], marks[number][0])
        scan_page(out, picture, boxes), out.showPage()
    out.bookmarkPage("order"), out.addOutlineEntry(f"Why there is no {plan.SECRET} on the label", "order")
    sheet = Sheet(out)
    where["picture"] = order(sheet, second)
    where["order words"] = sheet.boxes
    out.showPage()
    out.bookmarkPage("form"), out.addOutlineEntry("The form", "form")
    form(Sheet(out)), out.showPage()
    out.save()
    drawn.seek(0)
    with pikepdf.open(drawn) as pdf:
        hide(pdf, len(scans), second)
        now = io.BytesIO()
        pdf.save(now, static_id=True, object_stream_mode=pikepdf.ObjectStreamMode.disable, compress_streams=True)
        number = pdf.pages[len(scans)].Contents.objgen[0]
    file.write_bytes(add_version(now.getvalue(), len(scans)))
    return where


def hide(pdf, at, second):
    page, form_page = pdf.pages[at], pdf.pages[at + 1]
    page.contents_coalesce()
    with pdf.open_metadata(set_pikepdf_as_editor=False) as data:
        data["dc:title"] = f"Joint Oil No. 3, the one with {plan.SECRET}"
        data["dc:creator"] = ["Tin Robot Repair"]
    pdf.docinfo[Name.Title], pdf.docinfo[Name.Author] = f"Joint Oil No. 3, the one with {plan.SECRET}", "Tin Robot Repair"
    page.MediaBox, page.CropBox = Array([0, -60, WIDE, HIGH]), Array([0, 0, WIDE, HIGH])
    layer = pdf.make_indirect(Dictionary(Type=Name.OCG, Name=String("Notes for us")))
    pdf.Root.OCProperties = Dictionary(OCGs=Array([layer]), D=Dictionary(Order=Array([layer]), OFF=Array([layer]), ON=Array([])))
    page.Resources.Properties = Dictionary(Notes=layer)
    for name, words in (("shopping-list.txt", f"12 jars of {plan.SECRET}\n1 barrel of mineral oil\n1 new bell for the door\n"),):
        pdf.attachments[name] = pikepdf.AttachedFileSpec(pdf, words.encode(), filename=name, mime_type="text/plain", description="Shopping list")
    root = pdf.make_indirect(Dictionary(Type=Name.StructTreeRoot))
    whole = pdf.make_indirect(Dictionary(Type=Name.StructElem, S=Name.Document, P=root))
    figure = pdf.make_indirect(Dictionary(Type=Name.StructElem, S=Name.Figure, P=whole, Pg=page.obj, K=0, Alt=String(f"The new label. It doesn't say {plan.SECRET}")))
    whole.K, root.K = Array([figure]), Array([whole])
    root.ParentTree = pdf.make_indirect(Dictionary(Nums=Array([0, Array([figure])])))
    page.StructParents, pdf.Root.StructTreeRoot, pdf.Root.MarkInfo = 0, root, Dictionary(Marked=True)
    note = Dictionary(Type=Name.Annot, Subtype=Name.Text, Rect=Array([552, HIGH - 176, 572, HIGH - 156]), Contents=String(f"Robot 12: is the {plan.SECRET} line gone?"), T=String("Robot 12"),
                      Name=Name.Comment, C=Array([1, 0.85, 0.3]), M=String("D:20270101080000Z"), F=4)
    link = Dictionary(Type=Name.Annot, Subtype=Name.Link, Rect=Array([54, HIGH - 776, 180, HIGH - 760]), Border=Array([0, 0, 0]),
                      A=Dictionary(S=Name.URI, URI=String("https://example.com/jars" if second else f"https://example.com/{plan.SECRET}/jars")))
    page.Annots = Array([pdf.make_indirect(link), pdf.make_indirect(note)])


def add_version(data, at):
    """Saves the page once more the quick way, as many programs do: the new one goes behind the old one, and the old one stays in the file."""
    with pikepdf.open(io.BytesIO(data)) as pdf:
        page = pdf.pages[at]
        number, old = page.Contents.objgen[0], page.Contents.read_bytes()
        size, root, info, name = int(pdf.trailer.Size), pdf.Root.objgen[0], pdf.trailer.Info.objgen[0], bytes(pdf.trailer.ID[0]).hex()
    new = re.sub(rb"/Earlier BMC.*?EMC\s", b"", old, flags=re.S)
    assert len(new) < len(old)
    packed, start = zlib.compress(new, 9), len(data)
    last = int(re.findall(rb"startxref\s+(\d+)", data)[-1])
    body = b"%d 0 obj\n<< /Filter /FlateDecode /Length %d >>\nstream\n" % (number, len(packed)) + packed + b"\nendstream\nendobj\n"
    table = b"xref\n%d 1\n%010d 00000 n \n" % (number, start)
    end = f"trailer\n<< /Size {size} /Root {root} 0 R /Info {info} 0 R /Prev {last} /ID [<{name}> <{name}>] >>\nstartxref\n{start + len(body)}\n%%EOF\n".encode()
    return data + body + table + end


def main():
    folder = pathlib.Path(sys.argv[1])
    folder.mkdir(parents=True, exist_ok=True)
    pdfmetrics.registerFont(TTFont("Bebas", str(GIVEN / "BebasNeue-Regular.ttf")))
    pdfmetrics.registerFont(TTFont("Lato", str(GIVEN / "Lato-Regular.ttf")))
    (first, first_words), (second, second_words, hand) = letter(), card()
    first.save(folder / "letter.png"), second.save(folder / "card.png")
    out = canvas.Canvas(str(folder / "scans.pdf"), pagesize=(WIDE, HIGH), invariant=1)
    for page, turn in ((first, plan.TILT[1]), (second, plan.TILT[2])):
        scan_page(out, scanned(page, turn)), out.showPage()
    out.save()
    clean = [(jpeg(first, 86), first_words), (jpeg(second, 86), second_words)]
    where = digital(folder / "before.pdf", clean)
    digital(folder / "order.pdf"), digital(folder / "order-2.pdf", second=True)
    where |= {"letter words": first_words, "card words": second_words, "hand": hand}
    (folder / "truth.json").write_text(json.dumps(where, indent=1))


if __name__ == "__main__":
    main()
