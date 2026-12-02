"""Mix VO + synthesized SFX + music bed for bandit01v3, timed from the scene timelines."""
import sys, json, numpy as np, soundfile as sf
from scipy.signal import butter, sosfilt, resample_poly
sys.argv = ["x"]
import level as b

SR = 48000
N = int((b.TOTAL + 0.5) * SR)
rng = np.random.default_rng(3)
def tt(d): return np.arange(int(d * SR)) / SR
def lp(x, f): return sosfilt(butter(4, f, "low", fs=SR, output="sos"), x)
def hp(x, f): return sosfilt(butter(4, f, "high", fs=SR, output="sos"), x)
def bp(x, a, c): return sosfilt(butter(2, [a, c], "band", fs=SR, output="sos"), x)
def env(d, a=0.003, r=None):
    t = tt(d); e = np.minimum(1, t / max(a, 1e-4))
    return e * (np.exp(-t / r) if r else np.ones_like(t))

# ---------- sound effects ----------
def click():
    d = 0.018; x = hp(rng.standard_normal(int(d * SR)), 2500) * env(d, 0.0005, 0.004)
    return x * rng.uniform(0.25, 0.4) + np.sin(2 * np.pi * rng.uniform(1800, 2600) * tt(d)) * env(d, 0.0003, 0.002) * 0.1
def keypress():
    return np.concatenate([click() * 2.2, np.zeros(int(0.05 * SR)), click() * 1.4])
def whoosh(d=0.45):
    n = rng.standard_normal(int(d * SR)); t = tt(d)
    e = np.sin(np.pi * t / d) ** 2
    return bp(n, 300, 4000) * e * 0.35
def boom(d=0.9):
    t = tt(d); f = 40 + 90 * np.exp(-t * 9)
    ph = 2 * np.pi * np.cumsum(f) / SR
    return (np.sin(ph) * np.exp(-t * 4) + lp(rng.standard_normal(len(t)), 900) * np.exp(-t * 30) * 0.6) * 0.9
def hit():
    d = 0.35; t = tt(d); ph = 2 * np.pi * np.cumsum(70 + 80 * np.exp(-t * 25)) / SR
    return np.sin(ph) * np.exp(-t * 10) * 0.75 + hp(rng.standard_normal(len(t)), 3000) * np.exp(-t * 60) * 0.25
def glitch(d=0.22):
    out = np.zeros(int(d * SR)); i = 0
    while i < len(out):
        L = int(rng.uniform(0.008, 0.03) * SR); f = rng.uniform(150, 2400)
        seg = np.sign(np.sin(2 * np.pi * f * tt(L / SR))) * rng.uniform(0.1, 0.3)
        if rng.random() < 0.35: seg = rng.standard_normal(L) * 0.25
        m = min(len(seg), len(out) - i); out[i:i + m] = seg[:m]; i += L
    q = np.round(out * 6) / 6
    return lp(q, 6000) * 0.8
def buzz():
    d = 0.32; t = tt(d)
    x = np.sign(np.sin(2 * np.pi * 98 * t)) + np.sign(np.sin(2 * np.pi * 103.5 * t))
    return lp(x, 1800) * env(d, 0.004, 0.18) * 0.32 + hit() [:len(t)] * 0.5
def chime():
    out = np.zeros(int(1.4 * SR))
    for k, (f, st) in enumerate([(659.25, 0), (987.77, 0.09), (1318.5, 0.18)]):
        t = tt(1.1); s = (np.sin(2 * np.pi * f * t) + 0.3 * np.sin(4 * np.pi * f * t)) * np.exp(-t * 4.5)
        i = int(st * SR); out[i:i + len(s)] += s * 0.22
    # cheap room
    for dl, g in [(0.071, 0.35), (0.113, 0.25), (0.167, 0.18)]:
        i = int(dl * SR); out[i:] += out[:-i] * g
    return out
def tick():
    d = 0.03; return np.sin(2 * np.pi * 2300 * tt(d)) * env(d, 0.0005, 0.006) * 0.3
def pop():
    d = 0.08; t = tt(d); ph = 2 * np.pi * np.cumsum(500 + 700 * t / d) / SR
    return np.sin(ph) * env(d, 0.002, 0.03) * 0.3
def freeze():
    d = 1.6; t = tt(d); ph = 2 * np.pi * np.cumsum(110 * np.exp(-t * 1.6) + 30) / SR
    return (np.sin(ph) + 0.4 * np.sin(2 * ph)) * np.exp(-t * 1.5) * 0.45

sfx = np.zeros(N)
def put(sig, at, gain=1.0):
    i = int(at * SR)
    if i >= N: return
    e = min(N, i + len(sig)); sfx[i:e] += sig[:e - i] * gain

O = b.OFF
# scene transitions
for n, off in O.items():
    if off > 0: put(whoosh(), off - 0.2, 0.9); put(glitch(0.16), off, 0.8)
# hook
put(boom(), 0.05, 1.0); put(hit(), O["hook"] + 0.9, 0.9); put(hit(), O["hook"] + 1.15, 0.8)
put(glitch(), 0.15, 0.9); put(glitch(), 1.75, 0.9); put(pop(), 2.3, 0.8)
# terminal typing
def term_clicks(term, off):
    for (st, kind, p, dur) in term.ev:
        if kind in ("cmd", "typ"):
            text = p[1] if kind == "cmd" else p
            for i in range(len(text)): put(click(), off + st + (i / max(len(text), 1)) * dur)
            if kind == "cmd": put(click() * 1.6, off + st + dur + 0.12)  # enter
term_clicks(b.T, O["story"]); term_clicks(b.F, O["fix"])
M = b.T.marks; so = O["story"]
put(freeze(), so + M["hang"], 1.0)
for k in range(1, int(M["ctrlc"] - M["hang"]) + 1): put(tick(), so + M["hang"] + k, 1.0)
put(glitch(0.12), so + M["echo"], 0.9)
put(keypress(), so + M["ctrlc"] + 0.35, 1.0)
for i in range(4): put(pop(), so + b.SC[f"s{i+2}"], 0.5)
# how I figured it out
go = O["figure"]
term_clicks(b.G, go); put(pop(), go + b.G2, 0.9); put(chime() * 0.5, go + b.G2, 0.6)
put(glitch(0.12), go + b.G3, 0.8)
for i in range(3): put(pop(), go + b.G3 + 0.1 + i * 0.3, 0.8)
put(whoosh(0.3), go + b.G3 + 2.0, 0.7); put(pop(), go + b.G3 + 2.6, 0.7)
# wrong
xo = O["wrong"]
for st in b.XS:
    put(whoosh(0.3), xo + st, 0.6)
    L = 7
    for i in range(L): put(click(), xo + st + 0.3 + i * 0.6 / L)
    put(buzz(), xo + st + 1.1, 1.0)
# fix
fo = O["fix"]
put(chime(), fo + b.F.marks["out"], 1.0); put(hit(), fo + b.F.marks["out"] + 0.8, 0.7); put(pop(), fo + b.F3, 0.7)
# rule
ro = O["rule"]
for i in range(4): put(hit(), ro + 0.6 + i * 0.35, 0.7)
put(boom(0.7), ro + b.R2, 0.6)

# ---------- voiceover ----------
vo = np.zeros(N)
meta = json.load(open("/home/claude/otw/vo/meta.json"))
for scene, cues in b.CUE.items():
    for lt, key in cues:
        a, sr = sf.read(f"/home/claude/otw/vo/{key}.wav")
        a = resample_poly(a, SR, sr); a = a / (np.abs(a).max() + 1e-9) * 0.85
        a = lp(hp(a, 80), 12000)
        i = int((O[scene] + lt) * SR); e = min(N, i + len(a)); vo[i:e] += a[:e - i]

# ---------- music bed (darksynth, arranged to the story) ----------
import music
hs, he = so + M["hang"], so + M["ctrlc"] + 0.4
fig = O["figure"]; G3 = fig + b.G3
arr = {
    "pad":   [(0, 0.6), (O["story"], 0.8), (hs, 0.35), (he, 0.8), (O["rule"] + b.RULE_D - 2.5, 0.0)],
    "arp":   [(0, 0.5), (O["story"], 0.0), (he, 1.0), (fig, 0.6), (O["fix"], 1.0), (O["rule"] + b.RULE_D - 2.5, 0.0)],
    "kick":  [(0, 0.0), (O["story"], 1.0), (hs, 0.0), (he, 1.0), (fig, 0.0), (G3, 1.0), (O["rule"] + b.RULE_D - 2.0, 0.0)],
    "clap":  [(0, 0.0), (he, 1.0), (fig, 0.0), (G3, 1.0), (O["rule"] + b.RULE_D - 2.0, 0.0)],
    "hats":  [(0, 0.0), (O["story"], 0.7), (hs, 0.0), (he, 1.0), (O["rule"] + b.RULE_D - 2.0, 0.0)],
    "bass":  [(0, 0.0), (O["story"], 1.0), (hs, 0.0), (he, 1.0), (O["rule"] + b.RULE_D - 2.0, 0.0)],
    "drone": [(0, 0.0), (hs, 1.0), (he, 0.0)],
}
mus = music.make(b.TOTAL, arr)[:, :N]
if mus.shape[1] < N: mus = np.pad(mus, ((0, 0), (0, N - mus.shape[1])))
for at in [O["story"] - 1.6, he - 1.4, G3 - 1.6, O["fix"] - 1.6]:
    r = music.riser(1.6); i0 = int(at * SR); e = min(N, i0 + len(r))
    if i0 >= 0: mus[:, i0:e] += r[:e - i0] * 0.5
ve = np.abs(vo); win = int(0.3 * SR)
ve = np.convolve(ve, np.ones(win) / win, mode="same"); ve = np.clip(ve / 0.04, 0, 1)
duck = 1 - 0.8 * ve
end_fade = np.ones(N); ef = int(1.5 * SR); end_fade[-ef:] = np.linspace(1, 0, ef)
fg = vo * 1.0 + sfx * 0.55 * (1 - 0.3 * ve)
mix = np.stack([fg, fg]) + mus * 0.27 * duck * end_fade
mix = np.tanh(mix * 1.1) / np.tanh(1.1)
mix = mix / np.abs(mix).max() * 0.95
sf.write("/home/claude/otw/build/v3_mix.wav", mix.T, SR)
np.save("build/stem_vo.npy", vo.astype(np.float32)); np.save("build/stem_mus.npy", (mus * 0.27 * duck * end_fade).mean(0).astype(np.float32))
print("audio", N / SR)
