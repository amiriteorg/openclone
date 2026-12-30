"""Measure the film against the plan. It needs numpy and ffmpeg, and works at the desk and anywhere else.

    python3 check.py clips truth out > measured.json

"clips" and "truth" are what prepare.sh made, "out" is what the editors saved. A step whose files are missing is left out."""

import json
import pathlib
import re
import subprocess
import sys
import xml.etree.ElementTree as ET

import numpy as np

sys.path.insert(0, str(pathlib.Path(__file__).resolve().parent))
import plan  # noqa: E402

SOUND = 48000
WORDS = [word for line in plan.SAID for word in line["text"].split()]


# Reading

def ran(*words):
    return subprocess.run(list(map(str, words)), check=True, capture_output=True)


def pictures(file, first, count=1, wide=1920, high=1080, deep=8):
    """Pictures as numbers from 0 to 1, in red, green and blue. "first" counts from 0."""
    kind, form = (np.uint16, "gbrp16le") if deep > 8 else (np.uint8, "gbrp")
    data = ran("ffmpeg", "-v", "error", "-i", file, "-an", "-vf", f"select=between(n\\,{first}\\,{first + count - 1}),"
               f"scale={wide}:{high}:flags=bicubic:in_color_matrix=bt709:in_range=tv,format={form}", "-fps_mode", "passthrough", "-frames:v", count,
               "-f", "rawvideo", "-").stdout
    green, blue, red = np.moveaxis(np.frombuffer(data, kind).reshape(-1, 3, high, wide), 1, 0)
    return np.stack([red, green, blue], -1) / np.iinfo(kind).max


def sound(file, channels=1):
    data = ran("ffmpeg", "-v", "error", "-i", file, "-vn", "-ac", channels, "-ar", SOUND, "-f", "f32le", "-").stdout
    return np.frombuffer(data, "<f4").reshape(-1, channels).T.squeeze()


def about(file):
    return json.loads(ran("ffprobe", "-v", "error", "-count_packets", "-show_streams", "-show_format", "-of", "json", file).stdout)


# Comparing

def db(power):
    return float(10 * np.log10(max(power, 1e-14)))


def psnr(one, other):
    return db(1 / max(float(np.mean((one - other) ** 2)), 1e-14))


def shift(long, short):
    """Where "short" begins in "long", in samples."""
    size = 1 << int(np.ceil(np.log2(len(long) + len(short))))
    return int(np.argmax(np.fft.irfft(np.fft.rfft(long, size) * np.conj(np.fft.rfft(short, size)), size)[:len(long)]))


def wrong_words(wanted, heard):
    """How many words are changed, missing or too many, and which."""
    def plain(words):
        return [re.sub(r"[^a-z0-9]", "", word.lower().replace("'", "")) for word in words]
    a, b = plain(wanted), [word for word in plain(heard) if word]
    cost = np.zeros((len(a) + 1, len(b) + 1), int)
    cost[:, 0], cost[0] = np.arange(len(a) + 1), np.arange(len(b) + 1)
    for i, one in enumerate(a, 1):
        for j, other in enumerate(b, 1):
            cost[i, j] = min(cost[i - 1, j] + 1, cost[i, j - 1] + 1, cost[i - 1, j - 1] + (one != other))
    i, j, which, pairs = len(a), len(b), [], {}
    while i or j:
        if i and j and cost[i, j] == cost[i - 1, j - 1] + (a[i - 1] != b[j - 1]):
            i, j = i - 1, j - 1
            pairs[i] = j
            if a[i] != b[j]:
                which.append(f"{a[i]} > {b[j]}")
        elif i and cost[i, j] == cost[i - 1, j] + 1:
            i -= 1
            which.append(f"{a[i]} is missing")
        else:
            j -= 1
            which.append(f"{b[j]} is too much")
    return int(cost[-1, -1]), which[::-1], pairs


# The steps

def cut_starts():
    starts = [0]
    for cut in plan.CUTS:
        starts.append(starts[-1] + cut["pictures"])
    return starts


def cuts_in_film(film, clips, truth):
    """Which picture of which clip is shown a second before and after each cut, whatever the project file says."""
    wide, high, off = 480, 270, {}
    for cut, start in zip(plan.CUTS, cut_starts()):
        source = pathlib.Path(clips, cut["clip"] + ".mp4")
        found = []
        for at in (18, cut["pictures"] // 2, cut["pictures"] - 19):
            shown = pictures(film, start + at, 1, wide, high)[0][:220]  # captions are at the bottom
            first = max(0, cut["from"] + at - 6)
            near = pictures(source, first, 13, wide, high)[:, :220]

            def alike(picture):
                a, b = picture.mean(-1) - picture.mean(), shown.mean(-1) - shown.mean()
                return float((a * b).sum() / np.sqrt((a * a).sum() * (b * b).sum() + 1e-12))
            scores = [alike(picture) for picture in near]
            wanted = cut["from"] + at - first  # each photo of the storm is there twice, and then the planned one counts
            best = wanted if max(scores) - scores[wanted] < 0.0005 else int(np.argmax(scores))
            found.append(best - wanted)
        off[cut["clip"]] = found
    return off


def project_cuts(file):
    """The cuts as the project file has them: where a clip begins in the film, and which picture of the source that is."""
    root = ET.parse(file).getroot()
    chains = {node.get("id"): node for node in root if node.tag in ("chain", "producer")}

    def value(node, name):
        return next((item.text for item in node.findall("property") if item.get("name") == name), "") or ""

    def frames(text):
        if ":" in text:
            hours, minutes, seconds = text.split(":")
            return round((int(hours) * 3600 + int(minutes) * 60 + float(seconds)) * plan.RATE)
        return int(text)

    rows = []
    for playlist in root.findall("playlist"):
        if playlist.get("id") == "main_bin":
            continue  # the list of clips, not the film
        at = 0
        for item in playlist:
            if item.tag == "blank":
                at += frames(item.get("length"))
            elif item.tag == "entry":
                first, last = frames(item.get("in")), frames(item.get("out"))
                source = chains.get(item.get("producer"))
                original = value(source, "kdenlive:originalurl") or value(source, "resource") if source is not None else ""  # not the light copy
                name = pathlib.PurePath(original).name
                rows.append({"playlist": playlist.get("id"), "file": name, "at": at, "from": first, "pictures": last - first + 1})
                at += last - first + 1
    mixes = [{"from": frames(item.get("in")), "to": frames(item.get("out")) + 1} for item in root.iter("transition")
             if value(item, "kdenlive:mixcut")]
    return rows, mixes


def spoken(rows, said):
    """The words that the cuts of the voice let through: when each is said in the film, and how much of it is cut off."""
    out = []
    for row in sorted((row for row in rows if row["file"].startswith("voice")), key=lambda row: row["at"]):
        begin, end = row["from"] / plan.RATE, (row["from"] + row["pictures"]) / plan.RATE
        for word in said:
            left = min(end, word["to"]) - max(begin, word["from"])
            if left > min(0.05, (word["to"] - word["from"]) / 2):
                out.append({**word, "at": row["at"] / plan.RATE + word["from"] - begin, "until": row["at"] / plan.RATE + word["to"] - begin,
                            "cut_off": round(word["to"] - word["from"] - left, 2)})
    return out


def words_left(heard):
    number, which, _ = wrong_words(WORDS, [word["word"] for word in heard if not word["slip"]])
    return {"words": len(heard), "wrong": number, "which": which, "left_of_the_slips": [word["word"] for word in heard if word["slip"]],
            "cut_off_seconds": {word["word"]: word["cut_off"] for word in heard if word["cut_off"] > 0.05}}


def voice(clean, noisy, cleaned, words):
    """Noise before and after, and what the cleaning did to the voice. Every file is moved and made louder or quieter to fit the clean one."""
    true = sound(clean)
    speaks = np.zeros(len(true), bool)
    for word in words:
        speaks[int(word["from"] * SOUND):int(word["to"] * SOUND)] = True
    near = np.convolve(true ** 2, np.ones(SOUND // 20) / (SOUND // 20), "same") > 1e-8  # a pause is where the clean recording is silent
    near = np.convolve(near, np.ones(SOUND // 10), "same") > 0.5
    out = {}
    for name, file in (("before", noisy), ("after", cleaned)):
        other = sound(file)
        lead = np.concatenate([np.zeros(SOUND, "f4"), other])
        at = shift(lead, true) - SOUND
        other = np.roll(np.pad(other, (0, max(0, len(true) - len(other) + abs(at)))), -at)[:len(true)]
        gain = float(other[speaks] @ true[speaks] / (true[speaks] @ true[speaks]))
        rest = other / gain - true
        loud = float(np.mean(true[speaks] ** 2))
        out[name] = {"moved_samples": at, "gain_db": round(db(gain ** 2), 1),
                     "noise_in_pauses_below_voice_db": round(db(loud) - db(float(np.mean(rest[~near] ** 2))), 1),
                     "difference_while_speaking_below_voice_db": round(db(loud) - db(float(np.mean(rest[speaks] ** 2))), 1)}
    out["noise_quieter_db"] = round(out["after"]["noise_in_pauses_below_voice_db"] - out["before"]["noise_in_pauses_below_voice_db"], 1)
    return out


def music_level(film, music, step=0.1):
    """How loud the music is in the film, ten times a second. The voice is the same left and right, so left minus right is music alone."""
    film, music = sound(film, 2), sound(music, 2)
    side, other = film[0] - film[1], music[0] - music[1]
    at = shift(side, other[:len(side)])
    other = np.concatenate([np.zeros(at, "f4"), other])[:len(side)]
    size, wide = int(step * SOUND), int(0.4 * SOUND)
    out = []
    for middle in range(0, len(side), size):
        a, b = side[max(0, middle - wide // 2):middle + wide // 2], other[max(0, middle - wide // 2):middle + wide // 2]
        out.append(db(float((a @ b) / max(b @ b, 1e-9)) ** 2) if b @ b > 1e-7 else None)
    return at / SOUND, out


def loudness(file):
    said = ran("ffmpeg", "-hide_banner", "-nostats", "-i", file, "-vn", "-af", "ebur128=peak=true", "-f", "null", "-").stderr.decode()
    said = said[said.rindex("Summary"):]
    return {"lufs": float(re.search(r"I:\s+(-?[\d.]+)", said)[1]), "peak_db": float(re.search(r"Peak:\s+(-?[\d.]+)", said)[1])}


def captions(file):
    """The captions of an .srt or .vtt file: from, to, and the words."""
    def seconds(text):
        return sum(float(part) * 60 ** power for power, part in enumerate(reversed(text.replace(",", ".").split(":"))))
    found = re.findall(r"([\d:.,]+) --> ([\d:.,]+)[^\n]*\n(.+?)(?:\n\n|\Z)", pathlib.Path(file).read_text().replace("\r", ""), re.S)
    return [(seconds(a), seconds(b), re.sub(r"<[^>]+>", "", text).split()) for a, b, text in found]


ALSO_RIGHT = {"400": ["four", "hundred"], "90": ["ninety"], "16": ["sixteen"], "kilometers": ["kilometres"]}


def captions_against(file, heard):
    """The words of the captions against the text, and when each caption begins against its first word. "wrong" counts every difference,
    "wrong_when_heard" takes a number in digits and the American spelling for right: both sound the same."""
    rows = captions(file)
    words = [word for _, _, words in rows for word in words]
    number, which, pairs = wrong_words(WORDS, words)
    same = [right for word in words for right in ALSO_RIGHT.get(word.strip(".,:"), [word])]
    right, times, first = [word for word in heard if not word["slip"]], [], 0
    for begin, _, words in rows:  # the wanted word that this caption's first word stands for, and when it is said in the film
        word = next((w for w, h in pairs.items() if h == first), None)
        first += len([w for w in words if re.search(r"\w", w)])
        if word is not None:
            times.append(round(begin - right[word]["at"], 2))
    return {"captions": len(rows), "words": first, "wrong": number, "wrong_when_heard": wrong_words(WORDS, same)[0], "which": which,
            "seconds_off": times, "most_seconds_off": max(map(abs, times), default=None)}


def steps_left(file, picture=24):
    """How many of the ramp's greys still differ from the grey next to them, on a line through the middle. Saving a film
    moves a grey a little, so a difference counts when it is more than half of what an even ramp would have."""
    stream = next(item for item in about(file)["streams"] if item["codec_type"] == "video")
    deep = "10" in stream["pix_fmt"] or "12" in stream["pix_fmt"]
    data = ran("ffmpeg", "-v", "error", "-i", file, "-vf", f"select=eq(n\\,{picture}),extractplanes=y", "-frames:v", 1, "-f", "rawvideo",
               "-pix_fmt", "gray16le" if deep else "gray", "-").stdout
    lines = np.frombuffer(data, np.uint16 if deep else np.uint8).reshape(1080, 1920).astype(float)
    greys = np.median(lines[440:640].reshape(200, plan.RAMP[1] - plan.RAMP[0], -1), axis=(0, 2))
    even = (greys[-1] - greys[0]) / (len(greys) - 1)
    return {"format": stream["pix_fmt"], "codec": stream["codec_name"], "steps": 1 + int(np.sum(np.diff(greys) > even / 2)),
            "contrast": round(float(even) / (65535 / 1023 if deep else 255 / 1023), 2)}  # 1 as it was, 3 after the correction


def mistake_left(film, clips, truth):
    """How much of the planted colour mistake is left in the clip over Spain, and its mean red, green and blue."""
    at, wrong = cut_starts()[1] + 100, plan.CUTS[1]["from"] + 100
    shown, true, bad = (pictures(file, number, 1, 960, 540)[0][:440] for file, number in
                        ((film, at), (truth / "spain.mp4", wrong), (clips / "spain.mp4", wrong)))
    return {"left_of_the_mistake": round(float(np.sqrt(np.mean((shown - true) ** 2) / np.mean((bad - true) ** 2))), 3),
            **{name: [round(float(x), 4) for x in image.mean((0, 1))] for name, image in
               (("mean_rgb_true", true), ("mean_rgb_wrong", bad), ("mean_rgb_corrected", shown))}}


def main(clips, truth, out):
    clips, truth, out = map(pathlib.Path, (clips, truth, out))
    film, done, starts = out / "film.mp4", {}, cut_starts()
    said = json.loads((truth / "words.json").read_text())
    rows, mixes = project_cuts(out / "film.kdenlive")
    heard = spoken(rows, said)

    if film.exists():
        streams = {item["codec_type"]: item for item in about(film)["streams"]}
        picture, tone = streams["video"], streams.get("audio", {})
        done["title"] = {"seconds": round(float(about(film)["format"]["duration"]), 3), "pictures": int(picture["nb_read_packets"]),
                         "size": [picture["width"], picture["height"]], "rate": picture["r_frame_rate"], "codecs": [picture["codec_name"], tone.get("codec_name")],
                         "megabytes": round(film.stat().st_size / 1e6, 1), **loudness(film)}
        done["cut"] = {"pictures_off_at_start_middle_end": cuts_in_film(film, clips, truth)}
        done["colour"] = mistake_left(film, clips, truth)
        if (out / "film-ten-bit.mp4").exists():  # the same project, saved with a 10-bit preset
            done["ten-bit-film"] = {name: [round(float(pictures(file, number, 1, 960, 540)[0].mean()), 4) for number in (starts[1] + 100, starts[2] + 40)]
                                    for name, file in (("grey_8_bit", film), ("grey_10_bit", out / "film-ten-bit.mp4"))}  # the corrected clip, and the next
        light = next(iter(sorted(out.glob("light-day.*"))), None)
        if light:
            at, number = starts[-2] + 72, plan.CUTS[-1]["from"] + 72
            shown, true, small = pictures(film, at)[0], pictures(clips / "day.mp4", number)[0], pictures(light, number)[0]
            size = next(item for item in about(light)["streams"] if item["codec_type"] == "video")
            done["light"] = {"light_copy": [size["width"], size["height"], size["codec_name"]], "light_copy_megabytes": round(light.stat().st_size / 1e6, 1),
                             "original_megabytes": round((clips / "day.mp4").stat().st_size / 1e6, 1),
                             "film_to_original_db": round(psnr(shown[:880], true[:880]), 1), "light_to_original_db": round(psnr(small[:880], true[:880]), 1)}
        at, levels = music_level(film, clips / "music.mp3")
        speech = [(min(times)[0], max(times)[1]) for times in
                  ([(word["at"], word["until"]) for word in heard if word["sentence"] == n] for n in range(len(plan.SAID))) if times]
        under = [x for n, x in enumerate(levels) if x is not None and any(a + 1.5 < n / 10 < b for a, b in speech)]
        alone = [x for n, x in enumerate(levels) if x is not None and 2 < n / 10 < speech[0][0] - 0.3]
        done["lower"] = {"music_alone_db": round(float(np.median(alone)), 1), "music_under_voice_db": round(float(np.median(under)), 1),
                         "after_last_word_db": {str(s): levels[round((speech[-1][1] + s) * 10)] and round(levels[round((speech[-1][1] + s) * 10)], 1)
                                                for s in (0.5, 1, 1.5, 2, 2.5) if (speech[-1][1] + s) * 10 < len(levels)},
                         "ten_a_second_db": [x if x is None else round(x, 1) for x in levels]}
    done.setdefault("cut", {}).update({"project": [row for row in rows if row["file"].endswith(".mp4")], "soft": mixes})
    done["words"] = {**words_left(heard), "project": [row for row in rows if row["file"].endswith(".wav")]}
    if (out / "first-words.kdenlive").exists():  # as the text cut them, before anybody mended the ends
        done["words"]["before_mending"] = words_left(spoken(project_cuts(out / "first-words.kdenlive")[0], said))
    if (out / "voice-clean.wav").exists():
        done["clean"] = voice(truth / "voice.wav", clips / "voice.wav", out / "voice-clean.wav", said)
    done["captions"] = {file.stem: captions_against(file, heard) for file in sorted(out.glob("captions*.srt"))}
    done["ten-bit"] = {file.stem: steps_left(file) for file in sorted(out.glob("ramp*"))}
    other = out / "film-shotcut.mp4"
    if other.exists():
        picture = next(item for item in about(other)["streams"] if item["codec_type"] == "video")
        done["shotcut"] = {"pictures": int(picture["nb_read_packets"]), "codec": picture["codec_name"], "format": picture["pix_fmt"],
                           "pictures_off_at_start_middle_end": cuts_in_film(other, clips, truth), **mistake_left(other, clips, truth)}
    print(json.dumps(done, indent=1))


if __name__ == "__main__":
    main(*sys.argv[1:])
