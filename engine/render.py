"""Zekkenjun shorts renderer: PIL frames piped into ffmpeg, one mp4 per scene."""
import math, os, subprocess, sys, random
from PIL import Image, ImageDraw, ImageFont, ImageFilter

W, H, FPS = 1080, 1920, 30
ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
OUT = os.path.join(ROOT, "build")
os.makedirs(OUT, exist_ok=True)

F_MONO = "/usr/share/fonts/truetype/dejavu/DejaVuSansMono.ttf"
F_MONO_B = "/usr/share/fonts/truetype/dejavu/DejaVuSansMono-Bold.ttf"
F_DISP = "/usr/share/fonts/truetype/google-fonts/ofl/anton/Anton-Regular.ttf"
F_UI = "/usr/share/fonts/opentype/inter/Inter-Bold.otf"
F_UI_M = "/usr/share/fonts/opentype/inter/InterDisplay-Medium.otf"

BG = (9, 12, 17)
GRID = (22, 30, 40)
GREEN = (57, 255, 136)
AMBER = (255, 181, 71)
RED = (255, 84, 104)
WHITE = (236, 242, 248)
DIM = (120, 136, 154)
TERM_BG = (14, 19, 26)

_fc = {}
def font(path, size):
    k = (path, size)
    if k not in _fc:
        _fc[k] = ImageFont.truetype(path, size)
    return _fc[k]

def clamp(x, a=0.0, b=1.0): return max(a, min(b, x))
def ease_out(x): x = clamp(x); return 1 - (1 - x) ** 3
def ease_back(x):
    x = clamp(x)
    if x <= 0: return 0.0
    c1 = 1.70158; c3 = c1 + 1
    return 1 + c3 * (x - 1) ** 3 + c1 * (x - 1) ** 2
def prog(t, a, d): return clamp((t - a) / d)
def mix(c1, c2, k): return tuple(int(c1[i] + (c2[i] - c1[i]) * k) for i in range(3))

# ---------- shared background + chrome ----------
_bg_cache = None
def background():
    global _bg_cache
    if _bg_cache is None:
        im = Image.new("RGB", (W, H), BG)
        d = ImageDraw.Draw(im)
        for x in range(0, W, 60): d.line([(x, 0), (x, H)], fill=GRID, width=1)
        for y in range(0, H, 60): d.line([(0, y), (W, y)], fill=GRID, width=1)
        # radial green glow, top-left, and vignette
        glow = Image.new("L", (W, H), 0)
        gd = ImageDraw.Draw(glow)
        gd.ellipse([-400, -300, 900, 900], fill=60)
        glow = glow.filter(ImageFilter.GaussianBlur(220))
        im = Image.composite(Image.new("RGB", (W, H), (20, 70, 45)), im, glow)
        vig = Image.new("L", (W, H), 0)
        vd = ImageDraw.Draw(vig)
        vd.rectangle([0, 0, W, H], fill=140)
        vd.ellipse([-200, 100, W + 200, H - 100], fill=0)
        vig = vig.filter(ImageFilter.GaussianBlur(200))
        im = Image.composite(Image.new("RGB", (W, H), (0, 0, 0)), im, vig)
        _bg_cache = im
    return _bg_cache.copy()

def text_center(d, y, s, f, fill):
    tw = d.textlength(s, font=f)
    d.text(((W - tw) / 2, y), s, font=f, fill=fill)

def paste_alpha(base, layer, alpha):
    if alpha <= 0: return base
    if alpha >= 1: base.paste(layer, (0, 0), layer); return base
    a = layer.getchannel("A").point(lambda v: int(v * alpha))
    base.paste(layer, (0, 0), a); return base

# ---------- caption pill ----------
def caption(im, s, t_in, t, y=1330, color=WHITE, accent=GREEN):
    k = ease_back(prog(t, t_in, 0.35))
    if k <= 0: return
    layer = Image.new("RGBA", (W, H), (0, 0, 0, 0))
    d = ImageDraw.Draw(layer)
    f = font(F_UI, 50)
    lines = s.split("\n")
    widths = [d.textlength(l, font=f) for l in lines]
    bw = max(widths) + 80; bh = 70 * len(lines) + 40
    x0 = (W - bw) / 2; yy = y + (1 - k) * 60
    d.rounded_rectangle([x0, yy, x0 + bw, yy + bh], 24, fill=(0, 0, 0, 200), outline=accent + (255,), width=3)
    for i, l in enumerate(lines):
        d.text(((W - widths[i]) / 2, yy + 22 + i * 70), l, font=f, fill=color + (255,))
    paste_alpha(im, layer, clamp(k))

# ---------- encode ----------
def encode(name, dur, draw_fn):
    tmp = f"{OUT}/{name}.tmp.mp4"; final = f"{OUT}/{name}.mp4"
    p = subprocess.Popen(["ffmpeg", "-y", "-loglevel", "error", "-f", "rawvideo", "-pix_fmt", "rgb24",
                          "-s", f"{W}x{H}", "-r", str(FPS), "-i", "-", "-c:v", "libx264", "-preset", "veryfast",
                          "-crf", "21", "-pix_fmt", "yuv420p", tmp], stdin=subprocess.PIPE)
    n = int(round(dur * FPS))
    for i in range(n):
        p.stdin.write(draw_fn(i / FPS).tobytes())
    p.stdin.close()
    if p.wait() == 0: os.replace(tmp, final)
    else: sys.exit(f"encode failed: {name}")
    return final
