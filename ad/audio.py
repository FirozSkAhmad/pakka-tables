"""Synthesises the ad's soundtrack from out/events.json (cues exported by ad.html).

Writes two files next to it:
  out/audio_music.wav  sound effects + a light 120 BPM beat (for WhatsApp Status and anywhere without music)
  out/audio_sfx.wav    sound effects only (for Reels/Shorts where you add trending audio)
Everything is generated here, so there is nothing to license.
"""
import json
import math
import os
import random
import struct
import wave

HERE = os.path.dirname(os.path.abspath(__file__))
OUT = os.path.join(HERE, "out")
SR = 44100
DUR = 24.0
N = int(SR * DUR)
TAU = math.tau
rnd = random.Random(7)


def buf():
    return [0.0] * N


def add(dst, t, samples, gain=1.0):
    i0 = int(t * SR)
    for i, s in enumerate(samples):
        j = i0 + i
        if 0 <= j < N:
            dst[j] += s * gain


def noise():
    return rnd.uniform(-1.0, 1.0)


# ---------------------------------------------------------------- sound effects
def whoosh(dur=0.5, peak=0.45, bright=0.22, loud=1.0):
    n = int(dur * SR)
    out, lp, lp2 = [0.0] * n, 0.0, 0.0
    for i in range(n):
        x = i / n
        env = (x / peak) ** 2 if x < peak else ((1 - x) / (1 - peak)) ** 1.6
        a = 0.015 + bright * env
        lp += a * (noise() - lp)
        lp2 += a * (lp - lp2)
        out[i] = lp2 * env * loud * 3.0
    return out


def wipe():
    n = int(0.62 * SR)
    body = whoosh(0.62, 0.78, 0.3, 1.1)
    ph = 0.0
    for i in range(n):
        x = i / n
        f = 170 - 110 * x
        ph += TAU * f / SR
        env = (x / 0.78) ** 2 if x < 0.78 else (1 - x) / 0.22
        body[i] += 0.28 * math.sin(ph) * env
    return body


def swish(v=1.0):
    n = int(0.26 * SR)
    out, slow, fast = [0.0] * n, 0.0, 0.0
    for i in range(n):
        x = i / n
        env = (x / 0.3) ** 2 if x < 0.3 else ((1 - x) / 0.7) ** 2
        w = noise()
        fast += 0.6 * (w - fast)
        slow += 0.08 * (w - slow)
        out[i] = (fast - slow) * env * 0.5 * v
    return out


def pen():
    n = int(0.22 * SR)
    out, slow = [0.0] * n, 0.0
    for i in range(n):
        t = i / SR
        w = noise()
        slow += 0.2 * (w - slow)
        flutter = 0.55 + 0.45 * math.sin(TAU * 38 * t) ** 2
        env = min(1.0, t / 0.01) * math.exp(-t / 0.09)
        out[i] = (w - slow) * flutter * env * 0.32
    return out


def buzz():
    n = int(0.3 * SR)
    out, ph, lp = [0.0] * n, 0.0, 0.0
    for i in range(n):
        t = i / SR
        f = 165 - 55 * (t / 0.3)
        ph += TAU * f / SR
        sq = 1.0 if math.sin(ph) > 0 else -1.0
        lp += 0.12 * (sq - lp)
        env = min(1.0, t / 0.005) * math.exp(-t / 0.11)
        out[i] = (lp * 0.5 + 0.3 * math.sin(2 * ph)) * env
    return out


def thump(v=1.0):
    n = int(0.45 * SR)
    out, ph = [0.0] * n, 0.0
    for i in range(n):
        t = i / SR
        f = 45 + 95 * math.exp(-t / 0.05)
        ph += TAU * f / SR
        env = math.exp(-t / 0.13)
        click = noise() * math.exp(-t / 0.004) * 0.35
        out[i] = (math.sin(ph) * 0.9 + 0.25 * math.sin(2 * ph) + click) * env * v
    return out


def tick(v=1.0):
    n = int(0.04 * SR)
    return [(math.sin(TAU * 2700 * i / SR) * 0.5 + noise() * 0.25) * math.exp(-(i / SR) / 0.006) * v for i in range(n)]


def tap():
    n = int(0.06 * SR)
    return [(math.sin(TAU * 1450 * i / SR) * 0.35 + noise() * 0.3 * math.exp(-(i / SR) / 0.003)) * math.exp(-(i / SR) / 0.012)
            for i in range(n)]


def bell(freq, dur=0.7, decay=0.35, amp=0.35):
    n = int(dur * SR)
    parts = ((1.0, 1.0, 1.0), (2.76, 0.35, 0.5), (5.4, 0.12, 0.3))
    out = [0.0] * n
    for i in range(n):
        t = i / SR
        att = min(1.0, t / 0.003)
        s = 0.0
        for mul, a, dmul in parts:
            s += a * math.sin(TAU * freq * mul * t) * math.exp(-t / (decay * dmul))
        out[i] = s * att * amp
    return out


def ding():
    out = bell(1318.5, 0.7, 0.3, 0.3)
    add_local(out, 0.07, bell(1975.5, 0.63, 0.35, 0.3))
    return out


def chime(v=1.0):
    notes = (1046.5, 1318.5, 1568.0, 2093.0)
    out = [0.0] * int(1.2 * SR)
    for k, f in enumerate(notes):
        add_local(out, k * 0.07, bell(f, 0.9, 0.45, 0.22 * v))
    return out


def sparkle(v=1.0):
    scale = (1568.0, 1760.0, 2093.0, 2349.3, 2637.0, 3136.0)
    out = [0.0] * int(0.8 * SR)
    for k in range(6):
        add_local(out, k * 0.055, bell(scale[(k * 2) % 6], 0.35, 0.12, 0.12 * v))
    return out


PENTA = (523.25, 587.33, 659.25, 783.99, 880.0, 1046.5, 1174.7, 1318.5, 1568.0, 1760.0)


def note(i):
    return bell(PENTA[int(i) % len(PENTA)], 0.4, 0.14, 0.2)


def pop(v=1.0):
    n = int(0.12 * SR)
    out, ph = [0.0] * n, 0.0
    for i in range(n):
        t = i / SR
        f = 380 + 700 * (t / 0.12)
        ph += TAU * f / SR
        out[i] = (math.sin(ph) * 0.5 + noise() * 0.2 * math.exp(-t / 0.003)) * math.exp(-t / 0.035) * v
    return out


def alarm():
    out = [0.0] * int(0.3 * SR)
    for k in range(2):
        seg = [(math.sin(TAU * 1760 * i / SR) + 0.3 * math.sin(TAU * 3520 * i / SR)) * 0.22 * min(1, (0.08 - i / SR) / 0.01)
               for i in range(int(0.08 * SR))]
        add_local(out, k * 0.13, seg)
    return out


def stamp():
    out = thump(1.4)
    lp = 0.0
    for i in range(int(0.25 * SR)):
        t = i / SR
        lp += 0.25 * (noise() - lp)
        out[i] += lp * math.exp(-t / 0.05) * 0.9
    return out


def add_local(dst, t, samples):
    i0 = int(t * SR)
    for i, s in enumerate(samples):
        if i0 + i < len(dst):
            dst[i0 + i] += s


SFX = {
    "whoosh": lambda v: whoosh(0.55, 0.35, 0.25, v), "wipe": lambda v: wipe(), "swish": swish, "pen": lambda v: pen(),
    "buzz": lambda v: buzz(), "thump": thump, "tick": tick, "tap": lambda v: tap(), "ding": lambda v: ding(),
    "chime": chime, "sparkle": sparkle, "note": note, "pop": pop, "alarm": lambda v: alarm(), "stamp": lambda v: stamp(),
}


# ---------------------------------------------------------------- music bed
BEAT = 0.5          # 120 BPM
DROP = 3.3          # beat grid starts where the first wipe lands
BREAK = 20.1        # kick drops out for the call to action
HIT = 21.35         # the stamp
CHORDS = [          # Am, F, C, G — one per bar (2 s)
    (220.0, 261.63, 329.63), (174.61, 220.0, 261.63), (261.63, 329.63, 392.0), (196.0, 246.94, 293.66)]
BASS = (110.0, 87.31, 130.81, 98.0)


def kick():
    n = int(0.32 * SR)
    out, ph = [0.0] * n, 0.0
    for i in range(n):
        t = i / SR
        f = 52 + 110 * math.exp(-t / 0.035)
        ph += TAU * f / SR
        out[i] = (math.sin(ph) + 0.35 * math.sin(2 * ph)) * math.exp(-t / 0.09) * 0.8 + noise() * math.exp(-t / 0.003) * 0.25
    return out


def clap():
    n = int(0.2 * SR)
    out, a, b = [0.0] * n, 0.0, 0.0
    for i in range(n):
        t = i / SR
        w = noise()
        a += 0.35 * (w - a)
        b += 0.05 * (w - b)
        env = sum(math.exp(-(t - d) / 0.012) for d in (0.0, 0.011, 0.022) if t >= d) + 0.6 * math.exp(-t / 0.09)
        out[i] = (a - b) * env * 0.33
    return out


def hat():
    n = int(0.05 * SR)
    out, lp = [0.0] * n, 0.0
    for i in range(n):
        w = noise()
        lp += 0.5 * (w - lp)
        out[i] = (w - lp) * math.exp(-(i / SR) / 0.012) * 0.16
    return out


def pluck(freq, dur=0.22):
    n = int(dur * SR)
    return [(math.sin(TAU * freq * i / SR) + 0.45 * math.sin(TAU * 2 * freq * i / SR) + 0.2 * math.sin(TAU * 3 * freq * i / SR))
            * min(1, (i / SR) / 0.004) * math.exp(-(i / SR) / 0.09) * 0.26 for i in range(n)]


def pad_chord(freqs, dur, attack=0.35, amp=0.05):
    n = int(dur * SR)
    out = [0.0] * n
    for i in range(n):
        t = i / SR
        env = min(1.0, t / attack) * min(1.0, (dur - t) / 0.35)
        s = 0.0
        for f in freqs:
            s += math.sin(TAU * f * t) + 0.3 * math.sin(TAU * 2.003 * f * t) + 0.12 * math.sin(TAU * 3.01 * f * t)
        out[i] = s * env * amp
    return out


def riser(dur, amp=0.35):
    n = int(dur * SR)
    out, lp = [0.0] * n, 0.0
    for i in range(n):
        x = i / n
        lp += (0.01 + 0.5 * x * x) * (noise() - lp)
        out[i] = lp * (x ** 2) * amp
    return out


def build_music():
    m = buf()
    add(m, 0.0, pad_chord(CHORDS[0], DROP + 0.2, attack=1.2, amp=0.035))
    add(m, 2.2, riser(DROP - 2.2, 0.5))
    k_kick, k_clap, k_hat = kick(), clap(), hat()
    beat_i = 0
    t = DROP
    while t < HIT - 1e-6:
        bar = int((t - DROP) / (4 * BEAT))
        chord = bar % 4
        if (t - DROP) % (4 * BEAT) < 1e-6:
            add(m, t, pad_chord(CHORDS[chord], 4 * BEAT + 0.3, amp=0.04))
        if t < BREAK:
            add(m, t, k_kick, 0.9)
            if beat_i % 2 == 1:
                add(m, t, k_clap)
            add(m, t, pluck(BASS[chord]))
            add(m, t + BEAT / 2, pluck(BASS[chord]), 0.7)
        add(m, t + BEAT / 2, k_hat)
        beat_i += 1
        t = DROP + beat_i * BEAT
    add(m, HIT - 0.75, riser(0.75, 0.35))
    add(m, HIT, pad_chord(CHORDS[2], DUR - HIT, attack=0.02, amp=0.05))
    add(m, HIT, pluck(BASS[2] / 2, 1.2), 1.2)
    return m


# ---------------------------------------------------------------- mix + write
def write_wav(path, samples):
    peak = max(1e-9, max(abs(s) for s in samples))
    g = 0.89 / peak
    with wave.open(path, "wb") as w:
        w.setnchannels(1)
        w.setsampwidth(2)
        w.setframerate(SR)
        w.writeframes(b"".join(struct.pack("<h", int(max(-1.0, min(1.0, s * g)) * 32767)) for s in samples))


def soft(x):
    return math.tanh(1.3 * x) / math.tanh(1.3)


def main():
    with open(os.path.join(OUT, "events.json"), encoding="utf-8") as f:
        events = json.load(f)
    sfx = buf()
    for e in events:
        add(sfx, e["t"], SFX[e["k"]](e.get("v", 1)), 0.9)
    music = build_music()
    fade = int(0.6 * SR)
    for i in range(fade):   # gentle tail at the very end
        g = 1 - i / fade
        sfx[N - fade + i] *= g
        music[N - fade + i] *= g
    write_wav(os.path.join(OUT, "audio_sfx.wav"), [soft(s) for s in sfx])
    write_wav(os.path.join(OUT, "audio_music.wav"), [soft(s + 0.62 * m) for s, m in zip(sfx, music)])
    print("wrote audio_sfx.wav and audio_music.wav")


if __name__ == "__main__":
    main()
