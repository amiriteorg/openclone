"""Speak the text with Piper, plant the slips, and add hum and hiss. It also writes down when each word is said, from Piper's own timing.

    python3 voice.py model.onnx folder-for-the-editor folder-for-check.py"""

import json
import pathlib
import sys
import wave

import numpy as np
import onnxruntime
from piper_tts import PiperVoice

import plan

GAP = 0.8  # seconds between two sentences
LOUD = -20.0  # dB, while somebody speaks


def level(sound):
    return 20 * np.log10(np.sqrt(np.mean(np.square(sound))) + 1e-12)


def spoken(voice, text):
    """The sound of one sentence, and where each of its words begins and ends, in samples."""
    sound, spans, words = [], [], text.split()
    for chunk in voice.synthesize(text, include_alignments=True):
        at, begun, sounds = sum(map(len, sound)), None, chunk.phoneme_alignments
        for number, item in enumerate(sounds):
            if begun is not None and "".join(i.phoneme for i in sounds[number - 1:number + 3]) in ("mðə ", "əðə "):  # "from the", in one breath
                spans.append([begun, at])
                begun = at
            if item.phoneme in ("^", "$", "_", " ") or not item.phoneme.isalpha() and item.phoneme not in "ˈˌː":
                if begun is not None and item.phoneme != "_":
                    spans.append([begun, at])
                    begun = None
            elif begun is None:
                begun = at
            at += item.num_samples
        if begun is not None:
            spans.append([begun, at])
        sound.append(chunk.audio_float_array)
    if len(spans) != len(words):
        raise SystemExit(f"{len(words)} words and {len(spans)} spans: {text} " + "".join(i.phoneme for i in sounds))
    return np.concatenate(sound), spans, words


def main(model, editor, truth):
    onnxruntime.set_seed(24)  # the voice is a little different each time otherwise, and the steps wouldn't fit any more
    voice = PiperVoice.load(model, include_alignments=True)
    rate = voice.config.sample_rate
    parts, said, at = [np.zeros(rate)], [], rate
    for number, line in enumerate(plan.SAID):
        for text, slip in ((line.get("slip"), True), (line["text"], False)):
            if not text:
                continue
            sound, spans, words = spoken(voice, text)
            for word, (begin, end) in zip(words, spans):
                said.append({"word": word, "from": (at + begin) / rate, "to": (at + end) / rate, "sentence": number, "slip": slip})
            quiet = np.zeros(int(rate * (0.6 if slip else line.get("pause", GAP))))
            parts += [sound, quiet]
            at += len(sound) + len(quiet)
    clean = np.concatenate(parts)
    speech = np.concatenate([clean[int(w["from"] * rate):int(w["to"] * rate)] for w in said])
    clean *= 10 ** ((LOUD - level(speech)) / 20)
    time, chance = np.arange(len(clean)) / rate, np.random.default_rng(24)
    hum = sum(share * np.sin(2 * np.pi * pitch * time) for pitch, share in ((50, 1), (100, 0.5), (150, 0.25)))
    hiss = chance.standard_normal(len(clean))
    noise = hum * 10 ** ((plan.HUM - level(hum)) / 20) + hiss * 10 ** ((plan.HISS - level(hiss)) / 20)
    for folder, name, sound in ((editor, "voice.wav", clean + noise), (truth, "voice.wav", clean)):
        with wave.open(str(pathlib.Path(folder, name)), "wb") as file:
            file.setparams((1, 2, rate, 0, "NONE", ""))
            file.writeframes((np.clip(sound, -1, 1) * 32767).astype("<i2").tobytes())
    pathlib.Path(truth, "words.json").write_text(json.dumps(said, indent=1))
    print(f"{len(clean) / rate:.2f} seconds, {len(said)} words, {sum(w['slip'] for w in said)} of them slips")


if __name__ == "__main__":
    main(*sys.argv[1:])
