#!/usr/bin/env python3
"""sfx_synth.py - deterministic foley for animation segments (no downloads, no licences).

Reads events.json  [{"t":1.2,"kind":"hit","big":false}, {"t":4.0,"kind":"riser","dur":2.5}, ...]
kinds: whoosh hit hitS hitB block land boom riser pop click tick drone
Writes a mono 44.1k wav, peak-normalised to -3 dBFS (compose.py masters loudness afterwards).

    python3 sfx_synth.py events.json --duration 30 --out audio/sfx.wav [--wind] [--seed 4]

For brand films with a music bed + score use engines/sound-design + engines/video-director (cinetic cues)
instead; this is the fast path for stickman/canvas/explainer clips.
"""
import argparse, json, wave
import numpy as np

SR = 44100


def lp(x, a):
    # one-pole low-pass, vectorised via scipy-free recursion in chunks (fast enough for short sounds)
    y = np.empty_like(x); s = 0.0
    for i, v in enumerate(x):
        s += a * (v - s); y[i] = s
    return y


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("events")
    ap.add_argument("--duration", type=float, required=True)
    ap.add_argument("--out", required=True)
    ap.add_argument("--seed", type=int, default=4)
    ap.add_argument("--wind", action="store_true", help="quiet ambient wind bed")
    a = ap.parse_args()
    rng = np.random.default_rng(a.seed)
    N = int(a.duration * SR)
    out = np.zeros(N)
    noise = lambda n: rng.standard_normal(n)

    def put(t, x, g=1.0):
        i = int(t * SR)
        if i < 0: x = x[-i:]; i = 0
        j = min(N, i + len(x))
        if j > i: out[i:j] += x[: j - i] * g

    def thump(big):
        d = .35 if big else .18; n = int(d * SR); t = np.arange(n) / SR
        f = (150 if big else 190) * np.exp(-t * (14 if big else 20)) + 45
        ph = 2 * np.pi * np.cumsum(f) / SR
        return np.sin(ph) * np.exp(-t * (9 if big else 17)) + lp(noise(n), .5) * np.exp(-t * (40 if big else 60)) * .9

    def clang():
        n = int(.25 * SR); t = np.arange(n) / SR
        return (np.sin(2 * np.pi * 1180 * t) + .6 * np.sin(2 * np.pi * 1760 * t) + .4 * np.sin(2 * np.pi * 2630 * t)) * np.exp(-t * 22) * .35 + lp(noise(n), .7) * np.exp(-t * 70) * .4

    def whoosh(big):
        d = .4 if big else .22; n = int(d * SR); t = np.arange(n) / SR
        y = lp(noise(n), .18); y = y - lp(y, .015)
        return y * np.sin(np.pi * t / d) ** 2 * (1.8 if big else 1.2)

    def boom():
        n = int(1.6 * SR); t = np.arange(n) / SR
        ph = 2 * np.pi * np.cumsum(90 * np.exp(-t * 3) + 32) / SR
        return np.sin(ph) * np.exp(-t * 2.4) * 1.3 + lp(noise(n), .12) * np.exp(-t * 5) * .8

    def pop():
        n = int(.12 * SR); t = np.arange(n) / SR
        return np.sin(2 * np.pi * (500 + 900 * np.exp(-t * 40)) * t) * np.exp(-t * 35) * .6

    def click():
        n = int(.05 * SR); t = np.arange(n) / SR
        return lp(noise(n), .6) * np.exp(-t * 120) * .5

    def riser(d):
        n = int(d * SR); t = np.arange(n) / SR
        ph = 2 * np.pi * np.cumsum(60 + 420 * (t / d) ** 2) / SR
        return ((np.sin(ph) + .5 * np.sin(2 * ph)) * (t / d) ** 1.5 * .16 + lp(noise(n), .2) * (t / d) ** 2 * .15) * 5

    for e in json.load(open(a.events)):
        k, t, big = e.get("kind", ""), float(e["t"]), bool(e.get("big"))
        if k == "whoosh": put(t, whoosh(big), .5)
        elif k in ("hit", "hitS"): put(t, thump(False), .8)
        elif k in ("hitB", "launch"): put(t, thump(True), .95)
        elif k == "block": put(t, clang(), .8 if big else .5); put(t, thump(False), .5)
        elif k in ("land", "tick"): put(t, thump(False), .45)
        elif k in ("boom", "slam"): put(t, boom(), 1.0)
        elif k == "axe": put(t, thump(True), 1.0); put(t, whoosh(True), .6)
        elif k == "pop": put(t, pop(), .8)
        elif k == "click": put(t, click(), .8)
        elif k == "riser": put(t, riser(float(e.get("dur", 2))), 1.0)
    if a.wind:
        w = lp(noise(N), .01); w = w / (np.max(np.abs(w)) + 1e-9) * .1
        out += w * (0.7 + 0.3 * np.sin(2 * np.pi * .15 * np.arange(N) / SR))
    out = np.tanh(out * 1.1)
    out *= 0.708 / (np.max(np.abs(out)) + 1e-9)  # -3 dBFS peak
    fade = np.ones(N); k = min(N, SR // 2); fade[-k:] = np.linspace(1, 0, k); out *= fade
    with wave.open(a.out, "wb") as wf:
        wf.setnchannels(1); wf.setsampwidth(2); wf.setframerate(SR)
        wf.writeframes((out * 32767).astype(np.int16).tobytes())
    print("sfx ->", a.out)


if __name__ == "__main__":
    main()
