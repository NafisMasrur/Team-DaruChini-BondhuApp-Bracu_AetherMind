"""Soundtrack for the showcase video, synthesized here from sine waves (no samples, no outside music, no AI audio).

    python tools/music.py out/timeline.json out/music.wav

A calm D-Bm-G-A loop: a soft pad, a light bass, a plucked arpeggio from the title onward, and a small "pop" at
each callout (times come from window.SFX in video.html, saved by tools/render.cjs as out/timeline.json).
Pure Python (no numpy), about a minute to run.
"""
import array
import json
import math
import random
import sys
import wave

RATE = 32000
timeline = json.load(open(sys.argv[1], encoding='utf-8'))
DUR = float(timeline['duration'])
N = int(DUR * RATE)
L = array.array('f', bytes(4 * N))
R = array.array('f', bytes(4 * N))

BPM = 90
BEAT = 60 / BPM
BAR = 4 * BEAT
CHORDS = [  # midi notes: D, Bm, G, A
    (50, [62, 66, 69]), (47, [59, 62, 66]), (43, [55, 59, 62]), (45, [57, 61, 64])]
hz = lambda m: 440 * 2 ** ((m - 69) / 12)
ARP_FROM, ARP_TO = 8.8, 139.0


def add(buf, start, samples, gain):
    i0 = int(start * RATE)
    for k, v in enumerate(samples):
        i = i0 + k
        if 0 <= i < N:
            buf[i] += v * gain


def tone(f, dur, attack, release, harm=0.0, detune=0.0):
    n = int(dur * RATE)
    out = []
    w = 2 * math.pi * f * (1 + detune) / RATE
    for k in range(n):
        t = k / RATE
        env = min(1.0, t / attack) if attack > 0 else 1.0
        if t > dur - release:
            env *= max(0.0, (dur - t) / release)
        out.append(env * (math.sin(w * k) + harm * math.sin(2 * w * k)))
    return out


def pluck(f, dur=0.9, tau=0.28):
    n = int(dur * RATE)
    w = 2 * math.pi * f / RATE
    return [math.exp(-(k / RATE) / tau) * min(1, k / 80) * (math.sin(w * k) + 0.25 * math.sin(3 * w * k)) for k in range(n)]


cache = {}
bar = 0
t = 0.0
while t < DUR:
    root, notes = CHORDS[bar % 4]
    quiet = 0.6 if t < 8.8 else 1.0
    for m in notes:   # pad: slightly detuned left and right
        key = ('pad', m)
        if key not in cache:
            cache[key] = (tone(hz(m), BAR + 0.9, 0.7, 0.9, 0.15, -0.0015), tone(hz(m), BAR + 0.9, 0.7, 0.9, 0.15, 0.0015))
        add(L, t, cache[key][0], 0.050 * quiet)
        add(R, t, cache[key][1], 0.050 * quiet)
    if t >= 8.8:
        for beat in (0, 2):   # bass on beats 1 and 3
            key = ('bass', root)
            if key not in cache:
                cache[key] = pluck(hz(root), 1.4, 0.55)
            add(L, t + beat * BEAT, cache[key], 0.11)
            add(R, t + beat * BEAT, cache[key], 0.11)
    if ARP_FROM <= t < ARP_TO:
        seq = [notes[0] + 12, notes[1] + 12, notes[2] + 12, notes[1] + 12, notes[0] + 24, notes[2] + 12, notes[1] + 12, notes[2] + 12]
        for i, m in enumerate(seq):   # eighth-note arpeggio, panned a little
            key = ('pl', m)
            if key not in cache:
                cache[key] = pluck(hz(m))
            pan = 0.35 + 0.3 * (i % 2)
            add(L, t + i * BEAT / 2, cache[key], 0.040 * (1 - pan) * 2)
            add(R, t + i * BEAT / 2, cache[key], 0.040 * pan * 2)
    bar += 1
    t += BAR

# pops
pop = []
for k in range(int(0.09 * RATE)):
    tt = k / RATE
    f = 900 + 500 * min(1, tt / 0.05)
    pop.append(math.exp(-tt / 0.025) * math.sin(2 * math.pi * f * tt))
for s in timeline['sfx']:
    add(L, s, pop, 0.10)
    add(R, s, pop, 0.10)

# fades and soft limit
fade_in, fade_out = 1.5 * RATE, 3.5 * RATE
peak = max(max(abs(x) for x in L), max(abs(x) for x in R)) or 1
gain = 0.8 / peak   # loudest moment at 0.8
out = array.array('h')
for i in range(N):
    g = gain * min(1.0, i / fade_in) * min(1.0, (N - i) / fade_out)
    out.append(int(max(-1, min(1, L[i] * g)) * 32000))
    out.append(int(max(-1, min(1, R[i] * g)) * 32000))
with wave.open(sys.argv[2], 'wb') as w:
    w.setnchannels(2)
    w.setsampwidth(2)
    w.setframerate(RATE)
    w.writeframes(out.tobytes())
print('music', sys.argv[2], f'{DUR:.1f} s, peak {peak:.2f}')
