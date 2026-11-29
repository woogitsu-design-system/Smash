#!/usr/bin/env python3
"""Snack Smash audio synth (cannon agent). numpy only; ffmpeg encodes OGG Vorbis.

    python3 tools/audio/synth.py            # everything -> assets/audio/*.ogg
    python3 tools/audio/synth.py sfx        # only the sound effects
    python3 tools/audio/synth.py music      # only the music loops

All sounds are original: additive/modal synthesis + filtered noise, soft envelopes, deterministic seeds.
"""
import os
import subprocess
import sys
import wave

import numpy as np

SR = 44100
ROOT = os.path.abspath(os.path.join(os.path.dirname(__file__), "..", ".."))
OUT = os.path.join(ROOT, "assets", "audio")
TAU = 2.0 * np.pi


# ----------------------------------------------------------------- building blocks
def tt(d):
    return np.arange(int(SR * d)) / SR


def env(d, tau, attack=0.003):
    x = tt(d)
    return np.minimum(x / attack, 1.0) * np.exp(-x / tau)


def sweep(d, f0, f1, curve=1.0):
    x = tt(d) / d
    f = f0 + (f1 - f0) * x ** curve
    return np.sin(TAU * np.cumsum(f) / SR)


def tone(d, f, harm=((1, 1.0),)):
    x = tt(d)
    return sum(a * np.sin(TAU * f * h * x) for h, a in harm)


def noise(d, lo, hi, rng):
    n = int(SR * d)
    spec = np.fft.rfft(rng.standard_normal(n))
    fr = np.fft.rfftfreq(n, 1.0 / SR) + 1e-6
    spec *= 1.0 / (1.0 + (lo / fr) ** 4) / (1.0 + (fr / hi) ** 4)
    y = np.fft.irfft(spec, n)
    return y / (np.max(np.abs(y)) + 1e-9)


def modal(d, freqs, taus, amps=None, attack=0.0015):
    x = tt(d)
    amps = amps or [1.0 / (i + 1) for i in range(len(freqs))]
    y = np.zeros_like(x)
    for f, tau, a in zip(freqs, taus, amps):
        y += a * np.sin(TAU * f * x) * np.exp(-x / tau)
    return y * np.minimum(x / attack, 1.0)


def bell(d, f, tau=0.25):
    return modal(d, [f, f * 2.0, f * 3.01, f * 4.2], [tau, tau * 0.6, tau * 0.35, tau * 0.2], [1.0, 0.45, 0.2, 0.1])


def mix(d, *parts):
    """parts = (offset_seconds, gain, array)"""
    y = np.zeros(int(SR * d))
    for off, gain, arr in parts:
        i = int(SR * off)
        n = min(len(arr), len(y) - i)
        if n > 0:
            y[i:i + n] += gain * arr[:n]
    return y


def finish(y, peak=0.8, fade=0.012):
    n = int(SR * fade)
    y = y.copy()
    y[-n:] *= np.linspace(1.0, 0.0, n)
    y[:32] *= np.linspace(0.0, 1.0, 32)
    y = np.tanh(y / (np.max(np.abs(y)) + 1e-9) * 1.15) / np.tanh(1.15)   # gentle soft clip
    return y * peak


def save(name, y):
    os.makedirs(OUT, exist_ok=True)
    wav = os.path.join(OUT, name + ".wav")
    ogg = os.path.join(OUT, name + ".ogg")
    with wave.open(wav, "wb") as w:
        w.setnchannels(1)
        w.setsampwidth(2)
        w.setframerate(SR)
        w.writeframes((np.clip(y, -1, 1) * 32767).astype("<i2").tobytes())
    r = subprocess.run(["ffmpeg", "-y", "-loglevel", "error", "-i", wav, "-c:a", "libvorbis", "-q:a", "4", ogg])
    if r.returncode == 0:
        os.remove(wav)
    else:
        print("  (ffmpeg failed, kept wav)", name)
    print("  %-22s %.2fs" % (name, len(y) / SR))


# ----------------------------------------------------------------- sound effects
def make_sfx():
    R = np.random.default_rng
    # cannon: soft "pomf" - low sweep body, air puff, tiny cork pop
    save("cannon_fire", finish(mix(0.42,
        (0.0, 1.0, sweep(0.4, 170, 52, 0.5) * env(0.4, 0.11, 0.004)),
        (0.0, 0.55, noise(0.2, 180, 1400, R(1)) * env(0.2, 0.05, 0.006)),
        (0.004, 0.35, sweep(0.08, 520, 240) * env(0.08, 0.02))), 0.9))
    save("cannon_aim_tick", finish(mix(0.04,
        (0.0, 1.0, tone(0.035, 1500) * env(0.035, 0.006, 0.001)),
        (0.0, 0.3, noise(0.02, 1500, 5000, R(2)) * env(0.02, 0.004, 0.001))), 0.35, 0.004))

    # impacts: two variants per material (b = slightly different pitch / seed)
    for v, k, seed in (("a", 1.0, 10), ("b", 1.12, 20)):
        save("impact_cardboard_" + v, finish(mix(0.16,
            (0.0, 1.0, noise(0.14, 90, 750 * k, R(seed)) * env(0.14, 0.035, 0.004)),
            (0.0, 0.6, tone(0.12, 115 * k) * env(0.12, 0.04))), 0.8))
        save("impact_plastic_" + v, finish(mix(0.14,
            (0.0, 1.0, modal(0.13, [430 * k, 770 * k, 1310 * k], [0.035, 0.025, 0.015])),
            (0.0, 0.25, noise(0.03, 800, 4000, R(seed + 1)) * env(0.03, 0.006, 0.001))), 0.75))
        save("impact_glass_" + v, finish(mix(0.3,
            (0.0, 1.0, modal(0.3, [2090 * k, 3310 * k, 4720 * k, 6150 * k], [0.07, 0.05, 0.035, 0.02])),
            (0.0, 0.2, noise(0.02, 3000, 9000, R(seed + 2)) * env(0.02, 0.004, 0.001))), 0.6))
        save("impact_metal_" + v, finish(mix(0.4,
            (0.0, 1.0, modal(0.4, [520 * k, 1180 * k, 1750 * k, 2900 * k, 4100 * k], [0.11, 0.09, 0.07, 0.05, 0.03])),
            (0.0, 0.2, noise(0.03, 1200, 6000, R(seed + 3)) * env(0.03, 0.006, 0.001))), 0.65))
        save("impact_ice_" + v, finish(mix(0.18,
            (0.0, 1.0, modal(0.16, [1480 * k, 2620 * k, 3900 * k], [0.04, 0.03, 0.02])),
            (0.0, 0.5, noise(0.06, 2500, 9000, R(seed + 4)) * env(0.06, 0.014, 0.001))), 0.65))
        save("impact_wood_" + v, finish(mix(0.18,
            (0.0, 1.0, modal(0.16, [235 * k, 505 * k, 890 * k], [0.05, 0.035, 0.02])),
            (0.0, 0.35, noise(0.03, 400, 2500, R(seed + 5)) * env(0.03, 0.007, 0.001))), 0.8))
        save("impact_rubber_" + v, finish(mix(0.2,
            (0.0, 1.0, sweep(0.18, 230 * k, 135 * k, 0.6) * env(0.18, 0.05, 0.005)),
            (0.0, 0.2, noise(0.04, 150, 900, R(seed + 6)) * env(0.04, 0.012, 0.003))), 0.75))
        save("impact_deck_" + v, finish(mix(0.26,
            (0.0, 1.0, modal(0.24, [92 * k, 184 * k, 318 * k], [0.08, 0.05, 0.03], [1.0, 0.6, 0.3])),
            (0.0, 0.4, noise(0.06, 120, 900, R(seed + 7)) * env(0.06, 0.016, 0.002))), 0.85))

    # breaks
    r = R(40)
    parts = [(0.0, 0.8, noise(0.4, 2500, 11000, r) * env(0.4, 0.09, 0.002))]
    for _ in range(28):
        f = r.uniform(1900, 8500)
        parts.append((r.uniform(0.0, 0.3) ** 1.6, r.uniform(0.15, 0.5), modal(0.25, [f, f * 1.52], [r.uniform(0.03, 0.09), 0.03])))
    save("break_glass", finish(mix(0.6, *parts), 0.8))
    r = R(41)
    parts = []
    for i in range(14):
        parts.append((r.uniform(0.0, 0.26), r.uniform(0.4, 1.0), noise(0.05, 1400, 7000, r) * env(0.05, r.uniform(0.006, 0.016), 0.001)))
    for _ in range(5):
        f = r.uniform(1300, 3600)
        parts.append((r.uniform(0.0, 0.2), 0.3, modal(0.12, [f, f * 1.7], [0.03, 0.02])))
    save("break_ice", finish(mix(0.4, *parts), 0.8))
    r = R(42)
    n = int(SR * 0.34)
    grain = np.repeat(r.uniform(0.15, 1.0, n // 180 + 1), 180)[:n]          # tearing flutter
    rip = noise(0.34, 320, 2600, r) * grain * np.minimum(tt(0.34) / 0.01, 1.0) * np.exp(-tt(0.34) / 0.14)
    save("break_cardboard", finish(mix(0.36, (0.0, 1.0, rip), (0.0, 0.5, tone(0.1, 105) * env(0.1, 0.035))), 0.8))
    r = R(43)
    parts = [(0.0, 1.0, modal(0.25, [190, 420, 760, 1240], [0.06, 0.045, 0.03, 0.02]))]
    for off in (0.0, 0.035, 0.085):
        parts.append((off, 0.7, noise(0.03, 700, 5000, r) * env(0.03, 0.005, 0.0008)))
    save("break_wood", finish(mix(0.3, *parts), 0.85))
    save("break_plastic", finish(mix(0.2,
        (0.0, 1.0, modal(0.18, [360, 690, 1180, 1900], [0.04, 0.03, 0.02, 0.012])),
        (0.0, 0.6, noise(0.04, 900, 6000, R(44)) * env(0.04, 0.008, 0.0008)),
        (0.03, 0.4, noise(0.03, 900, 6000, R(45)) * env(0.03, 0.006, 0.0008))), 0.8))
    save("break_metal", finish(mix(0.55,
        (0.0, 1.0, modal(0.55, [390, 880, 1320, 2170, 3050], [0.16, 0.13, 0.1, 0.07, 0.04])),
        (0.0, 0.4, noise(0.05, 900, 6000, R(46)) * env(0.05, 0.01, 0.001))), 0.75))

    # UI - soft sine blips and little bells
    save("click", finish(sweep(0.06, 900, 680) * env(0.06, 0.014, 0.002), 0.5, 0.006))
    save("back", finish(sweep(0.09, 620, 420) * env(0.09, 0.022, 0.003), 0.5, 0.008))
    save("pause", finish(mix(0.22, (0.0, 1.0, bell(0.12, 587, 0.05)), (0.08, 0.9, bell(0.14, 440, 0.06))), 0.5))
    save("buy", finish(mix(0.5, (0.0, 1.0, bell(0.3, 1047, 0.1)), (0.07, 1.0, bell(0.3, 1319, 0.1)),
                           (0.14, 1.0, bell(0.36, 1568, 0.14))), 0.6))
    save("error", finish(mix(0.3, (0.0, 1.0, tone(0.12, 247, ((1, 1.0), (2, 0.3), (3, 0.12))) * env(0.12, 0.04, 0.006)),
                             (0.11, 1.0, tone(0.18, 196, ((1, 1.0), (2, 0.3), (3, 0.12))) * env(0.18, 0.06, 0.006))), 0.5))
    save("star", finish(mix(0.7, (0.0, 1.0, bell(0.6, 1568, 0.2)), (0.05, 0.6, bell(0.6, 2349, 0.2)),
                            (0.1, 0.35, bell(0.5, 3136, 0.16))), 0.6))
    save("coin", finish(mix(0.4, (0.0, 0.9, bell(0.12, 1319, 0.05)), (0.06, 1.0, bell(0.34, 1976, 0.12))), 0.55))
    w = noise(0.3, 500, 3500, R(50)) * np.sin(np.pi * tt(0.3) / 0.3) ** 2
    save("whoosh", finish(w * (0.5 + 0.5 * sweep(0.3, 2, 5)), 0.45))
    save("booster_select", finish(mix(0.3, (0.0, 1.0, sweep(0.12, 500, 900) * env(0.12, 0.05, 0.004)),
                                      (0.09, 0.8, bell(0.2, 1175, 0.07))), 0.55))
    save("burst", finish(mix(0.6, (0.0, 1.0, sweep(0.5, 140, 42, 0.5) * env(0.5, 0.16, 0.004)),
                             (0.0, 0.7, noise(0.4, 150, 2600, R(51)) * env(0.4, 0.1, 0.004))), 0.9))
    x = tt(0.32)
    boing = np.sin(TAU * np.cumsum(190 + 170 * (x / 0.32) ** 0.5 + 28 * np.sin(TAU * 17 * x)) / SR) * env(0.32, 0.1, 0.004)
    save("boing", finish(boing, 0.6))
    arp = [(i * 0.07, 1.0, bell(0.35, f, 0.12)) for i, f in enumerate((784, 988, 1175, 1568, 1976))]
    save("chest_open", finish(mix(0.9, (0.0, 0.5, noise(0.12, 200, 1500, R(52)) * env(0.12, 0.04, 0.01)), *arp), 0.6))
    arp = [(i * 0.09, 1.0, bell(0.4, f, 0.14)) for i, f in enumerate((659, 880, 1109, 1319))]
    save("daily_reward", finish(mix(0.9, *arp, (0.36, 0.5, bell(0.5, 2637, 0.16))), 0.6))
    save("slowmo", finish(mix(0.7, (0.0, 1.0, sweep(0.65, 520, 130, 0.6) * np.sin(np.pi * tt(0.65) / 0.65) ** 0.7),
                              (0.0, 0.3, noise(0.65, 200, 1200, R(53)) * np.sin(np.pi * tt(0.65) / 0.65))), 0.45))
    save("mega_smash", finish(mix(0.9, (0.0, 1.0, sweep(0.5, 150, 48, 0.5) * env(0.5, 0.15, 0.004)),
                                  (0.0, 0.5, noise(0.3, 200, 3000, R(54)) * env(0.3, 0.07, 0.003)),
                                  (0.03, 0.5, bell(0.8, 523, 0.25)), (0.03, 0.4, bell(0.8, 659, 0.25)),
                                  (0.03, 0.4, bell(0.8, 784, 0.25)), (0.1, 0.3, bell(0.7, 1047, 0.22))), 0.85))
    save("combo", finish(mix(0.45, (0.0, 1.0, bell(0.2, 880, 0.07)), (0.06, 1.0, bell(0.2, 1109, 0.07)),
                             (0.12, 1.0, bell(0.3, 1319, 0.11))), 0.55))

    # jingles
    def note(m, d, tau=0.3):
        f = 440.0 * 2 ** ((m - 69) / 12.0)
        return bell(d, f, tau) + 0.5 * tone(d, f, ((1, 1.0), (2, 0.25))) * env(d, tau * 1.2, 0.008)
    vic = [(0.0, 67, 0.3), (0.14, 72, 0.3), (0.28, 76, 0.3), (0.42, 79, 0.45), (0.7, 76, 0.25), (0.84, 84, 1.3)]
    parts = [(s, 1.0, note(m, d, 0.2 if d < 1 else 0.5)) for s, m, d in vic]
    parts += [(0.84, 0.55, note(m, 1.3, 0.5)) for m in (60, 67, 72, 76)]
    save("victory", finish(mix(2.3, *parts), 0.7, 0.05))
    dfe = [(0.0, 67, 0.4), (0.24, 64, 0.4), (0.48, 62, 0.4), (0.76, 57, 1.1)]
    parts = [(s, 1.0, note(m, d, 0.28 if d < 1 else 0.45)) for s, m, d in dfe]
    parts += [(0.76, 0.5, note(m, 1.1, 0.45)) for m in (45, 52, 60)]
    save("defeat", finish(mix(2.0, *parts), 0.6, 0.05))


# ----------------------------------------------------------------- music loops
def midi(m):
    return 440.0 * 2 ** ((m - 69) / 12.0)


def mallet(m, d):
    f = midi(m)
    x = tt(d)
    y = np.sin(TAU * f * x) * np.exp(-x / 0.28) + 0.28 * np.sin(TAU * 4 * f * x) * np.exp(-x / 0.05)
    y += 0.15 * np.sin(TAU * 2 * f * x) * np.exp(-x / 0.14)
    return y * np.minimum(x / 0.003, 1.0)


def bass(m, d):
    f = midi(m)
    x = tt(d)
    return (np.sin(TAU * f * x) + 0.3 * np.sin(TAU * 2 * f * x)) * np.exp(-x / 0.4) * np.minimum(x / 0.008, 1.0)


def make_song(name, bpm, root, prog, seed, swing=0.0, beats=4):
    """prog = list of (semitone offset of the chord root, 'M'|'m') per bar."""
    rng = np.random.default_rng(seed)
    beat = 60.0 / bpm
    total = len(prog) * beats * beat
    tail = 1.5
    parts = []
    penta = [0, 2, 4, 7, 9]
    prev = 7
    for bar, (off, kind) in enumerate(prog):
        t0 = bar * beats * beat
        third = 4 if kind == "M" else 3
        chord = [root + off, root + off + third, root + off + 7]
        parts.append((t0, 0.9, bass(chord[0] - 24, beat * 1.8)))
        parts.append((t0 + (beats - 2) * beat, 0.7, bass(chord[2] - 24 if beats == 4 else chord[0] - 24, beat * 1.5)))
        for b in range(beats):                                   # off-beat chord stabs
            ts = t0 + (b + 0.5 + swing * 0.5) * beat
            for cn in chord:
                parts.append((ts, 0.16, mallet(cn, beat * 0.6)))
            parts.append((t0 + b * beat, 0.05 if b else 0.08, noise(0.05, 5000, 12000, rng) * env(0.05, 0.012, 0.001)))
        # melody: pentatonic walk that lands on a chord tone at the start of each bar
        steps = beats * 2
        for s in range(steps):
            if s and rng.random() < (0.3 if s % 2 else 0.12):
                continue
            if s == 0:
                cands = [c - root for c in chord]
                deg = min(cands, key=lambda c: abs((c % 12) - (penta[prev % 5])))
                m_note = root + 12 + deg % 12
            else:
                prev = int(np.clip(prev + rng.choice([-2, -1, -1, 1, 1, 2]), 3, 11))
                m_note = root + 12 * (prev // 5) + penta[prev % 5]
            ts = t0 + (s * 0.5 + (swing * 0.5 if s % 2 else 0.0)) * beat
            parts.append((ts, 0.5 if s % 2 == 0 else 0.38, mallet(m_note, beat * (1.4 if s % 4 == 0 else 0.8))))
    y = mix(total + tail, *parts)
    n = int(SR * total)
    y[:len(y) - n] += y[n:]                                       # wrap the tail -> seamless loop
    y = y[:n]
    y = np.tanh(y / np.max(np.abs(y)) * 1.1) / np.tanh(1.1) * 0.55
    save("music_" + name, y)


def make_music():
    make_song("boardwalk", 112, 60, [(0, "M"), (9, "m"), (5, "M"), (7, "M"), (0, "M"), (4, "m"), (5, "M"), (7, "M")], 7, swing=0.33)
    make_song("menu", 92, 65, [(0, "M"), (5, "M"), (9, "m"), (7, "M"), (0, "M"), (5, "M"), (2, "m"), (7, "M")], 11)
    make_song("harbor", 104, 62, [(0, "M"), (7, "M"), (9, "m"), (5, "M"), (0, "M"), (2, "m"), (5, "M"), (7, "M")], 23, swing=0.2)
    make_song("alpine", 132, 67, [(0, "M"), (5, "M"), (0, "M"), (7, "M"), (9, "m"), (5, "M"), (7, "M"), (0, "M")], 31, beats=3)


if __name__ == "__main__":
    what = sys.argv[1] if len(sys.argv) > 1 else "all"
    if what in ("all", "sfx"):
        print("sfx ->", OUT)
        make_sfx()
    if what in ("all", "music"):
        print("music ->", OUT)
        make_music()
