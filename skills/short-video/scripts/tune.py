"""Makes an original soundtrack, so there is no music licence to clear.

Usage: tune.py <cues.json> <output.wav>
cues.json: {"duration": 25.6, "bpm": 112.5, "keys": [0.5], "clicks": [7.3], "chimes": [10.6], "muffle": [[13.4, 15.7]]}
Only duration is required. For a different tune, add "chords": four lists of five MIDI notes, lowest first. Times are in seconds. muffle dulls the music between two times.
"""
import json
import sys

import numpy as np
import soundfile

RATE = 48000
cues = json.load(open(sys.argv[1], encoding="utf-8"))
CHORDS = cues.get("chords", [
    [45, 52, 60, 64, 67], [41, 48, 57, 60, 64], [48, 55, 60, 64, 71], [43, 50, 59, 62, 69],
])
LENGTH = cues["duration"]
BEAT = 60 / cues.get("bpm", 112.5)
BARS = max(1, round(LENGTH / (4 * BEAT)))

random = np.random.default_rng(1)
seconds = lambda length: np.arange(int(length * RATE)) / RATE
pitch = lambda note: 440 * 2 ** ((note - 69) / 12)


def add(track, sound, at, level=1.0, pan=0.0):
    start = int(at * RATE)
    end = min(len(track), start + len(sound))
    if start < 0 or end <= start:
        return
    sides = np.array([1 - max(0, pan), 1 + min(0, pan)])
    track[start:end] += sound[: end - start, None] * sides * level


def low_pass(sound, cutoff):
    spectrum = np.fft.rfft(sound, axis=0)
    frequency = np.fft.rfftfreq(len(sound), 1 / RATE)
    gain = 1 / np.sqrt(1 + (frequency / cutoff) ** 6)
    return np.fft.irfft(spectrum * gain.reshape(-1, *[1] * (sound.ndim - 1)), len(sound), axis=0)


def pluck(note, length=0.9):
    t = seconds(length)
    tone = sum(np.sin(2 * np.pi * pitch(note) * n * t) * np.exp(-t * (4 + 3 * n)) / n for n in range(1, 6))
    return tone * np.minimum(1, t / 0.004)


def pad(note, length):
    t = seconds(length)
    tone = sum(np.sin(2 * np.pi * pitch(note) * detune * t) for detune in (0.997, 1, 1.003))
    tone += 0.3 * np.sin(4 * np.pi * pitch(note) * t)
    return tone * np.minimum(1, t / 0.35) * np.minimum(1, (length - t) / 0.35)


def kick():
    t = seconds(0.32)
    return np.sin(2 * np.pi * (48 * t + 5.5 * (1 - np.exp(-t * 32)))) * np.exp(-t * 11)


def hiss(length, decay, low):
    noise = random.standard_normal(int(length * RATE))
    return (noise - low_pass(noise, low)) * np.exp(-seconds(length) * decay)


def key():
    t = seconds(0.09)
    return hiss(0.09, 90, 1800) * 0.5 + np.sin(2 * np.pi * 210 * t) * np.exp(-t * 60)


def chime(notes, gap=0.07):
    track = np.zeros(int(1.6 * RATE))
    for index, note in enumerate(notes):
        sound = pluck(note, 1.2)
        start = int(index * gap * RATE)
        track[start : start + len(sound)] += sound
    return track


def tune():
    track = np.zeros((int(LENGTH * RATE), 2))
    bar = 4 * BEAT
    for number in range(BARS):
        at = number * bar
        last = number == BARS - 1
        chord = CHORDS[2] if last else CHORDS[number % 4]
        for note in chord[1:]:
            add(track, pad(note, bar + 0.3), at, 0.016)
        for eighth, step in enumerate([0, 2, 3, 1, 4, 3, 2, 3][: 3 if last else 8]):
            add(track, pluck(chord[step] + 12), at + eighth * BEAT / 2, 0.085, 0.35 * (-1) ** eighth)
        for start, length in ((0, 3.5),) if last else ((0, 1.4), (1.5, 0.45), (2, 1.4)):
            t = seconds(length * BEAT)
            bass = np.tanh(1.6 * np.sin(2 * np.pi * pitch(chord[0] - 12) * t))
            add(track, bass * np.minimum(1, t / 0.01) * np.minimum(1, (t[-1] - t) / 0.05), at + start * BEAT, 0.13)
        if last:
            add(track, kick(), at, 0.4)
            continue
        for beat in range(4):
            add(track, kick(), at + beat * BEAT, 0.4)
            add(track, hiss(0.05, 90, 7000), at + (beat + 0.5) * BEAT, 0.07, 0.2)
            if beat % 2 and number > 0:
                add(track, hiss(0.16, 26, 1400), at + beat * BEAT, 0.085)

    t = seconds(LENGTH)[:, None]
    muffled = low_pass(track, 260) * 0.8
    for start, end in cues.get("muffle", []):
        away = np.clip((t - start) / 0.12, 0, 1) * np.clip((end + 0.15 - t) / 0.25, 0, 1)
        track = track * (1 - away) + muffled * away
    return track * np.clip((LENGTH - t) / 1.1, 0, 1)


def effects():
    track = np.zeros((int(LENGTH * RATE), 2))
    for at in cues.get("keys", []):
        add(track, key(), at, 0.2)
    for at in cues.get("clicks", []):
        add(track, key(), at, 0.16)
    for at in cues.get("chimes", []):
        add(track, chime([84, 88, 91]), at, 0.07)
    return track


track = tune() + effects()
soundfile.write(sys.argv[2], track * 0.89 / np.abs(track).max(), RATE)
