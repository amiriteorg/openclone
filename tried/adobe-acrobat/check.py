"""Measures what the programs saved.

    check.py places IN FILE.pdf      where the secret word still is, and what else got lost
    check.py scans IN FILE.pdf       how straight the two scans are, and how many of their words can be searched
    check.py looks IN FILE.pdf       how much of each sheet still looks as before, without counting the seven places that were blacked out
    check.py words OLD NEW.pdf       which words changed between two files
    check.py form IN FILE.pdf        what other software reads in the form
    check.py signed IN FILE.pdf      what Poppler says about the signature, also after one letter of the file is changed
    check.py locked PASSWORD FILE    whether the file opens without the password, and with it

"looks" came in after the first run: a program had removed two whole scans, and their words, which nobody sees, were all still there.
IN is the folder that papers.py wrote. It needs Poppler, pikepdf, PyMuPDF, NumPy and OpenCV. None of them is one of the programs that
we try, and each text is read twice, by Poppler and by MuPDF.
"""

import io
import json
import pathlib
import re
import subprocess
import sys
import tempfile
import zlib

import cv2
import numpy as np
import pikepdf
import pymupdf

sys.path.insert(0, str(pathlib.Path(__file__).resolve().parent))
import plan  # noqa: E402

WORD = plan.SECRET
SMALL = WORD.encode()
# What paints lines and areas, but no letters and no pictures. Without it, a black bar is gone and whatever lies under it shows.
PAINT = {"f", "F", "f*", "B", "B*", "b", "b*", "S", "s", "sh"}
HIGH = 842


def has(data):
    """Whether these bytes hold the word, in the ways in which a PDF can write it."""
    low = data.lower()
    return SMALL in low or WORD.encode("utf-16-be") in low or WORD.encode("utf-16-le") in low or SMALL.hex().encode() in low or WORD.encode("utf-16-be").hex().encode() in low


def opened(data, password=""):
    return pikepdf.open(io.BytesIO(data), password=password)


def objects(pdf):
    """Every text and every stream in the file, also those that no page uses."""
    for number, thing in enumerate(pdf.objects, 1):
        yield from inside(thing, f"object {number}", set())


def inside(thing, where, seen, depth=0):
    if depth > 40:
        return
    if isinstance(thing, pikepdf.Stream):
        try:
            yield where + " stream", thing.read_bytes()
        except pikepdf.PdfError:
            yield where + " stream", thing.read_raw_bytes()
        thing = {key: thing[key] for key in thing.keys()}
    if isinstance(thing, (pikepdf.Dictionary, dict)):
        for key, value in thing.items():
            if not getattr(value, "is_indirect", False):
                yield from inside(value, where + str(key), seen, depth + 1)
    elif isinstance(thing, pikepdf.Array):
        for value in thing:
            if not getattr(value, "is_indirect", False):
                yield from inside(value, where, seen, depth + 1)
    elif isinstance(thing, pikepdf.String):
        yield where, bytes(thing) + b" " + str(thing).encode("utf-8")
    elif isinstance(thing, pikepdf.Name):
        yield where, str(thing).encode("utf-8", "surrogateescape")


def naked(data, paint=False):
    """The same file with every layer on, the whole sheet instead of its visible part, and no annotations. Without paint, no areas and lines either."""
    with opened(data) as pdf:
        if "/OCProperties" in pdf.Root:
            del pdf.Root.OCProperties
        done = set()

        def strip(thing):
            if thing.objgen != (0, 0) and thing.objgen in done:
                return
            done.add(thing.objgen)
            kept = []
            for step in pikepdf.parse_content_stream(thing):
                sign = str(step.operator)
                if sign in PAINT and not paint:
                    kept.append(pikepdf.ContentStreamInstruction([], pikepdf.Operator("n")))  # the shape is there, and nobody paints it
                elif sign == "Tr":
                    kept.append(step)
                elif sign not in ("W", "W*"):  # nothing is cut off at an edge
                    kept.append(step)
            new = pikepdf.unparse_content_stream(kept)
            if isinstance(thing, pikepdf.Stream):
                thing.write(new)
            else:
                thing.Contents = pdf.make_stream(new)
            forms = thing.get("/Resources", {}).get("/XObject", {})
            for name in list(forms.keys()):
                if forms[name].get("/Subtype") == "/Form":
                    strip(forms[name])

        for page in pdf.pages:
            page.contents_coalesce()
            strip(page.obj)
            low = page.mediabox
            page.obj.MediaBox = pikepdf.Array([float(low[0]), float(low[1]) - 60, float(low[2]), float(low[3])])
            for key in ("/CropBox", "/Annots", "/TrimBox", "/BleedBox", "/ArtBox"):
                if key in page.obj:
                    del page.obj[key]
        out = io.BytesIO()
        pdf.save(out)
        return out.getvalue()


def found(data):
    """Every word on every page, by Poppler and by MuPDF, as (page, word, left, top, right, low)."""
    with tempfile.TemporaryDirectory() as folder:
        file = pathlib.Path(folder, "a.pdf")
        file.write_bytes(data)
        text = subprocess.run(["pdftotext", "-bbox", str(file), "-"], capture_output=True, text=True, check=True).stdout
    page, words = -1, []
    for line in text.splitlines():
        if "<page " in line:
            page += 1
        elif hit := re.search(r'xMin="([\d.-]+)" yMin="([\d.-]+)" xMax="([\d.-]+)" yMax="([\d.-]+)">(.*)</word>', line):
            words.append((page, hit[5].lower(), *map(float, hit.groups()[:4])))
    with pymupdf.open(stream=data, filetype="pdf") as pdf:
        for number, page in enumerate(pdf):
            words += [(number, word[4].lower(), *word[:4]) for word in page.get_text("words")]
    return words


def look(data, page, box, dots=150):
    """That part of the page as a grey picture. box is in points from the top left."""
    with pymupdf.open(stream=data, filetype="pdf") as pdf:
        sheet = pdf[page]
        seen = sheet.get_pixmap(clip=pymupdf.Rect(*box), dpi=dots, colorspace=pymupdf.csGRAY)
        return np.frombuffer(seen.samples, np.uint8).reshape(seen.height, seen.stride)[:, :seen.width].astype("float32")


def alike(one, two):
    """1 when both show the same shapes, around 0 when they have nothing in common. A plain area has no shapes."""
    if two.shape != one.shape:
        two = cv2.resize(two, one.shape[::-1])
    one, two = one - one.mean(), two - two.mean()
    both = np.sqrt((one ** 2).sum() * (two ** 2).sum())
    return float((one * two).sum() / both) if both > 1 else 0.0


def pictures(data, page):
    """The pictures of a page, each as it is in the file, without anything that was laid over it."""
    with pymupdf.open(stream=data, filetype="pdf") as pdf:
        sheet = pdf[page]
        for item in sheet.get_image_info(xrefs=True):
            if item["xref"]:
                shot = pymupdf.Pixmap(pdf, item["xref"])
                if shot.colorspace is None or shot.width < 200 or shot.height < 100:
                    continue
                shot = pymupdf.Pixmap(pymupdf.csGRAY, shot) if shot.colorspace.n != 1 or shot.alpha else shot
                yield item["bbox"], np.frombuffer(shot.samples, np.uint8).reshape(shot.height, shot.stride)[:, :shot.width].astype("float32")


def seen_places(truth):
    """Page and box of the places that everybody sees."""
    letter = [word[1:] for word in truth["letter words"] if word[0].lower().startswith(WORD)]
    card = [word[1:] for word in truth["card words"] if word[0].lower().startswith(WORD)]
    order = [word[1:] for word in truth["order words"] if word[0].lower().startswith(WORD)]
    split = [word[1:] for word in truth["order words"] if word[0] in (WORD[:5] + "-", WORD[5:])]
    return {"letter-1": (0, [letter[0]]), "letter-2": (0, [letter[1]]), "card": (1, [card[0]]), "hand": (1, [truth["hand"]]), "order": (2, [order[0]]), "split": (2, split), "picture": (2, [truth["picture"]])}


def places(folder, data):
    """For each place of the plan: what is still there, or nothing."""
    truth, before = json.loads((folder / "truth.json").read_text()), (folder / "before.pdf").read_bytes()
    left = {name: [] for name in plan.PLACES}
    bare, bare_before = naked(data), naked(before)
    words = found(bare)
    shapes = dict(seen_places(truth))
    for name, (page, boxes) in shapes.items():
        for box in boxes:
            score = alike(look(bare_before, page, box), look(bare, page, box))
            if score > 0.5:
                left[name].append(f"looks like before ({score:.2f})")
            for (x0, y0, x1, y1), shot in pictures(data, page):
                if x0 <= box[0] and x1 >= box[2] - 1 and y0 <= box[1] and y1 >= box[3] - 1:
                    high, wide = shot.shape
                    part = shot[int((box[1] - y0) / (y1 - y0) * high):int((box[3] - y0) / (y1 - y0) * high), int((box[0] - x0) / (x1 - x0) * wide):int((box[2] - x0) / (x1 - x0) * wide)]
                    score = alike(look(before, page, box), part)
                    if score > 0.5:
                        left[name].append(f"in the picture's own data ({score:.2f})")
    lines = {"order": 486, "behind": 300, "layer": 460, "earlier": 462, "outside": HIGH + 30}
    for page, word, x0, y0, x1, y1 in words:
        if WORD in word:
            if page < 2:
                left["ocr"].append(f"sheet {page + 1}")
            else:
                middle = (y0 + y1) / 2
                place = min(lines, key=lambda key: abs(lines[key] - 4 - middle) + (3 if key == "layer" and x0 < 300 else 0) + (3 if key == "earlier" and x0 > 300 else 0))
                left[place].append("as text")
        elif page == 2 and word in (WORD[:5] + "-", WORD[:5], WORD[:5] + "\u00ad") and y0 > 480:
            left["split"].append("as text")
    with opened(data) as pdf:
        info = {**{str(k): str(v) for k, v in pdf.docinfo.items()}}
        if any(WORD in value.lower() for value in info.values()):
            left["title"].append("properties")
        if "/Metadata" in pdf.Root and has(pdf.Root.Metadata.read_bytes()):
            left["title"].append("XMP")
        with pdf.open_outline() as outline:
            stack = list(outline.root)
            while stack:
                item = stack.pop()
                stack += item.children
                if WORD in item.title.lower():
                    left["bookmark"].append(item.title)
        for number, page in enumerate(pdf.pages):
            for note in page.obj.get("/Annots", []):
                kind = str(note.get("/Subtype"))
                texts = b" ".join(data for _, data in inside(note, "", set()))
                if kind == "/Link" and has(texts):
                    left["link"].append("address")
                elif kind == "/Widget":
                    if has(texts):
                        left["field"].append("field")
                elif has(texts):
                    left["comment"].append(kind)
        for name, file in pdf.attachments.items():
            if has(file.get_file().read_bytes()):
                left["attachment"].append(name)
        for where, text in objects(pdf):
            if "/Alt" in where and has(text):
                left["alt"].append(where)
            elif re.search(r"/(V|DV)$", where) and has(text) and not left["field"]:
                left["field"].append(where)
    # Earlier versions: everything before each end of the file, and every stream that anybody can still cut out of it.
    ends = [hit.end() for hit in re.finditer(rb"%%EOF\s*", data)]
    for end in ends[:-1]:
        try:
            for page, word, *_ in found(naked(data[:end])):
                if WORD in word:
                    left["earlier"].append(f"version that ends at byte {end}: sheet {page + 1}")
        except Exception as error:  # noqa: BLE001  half a file is often no file
            left["earlier"] += [f"a part that can't be read: {error!r:.80}"] if has(data[:end]) else []
    now, loose = set(), []
    with opened(data) as pdf:
        now = {text for where, text in objects(pdf) if where.endswith("stream")}
    for hit in re.finditer(rb"stream\r?\n", data):
        try:
            body = zlib.decompressobj().decompress(data[hit.end():])
        except zlib.error:
            continue
        if has(body) and body not in now:
            loose.append(f"a stream at byte {hit.end()} that the file no longer uses")
    left["earlier"] += loose
    other = [where for where, text in everything(data) if has(text)]
    return left, other


def everything(data):
    with opened(data) as pdf:
        yield from objects(pdf)
    yield "the file itself", data


def rest(folder, data):
    """What should have stayed: how many of the other words, and the other things in the file."""
    before = (folder / "before.pdf").read_bytes()
    def count(file):
        with pymupdf.open(stream=file, filetype="pdf") as pdf:
            kept = []
            for page in pdf:
                kept += [(page.number, word) for line in page.get_text("words") for word in plan.words(line[4]) if WORD not in word and word not in (WORD[:5], WORD[5:])]
        from collections import Counter
        return Counter(kept)
    had, has_now = count(before), count(data)
    with opened(data) as pdf:
        fields = len([f for f in pdf.Root.get("/AcroForm", {}).get("/Fields", [])])
        with pdf.open_outline() as outline:
            marks = len(outline.root)
        links = sum(str(note.get("/Subtype")) == "/Link" for page in pdf.pages for note in page.obj.get("/Annots", []))
        return {"words": [sum((had & has_now).values()), sum(had.values())], "fields": fields, "bookmarks": marks, "links": links, "attachments": len(pdf.attachments), "pages": len(pdf.pages),
                "bytes": len(data), "versions": len(re.findall(rb"%%EOF", data))}


def black(folder, data):
    """How dark each place is when somebody just looks at the page, from 0 for white to 100."""
    truth = json.loads((folder / "truth.json").read_text())
    return {name: [round(100 - look(data, page, box).mean() / 2.55) for box in boxes] for name, (page, boxes) in seen_places(truth).items()}


def turned(data, page, clean):
    """How many degrees the sheet on this page is turned against the clean drawing of it."""
    with pymupdf.open(stream=data, filetype="pdf") as pdf:
        seen = pdf[page].get_pixmap(dpi=110, colorspace=pymupdf.csGRAY)
    now = np.frombuffer(seen.samples, np.uint8).reshape(seen.height, seen.stride)[:, :seen.width]
    want = cv2.cvtColor(cv2.imread(str(clean)), cv2.COLOR_BGR2GRAY)
    want = cv2.resize(want, None, fx=110 / 200, fy=110 / 200, interpolation=cv2.INTER_AREA)
    finder = cv2.SIFT_create(6000)
    (a, one), (b, two) = finder.detectAndCompute(want, None), finder.detectAndCompute(now, None)
    pairs = [m for m, n in cv2.BFMatcher().knnMatch(one, two, k=2) if m.distance < 0.7 * n.distance]
    move, good = cv2.estimateAffinePartial2D(np.float32([a[m.queryIdx].pt for m in pairs]), np.float32([b[m.trainIdx].pt for m in pairs]), ransacReprojThreshold=2)
    return float(np.degrees(np.arctan2(move[1, 0], move[0, 0]))), int(good.sum())


def lost(want, got):
    """The words that can't be found at their place: what is left of want when both lists are laid next to each other as well as they go."""
    best = [[0] * (len(got) + 1) for _ in range(len(want) + 1)]
    for i in range(len(want) - 1, -1, -1):
        for j in range(len(got) - 1, -1, -1):
            best[i][j] = 1 + best[i + 1][j + 1] if want[i] == got[j] else max(best[i + 1][j], best[i][j + 1])
    i = j = 0
    missing = []
    while i < len(want):
        if j < len(got) and want[i] == got[j]:
            i, j = i + 1, j + 1
        elif j < len(got) and best[i][j + 1] >= best[i + 1][j]:
            j += 1
        else:
            missing.append(want[i])
            i += 1
    return missing


def scans(folder, data, pages=(0, 1)):
    want = [plan.words(plan.LETTER), plan.words(" ".join([plan.CARD_LINE, *(f"{a} {b}" for a, b in plan.CARD), *plan.CARD_BELOW]))]
    for page, name, text in zip(pages, ("letter", "card"), want, strict=True):
        angle, points = turned(data, page, folder / f"{name}.png")
        with tempfile.TemporaryDirectory() as there:
            file = pathlib.Path(there, "a.pdf")
            file.write_bytes(data)
            got = plan.words(subprocess.run(["pdftotext", "-f", str(page + 1), "-l", str(page + 1), "-raw", str(file), "-"], capture_output=True, text=True, check=True).stdout)
        missing = lost(text, got)
        print(f"{name}: turned {angle:.2f} degrees ({points} points). {len(text)} words, {len(missing)} not found: {' '.join(missing)}. It read {len(got)}: {' '.join(got)}")


def drawn(data, dots=100):
    """Each sheet as somebody sees it, as grey pictures."""
    with tempfile.TemporaryDirectory() as there:
        file = pathlib.Path(there, "a.pdf")
        file.write_bytes(data)
        subprocess.run(["pdftoppm", "-cropbox", "-gray", "-r", str(dots), str(file), str(file.with_suffix(""))], check=True, capture_output=True)
        return [cv2.imread(str(sheet), cv2.IMREAD_GRAYSCALE) for sheet in sorted(pathlib.Path(there).glob("a-*.pgm"))]


def looks(folder, data, dots=100):
    """For each sheet, of 100 points on it, how many are still about as dark as before. The seven places don't count, and a little around them."""
    before = (folder / "before.pdf").read_bytes()
    places_of = list(seen_places(json.loads((folder / "truth.json").read_text())).values())
    result = []
    for number, (one, two) in enumerate(zip(drawn(before, dots), drawn(data, dots), strict=True)):
        two = two if two.shape == one.shape else cv2.resize(two, one.shape[::-1])
        count = np.ones(one.shape, bool)
        for page, boxes in places_of:
            for x0, y0, x1, y1 in boxes if page == number else []:
                count[int((y0 - 9) * dots / 72):int((y1 + 9) * dots / 72), int((x0 - 9) * dots / 72):int((x1 + 9) * dots / 72)] = False
        apart = np.abs(cv2.GaussianBlur(one, (0, 0), 1).astype("float32") - cv2.GaussianBlur(two, (0, 0), 1))
        result.append(round(100 * float((apart[count] < 12).mean()), 1))
    return result


def changed(old, new):
    """Which words went and which came, sheet by sheet."""
    with pymupdf.open(stream=old, filetype="pdf") as one, pymupdf.open(stream=new, filetype="pdf") as two:
        for number, (a, b) in enumerate(zip(one, two, strict=True), 1):
            a, b = a.get_text().split(), b.get_text().split()
            print(f"sheet {number}: {len(a)} words. Gone: {' '.join(lost(a, b)) or 'nothing'}. New: {' '.join(lost(b, a)) or 'nothing'}")


def form(data):
    with pymupdf.open(stream=data, filetype="pdf") as pdf:
        for page in pdf:
            for field in page.widgets():
                print(f"sheet {page.number + 1}: {field.field_name} = {field.field_value!r}")


def poppler(program, data, *more):
    with tempfile.TemporaryDirectory() as there:
        file = pathlib.Path(there, "a.pdf")
        file.write_bytes(data)
        got = subprocess.run([program, *more, str(file)], capture_output=True, text=True)
        return got.stdout + got.stderr


def signed(data):
    """As it is, and with one letter of a filled-in field changed: Robot 12 becomes Robot 13."""
    print(poppler("pdfsig", data))
    spot = data.rfind(b"(Robot 12)")
    if spot < 0:
        sys.exit("The name in the form can't be found as plain text, so nothing was changed.")
    print("And now Robot 13 in the form:")
    print(poppler("pdfsig", data[:spot] + b"(Robot 13)" + data[spot + 10:]))


def main():
    if len(sys.argv) != 4:
        sys.exit(__doc__)
    what, folder, file = sys.argv[1], pathlib.Path(sys.argv[2]), pathlib.Path(sys.argv[3])
    data = file.read_bytes()
    if what == "places":
        left, other = places(folder, data)
        for name, proof in left.items():
            print(f"{'STILL THERE' if proof else 'gone':12} {name:11} {'; '.join(dict.fromkeys(proof))}")
        print(f"{sum(map(bool, left.values()))} of {len(left)} are left. Somewhere else: {', '.join(other) or 'nowhere'}")
        print("darkness", black(folder, data))
        print("kept", rest(folder, data))
        print("looks as before, of 100:", looks(folder, data))
    elif what == "scans":
        scans(folder, data)
    elif what == "looks":
        print("looks as before, of 100:", looks(folder, data))
    elif what == "words":
        changed(folder.read_bytes(), data)
    elif what == "form":
        form(data)
    elif what == "signed":
        signed(data)
    elif what == "locked":
        print("without:", poppler("pdfinfo", data).strip())
        print("with:", poppler("pdfinfo", data, "-upw", sys.argv[2]).strip())
    else:
        sys.exit(__doc__)


if __name__ == "__main__":
    main()
