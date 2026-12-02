"""Darksynth bed, 110 bpm, A minor (Am F C G). Returns stereo (2, N) at SR, arranged by section envelopes."""
import numpy as np
from scipy.signal import butter, sosfilt, fftconvolve

SR = 48000
rng = np.random.default_rng(11)
def tt(d): return np.arange(int(d * SR)) / SR
def lp(x, f, o=2): return sosfilt(butter(o, f, "low", fs=SR, output="sos"), x)
def hp(x, f, o=2): return sosfilt(butter(o, f, "high", fs=SR, output="sos"), x)
def bp(x, a, c): return sosfilt(butter(2, [a, c], "band", fs=SR, output="sos"), x)
def mtof(m): return 440 * 2 ** ((m - 69) / 12)
def saw(f, t, ph=0.0): return 2 * ((f * t + ph) % 1) - 1

BPM = 110; BEAT = 60 / BPM; S16 = BEAT / 4; BAR = BEAT * 4
CH = [[57, 60, 64], [53, 57, 60], [48, 52, 55], [55, 59, 62]]  # Am F C G (midi)

def add(buf, sig, at):
    i = int(at * SR)
    if i >= buf.shape[-1] or i < 0: return
    e = min(buf.shape[-1], i + sig.shape[-1]); buf[..., i:e] += sig[..., :e - i]

def kick():
    d = 0.45; t = tt(d); f = 45 + 110 * np.exp(-t * 28)
    s = np.sin(2 * np.pi * np.cumsum(f) / SR) * np.exp(-t * 6.5)
    s += hp(rng.standard_normal(len(t)), 3000) * np.exp(-t * 200) * 0.3
    return np.tanh(s * 1.6)
def clap():
    d = 0.3; t = tt(d); n = rng.standard_normal(len(t))
    e = np.exp(-t * 18)
    for k in (0.008, 0.017, 0.026): e[:int(k * SR)] *= 0.6
    return bp(n, 900, 5000) * e * 0.9
def hat(open_=False):
    d = 0.22 if open_ else 0.045; t = tt(d)
    return hp(rng.standard_normal(len(t)), 7500, 4) * np.exp(-t * (14 if open_ else 90))
def pluck(f, d=0.22):
    t = tt(d)
    s = 0.5 * saw(f, t) + 0.5 * saw(f * 1.006, t, 0.3) + 0.25 * np.sign(np.sin(2 * np.pi * f * 0.5 * t))
    cut = 600 + 4500 * np.exp(-t * 18)
    # time-varying lowpass via short blocks
    out = np.zeros_like(s); B = 512
    for i in range(0, len(s), B):
        out[i:i + B] = lp(s[max(0, i - 2048):i + B], min(cut[i], 20000))[-len(s[i:i + B]):]
    return out * np.exp(-t * 9)
def bassnote(f, d):
    t = tt(d); s = saw(f, t) + saw(f * 0.997, t, 0.5) + 0.8 * np.sin(2 * np.pi * f / 2 * t)
    s = lp(s, 380, 4) * np.minimum(1, t / 0.005) * np.minimum(1, (d - t) / 0.02)
    return np.tanh(s * 1.4) * 0.8
def pad_chord(notes, d):
    t = tt(d); L = np.zeros_like(t); R = np.zeros_like(t)
    for m in notes:
        f = mtof(m)
        for k, det in enumerate([-0.011, -0.004, 0.0, 0.005, 0.012]):
            ph = rng.random()
            v = saw(f * (1 + det), t, ph)
            (L if k % 2 else R)[:] += v; (R if k % 2 else L)[:] += v * 0.5
    env = np.minimum(1, t / 0.8) * np.minimum(1, (d - t) / 0.4)
    return np.stack([lp(L, 1800), lp(R, 1800)]) * env * 0.05

def reverb(x, secs=2.4, wet=0.35):
    t = tt(secs)
    irL = rng.standard_normal(len(t)) * np.exp(-t * 3.2); irR = rng.standard_normal(len(t)) * np.exp(-t * 3.2)
    irL = lp(irL, 6000); irR = lp(irR, 6000)
    yL = fftconvolve(x[0], irL)[:x.shape[1]]; yR = fftconvolve(x[1], irR)[:x.shape[1]]
    y = np.stack([yL, yR]); y /= (np.abs(y).max() + 1e-9) / (np.abs(x).max() + 1e-9)
    return x * (1 - wet) + y * wet
def pingpong(x, delay, fb=0.45, n=5):
    out = np.stack([x.copy(), x.copy()]); d = int(delay * SR)
    for k in range(1, n + 1):
        ch = k % 2; g = fb ** k
        out[ch, d * k:] += x[:len(x) - d * k] * g
    return out

def envelope(N, points, fade=0.25):
    """points: list of (time, value) step changes, smoothed by `fade` seconds."""
    g = np.zeros(N); pts = sorted(points)
    for i, (t0, v) in enumerate(pts):
        t1 = pts[i + 1][0] if i + 1 < len(pts) else N / SR
        g[int(t0 * SR):int(t1 * SR)] = v
    w = max(1, int(fade * SR)); k = np.ones(w) / w
    return np.convolve(g, k, mode="same")

def make(total, arr):
    """arr: dict element -> list of (time, gain) points."""
    N = int((total + 0.5) * SR)
    drums = np.zeros(N); clapb = np.zeros(N); hats = np.zeros(N); bass = np.zeros(N); arp = np.zeros(N)
    pads = np.zeros((2, N)); side = np.ones(N)
    K, C, Hc, Ho = kick(), clap(), hat(), hat(True)
    nb = int(total / BAR) + 2
    for b in range(nb):
        t0 = b * BAR; ch = CH[b % 4]
        add(pads, pad_chord([m - 12 for m in ch] + [ch[0]], BAR + 0.4), t0)
        root = mtof(ch[0] - 24)
        for s in range(16):
            ts = t0 + s * S16
            if s % 4 == 0:
                add(drums, K, ts)
                i = int(ts * SR); L = int(0.28 * SR)
                if i < N: side[i:i + L] = np.minimum(side[i:i + L], 0.25 + 0.75 * (np.arange(min(L, N - i)) / L) ** 0.6)
            if s in (4, 12): add(clapb, C, ts)
            if s % 4 == 2: add(hats, Ho * 0.35, ts)
            else: add(hats, Hc * (0.22 if s % 2 else 0.14) * rng.uniform(0.8, 1.1), ts)
            if s % 2 == 0 or s in (3, 11):
                add(bass, bassnote(root * (2 if s in (6, 14) else 1), S16 * 1.8), ts)
            notes = ch + [ch[0] + 12]
            pat = [0, 1, 2, 3, 2, 1, 0, 2, 3, 2, 1, 3, 2, 3, 1, 2]
            add(arp, pluck(mtof(notes[pat[s]] + 12), 0.2) * (1.0 if s % 4 == 0 else 0.7), ts)
    arpS = reverb(pingpong(arp, S16 * 3), wet=0.3)
    pads = reverb(pads, wet=0.45)
    # riser bank for transitions handled by caller; sidechain pumping on bass/pads
    E = {k: envelope(N, v) for k, v in arr.items()}
    mono = drums * 0.9 * E["kick"] + clapb * 0.45 * E["clap"] + hats * 0.6 * E["hats"] + bass * 0.55 * side * E["bass"]
    st = np.stack([mono, mono])
    st += arpS * 0.22 * E["arp"] + pads * side * 1.1 * E["pad"]
    # sub drone for the freeze moments
    t = np.arange(N) / SR
    drone = (np.sin(2 * np.pi * 55 * t) + 0.3 * np.sin(2 * np.pi * 82.4 * t)) * 0.12 * E["drone"]
    st += np.stack([drone, drone])
    return st

def riser(d=1.6):
    t = tt(d); n = rng.standard_normal(len(t))
    out = np.zeros_like(n); B = 1024
    for i in range(0, len(n), B):
        f = 300 + 7000 * (i / len(n)) ** 2
        out[i:i + B] = bp(n[max(0, i - 4096):i + B], f * 0.7, min(f * 1.4, 20000))[-len(n[i:i + B]):]
    return out * (t / d) ** 2 * 0.5
