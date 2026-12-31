"""Makes the sounds of the game out of nothing but arithmetic, so they are our own: sounds.py FOLDER"""

import pathlib
import struct
import sys

import numpy

RATE = 44100
dice = numpy.random.default_rng(4)


def time(seconds):
    return numpy.arange(int(seconds * RATE)) / RATE


def bell(pitch, seconds, fade, tones=((1, 1), (2.76, 0.4), (5.4, 0.2), (8.9, 0.08))):
    """Something of metal that was hit: a few tones that don't fit together, and the high ones fade first."""
    t = time(seconds)
    return sum(loud * numpy.sin(2 * numpy.pi * pitch * one * t) * numpy.exp(-t * fade * one ** 0.7) for one, loud in tones)


def noise(seconds, low, high):
    """Only the part of a noise that lies between two pitches. It joins its own beginning."""
    many = int(seconds * RATE)
    parts = numpy.fft.rfft(dice.standard_normal(many))
    pitch = numpy.fft.rfftfreq(many, 1 / RATE)
    out = numpy.fft.irfft(parts * numpy.exp(-(numpy.log2(numpy.maximum(pitch, 1) / numpy.sqrt(low * high)) / numpy.log2(high / low) * 2) ** 2), many)
    return out / abs(out).max()


def put(into, at, what, loud=1.0):
    """Add a sound at a time. What runs over the end goes on at the beginning, because all long sounds repeat."""
    where = (int(at * RATE) + numpy.arange(len(what))) % len(into)
    numpy.add.at(into, where, what * loud)


def save(name, sound, loud, repeats=False):
    sound = numpy.asarray(sound) / abs(sound).max() * loud
    if not repeats:
        sound[-400:] *= numpy.linspace(1, 0, 400)
    data = (sound * 32767).astype("<i2").tobytes()
    parts = b"fmt " + struct.pack("<IHHIIHH", 16, 1, 1, RATE, RATE * 2, 2, 16)
    if repeats:  # the file itself says that it repeats, from the first point to the last
        parts += b"smpl" + struct.pack("<IIIIIIIIIIIIIIII", 60, 0, 0, 10 ** 9 // RATE, 60, 0, 0, 0, 1, 0, 0, 0, 0, len(sound) - 1, 0, 0)
    parts += b"data" + struct.pack("<I", len(data)) + data
    (pathlib.Path(sys.argv[1]) / f"{name}.wav").write_bytes(b"RIFF" + struct.pack("<I", 4 + len(parts)) + b"WAVE" + parts)


def step():
    t = time(0.22)
    return bell(310, 0.22, 26) + 0.7 * bell(97, 0.22, 30) + 0.35 * noise(0.22, 900, 4000) * numpy.exp(-t * 70)


def cog():
    out = numpy.zeros(int(1.3 * RATE))
    for number, pitch in enumerate((784, 988, 1175, 1568)):
        put(out[:], 0.07 * number, bell(pitch, 1.0, 5, ((1, 1), (2, 0.35), (3.01, 0.2), (6.2, 0.05))))
    return out


def door():
    t = time(2.4)
    out = noise(2.4, 60, 420) * (0.35 + 0.3 * numpy.sin(2 * numpy.pi * 11 * t) ** 8) * numpy.minimum(1, 6 * t) * (t < 2)
    put(out, 2.0, bell(74, 0.4, 14), 1.1)
    return out


def caught():
    t = time(0.9)
    return numpy.sign(numpy.sin(2 * numpy.pi * numpy.cumsum(240 * 2 ** (-t * 2)) / RATE)) * numpy.exp(-t * 3) * 0.4 + bell(130, 0.9, 6)


def fire():
    out = 0.12 * noise(6, 90, 700)
    for _ in range(90):
        put(out, dice.uniform(0, 6), noise(0.012, 1500, 7000) * numpy.exp(-time(0.012) * 400), dice.uniform(0.1, 0.8) ** 2)
    return out


def rain():
    out = 0.5 * noise(6, 1800, 9000)
    for _ in range(500):
        put(out, dice.uniform(0, 6), bell(dice.uniform(1500, 5000), 0.03, 200, ((1, 1),)), dice.uniform(0, 0.25))
    return out


def song(notes, bars, beat):
    """A music box: which note of the scale, on which beat. Three beats make a bar."""
    scale = [0, 2, 3, 5, 7, 8, 10]  # minor
    out = numpy.zeros(int(bars * 3 * beat * RATE))
    for at, note, loud in notes:
        pitch = 440 * 2 ** ((scale[note % 7] + 12 * (note // 7)) / 12)
        put(out, at * beat, bell(pitch, 2.2, 3.2, ((1, 1), (3, 0.22), (5.02, 0.1), (9.1, 0.03))), loud)
    return out


def music():
    tune = [[7, 9, 11], [10, None, 9], [8, 10, 12], [11, None, None], [9, 11, 13], [12, None, 11], [10, 9, 8], [7, None, None],
            [14, 13, 11], [12, None, 9], [11, 10, 8], [9, None, None], [8, 9, 10], [11, None, 13], [10, 8, 6], [7, None, None]]
    under = [0, 3, 1, 4, 2, 5, 4, 0, 0, 5, 1, 2, 3, 2, 4, 0]
    notes = [(3 * bar + beat, note, 0.8) for bar, row in enumerate(tune) for beat, note in enumerate(row) if note is not None]
    notes += [(3 * bar + beat, low - 7 + more, 0.45 if beat else 0.7) for bar, low in enumerate(under) for beat, more in ((0, 0), (1, 4), (2, 9))]
    return song(notes, len(tune), 0.42)


def won():
    out = song([(at, note, 1) for at, note in ((0, 7), (0.5, 9), (1, 11), (1.5, 14), (2.5, 13), (3, 14), (3, 9), (3, 11))], 3, 0.36)
    return out


if __name__ == "__main__":
    for name, loud, repeats in (("step", 0.35, False), ("cog", 0.6, False), ("door", 0.7, False), ("caught", 0.6, False), ("won", 0.7, False),
                                ("fire", 0.5, True), ("rain", 0.3, True), ("music", 0.5, True)):
        save(name, globals()[name](), loud, repeats)
