"""Makes the sound of the commercial out of nothing but arithmetic, so it is our own: sounds.py FILE.wav

It needs numpy, which Blender has: Blender --background --python-exit-code 1 --python sounds.py -- FILE.wav"""

import pathlib
import sys
import wave

import numpy

sys.path.insert(0, str(pathlib.Path(__file__).resolve().parent))
import plan  # noqa: E402

RATE = 48000
dice = numpy.random.default_rng(3)
MUSIC_BOX = ((1, 1), (3, 0.22), (5.02, 0.10), (9.1, 0.03))
TIN = ((1, 1), (2.76, 0.5), (5.4, 0.28), (8.9, 0.12))


def time(seconds):
    return numpy.arange(int(seconds * RATE)) / RATE


def bell(pitch, seconds, fade, tones=TIN):
    """Something of metal that was hit: a few tones that don't fit together, and the high ones fade first."""
    t = time(seconds)
    return sum(loud * numpy.sin(2 * numpy.pi * pitch * one * t) * numpy.exp(-t * fade * one ** 0.7) for one, loud in tones)


def noise(seconds, low, high):
    """Only the part of a noise that lies between two pitches."""
    many = int(seconds * RATE)
    parts = numpy.fft.rfft(dice.standard_normal(many))
    pitch = numpy.fft.rfftfreq(many, 1 / RATE)
    out = numpy.fft.irfft(parts * numpy.exp(-(numpy.log2(numpy.maximum(pitch, 1) / numpy.sqrt(low * high)) / numpy.log2(high / low) * 2) ** 2), many)
    return out / abs(out).max()


def squeak(low, high, seconds):
    """Rusty metal on metal: it sticks and slips many times a second, and the pitch creeps up while it moves."""
    t = time(seconds)
    part = t / seconds
    pitch = low * (high / low) ** (part ** 0.7) * (1 + 0.035 * numpy.sin(2 * numpy.pi * 31 * t) + 0.02 * noise(seconds, 20, 90))
    turn = 2 * numpy.pi * numpy.cumsum(pitch) / RATE
    voice = numpy.sin(turn) + 0.55 * numpy.sin(2.01 * turn + 0.4) + 0.35 * numpy.sin(3.02 * turn) + 0.18 * numpy.sin(5.03 * turn)
    grip = 0.55 + 0.45 * numpy.sign(numpy.sin(2 * numpy.pi * (46 + 30 * part) * t)) * numpy.minimum(1, 8 * part)
    shape = numpy.minimum(1, t / 0.006) * numpy.minimum(1, (seconds - t) / 0.03)
    return (voice * grip + 0.35 * noise(seconds, 2500, 9000)) * shape


def put(into, at, what, loud=1.0, side=0.0):
    """Add a sound at a time, more to the left (-1) or to the right (1)."""
    start = int(round(at * RATE))
    what = what[:max(0, into.shape[1] - start)]
    into[0, start:start + len(what)] += what * loud * min(1, 1 - side)
    into[1, start:start + len(what)] += what * loud * min(1, 1 + side)


def seconds(picture):
    """When a picture begins. The first one begins at nothing."""
    return (picture - 1) / plan.RATE


def tune():
    """A music box in F major: four beats, a cut, two more and the last chord. Every pair is a beat and a note, in half tones from A."""
    high = [(0, 15), (0.5, 12), (1, 8), (1.5, 12), (2, 15), (3, 20), (3.5, 17), (4, 22), (4.5, 19), (5, 15), (5.5, 19)]
    last = [(plan.CHORD, note) for note in (8, 12, 15, 20)]
    bass = [(0, -4), (1, 0), (1, 3), (2, -4), (3, 0), (3, 3), (4, -9), (5, 1), (5, 3), (plan.CHORD, -4), (plan.CHORD, -16)]
    return high, last, bass


def sound():
    out = numpy.zeros((2, int(plan.LAST / plan.RATE * RATE)))
    whole = plan.LAST / plan.RATE
    # the night: wind behind the window until the lamp goes on, and then the lamp
    on = seconds(plan.LAMP)
    night = noise(whole, 90, 420) * (0.6 + 0.4 * numpy.sin(2 * numpy.pi * time(whole) / 4.1)) * numpy.clip((on + 0.4 - time(whole)) / 0.5, 0, 1)
    put(out, 0, night, 0.028)
    put(out, 0, noise(whole, 60, 2500) * 0.4, 0.010)
    # the rusty arm
    for number, ((first, last), (low, high)) in enumerate(plan.JERKS):
        long = (last - first) / plan.RATE + 0.12
        put(out, seconds(first), squeak(620 + 90 * number, 900 + 150 * number, long), 0.16 + 0.012 * number, -0.25)
        put(out, seconds(last) + 0.02, bell(170 - 8 * number, 0.4, 16), 0.16, -0.25)
    # it tries again and can't
    for at in (67, 70.5, 73, 75, 77):
        put(out, seconds(at), squeak(1350, 1230, 0.06), 0.05, -0.25)
    put(out, seconds(81), bell(98, 0.9, 7), 0.20, -0.15)
    # the can comes in and stops
    first = plan.SCENES["can"][0]
    slides = noise(1.05, 260, 1500) * (1 - time(1.05) / 1.05) ** 1.4 * numpy.minimum(1, time(1.05) / 0.05)
    put(out, seconds(first + 4), slides, 0.13, 0.5)
    put(out, seconds(plan.CAN_STANDS), bell(415, 0.8, 9) + 0.8 * bell(233, 0.8, 8), 0.12, 0.3)
    for number in range(3):  # the oil inside goes on moving
        put(out, seconds(plan.CAN_STANDS) + 0.16 + 0.17 * number, noise(0.16, 220, 900) * numpy.hanning(int(0.16 * RATE)), 0.07 / (number + 1), 0.3)
    put(out, seconds(plan.CAN_STANDS + 14), bell(1568, 1.6, 3.5, MUSIC_BOX), 0.075, 0.2)
    put(out, seconds(plan.CAN_STANDS + 14) + 0.09, bell(2093, 1.6, 3.5, MUSIC_BOX), 0.075, 0.2)
    # and leaves again
    up = noise(0.62, 300, 1900) * numpy.hanning(int(0.62 * RATE)) * (0.4 + 0.6 * time(0.62) / 0.62)
    put(out, seconds(plan.CAN_GOES) - 0.04, up, 0.10, 0.3)
    put(out, seconds(plan.CAN_GOES), bell(415, 0.5, 14), 0.05, 0.3)
    # the drop: a tone that sinks while it falls, ten times slower, and then it lands
    falls, lands = seconds(plan.DROP["falls"]), seconds(plan.lands())
    long = lands - falls
    t = time(long)
    whistle = numpy.sin(2 * numpy.pi * numpy.cumsum(1500 - 850 * (t / long) ** 2) / RATE) * numpy.minimum(1, t / 0.15) * numpy.minimum(1, (long - t) / 0.02)
    put(out, falls, whistle, 0.022, -0.1)
    put(out, falls, noise(0.07, 700, 2600) * numpy.exp(-time(0.07) * 60), 0.10, -0.1)
    t = time(0.5)
    plop = numpy.sin(2 * numpy.pi * numpy.cumsum(330 + 620 * numpy.minimum(1, t / 0.07) ** 1.5) / RATE) * numpy.exp(-t * 17) * numpy.minimum(1, t / 0.002)
    put(out, lands, plop, 0.42, -0.1)
    put(out, lands, bell(62, 0.8, 9, ((1, 1),)), 0.30)
    for number, pitch in enumerate((8, 12, 15, 20)):  # the rust goes
        put(out, lands + 0.16 + 0.075 * number, bell(440 * 2 ** (pitch / 12), 1.4, 3.6, MUSIC_BOX), 0.055)
    # the lamp
    put(out, on, bell(2300, 0.05, 90) + noise(0.05, 1500, 6000) * numpy.exp(-time(0.05) * 160), 0.16, 0.25)
    # the oiled arm: nothing but air
    first, last = plan.UP[0]
    air = noise((last - first) / plan.RATE, 350, 2400)
    put(out, seconds(first), air * numpy.hanning(len(air)), 0.085, -0.2)
    # the tune, on the beat of the dance, and a tin foot on every beat
    start = seconds(plan.UP[0][1])
    beat = plan.BEAT / plan.RATE
    high, last, bass = tune()
    for at, note in high + last:
        if start + at * beat < whole:
            put(out, start + at * beat, bell(440 * 2 ** (note / 12), 2.0, 2.9, MUSIC_BOX), 0.115 if at < plan.CHORD else 0.09, 0.12)
    for at, note in bass:
        if start + at * beat < whole:
            put(out, start + at * beat, bell(220 * 2 ** (note / 12), 1.2, 4.0, ((1, 1), (2, 0.4), (3, 0.15))), 0.13, -0.12)
    for number in range(plan.CHORD + 1):
        quieter = 1 if start + number * beat < seconds(plan.SCENES["end"][0]) else 0.5
        put(out, start + number * beat, bell(290, 0.2, 28) + 0.6 * bell(97, 0.2, 30), 0.075 * quieter, 0.2 * (-1) ** number)
    # nobody oiled the other arm
    (first, last), _ = plan.OTHER
    put(out, seconds(first), squeak(980, 1420, (last - first) / plan.RATE + 0.10), 0.12, 0.05)
    put(out, seconds(last) + 0.02, bell(150, 0.4, 16), 0.12, 0.05)
    # a room around all of it: short echoes, different on both sides
    dry = out.copy()
    for number, (late, quiet) in enumerate(((0.011, 0.16), (0.017, 0.13), (0.029, 0.10), (0.041, 0.075), (0.059, 0.055), (0.083, 0.035))):
        for side in (0, 1):
            shift = int((late + 0.003 * side * (number % 2)) * RATE)
            out[side, shift:] += dry[1 - side if number % 2 else side, :-shift] * quiet
    out *= numpy.minimum(1, (whole - time(whole)) / 0.30) ** 0.6 * numpy.minimum(1, time(whole) / 0.05)
    return out


def save(file, out):
    out = numpy.tanh(out * plan.LOUD)  # never above the top, and softly there
    out *= min(1, 0.84 / abs(out).max())
    with wave.open(str(file), "wb") as wav:
        wav.setnchannels(2)
        wav.setsampwidth(2)
        wav.setframerate(RATE)
        wav.writeframes((out.T * 32767).astype("<i2").tobytes())


if __name__ == "__main__":
    save(sys.argv[-1], sound())
