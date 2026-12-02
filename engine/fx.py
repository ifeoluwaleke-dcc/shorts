"""Effects layer: camera zoom/shake, RGB glitch, scanlines, grain, flashes, stamps, keycaps."""
import random
from render import *

_scan = None
def scanlines(im):
    global _scan
    if _scan is None:
        _scan = Image.new("RGBA", (W, H), (0, 0, 0, 0))
        d = ImageDraw.Draw(_scan)
        for y in range(0, H, 4): d.line([(0, y), (W, y)], fill=(0, 0, 0, 38))
    im.paste(_scan, (0, 0), _scan); return im

_grain = []
def grain(im, t):
    if not _grain:
        rnd = random.Random(7)
        for i in range(1):
            n = Image.effect_noise((W // 2, H // 2), 40).resize((W, H)).convert("L")
            a = n.point(lambda v: 10 if v > 150 else 0)
            g = Image.merge("RGBA", (n, n, n, a)); _grain.append(g)
    g = _grain[int(t * FPS) % len(_grain)]
    im.paste(g, (0, 0), g); return im

def camera(im, zoom=1.0, cx=W / 2, cy=H / 2, shake=0.0, t=0.0):
    if zoom <= 1.001 and shake <= 0: return im
    zoom = max(zoom, 1.0)
    w, h = W / zoom, H / zoom
    sx = math.sin(t * 61) * shake * 18; sy = math.cos(t * 47) * shake * 18
    x0 = clamp(cx - w / 2 + sx, 0, W - w); y0 = clamp(cy - h / 2 + sy, 0, H - h)
    if zoom <= 1.001:
        out = Image.new("RGB", (W, H), BG); out.paste(im, (int(sx), int(sy))); return out
    return im.crop((int(x0), int(y0), int(x0 + w), int(y0 + h))).resize((W, H), Image.BICUBIC)

def glitch(im, amount, t):
    if amount <= 0: return im
    rnd = random.Random(int(t * FPS))
    r, g, b = im.split()
    off = int(14 * amount)
    r = ImageChops_offset(r, off, 0); b = ImageChops_offset(b, -off, 0)
    im = Image.merge("RGB", (r, g, b))
    for _ in range(int(7 * amount)):
        y = rnd.randint(0, H - 60); hgt = rnd.randint(8, 60); dx = rnd.randint(-80, 80)
        band = im.crop((0, y, W, y + hgt)); im.paste(band, (dx, y))
    return im

def ImageChops_offset(ch, dx, dy):
    from PIL import ImageChops
    return ImageChops.offset(ch, dx, dy)

def flash(im, k, color=(255, 255, 255)):
    if k <= 0: return im
    return Image.blend(im, Image.new("RGB", (W, H), color), clamp(k) * 0.55)

def stamp(im, kind, x, y, t, t_in, size=120):
    k = prog(t, t_in, 0.25)
    if k <= 0: return
    s = 1.0 + (1 - ease_out(k)) * 1.6
    col = RED if kind == "x" else GREEN
    r = size * s / 2
    layer = Image.new("RGBA", (W, H), (0, 0, 0, 0)); d = ImageDraw.Draw(layer)
    d.ellipse([x - r, y - r, x + r, y + r], fill=col + (255,))
    lw = max(6, int(size * 0.11 * s)); q = r * 0.42
    if kind == "x":
        d.line([(x - q, y - q), (x + q, y + q)], fill=BG + (255,), width=lw)
        d.line([(x - q, y + q), (x + q, y - q)], fill=BG + (255,), width=lw)
    else:
        d.line([(x - q, y + 2), (x - q * 0.2, y + q * 0.8), (x + q, y - q * 0.7)], fill=BG + (255,), width=lw, joint="curve")
    paste_alpha(im, layer, clamp(k * 1.5))

def keycap(im, label, x, y, t, t_in, t_out=99):
    k = ease_back(prog(t, t_in, 0.25)) * (1 - prog(t, t_out, 0.2))
    if k <= 0: return
    layer = Image.new("RGBA", (W, H), (0, 0, 0, 0)); d = ImageDraw.Draw(layer)
    f = font(F_MONO_B, max(8, int(64 * k)))
    tw = d.textlength(label, font=f); hgt = 110 * k
    press = 8 if t - t_in > 0.35 and t - t_in < 0.5 else 0
    d.rounded_rectangle([x - tw / 2 - 40, y + 14, x + tw / 2 + 40, y + hgt + 14], 22, fill=(40, 50, 62, 255))
    d.rounded_rectangle([x - tw / 2 - 40, y + press, x + tw / 2 + 40, y + hgt + press], 22, fill=(232, 238, 245, 255))
    d.text((x - tw / 2, y + 18 * k + press), label, font=f, fill=BG + (255,))
    paste_alpha(im, layer, clamp(k))

def heading(im, s, t, t_in, y=330, color=GREEN):
    d = ImageDraw.Draw(im)
    k = prog(t, t_in, 0.45)
    if k <= 0: return
    n = int(len(s) * k)
    shown = s[:n] + ("".join(random.Random(int(t * 30)).choice("!<>-_\\/[]{}=+*^?#") for _ in range(min(3, len(s) - n))))
    f = font(F_MONO_B, 46)
    text_center(d, y, shown, f, color)

class Term2:
    """Typed terminal with stdin-echo, hang cursor and per-line highlight."""
    def __init__(self, cols=34, prompt="dailycrack@zekkenjun:~$ "):
        self.ev = []; self.t = 0.0; self.cols = cols; self.prompt = prompt; self.marks = {}
    def mark(self, name): self.marks[name] = self.t
    def wait(self, s): self.t += s
    def cmd(self, text, cps=14, after=0.35, prompt=None):
        p = self.prompt if prompt is None else prompt
        d = len(text) / cps; self.ev.append((self.t, "cmd", (p, text), d)); self.t += d + after
    def cmdr(self, text, after=0.35, prompt=None):
        """Instantly replace the last command line (Tab completion)."""
        p = self.prompt if prompt is None else prompt
        self.ev.append((self.t, "cmdr", (p, text), 0)); self.t += after
    def typed(self, text, cps=10, after=0.25):
        d = len(text) / cps; self.ev.append((self.t, "typ", text, d)); self.t += d + after
    def out(self, text, color=WHITE, gap=0.15):
        self.ev.append((self.t, "out", (text, color), 0)); self.t += gap
    def redacted(self, n=32, gap=0.2):
        self.ev.append((self.t, "red", n, 0)); self.t += gap
    def wrap(self, s): return [s[i:i + self.cols] for i in range(0, max(len(s), 1), self.cols)]
    def state(self, t):
        lines = []; cur = None; last = None; cstart = 0
        for (st, kind, p, dur) in self.ev:
            if t < st: break
            last = (st, kind, dur)
            if kind in ("typ", "out", "red", "cmd") and lines and lines[-1] == [("", WHITE)]: lines.pop()
            if kind == "cmdr":
                lines = lines[:cstart]; kind = "cmd"
            if kind == "cmd":
                cstart = len(lines)
                pr, tx = p; n = int(len(tx) * clamp((t - st) / dur)) if dur else len(tx)
                for i, c in enumerate(self.wrap(pr + tx[:n])):
                    lines.append([(c[:len(pr)], GREEN), (c[len(pr):], WHITE)] if i == 0 else [(c, WHITE)])
            elif kind == "typ":
                n = int(len(p) * clamp((t - st) / dur)); lines.append([(p[:n], AMBER)])
            elif kind == "out":
                for c in self.wrap(p[0]): lines.append([(c, p[1])])
            elif kind == "red":
                lines.append([("RED", p)])
        if last:
            st, kind, dur = last
            if kind in ("cmd", "typ", "cmdr"): cur = len(lines) - 1
            elif kind == "out" and lines and lines[-1][0][0] == "": cur = len(lines) - 1
        return lines, cur
    def draw(self, im, t, box, title="bash — zekkenjun", hl=(), fsize=40, alpha=1.0):
        x0, y0, x1, y1 = box
        layer = Image.new("RGBA", (W, H), (0, 0, 0, 0)); d = ImageDraw.Draw(layer)
        d.rounded_rectangle([x0, y0, x1, y1], 28, fill=TERM_BG + (255,), outline=(44, 58, 74, 255), width=2)
        d.rounded_rectangle([x0, y0, x1, y0 + 64], 28, fill=(24, 31, 41, 255)); d.rectangle([x0, y0 + 40, x1, y0 + 64], fill=(24, 31, 41, 255))
        for i, c in enumerate([(255, 95, 87), (254, 188, 46), (40, 200, 64)]):
            d.ellipse([x0 + 28 + i * 38, y0 + 21, x0 + 50 + i * 38, y0 + 43], fill=c + (255,))
        d.text((x0 + 160, y0 + 18), title, font=font(F_MONO, 24), fill=DIM + (255,))
        f = font(F_MONO, fsize); cw = d.textlength("M", font=f); lh = int(fsize * 1.45)
        lines, cur = self.state(t)
        maxl = int((y1 - y0 - 100) / lh); start = max(0, len(lines) - maxl)
        y = y0 + 92
        for li, segs in enumerate(lines[start:], start=start):
            x = x0 + 36
            if li in hl:
                d.rectangle([x0 + 14, y - 6, x1 - 14, y + lh - 8], fill=(255, 84, 104, 40) if hl[li] == "bad" else (57, 255, 136, 40))
            for s, col in segs:
                if s == "RED":
                    wbar = int(cw * min(col, self.cols)); sh = (math.sin(t * 6) + 1) / 2
                    d.rectangle([x, y + 4, x + wbar, y + fsize + 6], fill=mix(GREEN, (180, 255, 210), sh * 0.4) + (255,))
                    lab = "PASSWORD — PLAY IT YOURSELF"; lf = font(F_MONO_B, 24); lw = d.textlength(lab, font=lf)
                    d.text((x + (wbar - lw) / 2, y + 12), lab, font=lf, fill=BG + (255,)); continue
                d.text((x, y), s, font=f, fill=col + (255,)); x += cw * len(s)
            if li == cur and int(t * 2.4) % 2 == 0:
                d.rectangle([x + 2, y + 4, x + cw - 2, y + fsize + 8], fill=GREEN + (255,))
            y += lh
        paste_alpha(im, layer, alpha)
        return (x0 + 36, y0 + 92, cw, lh, start)

def explain(im, cmd, meaning, t, t_in, t_out, y=1340, col=GREEN):
    """Plain-English explainer card: [cmd] = meaning."""
    k = ease_back(prog(t, t_in, 0.35)) * (1 - prog(t, t_out, 0.25))
    if k <= 0: return
    layer = Image.new("RGBA", (W, H), (0, 0, 0, 0)); d = ImageDraw.Draw(layer)
    fm = font(F_MONO_B, 46); fu = font(F_UI, 40)
    cw = d.textlength(cmd, font=fm); lines = meaning.split("\n")
    tw = max(d.textlength(l, font=fu) for l in lines)
    bw = cw + 40 + 60 + tw + 40; bh = max(100, 52 * len(lines) + 44)
    x0 = (W - bw) / 2; y0 = y + (1 - min(k, 1)) * 50
    d.rounded_rectangle([x0, y0, x0 + bw, y0 + bh], 24, fill=(8, 12, 18, 235), outline=col + (255,), width=3)
    d.rounded_rectangle([x0 + 18, y0 + (bh - 76) / 2, x0 + 18 + cw + 40, y0 + (bh + 76) / 2], 14, fill=col + (255,))
    d.text((x0 + 38, y0 + (bh - 76) / 2 + 12), cmd, font=fm, fill=BG + (255,))
    d.text((x0 + cw + 78, y0 + (bh - 60) / 2 + 2), "=", font=font(F_UI, 48), fill=DIM + (255,))
    for i, l in enumerate(lines):
        d.text((x0 + cw + 128, y0 + 22 + i * 52 + (bh - 44 - 52 * len(lines)) / 2), l, font=fu, fill=WHITE + (255,))
    paste_alpha(im, layer, clamp(k))
