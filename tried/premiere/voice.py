"""Speak the text with Kokoro, plant the slips, and add hum and hiss. It also writes down when each word is said, from Kokoro's own timing.

    python3 voice.py folder-with-the-model folder-for-the-editor folder-for-check.py"""

import json
import pathlib
import sys
import wave

import numpy as np
import onnxruntime

import plan

RATE = 24000
STEP = 600    # samples for each step of the timing
GAP = 0.8     # seconds between two sentences
LOUD = -20.0  # dB, while somebody speaks


def level(sound):
    return 20 * np.log10(np.sqrt(np.mean(np.square(sound))) + 1e-12)


def spans(sounds, steps, loud):
    """Where each word of one sentence begins and ends, in samples. Its only full stop is at the end. "steps" is how long each sound takes, with one more before the first and after the last.
    "loud" says of each step whether it can be heard: the last sound of a sentence often goes on in the time of the full stop."""
    if len(steps) != len(sounds) + 2:
        raise SystemExit(f"{len(sounds)} sounds and {len(steps)} lengths: {sounds}")
    found, at, begun, ended = [], int(steps[0]), None, None
    for sound, step in zip(sounds + " ", [*map(int, steps[1:-1]), 0]):
        if sound == " ":
            found.append([begun * STEP, ended * STEP])
            begun = None
        elif sound in ".,:":
            till = len(loud) if sound == "." else at + step
            ended = max([ended, *(number + 1 for number in range(at, till) if loud[number])])
        else:
            begun = at if begun is None else begun
            ended = at + step
        at += step
    return found


def main(models, editor, truth):
    models, parts, said, at = pathlib.Path(models), [np.zeros(RATE)], [], RATE
    letters = json.loads((models / "kokoro-config.json").read_text(encoding="utf-8"))["vocab"]
    speaker = onnxruntime.InferenceSession(str(models / "kokoro.onnx"))
    style = sum(share * np.fromfile(models / f"kokoro-{name}.bin", "<f4") for name, share in plan.VOICE.items()).reshape(-1, 1, 256)
    for number, line in enumerate(plan.SAID):
        for text, sounds, slip in ((line.get("slip"), line.get("slip_sounds"), True), (line["text"], line["sounds"], False)):
            if not text:
                continue
            sound, steps = speaker.run(None, {"input_ids": np.array([[0, *(letters[letter] for letter in sounds), 0]]),
                                              "style": style[len(sounds)].astype("f4"), "speed": np.array([plan.SPEED], "f4")})
            sound = sound.ravel()
            loud = [level(sound[first:first + STEP]) > level(sound) - 20 for first in range(0, len(sound), STEP)]
            for word, (begin, end) in zip(text.split(), spans(sounds, steps.ravel(), loud), strict=True):
                said.append({"word": word, "from": (at + begin) / RATE, "to": (at + end) / RATE, "sentence": number, "slip": slip})
            quiet = np.zeros(int(RATE * (0.6 if slip else line.get("pause", GAP))))
            parts += [sound, quiet]
            at += len(sound) + len(quiet)
    clean = np.concatenate(parts)
    speech = np.concatenate([clean[int(w["from"] * RATE):int(w["to"] * RATE)] for w in said])
    clean *= 10 ** ((LOUD - level(speech)) / 20)
    time, chance = np.arange(len(clean)) / RATE, np.random.default_rng(24)
    hum = sum(share * np.sin(2 * np.pi * pitch * time) for pitch, share in ((50, 1), (100, 0.5), (150, 0.25)))
    hiss = chance.standard_normal(len(clean))
    noise = hum * 10 ** ((plan.HUM - level(hum)) / 20) + hiss * 10 ** ((plan.HISS - level(hiss)) / 20)
    for folder, name, sound in ((editor, "voice.wav", clean + noise), (truth, "voice.wav", clean)):
        with wave.open(str(pathlib.Path(folder, name)), "wb") as file:
            file.setparams((1, 2, RATE, 0, "NONE", ""))
            file.writeframes((np.clip(sound, -1, 1) * 32767).astype("<i2").tobytes())
    pathlib.Path(truth, "words.json").write_text(json.dumps(said, indent=1))
    print(f"{len(clean) / RATE:.2f} seconds, {len(said)} words, {sum(w['slip'] for w in said)} of them slips")


if __name__ == "__main__":
    main(*sys.argv[1:])
