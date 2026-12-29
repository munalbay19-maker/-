"""python audio.py <voice dir> <out.wav>  Every sound except the narrator is synthesised here."""
import json, os, sys, wave
import numpy as np
from scipy.signal import butter, sosfilt, resample_poly, fftconvolve
import pyloudnorm as pyln
here = os.path.dirname(os.path.abspath(__file__)); SR = 48000; rng = np.random.default_rng(7)
TL = json.load(open(f"{here}/timeline.json")); CUE = json.load(open(f"{here}/cues.json")); N = int((TL["total"] + .02) * SR)
S = {s["scene"]: s for s in TL["shots"]}; mus, sfx, vox = (np.zeros((N, 2)) for _ in range(3))
def T(d): return np.arange(int(d * SR)) / SR
def filt(x, kind, f, o=2): return sosfilt(butter(o, f, kind, fs=SR, output="sos"), x)
def noise(d): return rng.standard_normal(int(d * SR))
def add(bus, x, t, g=1., pan=0.):
    i = int(t * SR); x = x[:max(0, N - i)]; bus[i:i + len(x), 0] += x * g * np.sqrt((1 - pan) / 2) * 1.414; bus[i:i + len(x), 1] += x * g * np.sqrt((1 + pan) / 2) * 1.414
def env(d, a=.01, r=.1):
    t = T(d); return np.clip(t / a, 0, 1) * np.clip((d - t) / r, 0, 1)
def pluck(f, d=1.2, bright=.5):  # dombyra-like string, Karplus-Strong
    n = int(SR / f); b = filt(rng.uniform(-1, 1, n * 3), "low", 2500 + 5000 * bright)[-n:]; out = np.empty(int(d * SR)); L = len(out); k = 0
    while k < L:
        m = min(n, L - k); out[k:k + m] = b[:m]; b = .996 * (.5 * b + .5 * np.roll(b, 1)); k += n
    return out * env(d, .001, .15) / (np.abs(out).max() + 1e-9)
def kick(f=52): t = T(.3); return np.sin(2 * np.pi * (f * t + 9 * (1 - np.exp(-t * 30)) / 3)) * np.exp(-t * 13)
def whoosh(d=.5, lo=300, hi=3500):
    x = noise(d); t = T(d); k = np.sin(np.pi * t / d) ** 2; return (filt(x, "band", [lo, lo * 3]) * (1 - t / d) + filt(x, "band", [hi / 2, hi]) * t / d) * k * .6
def bell(fs, d, dec): t = T(d); return sum(np.sin(2 * np.pi * f * t) * np.exp(-t * dec * (1 + i * .5)) / (1 + i) for i, f in enumerate(fs))

# ---- music: a small dombyra riff over bass and shaker, A minor pentatonic, 112 bpm
bpm = 112; b = 60 / bpm; root = 110.0; pent = [0, 3, 5, 7, 10, 12, 15, 17, 19]; prog = [0, 0, -4, -2]
riff = [(0, 5), (.5, 3), (.75, 4), (1, 5), (1.5, 6), (2, 5), (2.5, 3), (3, 4), (3.25, 3), (3.5, 2)]; alt = [(0, 5), (.5, 6), (1, 7), (1.5, 6), (2, 5), (2.5, 4), (3, 3), (3.5, 5)]
bar = 0; end = S["sunset"]["start"]; t = 0
while t < TL["total"]:
    calm = t >= end - .3; sh = prog[bar % 4]
    for q, n in (alt if bar % 4 == 3 else riff):
        if calm and q % 1: continue
        add(mus, pluck(root * 2 ** ((pent[n] + sh) / 12) * (2 if n < 2 else 1), 1.1, .35), t + q * b, .5, .25)
        if not q % 1: add(mus, pluck(root * 2 ** (sh / 12), 1.0, .3), t + q * b, .3, -.2)
    for q in (0, 1.5, 2, 3.5) if not calm else (0,):
        x = T(b * .9); f = root / 2 * 2 ** (sh / 12); add(mus, (np.sin(2 * np.pi * f * x) + .3 * np.sin(4 * np.pi * f * x)) * env(b * .9, .01, .2), t + q * b, .5)
    if not calm:
        for q in (0, 2): add(mus, kick(), t + q * b, .8)
        for k in range(8): x = filt(noise(.05), "high", 7000) * np.exp(-T(.05) * 70); add(mus, x, t + k * b / 2, .16 if k % 2 else .09, .4)
        for q in (1, 3): x = filt(noise(.12), "band", [900, 3000]) * np.exp(-T(.12) * 40); add(mus, x, t + q * b, .3, -.1)
    chord = [0, 3, 7]; x = T(4 * b + .4); pad = sum(np.sin(2 * np.pi * root * 2 * 2 ** ((c + sh) / 12) * x * (1 + dt)) for c in chord for dt in (-.002, .002)); add(mus, pad * env(len(x) / SR, .4, .5), t, .05 if calm else .025)
    t += 4 * b; bar += 1

# ---- sound effects, per shot
for i, s in enumerate(TL["shots"]):
    if i: add(sfx, kick(46), s["start"], .55); add(sfx, whoosh(.42), s["start"] - .26, .42)
s = S["crowd"]; x = noise(s["dur"] + .3); cr = sum(filt(x if k == 0 else noise(s["dur"] + .3), "band", [f, f * 1.25]) * (1 + .5 * np.sin(2 * np.pi * r * T(s["dur"] + .3))) for k, (f, r) in enumerate([(420, 2.1), (700, 3.3), (1050, 2.7), (1600, 3.9), (2500, 4.7)])); add(sfx, cr * env(s["dur"] + .3, .15, .5), 0, .22)
s, c = S["tea"], CUE["tea"]; o = s["start"]
add(sfx, bell([1318, 2637], .5, 9), o + c["sign"], .12)
d = c["boil"] + .22 - c["pour"]; x = filt(noise(d), "band", [500, 2600]) * (1 + .6 * filt(noise(d), "low", 14) * 6); add(sfx, x * env(d, .08, .15), o + c["pour"], .16)
for k in range(46):
    tt = c["boil"] - .4 + rng.uniform(0, c["freeze"] - c["boil"] + .35); f = rng.uniform(220, 620); y = T(.07); add(sfx, np.sin(2 * np.pi * f * (1 + 3 * y) * y) * np.exp(-y * 45), o + tt, .16, rng.uniform(-.5, .5))
for k in range(26): f = rng.uniform(2400, 7800); add(sfx, bell([f, f * 1.51], .35, 16), o + c["freeze"] + abs(rng.normal(0, .16)), .07, rng.uniform(-.6, .6))
add(sfx, filt(noise(.35), "high", 3000) * np.exp(-T(.35) * 14), o + c["freeze"], .3)
s, c = S["xray"], CUE["xray"]; o = s["start"]; y = T(.4); add(sfx, np.sign(np.sin(2 * np.pi * 95 * y)) * filt(noise(.4), "band", [1500, 7000]) * np.exp(-y * 9), o + c["flash"], .3)
tt = 0
while tt < s["dur"]: add(sfx, filt(noise(.006), "high", 1500), o + tt, .13 if tt > c["flash"] else .1, rng.uniform(-.7, .7)); tt += rng.exponential(.045 if tt > c["flash"] else .16)
y = T(s["dur"] - c["flash"]); add(sfx, (np.sin(2 * np.pi * 110 * y) + .5 * np.sin(2 * np.pi * 221 * y)) * (1 + .5 * np.sin(2 * np.pi * 7 * y)) * env(len(y) / SR, .1, .2), o + c["flash"], .02)
s = S["cave"]; o = s["start"]; add(sfx, whoosh(2.4, 120, 1400), o + .3, .4); x = filt(noise(s["dur"]), "low", 160); add(sfx, x * env(s["dur"], .8, .4), o, .22)
for k in range(5): add(sfx, bell([1975 + 180 * k, 3950], .9, 5), o + 2.1 + k * .22, .035, -.5 + .25 * k)
s, c = S["oxygen"], CUE.get("oxygen", {}); o = s["start"]; y = T(s["dur"]); add(sfx, (np.sin(2 * np.pi * 72 * y) + .5 * np.sin(2 * np.pi * 144.6 * y) + .25 * filt(noise(s["dur"]), "band", [300, 900])) * env(s["dur"], .3, .3), o, .07)
for k in range(9): y = T(.12); f = 500 + 60 * k; add(sfx, np.sin(2 * np.pi * (f * y + 1500 * y * y)) * np.exp(-y * 28), o + 1.1 + k * .42, .13, rng.uniform(-.1, .7))
s = S["water"]; o = s["start"]; y = T(s["dur"]); add(sfx, (np.sign(np.sin(2 * np.pi * 58 * y)) * .3 + filt(noise(s["dur"]), "band", [700, 1900]) * .5) * (1 + .4 * np.sin(2 * np.pi * 21 * y)) * env(s["dur"], .1, .2), o, .07, -.4)
for k in range(10): y = T(.16); f = rng.uniform(260, 420); add(sfx, np.sin(2 * np.pi * (f * y + 1700 * y * y)) * np.exp(-y * 20), o + .15 + k * .24, .22, .4)
s, c = S["food"], CUE["food"]; o = s["start"]; add(sfx, bell([1180, 2790, 4430, 6120], 1.6, 3.2), o + c["lift"], .13); add(sfx, whoosh(.5, 400, 4000), o + c["lift"], .35)
tt = c["lift"] + .6
while tt < s["dur"] - .3:
    for k in range(3): y = T(.028); add(sfx, np.sin(2 * np.pi * 4500 * y) * np.sin(np.pi * y / .028) ** 2, o + tt + k * .042, .055, rng.uniform(-.7, .7))
    tt += rng.uniform(.14, .34)
y = T(.35); add(sfx, np.sin(2 * np.pi * (300 * y + 900 * y * y)) * np.exp(-y * 7), o + s["dur"] - .75, .22)
s, c = S["pipe"], CUE["pipe"]; o = s["start"]; add(sfx, kick(60), o + c["burst"], 1.); add(sfx, filt(noise(.4), "low", 2500) * np.exp(-T(.4) * 11), o + c["burst"], .6)
d = s["dur"] - c["burst"]; add(sfx, filt(noise(d), "band", [900, 6500]) * env(d, .02, .2), o + c["burst"], .1, -.4); tt = c["burst"] + .15
while tt < s["dur"] - .2: y = T(.2); add(sfx, np.sin(2 * np.pi * 740 * y) * env(.2, .01, .05), o + tt, .055, .5); y = T(.2); add(sfx, np.sin(2 * np.pi * 555 * y) * env(.2, .01, .05), o + tt + .22, .055, .5); tt += .698
for k in range(2): y = T(.42); add(sfx, np.sin(2 * np.pi * 425 * y) * env(.42, .02, .04), o + c["call"] + .1 + k * 1.1, .07)
s = S["sunset"]; o = s["start"]; x = filt(noise(s["dur"]), "band", [180, 700]) * (1 + .5 * np.sin(2 * np.pi * .35 * T(s["dur"]))); add(sfx, x * env(s["dur"], .8, 1.), o, .09)
add(sfx, bell([1568, 3136, 4704], 1.8, 3), o + 1.0, .05); add(sfx, bell([2093, 4186], 1.6, 3), o + s["dur"] - 1.6, .05)

# ---- narrator: resample, clean up, gentle compression
for s in TL["shots"]:
    w = wave.open(f"{sys.argv[1]}/{s['scene']}.wav"); x = np.frombuffer(w.readframes(w.getnframes()), np.int16) / 32768; x = resample_poly(x, 320, 147) if w.getframerate() == 22050 else x
    x = filt(x, "high", 85); x = x + .35 * filt(x, "high", 3200) + .12 * filt(x, "band", [120, 260]); e = np.sqrt(np.maximum(sosfilt(butter(1, 12, "low", fs=SR, output="sos"), x * x), 1e-8)); x = x * np.minimum(1, (.09 / e) ** .45); add(vox, x, s["voice"])
ir = rng.standard_normal(int(.9 * SR)) * np.exp(-T(.9) * 7); ir = filt(ir, "band", [250, 5000]); wet = np.stack([fftconvolve(sfx[:, k] * .5 + mus[:, k] * .25, ir)[:N] for k in (0, 1)], 1); wet *= .10 / (np.abs(wet).max() + 1e-9) * 1.5
M = pyln.Meter(SR)
def level(x, l): return x * 10 ** ((l - M.integrated_loudness(x)) / 20)
vox = level(vox, -15.5); mus = level(mus, -25); sfx = level(sfx + wet, -25)
duck = np.sqrt(np.maximum(sosfilt(butter(1, 4, "low", fs=SR, output="sos"), (vox ** 2).sum(1)), 0)); duck = 1 / (1 + 5 * duck)[:, None]
mix = vox + mus * duck * 1.25 + sfx * (.35 + .65 * duck); f = int(.9 * SR); mix[-f:] *= np.linspace(1, 0, f)[:, None] ** 1.2
for _ in range(3): mix = level(mix, -14); mix = np.where(np.abs(mix) > .7, np.sign(mix) * (.7 + .17 * np.tanh((np.abs(mix) - .7) / .17)), mix)
print("LUFS", round(M.integrated_loudness(mix), 2), "peak dB", round(20 * np.log10(np.abs(mix).max()), 2), "dur", N / SR)
o = wave.open(sys.argv[2], "wb"); o.setnchannels(2); o.setsampwidth(2); o.setframerate(SR); o.writeframes((np.clip(mix, -1, 1) * 32767).astype(np.int16).tobytes()); o.close()
