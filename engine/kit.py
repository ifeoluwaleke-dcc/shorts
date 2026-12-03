"""Reusable scene kit for @zekkenjun shorts: script-driven scenes, VO, SFX, music, render + mux."""
import sys, os, json, subprocess, numpy as np, soundfile as sf
from scipy.signal import butter, sosfilt, resample_poly
from render import *
from fx import *
import music

BASE = ROOT  # repo root; build/ and build/vo_<slug>/ live here
TTS_DIR = os.environ.get("TTS_DIR", "/home/claude/tts")
HOST = "[server]"   # never show the real game host

# ---------------- voiceover ----------------
def vo_build(lines, slug, voice="am_michael", speed=1.08):
    d = f"{BASE}/build/vo_{slug}"; os.makedirs(d, exist_ok=True)
    mp = f"{d}/meta.json"; meta = json.load(open(mp)) if os.path.exists(mp) else {}
    k = None
    for key, text in lines.items():
        if meta.get(key, {}).get("text") == text and os.path.exists(f"{d}/{key}.wav"): continue
        if k is None:
            from kokoro_onnx import Kokoro
            k = Kokoro(f"{TTS_DIR}/kokoro-v1.0.onnx", f"{TTS_DIR}/voices-v1.0.bin")
        a, sr = k.create(text, voice=voice, speed=speed, lang="en-us")
        sf.write(f"{d}/{key}.wav", a, sr); meta[key] = {"text": text, "dur": len(a) / sr}
    json.dump(meta, open(mp, "w"), indent=1)
    return {kk: meta[kk]["dur"] for kk in lines}, d

# ---------------- shared drawing ----------------
def finish(im, t, glitch_in=True, extra_glitch=0.0, flash_k=0.0, flash_col=(255, 255, 255)):
    g = (1 - prog(t, 0, 0.18)) if glitch_in else 0
    im = glitch(im, max(g, extra_glitch), t)
    im = flash(im, flash_k, flash_col)
    scanlines(im); grain(im, t)
    return im

def narrate(im, text, t, t_in, t_out=None, y=330, size=50):
    """Word-by-word pop caption. `word` tokens render as green code chips."""
    if t < t_in or (t_out is not None and t >= t_out): return
    d = ImageDraw.Draw(im); fu = font(F_UI, size); fm = font(F_MONO_B, size)
    rows, row, rw = [], [], 0
    for w in text.split(" "):
        code = w.startswith("`"); s = w.strip("`"); f = fm if code else fu
        ww = d.textlength(s, font=f) + (28 if code else 0)
        if rw + ww > 940 and row: rows.append((row, rw)); row, rw = [], 0
        row.append((s, code, ww)); rw += ww + 16
    rows.append((row, rw)); idx = 0
    for r, (row, rw) in enumerate(rows):
        x = (W - (rw - 16)) / 2; yy = y + r * (size + 22)
        for s, code, ww in row:
            k = ease_out(prog(t, t_in + idx * 0.06, 0.22)); idx += 1
            if k > 0:
                dy = (1 - k) * 22
                if code:
                    d.rounded_rectangle([x, yy + dy - 4, x + ww, yy + dy + size + 10], 10, fill=mix(BG, GREEN, k))
                    d.text((x + 14, yy + dy), s, font=fm, fill=BG)
                else:
                    d.text((x, yy + dy), s, font=fu, fill=mix(BG, WHITE, k))
            x += ww + 16

def fit_font(d, path, s, size, maxw):
    f = font(path, max(8, size)); tw = d.textlength(s, font=f)
    if tw > maxw: f = font(path, max(8, int(size * maxw / tw))); tw = d.textlength(s, font=f)
    return f, tw

def watermark(im):
    d = ImageDraw.Draw(im); f = font(F_MONO_B, 40); s = "@zekkenjun"
    tw = d.textlength(s, font=f); x = (W - tw) / 2 + 14; y = 1680
    d.rounded_rectangle([x - 46, y - 12, x + tw + 22, y + 58], 35, fill=(6, 9, 13), outline=(44, 58, 74), width=2)
    d.ellipse([x - 30, y + 14, x - 12, y + 32], fill=GREEN)
    d.text((x, y), s, font=f, fill=(225, 232, 240))

class Scene:
    name = "scene"; auto_center = True
    def __init__(self): self.cues = []; self.sfx = []; self.terms = []; self.dur = 1.0; self.camera_windows = []

# ---------------- HOOK ----------------
class Hook(Scene):
    name = "hook"
    def __init__(self, VD, key, big, title, sub, cursor=False):
        super().__init__(); self.big, self.title, self.sub, self.cursor = big, title, sub, cursor
        self.cues = [(0.25, key)]; self.dur = 0.25 + VD[key] + 0.6
        self.sfx = [(0.05, "boom", 1.0), (0.15, "glitch", 0.9), (1.75, "glitch", 0.9), (2.4, "pop", 0.8)]
        self.sfx += [(0.9 + i * 0.25, "hit", 0.85) for i in range(len(title))]
    def draw(self, t):
        im = background(); d = ImageDraw.Draw(im)
        n = len(self.title); top = 960 - (230 + n * 170 + 90) / 2
        k = ease_back(prog(t, 0.05, 0.35))
        if k > 0:
            f, tw = fit_font(d, F_MONO_B, self.big, int(210 * (0.6 + 0.4 * min(k, 1.2))), 960)
            y = top + (200 - f.size) / 2
            d.text(((W - tw) / 2, y), self.big, font=f, fill=WHITE)
            if self.cursor and int(t * 2.4) % 2 == 0 and t > 0.5:
                d.rectangle([(W + tw) / 2 + 30, y + f.size * 0.15, (W + tw) / 2 + 30 + f.size * 0.45, y + f.size * 1.05], fill=GREEN)
        for i, (w, c) in enumerate(self.title):
            kk = ease_back(prog(t, 0.9 + i * 0.25, 0.3))
            if kk > 0:
                f, tw = fit_font(d, F_DISP, w, int(160 * min(kk, 1.1)), 980)
                d.text(((W - tw) / 2, top + 250 + i * 170), w, font=f, fill=c)
        k3 = ease_out(prog(t, 2.4, 0.3))
        if k3 > 0: text_center(d, top + 250 + n * 170 + 40, self.sub, font(F_UI_M, 44), mix(BG, AMBER, k3))
        gl = 0.9 if (0.15 < t < 0.3 or 1.75 < t < 1.9) else 0
        return finish(im, t, extra_glitch=gl)

# ---------------- TERMINAL SCENE ----------------
class TermScene(Scene):
    """Heading + narration + live terminal + explainer cards + stamps/flash/timer/keycaps."""
    def __init__(self, name, heading_text, hcolor, fsize=40, box_h=560):
        super().__init__(); self.name = name; self.heading = heading_text; self.hcolor = hcolor
        self.fsize = fsize; cols = int((1000 - 80) / (0.6021 * fsize))
        self.T = Term2(cols=cols); self.terms = [self.T]
        self.box = (40, 500, 1040, 500 + box_h)
        self.narr = []; self.expl = []; self.hl = []; self.stamps = []; self.flashes = []
        self.shakes = []; self.timer = None; self.keycaps = []
    def say(self, VD, key, at, text=None, until=None):
        self.cues.append((at, key))
        if text: self.narr.append((at, until, text))
        return at + VD[key]
    def draw(self, t):
        im = background()
        heading(im, self.heading, t, 0.0, y=240, color=self.hcolor)
        for (a, b, txt) in self.narr:
            nxt = [x[0] for x in self.narr if x[0] > a]
            narrate(im, txt, t, a, b if b else (min(nxt) if nxt else None), y=320)
        hl = {}
        for (a, b, h) in self.hl:
            if a <= t < b: hl.update(h)
        self.T.draw(im, t, self.box, hl=hl, fsize=self.fsize)
        x0, y0, x1, y1 = self.box
        for (a, kind) in self.stamps: stamp(im, kind, x1 - 85, y1 - 85, t, a, size=110)
        if self.timer and self.timer[0] <= t < self.timer[1]:
            d = ImageDraw.Draw(im); el = t - self.timer[0]; pulse = (math.sin(t * 8) + 1) / 2
            lab = f"WAITING  0:{int(el):02d}"; f = font(F_MONO_B, 34); tw = d.textlength(lab, font=f)
            d.rounded_rectangle([x1 - tw - 50, y1 + 20, x1, y1 + 90], 16, fill=mix(RED, (120, 20, 35), pulse * 0.5))
            d.text((x1 - tw - 25, y1 + 32), lab, font=f, fill=WHITE)
        for (cmd, meaning, a, b, col) in self.expl: explain(im, cmd, meaning, t, a, b, y=y1 + 40, col=col)
        for (lab, a, b, y) in self.keycaps: keycap(im, lab, W / 2, y if y else y1 + 190, t, a, t_out=b)
        sh = 0
        for a in self.shakes:
            if a <= t < a + 0.4: sh = max(sh, 1 - (t - a) / 0.4)
        if sh: im = camera(im, zoom=1.0, shake=sh * 0.7, t=t)
        fl, fc = 0, WHITE
        for (a, col) in self.flashes:
            if a <= t < a + 0.35: fl, fc = (1 - (t - a) / 0.35) * 0.55, col
        return finish(im, t, flash_k=fl, flash_col=fc)

# ---------------- WHY IT FAILED ----------------
class WhyScene(Scene):
    """Big command with problem tokens highlighted + numbered reason cards."""
    name = "why"
    def __init__(self, VD, tokens, reasons, intro=None, heading_text="// WHY IT FAILED"):
        super().__init__(); self.tokens = tokens; self.reasons = reasons; self.heading = heading_text
        t = 0.3
        if intro: self.cues.append((t, intro)); t += VD[intro] + 0.2
        for r in reasons:
            r["t"] = t; self.cues.append((t, r["key"])); self.sfx += [(t, "pop", 0.9), (t + 0.1, "hit", 0.5)]
            t += VD[r["key"]] + 0.3
        self.dur = t + 0.5
    def layout(self, d):
        full = "".join(tx + (" " if sp else "") for tx, sp, gh in self.tokens).rstrip()
        f, tw = fit_font(d, F_MONO_B, full, 64, 960)
        cw = d.textlength("M", font=f); x = (W - cw * len(full)) / 2; pos = []
        for tx, sp, gh in self.tokens:
            pos.append((x, x + cw * len(tx))); x += cw * (len(tx) + (1 if sp else 0))
        return f, pos
    def draw(self, t):
        im = background(); d = ImageDraw.Draw(im)
        heading(im, self.heading, t, 0.0, y=240, color=RED)
        f, pos = self.layout(d); y = 360; fh = f.size
        active = None; shown_ghost = set()
        for r in self.reasons:
            if t >= r["t"]:
                active = r
                for i in r["hl"]:
                    if self.tokens[i][2]: shown_ghost.add(i)
        k0 = ease_out(prog(t, 0.1, 0.4))
        for i, (tx, sp, gh) in enumerate(self.tokens):
            x0, x1 = pos[i]
            if gh:
                if i in shown_ghost:
                    for xx in range(int(x0) - 10, int(x1) + 10, 22):
                        d.line([(xx, y - 8), (min(xx + 12, x1 + 10), y - 8)], fill=AMBER, width=3)
                        d.line([(xx, y + fh + 14), (min(xx + 12, x1 + 10), y + fh + 14)], fill=AMBER, width=3)
                    d.text((x0, y), tx, font=f, fill=AMBER)
                continue
            d.text((x0, y), tx, font=f, fill=mix(BG, WHITE, k0))
        if active:
            ka = ease_back(prog(t, active["t"], 0.3)); col = AMBER if any(self.tokens[i][2] for i in active["hl"]) else RED
            xs = []
            for i in active["hl"]:
                x0, x1 = pos[i]; xs += [x0, x1]
                if not self.tokens[i][2]:
                    d.rounded_rectangle([x0 - 10, y - 8, x1 + 10, y + fh + 14], 12, outline=col, width=max(1, int(5 * min(ka, 1))))
            if ka > 0:
                cx = (min(xs) + max(xs)) / 2; lf = font(F_UI, 38); lw = d.textlength(active["label"], font=lf)
                d.line([(cx, y + fh + 18), (cx, y + fh + 18 + 40 * min(ka, 1))], fill=col, width=4)
                lx = clamp(cx - lw / 2, 50, W - 50 - lw)
                d.text((lx, y + fh + 66), active["label"], font=lf, fill=col)
        cy = y + fh + 160
        for n, r in enumerate(self.reasons):
            kk = ease_back(prog(t, r["t"], 0.4))
            if kk <= 0: continue
            layer = Image.new("RGBA", (W, H), (0, 0, 0, 0)); ld = ImageDraw.Draw(layer)
            dx = (1 - min(kk, 1)) * 260; yy = cy + n * 250; on = r is active
            ld.rounded_rectangle([60 + dx, yy, 1020 + dx, yy + 220], 24, fill=(14, 19, 26, 255), outline=(RED if on else (44, 58, 74)) + (255,), width=3)
            ld.ellipse([95 + dx, yy + 40, 165 + dx, yy + 110], fill=RED + (255,))
            nf = font(F_MONO_B, 44); nw = ld.textlength(str(n + 1), font=nf)
            ld.text((130 + dx - nw / 2, yy + 47), str(n + 1), font=nf, fill=BG + (255,))
            ld.text((195 + dx, yy + 40), r["title"], font=font(F_UI, 50), fill=WHITE + (255,))
            for j, line in enumerate(r["sub"].split("\n")):
                ld.text((195 + dx, yy + 110 + j * 48), line, font=font(F_UI_M, 38), fill=(AMBER if on else DIM) + (255,))
            paste_alpha(im, layer, clamp(kk))
        if active and active.get("explain"):
            cmd, meaning = active["explain"]
            explain(im, cmd, meaning, t, active["t"] + 1.0, 99, y=cy + len(self.reasons) * 250 + 10, col=AMBER)
        return finish(im, t)

# ---------------- BIG STACK (bonus / lesson / CTA) ----------------
class StackScene(Scene):
    """Vertically centred stack of items, revealed per VO group. Items:
       ("anton", text, color, size) ("text", text, color) ("chip", text) ("explain", cmd, meaning)
       ("keycap", label) ("arrow",) ("pwdemo",) ("gap", px)"""
    auto_center = False
    def __init__(self, name, VD, groups, heading_text=None, hcolor=GREEN):
        super().__init__(); self.name = name; self.heading = heading_text; self.hcolor = hcolor
        t = 0.3; self.items = []
        for key, items in groups:
            self.cues.append((t, key)); self.sfx.append((t, "pop", 0.7))
            for i, it in enumerate(items):
                self.items.append((t + 0.15 + i * 0.3, it))
                if it[0] == "anton": self.sfx.append((t + 0.15 + i * 0.3, "hit", 0.6))
            t += VD[key] + 0.3
        self.dur = t + 0.7
    def h(self, it):
        return {"anton": lambda: int((it[3] if len(it) > 3 else 140) * 1.32), "text": lambda: 70, "chip": lambda: 170,
                "explain": lambda: 160, "keycap": lambda: 150, "arrow": lambda: 120, "pwdemo": lambda: 330,
                "gap": lambda: it[1]}[it[0]]()
    def draw(self, t):
        im = background(); d = ImageDraw.Draw(im)
        total = sum(self.h(it) for _, it in self.items) + (110 if self.heading else 0)
        y = max(160, 960 - total / 2 - 40)
        if self.heading: heading(im, self.heading, t, 0.0, y=y, color=self.hcolor); y += 110
        for (a, it) in self.items:
            hh = self.h(it); kind = it[0]; k = ease_back(prog(t, a, 0.35))
            if kind == "anton" and k > 0:
                f, tw = fit_font(d, F_DISP, it[1], int((it[3] if len(it) > 3 else 140) * min(k, 1.1)), 980)
                d.text(((W - tw) / 2, y), it[1], font=f, fill=it[2])
            elif kind == "text" and k > 0:
                f, tw = fit_font(d, F_UI, it[1], 46, 980)
                d.text(((W - tw) / 2, y + (1 - min(k, 1)) * 20), it[1], font=f, fill=mix(BG, it[2], clamp(k)))
            elif kind == "chip" and k > 0:
                f, tw = fit_font(d, F_MONO_B, it[1], 100, 900)
                d.rounded_rectangle([(W - tw) / 2 - 36, y, (W + tw) / 2 + 36, y + f.size + 50], 24, fill=GREEN)
                d.text(((W - tw) / 2, y + 18 + (1 - min(k, 1)) * 20), it[1], font=f, fill=BG)
            elif kind == "explain": explain(im, it[1], it[2], t, a, 99, y=y, col=it[3] if len(it) > 3 else GREEN)
            elif kind == "keycap":
                keycap(im, it[1], W / 2, y + (8 if int(t * 1.6) % 2 and t > a + 0.6 else 0), t, a)
            elif kind == "arrow" and k > 0:
                bob = math.sin(t * 5) * 10
                d.polygon([(W / 2 - 40, y + 20 + bob), (W / 2 + 40, y + 20 + bob), (W / 2, y + 90 + bob)], fill=mix(BG, GREEN, clamp(k)))
            elif kind == "pwdemo" and k > 0:
                ka = clamp(k); x0 = 90; x1 = 990
                d.rounded_rectangle([x0, y, x1, y + 120], 22, fill=TERM_BG, outline=(44, 58, 74), width=2)
                s = f"dailycrack0@{HOST}'s password: "; f = font(F_MONO, 36)
                d.text((x0 + 30, y + 38), s, font=f, fill=mix(BG, DIM, ka))
                cx = x0 + 30 + d.textlength(s, font=f)
                if int(t * 2.4) % 2 == 0: d.rectangle([cx, y + 38, cx + 20, y + 82], fill=GREEN)
                for j in range(6):  # keys being pressed, nothing appears
                    kx = W / 2 - 3 * 110 + j * 110 + 10; ph = ((t - a) * 3 - j) % 6
                    press = 10 if 0 <= ph < 0.6 else 0
                    d.rounded_rectangle([kx, y + 170 + 12, kx + 90, y + 260 + 12], 16, fill=(40, 50, 62))
                    d.rounded_rectangle([kx, y + 170 + press, kx + 90, y + 260 + press], 16, fill=(232, 238, 245) if press else (190, 200, 212))
            y += hh
        return finish(im, t)

# ---------------- standard ending ----------------
CTA_LINE = "Follow for more content."
def cta_scene(VD, key="cta"):
    """Brand ending used on every Short (Ayo's scripted CTAs are ignored)."""
    return StackScene("cta", VD, [(key, [("anton", "FOLLOW", GREEN, 160), ("anton", "FOR MORE CONTENT.", WHITE, 130),
                                         ("gap", 40), ("arrow",)])])

# ---------------- SFX ----------------
SR = 48000
rng = np.random.default_rng(3)
def tt(d): return np.arange(int(d * SR)) / SR
def lp(x, f): return sosfilt(butter(4, f, "low", fs=SR, output="sos"), x)
def hp(x, f): return sosfilt(butter(4, f, "high", fs=SR, output="sos"), x)
def bp(x, a, c): return sosfilt(butter(2, [a, c], "band", fs=SR, output="sos"), x)
def env(d, a=0.003, r=None):
    t = tt(d); e = np.minimum(1, t / max(a, 1e-4)); return e * (np.exp(-t / r) if r else np.ones_like(t))
def s_click():
    d = 0.018; x = hp(rng.standard_normal(int(d * SR)), 2500) * env(d, 0.0005, 0.004)
    return x * rng.uniform(0.25, 0.4) + np.sin(2 * np.pi * rng.uniform(1800, 2600) * tt(d)) * env(d, 0.0003, 0.002) * 0.1
def s_keypress(): return np.concatenate([s_click() * 2.2, np.zeros(int(0.05 * SR)), s_click() * 1.4])
def s_whoosh(d=0.45):
    n = rng.standard_normal(int(d * SR)); t = tt(d); return bp(n, 300, 4000) * np.sin(np.pi * t / d) ** 2 * 0.35
def s_boom(d=0.9):
    t = tt(d); ph = 2 * np.pi * np.cumsum(40 + 90 * np.exp(-t * 9)) / SR
    return (np.sin(ph) * np.exp(-t * 4) + lp(rng.standard_normal(len(t)), 900) * np.exp(-t * 30) * 0.6) * 0.9
def s_hit():
    d = 0.35; t = tt(d); ph = 2 * np.pi * np.cumsum(70 + 80 * np.exp(-t * 25)) / SR
    return np.sin(ph) * np.exp(-t * 10) * 0.75 + hp(rng.standard_normal(len(t)), 3000) * np.exp(-t * 60) * 0.25
def s_glitch(d=0.22):
    out = np.zeros(int(d * SR)); i = 0
    while i < len(out):
        L = int(rng.uniform(0.008, 0.03) * SR); f = rng.uniform(150, 2400)
        seg = np.sign(np.sin(2 * np.pi * f * tt(L / SR))) * rng.uniform(0.1, 0.3)
        if rng.random() < 0.35: seg = rng.standard_normal(L) * 0.25
        m = min(len(seg), len(out) - i); out[i:i + m] = seg[:m]; i += L
    return lp(np.round(out * 6) / 6, 6000) * 0.8
def s_buzz():
    d = 0.32; t = tt(d); x = np.sign(np.sin(2 * np.pi * 98 * t)) + np.sign(np.sin(2 * np.pi * 103.5 * t))
    return lp(x, 1800) * env(d, 0.004, 0.18) * 0.32 + s_hit()[:len(t)] * 0.5
def s_chime():
    out = np.zeros(int(1.4 * SR))
    for f, st in [(659.25, 0), (987.77, 0.09), (1318.5, 0.18)]:
        t = tt(1.1); s = (np.sin(2 * np.pi * f * t) + 0.3 * np.sin(4 * np.pi * f * t)) * np.exp(-t * 4.5)
        i = int(st * SR); out[i:i + len(s)] += s * 0.22
    for dl, g in [(0.071, 0.35), (0.113, 0.25), (0.167, 0.18)]:
        i = int(dl * SR); out[i:] += out[:-i] * g
    return out
def s_tick(): d = 0.03; return np.sin(2 * np.pi * 2300 * tt(d)) * env(d, 0.0005, 0.006) * 0.3
def s_pop():
    d = 0.08; t = tt(d); ph = 2 * np.pi * np.cumsum(500 + 700 * t / d) / SR; return np.sin(ph) * env(d, 0.002, 0.03) * 0.3
def s_freeze():
    d = 1.6; t = tt(d); ph = 2 * np.pi * np.cumsum(110 * np.exp(-t * 1.6) + 30) / SR
    return (np.sin(ph) + 0.4 * np.sin(2 * ph)) * np.exp(-t * 1.5) * 0.45
SFX = {"click": s_click, "keypress": s_keypress, "whoosh": s_whoosh, "boom": s_boom, "hit": s_hit, "glitch": s_glitch,
       "buzz": s_buzz, "chime": s_chime, "tick": s_tick, "pop": s_pop, "freeze": s_freeze}

# ---------------- build ----------------
def offsets(scenes):
    off = []; a = 0
    for s in scenes: off.append(a); a += s.dur
    return off, a

def measure_shift(sc):
    if getattr(sc, "shift", None) is not None: return sc.shift
    if not sc.auto_center: return 0
    bg = np.asarray(background()).astype(int); tops, bots = [], []
    for k in range(2, 12):
        im = np.asarray(sc.draw(sc.dur * k / 12)).astype(int)
        m = np.abs(im - bg).sum(2) > 60; rows = np.where(m[:, 60:-60].sum(1) > 8)[0]
        if len(rows) and len(rows) < 1500: tops.append(rows.min()); bots.append(rows.max())
    if not tops: return 0
    c = (min(tops) + max(bots)) / 2
    return int(round((H / 2 - c) / 60)) * 60

_bgf = None; _bga = None
def final(sc, dy, t):
    """Shift only the scene's content (pixels that differ from the finished background) by dy."""
    global _bgf, _bga
    if _bgf is None:
        _bgf = background(); scanlines(_bgf); grain(_bgf, 0); _bga = np.asarray(_bgf).astype(np.int16)
    im = sc.draw(t)
    if dy:
        m = (np.abs(np.asarray(im).astype(np.int16) - _bga).sum(2) > 18).astype(np.uint8) * 255
        out = _bgf.copy(); mask = Image.fromarray(m)
        if dy > 0: out.paste(im.crop((0, 0, W, H - dy)), (0, dy), mask.crop((0, 0, W, H - dy)))
        else: out.paste(im.crop((0, -dy, W, H)), (0, 0), mask.crop((0, -dy, W, H)))
        im = out
    watermark(im); return im

def build_audio(slug, scenes, vodir, drop):
    off, total = offsets(scenes); N = int((total + 0.5) * SR)
    sfx = np.zeros(N)
    def put(sig, at, g=1.0):
        i = int(at * SR)
        if i < 0 or i >= N: return
        e = min(N, i + len(sig)); sfx[i:e] += sig[:e - i] * g
    for sc, o in zip(scenes, off):
        if o > 0: put(s_whoosh(), o - 0.2, 0.9); put(s_glitch(0.16), o, 0.8)
        for (a, name, g) in sc.sfx: put(SFX[name](), o + a, g)
        for T in sc.terms:
            for (st, kind, p, dur) in T.ev:
                if kind in ("cmd", "typ") and dur > 0:
                    text = p[1] if kind == "cmd" else p
                    for i in range(len(text)): put(s_click(), o + st + i / max(len(text), 1) * dur)
                    if kind == "cmd": put(s_click() * 1.6, o + st + dur + 0.12)
    vo = np.zeros(N)
    for sc, o in zip(scenes, off):
        for (a, key) in sc.cues:
            x, sr = sf.read(f"{vodir}/{key}.wav"); x = resample_poly(x, SR, sr)
            x = lp(hp(x / (np.abs(x).max() + 1e-9) * 0.85, 80), 12000)
            i = int((o + a) * SR); e = min(N, i + len(x)); vo[i:e] += x[:e - i]
    s1 = off[1]; d0, d1 = drop; end = total
    arr = {"pad": [(0, 0.6), (s1, 0.8), (d0, 0.35), (d1, 0.8), (end - 2.5, 0.0)],
           "arp": [(0, 0.5), (s1, 0.0), (d1, 1.0), (end - 2.5, 0.0)],
           "kick": [(0, 0.0), (s1, 1.0), (d0, 0.0), (d1, 1.0), (end - 2.0, 0.0)],
           "clap": [(0, 0.0), (d1, 1.0), (end - 2.0, 0.0)],
           "hats": [(0, 0.0), (s1, 0.7), (d0, 0.0), (d1, 1.0), (end - 2.0, 0.0)],
           "bass": [(0, 0.0), (s1, 1.0), (d0, 0.0), (d1, 1.0), (end - 2.0, 0.0)],
           "drone": [(0, 0.0), (d0, 1.0), (d1, 0.0)]}
    mus = music.make(total, arr)[:, :N]
    if mus.shape[1] < N: mus = np.pad(mus, ((0, 0), (0, N - mus.shape[1])))
    for at in [s1 - 1.6, d1 - 1.6]:
        r = music.riser(1.6); i0 = int(at * SR); e = min(N, i0 + len(r))
        if i0 >= 0: mus[:, i0:e] += r[:e - i0] * 0.5
    ve = np.convolve(np.abs(vo), np.ones(int(0.3 * SR)) / int(0.3 * SR), mode="same"); ve = np.clip(ve / 0.04, 0, 1)
    duck = 1 - 0.8 * ve; ef = np.ones(N); n = int(1.5 * SR); ef[-n:] = np.linspace(1, 0, n)
    fg = vo + sfx * 0.55 * (1 - 0.3 * ve)
    musf = mus * 0.27 * duck * ef
    mixd = np.stack([fg, fg]) + musf
    mixd = np.tanh(mixd * 1.1) / np.tanh(1.1); mixd = mixd / np.abs(mixd).max() * 0.95
    sf.write(f"{BASE}/build/{slug}_mix.wav", mixd.T, SR)
    act = np.convolve(np.abs(vo), np.ones(4800) / 4800, "same") > 0.02
    db = lambda x: 20 * np.log10(np.sqrt((x ** 2).mean()) + 1e-9)
    print(slug, "VO", round(db(vo[act]), 1), "music under VO", round(db(musf.mean(0)[act]), 1))

def render(slug, scenes, vodir, drop, outname, stills=False):
    shifts = [measure_shift(s) for s in scenes]
    if stills:
        ims = []
        for sc, dy in zip(scenes, shifts):
            for fr in (0.45, 0.9):
                ims.append(final(sc, dy, sc.dur * fr).resize((270, 480)))
        sheet = Image.new("RGB", (270 * len(ims), 480))
        for i, im in enumerate(ims): sheet.paste(im, (i * 270, 0))
        sheet.save(f"{BASE}/build/{slug}_sheet.jpg"); print(slug, "shifts", shifts, "total", round(offsets(scenes)[1], 1)); return
    build_audio(slug, scenes, vodir, drop)
    files = []
    for i, (sc, dy) in enumerate(zip(scenes, shifts)):
        name = f"{slug}_{i}_{sc.name}"
        if os.environ.get("REUSE") and os.path.exists(f"{BASE}/build/{name}.mp4"):
            files.append(f"{BASE}/build/{name}.mp4"); continue
        files.append(encode(name, sc.dur, lambda t, sc=sc, dy=dy: final(sc, dy, t)))
    lst = f"{BASE}/build/{slug}_list.txt"
    open(lst, "w").write("".join(f"file '{f}'\n" for f in files))
    subprocess.run(["ffmpeg", "-y", "-loglevel", "error", "-f", "concat", "-safe", "0", "-i", lst, "-c", "copy", f"{BASE}/build/{slug}_silent.mp4"], check=True)
    subprocess.run(["ffmpeg", "-y", "-loglevel", "error", "-i", f"{BASE}/build/{slug}_silent.mp4", "-i", f"{BASE}/build/{slug}_mix.wav",
                    "-map", "0:v", "-map", "1:a", "-c:v", "copy", "-af", "loudnorm=I=-14:TP=-1:LRA=11", "-c:a", "aac", "-b:a", "192k",
                    "-ar", "48000", "-shortest", outname], check=True)
    print("done", outname, round(offsets(scenes)[1], 1))
