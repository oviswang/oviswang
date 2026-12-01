"""Procedural SFX + ambience + mix. Peaks aligned to event frames; ducked under narration."""
import numpy as np, wave, json, math
import shots
SR = 44100
rng = np.random.default_rng(7)
def env(n, a, d, shape=4.0):
    t = np.arange(n) / SR
    return np.minimum(1, t / max(a, 1e-4)) * np.exp(-np.maximum(0, t - a) * shape / max(d, 1e-4))
def noise(sec): return rng.normal(0, 1, int(sec * SR))
def lp(x, fc):
    fc = np.broadcast_to(np.asarray(fc, float), x.shape)
    a = 1 - np.exp(-2 * np.pi * fc / SR); y = np.zeros_like(x); s = 0.0
    for i in range(len(x)):
        s += a[i] * (x[i] - s); y[i] = s
    return y
def hp(x, fc): return x - lp(x, fc)
def bp(x, lo, hi): return lp(hp(x, lo), hi)
def tone(f, sec, kind="sin"):
    t = np.arange(int(sec * SR)) / SR; ph = 2 * np.pi * np.cumsum(np.broadcast_to(f, t.shape)) / SR
    return np.sin(ph) if kind == "sin" else 2 * ((ph / (2 * np.pi)) % 1) - 1
def norm(x, p=1.0): return x / (np.abs(x).max() + 1e-9) * p

S = {}
n = int(.45 * SR); sw = np.linspace(300, 3000, n) * np.concatenate([np.linspace(.6, 1, n // 2), np.linspace(1, .5, n - n // 2)])
S["whoosh"] = norm(lp(noise(.45), sw) * np.sin(np.linspace(0, np.pi, n)) ** 2, .7)
x = sum(tone(f, 1.2, "saw") for f in (196, 207.6, 293.7, 415.3)); x = lp(x, 2500) * env(len(x), .008, .9, 3)
S["sting"] = norm(x + lp(noise(1.2), 4000) * env(int(1.2 * SR), .002, .1, 6) * .6, .9)
x = tone(np.linspace(90, 38, int(.4 * SR)), .4) * env(int(.4 * SR), .002, .3, 5); S["hit"] = norm(x + hp(noise(.4), 2000) * env(int(.4 * SR), .001, .02, 6) * .5, 1)
x = sum(a * tone(880 * r, 2.0) * env(int(2 * SR), .003, 2.0 / r ** .5, 4) for r, a in ((1, 1), (2.76, .5), (5.4, .3), (8.93, .15))); S["chime"] = norm(x, .6)
x = sum(tone(f, .5) for f in (2093, 3140, 4710)) * env(int(.5 * SR), .001, .25, 6); y = np.zeros(int(.7 * SR)); y[:len(x)] += x; y[int(.12 * SR):int(.12 * SR) + len(x)] += x * .4; S["coin"] = norm(y, .5)
x = hp(noise(.5), 1500) * env(int(.5 * SR), .005, .12, 5); cr = np.zeros(int(.5 * SR)); cr[rng.integers(0, len(cr), 60)] = rng.normal(0, 1, 60)
S["strike"] = norm(x + lp(cr, 6000) * np.linspace(1, 0, len(cr)) * 2 + lp(noise(.5), 300) * env(int(.5 * SR), .08, .3, 3) * .7, .7)
x = np.zeros(int(.6 * SR))
for k in range(4): s0 = int(k * .12 * SR); m = int(.1 * SR); x[s0:s0 + m] += bp(noise(.1), 1200, 6000) * env(m, .01, .08, 4)
S["paper"] = norm(x, .5)
x = np.zeros(int(.5 * SR))
for k, f in enumerate((3200, 4100)): s0 = int(k * .09 * SR); m = int(.3 * SR); x[s0:s0 + m] += tone(f, .3) * env(m, .001, .15, 6)
S["key"] = norm(x, .45)
S["slide"] = norm(bp(noise(.8), 200, 1500) * np.sin(np.linspace(0, np.pi, int(.8 * SR))), .35)
x = lp(noise(2.0), 180) * .6
for k in range(8): s0 = int(k * .2 * SR); m = int(.08 * SR); x[s0:s0 + m] += tone(420 + 60 * (k % 2), .08) * env(m, .002, .05, 6) * 1.4
S["hooves"] = norm(x * np.linspace(.5, 1, len(x)), .6)
t = np.arange(int(.7 * SR)) / SR; cre = tone(260 + 60 * np.sin(t * 40) + rng.normal(0, 30, len(t)), .7, "saw"); S["door"] = norm(bp(cre, 300, 2500) * env(len(t), .05, .6, 2), .4)
S["puff"] = norm(lp(noise(.35), 600) * env(int(.35 * SR), .03, .25, 4), .35)
x = lp(noise(1.6), 3000) * env(int(1.6 * SR), .002, 1.2, 3) + tone(np.linspace(70, 35, int(1.6 * SR)), 1.6) * env(int(1.6 * SR), .002, .6, 4) * 1.4
S["crash"] = norm(x + hp(noise(1.6), 2500) * env(int(1.6 * SR), .05, 1.0, 3) * .8, 1)
x = tone(np.linspace(60, 40, int(2.5 * SR)), 2.5) * env(int(2.5 * SR), .01, 2.0, 3) * 1.5 + lp(noise(2.5), 900) * env(int(2.5 * SR), .005, 1.2, 4)
S["boom"] = norm(x + np.pad(S["chime"], (0, max(0, len(x) - len(S["chime"]))))[:len(x)] * .8, 1)
t = np.arange(int(6.5 * SR)) / SR; pad = sum(tone(f, 6.5) * (1 + .3 * np.sin(t * 2 + i)) for i, f in enumerate((130.8, 196, 261.6, 329.6, 392)))
S["swell"] = norm(lp(pad, 1800) * np.minimum(t / 2.5, 1) * np.minimum(1, (6.5 - t) / 2.5), .45)
t = np.arange(int(2.4 * SR)) / SR; S["wind"] = norm(lp(noise(2.4), 500 + 300 * np.sin(t * 2.3)) * np.sin(np.pi * t / 2.4), .35)
x = np.zeros(int(1.6 * SR))
for k in range(10): s0 = int(k * .15 * SR); m = int(.09 * SR); x[s0:s0 + m] += bp(noise(.09), 2500, 7000) * env(m, .005, .06, 4)
S["scribble"] = norm(x, .3)
def knocks(nk, gap, f, a=.5):
    x = np.zeros(int((nk * gap + .2) * SR))
    for k in range(nk): s0 = int(k * gap * SR); m = int(.07 * SR); x[s0:s0 + m] += lp(noise(.07), f) * env(m, .002, .05, 5)
    return norm(x, a)
S["steps"] = knocks(7, .16, 900, .5); S["tiptoe"] = knocks(5, .35, 1500, .25)
S["cloth"] = norm(bp(noise(.4), 500, 3000) * np.sin(np.linspace(0, np.pi, int(.4 * SR))) ** 2, .3)
x = tone(np.linspace(1800, 700, int(.18 * SR)), .18) * env(int(.18 * SR), .002, .12, 5); S["drip"] = norm(x, .35)
PEAK = {k: int(np.argmax(np.abs(v) > .6 * np.abs(v).max())) / SR for k, v in S.items()}
for k in ("hooves", "swell", "wind", "scribble", "steps", "tiptoe", "slide"): PEAK[k] = 0.0  # beds start at event

EXTRA = {"S13": [(.85, "coin")], "S20": [(1.6, "hit")], "S23": [(.3, "cloth"), (1.2, "cloth")], "S27": [(.6, "paper")],
         "S29": [(.6, "puff"), (1.4, "puff")], "S30": [(0, "wind")], "S33": [(.4, "drip")], "S35": [(.8, "whoosh")], "S38": [(.7, "cloth")],
         "S41": [(1.2, "chime")], "S42": [(.4, "steps"), (1.9, "door")], "S43": [(0, "wind")], "S44": [(0, "steps")], "S45": [(.8, "cloth")],
         "S49": [(.8, "chime"), (1.8, "chime")], "S50": [(.5, "cloth"), (.9, "chime")], "S52": [(0, "wind")], "S53": [(.6, "chime")], "S03": [(0, "paper")]}
def events():
    ev = []
    for s in shots.SHOTS:
        for t, name in EXTRA.get(s.id, []): ev.append((s.t0 + t, name))
    for s in shots.SHOTS:
        for t, name in s.sfx: ev.append((s.t0 + t, name))
    cuts = [s.t1 for s in shots.SHOTS[:-1]]
    busy = [t for t, _ in ev]
    for c in cuts:   # whip-pan whoosh on cuts that are not crowded
        if all(abs(c - b) > .45 for b in busy): ev.append((c, "whoosh")); busy.append(c)
    return sorted(ev)

def amb_for(scene):
    n = scene.__name__.lstrip("_")
    if n in ("lighthouse_night", "gallery", "harbor_fog", "tower_base", "door_night"): return "sea"
    if n in ("workshop",): return "work"
    if n in ("street_day",): return "street"
    return "room"

def build(total=120.0):
    N = int(total * SR)
    v = wave.open("../audio/narration.wav"); vo = np.frombuffer(v.readframes(v.getnframes()), np.int16).astype(np.float32) / 32768
    vo = np.interp(np.arange(N) / SR, np.arange(len(vo)) / v.getframerate(), vo); vo = norm(vo, .85)
    fx = np.zeros(N); amb = np.zeros(N)
    ev = events()
    for t, name in ev:
        x = S[name]; s0 = int((t - PEAK[name]) * SR)
        a, b = max(0, s0), min(N, s0 + len(x)); fx[a:b] += x[a - s0:b - s0]
    # ambience per shot with 0.25s crossfades
    base = {"sea": lp(noise(total), 400) * .5 + bp(noise(total), 800, 2500) * .08 * (1 + np.sin(np.arange(N) / SR * .7)),
            "room": lp(noise(total), 250) * .25, "work": lp(noise(total), 300) * .3, "street": lp(noise(total), 600) * .25}
    for k in base: base[k] = norm(base[k], 1)
    # street birds / workshop fire crackle sprinkles
    for _ in range(60):
        p = int(rng.uniform(0, total - .2) * SR); m = int(.12 * SR)
        base["street"][p:p + m] += tone(np.linspace(3000, 4200, m), .12) * env(m, .01, .1, 4) * .6
        q = int(rng.uniform(0, total - .1) * SR); base["work"][q:q + 200] += rng.normal(0, 1, 200) * .8
    for s in shots.SHOTS:
        a, b = int(s.t0 * SR), int(s.t1 * SR); k = amb_for(s.scene)
        seg = base[k][a:b].copy(); f = int(.25 * SR)
        seg[:f] *= np.linspace(0, 1, f); seg[-f:] *= np.linspace(1, 0, f)
        amb[a:b] += seg
    # music pad: low minor drone during the crisis, warm major after the match (93.6 s)
    t = np.arange(N) / SR
    minor = sum(tone(f, total) for f in (110, 130.8, 164.8)) ; major = sum(tone(f, total) for f in (130.8, 164.8, 196, 261.6))
    wm = np.clip((t - 30) / 4, 0, 1) * np.clip((93 - t) / 2, 0, 1); wM = np.clip((t - 93.6) / 3, 0, 1) * np.clip((120 - t) / 3, 0, 1)
    music = lp(minor * wm * .5 + major * wM * .7, 900)
    music = norm(music, 1)
    # duck everything but voice under narration
    ve = np.abs(vo); ve = lp(ve[::32], 8)[np.minimum(np.arange(N) // 32, len(ve[::32]) - 1)]
    duck = 1 - .5 * np.clip(ve / (ve.max() * .25), 0, 1)
    mix = vo + fx * .30 * duck + amb * .05 * duck + music * .07 * duck
    mix = np.tanh(mix * 1.1) / np.tanh(1.1)
    mix = norm(mix, .95)
    out = (np.stack([mix, mix], 1) * 32767).astype(np.int16)
    with wave.open("../audio/final_mix.wav", "wb") as w:
        w.setnchannels(2); w.setsampwidth(2); w.setframerate(SR); w.writeframes(out.tobytes())
    return ev
if __name__ == "__main__":
    ev = build()
    print("events", len(ev), "per10s", round(len(ev) / 12, 1))
    from collections import Counter; print(Counter(n for _, n in ev))
