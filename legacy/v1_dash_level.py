import sys, subprocess
from render import *
from fx import *
from vo import build as vo_build
VD = vo_build()
CUE = {}  # scene -> list of (local_t, vo_key)

LF, LT = 1, 2

def base(tg):
    return background()

def finish(im, t, glitch_in=True, extra_glitch=0.0, flash_k=0.0, flash_col=(255, 255, 255)):
    g = (1 - prog(t, 0, 0.18)) if glitch_in else 0
    im = glitch(im, max(g, extra_glitch), t)
    im = flash(im, flash_k, flash_col)
    scanlines(im); grain(im, t)
    return im

def story(im, text, t, t_in, y=290, size=52, t_out=None):
    """First-person narration: word-by-word pop. `word` tokens render as green code chips."""
    if t < t_in or (t_out is not None and t >= t_out): return
    d = ImageDraw.Draw(im)
    fu = font(F_UI, size); fm = font(F_MONO_B, size)
    words = text.split(" ")
    rows, row, rw = [], [], 0
    for w in words:
        code = w.startswith("`")
        s = w.strip("`"); f = fm if code else fu
        ww = d.textlength(s, font=f) + (28 if code else 0)
        if rw + ww > 940 and row: rows.append((row, rw)); row, rw = [], 0
        row.append((s, code, ww)); rw += ww + 16
    rows.append((row, rw))
    idx = 0
    for r, (row, rw) in enumerate(rows):
        x = (W - (rw - 16)) / 2; yy = y + r * (size + 24)
        for s, code, ww in row:
            k = ease_out(prog(t, t_in + idx * 0.07, 0.22)); idx += 1
            if k > 0:
                dy = (1 - k) * 22
                if code:
                    d.rounded_rectangle([x, yy + dy - 4, x + ww, yy + dy + size + 10], 10, fill=mix(BG, GREEN, k))
                    d.text((x + 14, yy + dy), s, font=fm, fill=BG)
                else:
                    d.text((x, yy + dy), s, font=fu, fill=mix(BG, WHITE, k))
            x += ww + 16

# ---------------- HOOK ----------------
def hook(t):
    im = base(t + OFF["hook"]); d = ImageDraw.Draw(im)
    k = ease_back(prog(t, 0.05, 0.35))
    if k > 0:
        f = font(F_MONO_B, int(250 * (0.6 + 0.4 * min(k, 1.2))))
        s = "cat -"; tw = d.textlength(s, font=f)
        d.text(((W - tw) / 2, 560), s, font=f, fill=WHITE)
        # blinking hang cursor after it
        if int(t * 2.4) % 2 == 0 and t > 0.5:
            d.rectangle([(W + tw) / 2 + 45, 600, (W + tw) / 2 + 100, 800], fill=GREEN)
    for i, w in enumerate(["FROZE", "MY TERMINAL."]):
        kk = ease_back(prog(t, 0.9 + i * 0.25, 0.3))
        if kk > 0:
            f = font(F_DISP, max(8, int(170 * min(kk, 1.1))))
            text_center(d, 920 + i * 190, w, f, RED if i == 0 else WHITE)
    k3 = ease_out(prog(t, 2.3, 0.3))
    if k3 > 0:
        text_center(d, 1340, "…and every “fix” I tried made it worse.", font(F_UI_M, 44), mix(BG, AMBER, k3))
    gl = 0.9 if (0.15 < t < 0.3 or 1.75 < t < 1.9) else 0
    return finish(im, t, extra_glitch=gl)

# ---------------- STORY ----------------
T = Term2(cols=36)
def until(x): T.t = max(T.t, x)
SC = {}
SC["s1"] = 0.2
T.wait(0.6); T.cmd("ls", cps=8); T.out("-", WHITE)
until(SC["s1"] + VD["s1"] + 0.15); T.mark("ls"); SC["s2"] = T.t
until(SC["s2"] + VD["s2"] - 1.3); T.mark("cat")
T.cmd("cat -", cps=7, after=0.2); T.out(""); T.mark("hang")
SC["s3"] = max(T.t + 0.3, SC["s2"] + VD["s2"] + 0.15)
until(SC["s3"] + VD["s3"] + 0.2); T.mark("typing"); SC["s4"] = T.t
T.typed("hello?", cps=7, after=0.3); T.out("hello?", WHITE); T.out(""); T.mark("echo")
until(SC["s4"] + VD["s4"] + 0.2); T.mark("ctrlc"); SC["s5"] = T.t
T.out("^C", DIM, gap=0.1); T.cmd("", after=0.1)
until(SC["s5"] + VD["s5"] + 0.5)
CUE["story"] = [(v, k) for k, v in SC.items()]
STORY_D = T.t

def story_scene(t):
    im = base(t + OFF["story"]); M = T.marks
    hang = M["hang"] <= t < M["ctrlc"]
    lines, _ = T.state(t)
    hl = {}
    if hang or (M["ctrlc"] <= t < M["ctrlc"] + 0.6):
        hl = {2: "bad"}
    T.draw(im, t, (40, 520, 1040, 1300), hl=hl, fsize=44)
    # narration
    story(im, "So I got into the server and listed the files…", t, SC["s1"], t_out=SC["s2"])
    story(im, "One file, literally named `-` Easy. cat it.", t, SC["s2"], t_out=SC["s3"])
    story(im, "…nothing. No output. No error. Just waiting.", t, SC["s3"], t_out=SC["s4"])
    story(im, "So I typed into it… and it REPEATED me?!", t, M["typing"], t_out=M["ctrlc"])
    story(im, "`Ctrl+C` to escape. Something's wrong.", t, M["ctrlc"], )
    # waiting timer badge
    if hang:
        el = t - M["hang"]; pulse = (math.sin(t * 8) + 1) / 2
        d = ImageDraw.Draw(im)
        lab = f"WAITING  0:{int(el):02d}"
        f = font(F_MONO_B, 34); tw = d.textlength(lab, font=f)
        d.rounded_rectangle([1000 - tw - 50, 1330, 1000, 1400], 16, fill=mix(RED, (120, 20, 35), pulse * 0.5))
        d.text((1000 - tw - 25, 1342), lab, font=f, fill=WHITE)
    explain(im, "ls", "list what's in this folder", t, 0.7, SC["s2"] + 0.4)
    explain(im, "cat", "show what's inside a file", t, SC["s2"] + 0.9, M["hang"])
    explain(im, "Ctrl+C", "stop whatever is running", t, M["ctrlc"] + 1.2, 99, col=AMBER)
    keycap(im, "Ctrl + C", W / 2, 1450, t, M["ctrlc"], t_out=M["ctrlc"] + 1.1)
    # camera: push in during the hang, shake at the freeze and at the echo
    z = 1.0 + 0.07 * ease_out(prog(t, M["hang"], 2.5)) * (1 - ease_out(prog(t, M["ctrlc"], 0.6)))
    sh = max(0, 1 - (t - M["hang"]) / 0.4) if t >= M["hang"] else 0
    sh = max(sh, max(0, 1 - (t - M["echo"]) / 0.4) if t >= M["echo"] else 0)
    im = camera(im, zoom=z, cx=W / 2, cy=760, shake=sh * 0.8, t=t)
    gl = 0.7 if (M["echo"] <= t < M["echo"] + 0.12) else 0
    return finish(im, t, extra_glitch=gl)


def flowbox(d, x, y, w, h, label, sub, k, col):
    d.rounded_rectangle([x, y, x + w, y + h], 22, fill=(16, 22, 30), outline=mix(BG, col, k), width=4)
    f = font(F_MONO_B, 40); tw = d.textlength(label, font=f)
    d.text((x + (w - tw) / 2, y + 34), label, font=f, fill=mix(BG, WHITE, k))
    f2 = font(F_UI_M, 28); tw2 = d.textlength(sub, font=f2)
    d.text((x + (w - tw2) / 2, y + 92), sub, font=f2, fill=mix(BG, DIM, k))

# ---------------- WRONG FIXES ----------------
WRONG = [
    ('cat "-"', "Still frozen.", "(the shell strips the quotes)"),
    ("cat -- -", "Still frozen.", "(-- ends options. - isn't one)"),
    ("cat \\-", "Still frozen.", "(escaping changes nothing)"),
]
XS = []; _v = 0.2 + VD["x0"]
for i in range(3):
    st = _v + 0.25 - 1.1 if i else _v - 0.3
    XS.append(st); _v = st + 1.1 + VD[f"x{i+1}"]
WRONG_D = _v + 0.6
CUE["wrong"] = [(0.2, "x0")] + [(XS[i] + 1.1, f"x{i+1}") for i in range(3)]
def wrong(t):
    im = base(t + OFF["wrong"]); d = ImageDraw.Draw(im)
    heading(im, "// FIXES I TRIED", t, 0.0, y=300, color=RED)
    shake = 0
    for i, (c, r1, r2) in enumerate(WRONG):
        st = XS[i]
        k = ease_out(prog(t, st, 0.35))
        if k <= 0: continue
        y = 420 + i * 350; dx = (1 - k) * 300
        layer = Image.new("RGBA", (W, H), (0, 0, 0, 0)); ld = ImageDraw.Draw(layer)
        ld.rounded_rectangle([60 + dx, y, 1020 + dx, y + 300], 24, fill=TERM_BG + (255,), outline=(44, 58, 74, 255), width=2)
        f = font(F_MONO, 50)
        n = int(len(c) * prog(t, st + 0.3, 0.6))
        ld.text((100 + dx, y + 36), "$ ", font=f, fill=GREEN + (255,))
        ld.text((100 + dx + ld.textlength("$ ", font=f), y + 36), c[:n], font=f, fill=WHITE + (255,))
        if t > st + 1.0:
            blink = int(t * 2.4) % 2 == 0
            if blink: ld.rectangle([100 + dx, y + 110, 128 + dx, y + 160], fill=GREEN + (255,))
            ld.text((150 + dx, y + 112), "(hangs…)", font=font(F_MONO, 36), fill=DIM + (255,))
        kr = ease_out(prog(t, st + 1.4, 0.3))
        if kr > 0:
            ld.text((100 + dx, y + 186), r1, font=font(F_UI, 38), fill=mix(BG, WHITE, kr) + (255,))
            ld.text((100 + dx, y + 236), r2, font=font(F_UI, 38), fill=mix(BG, AMBER, kr) + (255,))
        paste_alpha(im, layer, clamp(k))
        stamp(im, "x", 920, y + 95, t, st + 1.1, size=110)
        if st + 1.1 <= t < st + 1.4: shake = max(shake, 1 - (t - st - 1.1) / 0.3)
    im = camera(im, zoom=1.0, shake=shake * 0.6, t=t)
    return finish(im, t, flash_k=shake * 0.25, flash_col=RED)


# ---------------- HOW I FIGURED IT OUT ----------------
G = Term2(cols=36)
G.wait(1.3); G.cmd("man cat", cps=8, after=0.4)
for l, c in [("CAT(1)          User Commands", DIM), ("", WHITE), ("NAME", WHITE), ("  cat - concatenate files and print", WHITE),
             ("", WHITE), ("DESCRIPTION", WHITE), ("  With no FILE, or when FILE is -,", WHITE), ("  read standard input.", WHITE)]:
    G.out(l if l else " ", c, gap=0.05)
G1 = 0.3; G2 = max(G.t + 0.3, G1 + VD["g1"] + 0.2); G3 = G2 + VD["g2"] + 0.3
FIG_D = G3 + VD["g3"] + 0.6
CUE["figure"] = [(G1, "g1"), (G2, "g2"), (G3, "g3")]
def figure(t):
    im = base(t + OFF["figure"])
    heading(im, "// HOW I FIGURED IT OUT", t, 0.0, y=300, color=AMBER)
    if t < G3 + 0.4:
        lines, _ = G.state(t)
        hl = {7: "good", 8: "good"} if t >= G2 else {}
        a = 1 - prog(t, G3, 0.4)
        G.draw(im, t, (40, 400, 1040, 1240), hl=hl, fsize=36, alpha=a)
        explain(im, "man", "manual: the instruction\nbook for any command", t, G.marks.get("man", 1.3) + 1.2, G2, y=1280, col=AMBER)
        explain(im, "stdin", "whatever I type\non my keyboard", t, G2 + 3.2, G3, y=1280)
        if t >= G2:
            z = 1 + 0.12 * ease_out(prog(t, G2, 0.6)) * a
            im = camera(im, zoom=z, cx=W / 2, cy=950, t=t)
        return finish(im, t, flash_k=max(0, 1 - (t - G2) / 0.3) * 0.3 if t >= G2 else 0, flash_col=GREEN)
    tl = t - G3; d = ImageDraw.Draw(im)
    y0 = 620
    boxes = [(60, "KEYBOARD", "mine", AMBER), (400, "cat", "reads stdin", RED), (740, "SCREEN", "stdout", GREEN)]
    for i, (x, lab, sub, col) in enumerate(boxes):
        kk = ease_out(prog(tl, 0.1 + i * 0.3, 0.35))
        if kk > 0: flowbox(d, x, y0, 280, 160, lab, sub, kk, col)
    ka = ease_out(prog(tl, 1.0, 0.4))
    if ka > 0:
        for (xa, xb) in [(340, 400), (680, 740)]:
            d.line([(xa + 4, y0 + 80), (xa + 4 + (xb - xa - 8) * ka, y0 + 80)], fill=DIM, width=5)
        for j in range(3):
            p = ((tl - 1.0) * 0.6 + j / 3) % 1
            xp = 200 + p * 680; col = AMBER if xp < 540 else GREEN
            d.ellipse([xp - 11, y0 + 200, xp + 11, y0 + 222], fill=col)
        d.line([(200, y0 + 211), (880, y0 + 211)], fill=(40, 52, 66), width=2)
    kf = ease_out(prog(tl, 1.6, 0.4))
    if kf > 0:
        d.rounded_rectangle([400, y0 + 270, 680, y0 + 360], 18, outline=mix(BG, DIM, kf), width=3)
        d.text((436, y0 + 290), "file: -", font=font(F_MONO_B, 36), fill=mix(BG, DIM, kf))
        if tl > 2.1:
            d.line([(390, y0 + 315), (690, y0 + 315)], fill=RED, width=3)
            d.text((710, y0 + 292), "never opened", font=font(F_UI, 34), fill=RED)
    caption(im, "cat was reading MY keyboard.\nNot my file.", G3 + 2.6, t, y=1200, accent=RED)
    return finish(im, t, glitch_in=False, extra_glitch=0.7 if 0 <= tl < 0.12 else 0)

# ---------------- FIX ----------------
F = Term2(cols=36)
F.wait(max(0.6, 0.3 + VD["f1"] - 1.5)); F.cmd("cat ./-", cps=8, after=0.3); F.mark("out"); F.redacted(32); F.cmd("", after=0.1)
F2 = max(F.marks["out"] + 0.8, 0.3 + VD["f1"] + 0.2); F3 = F2 + VD["f2"] + 0.25
FIX_D = F3 + VD["f3"] + 0.5
CUE["fix"] = [(0.3, "f1"), (F2, "f2"), (F3, "f3")]
def fix(t):
    im = base(t + OFF["fix"]); M = F.marks
    heading(im, "// THE FIX", t, 0.0, y=300)
    F.draw(im, t, (40, 400, 1040, 820), hl={0: "good"} if t > M["out"] else {}, fsize=50)
    stamp(im, "ok", 930, 470 + 90, t, M["out"] + 0.1, size=120)
    k = ease_back(prog(t, F2, 0.4))
    if k > 0:
        d = ImageDraw.Draw(im)
        f = font(F_MONO_B, 150); s1 = "./"; s2 = "-"
        w1 = d.textlength(s1, font=f); w2 = d.textlength(s2, font=f)
        x = (W - w1 - w2) / 2; y = 900 + (1 - min(k, 1)) * 40
        d.rounded_rectangle([x - 20, y + 10, x + w1 + 6, y + 200], 18, fill=GREEN)
        d.text((x, y), s1, font=f, fill=BG); d.text((x + w1 + 10, y), s2, font=f, fill=WHITE)
        ka = ease_out(prog(t, F2 + 0.8, 0.4))
        if ka > 0:
            text_center(d, y + 240, ".  = this folder     /  = inside it", font(F_UI, 44), mix(BG, WHITE, ka))
            text_center(d, y + 305, "./-  = the file called  -  right here", font(F_UI, 44), mix(BG, GREEN, ka))
    caption(im, "also works:   cat < -     cat ~/-", F3, t, y=1440, accent=GREEN)
    fl = max(0, 1 - (t - M["out"]) / 0.35) if t >= M["out"] else 0
    return finish(im, t, flash_k=fl * 0.6, flash_col=GREEN)

# ---------------- RULE / OUTRO ----------------
R2 = 0.3 + VD["r1"] + 0.25
RULE_D = R2 + VD["r2"] + 0.9
CUE["rule"] = [(0.3, "r1"), (R2, "r2")]
CUE["hook"] = [(0.25, "hook")]
def rule(t):
    im = base(t + OFF["rule"]); d = ImageDraw.Draw(im)
    heading(im, "// WHAT I FIGURED OUT", t, 0.0, y=300)
    for i, (w, c) in enumerate([("A LONE DASH", WHITE), ("ISN'T A FILE.", WHITE), ("IT MEANS", DIM), ("“READ FROM ME.”", GREEN)]):
        kk = ease_back(prog(t, 0.6 + i * 0.35, 0.3))
        if kk > 0:
            text_center(d, 400 + i * 140, w, font(F_DISP, max(8, int(120 * min(kk, 1.1)))), c)
    k = ease_back(prog(t, R2, 0.4))
    if k > 0:
        text_center(d, 1060, "Starts with a dash? I give it a path:", font(F_UI, 46), mix(BG, WHITE, clamp(k)))
        f = font(F_MONO_B, 110); tw = d.textlength("cat ./-", font=f)
        d.rounded_rectangle([(W - tw) / 2 - 40, 1150, (W + tw) / 2 + 40, 1310], 24, fill=GREEN)
        d.text(((W - tw) / 2, 1160 + (1 - min(k, 1)) * 30), "cat ./-", font=f, fill=BG)
    return finish(im, t)

S = [("hook", 0.25 + VD["hook"] + 0.4), ("story", STORY_D), ("wrong", WRONG_D), ("figure", FIG_D), ("fix", FIX_D), ("rule", RULE_D)]
TOTAL = sum(dd for _, dd in S)
OFF = {}; _a = 0
for n, dd in S: OFF[n] = _a; _a += dd
FUNCS = {"hook": hook, "story": story_scene, "figure": figure, "wrong": wrong, "fix": fix, "rule": rule}

def watermark(im):
    d = ImageDraw.Draw(im); f = font(F_MONO_B, 40); s = "@zekkenjun"
    tw = d.textlength(s, font=f); x = (W - tw) / 2 + 14; y = 1680
    d.rounded_rectangle([x - 46, y - 12, x + tw + 22, y + 58], 35, fill=(6, 9, 13), outline=(44, 58, 74), width=2)
    d.ellipse([x - 30, y + 14, x - 12, y + 32], fill=GREEN)
    d.text((x, y), s, font=f, fill=(225, 232, 240))

# vertical-centring shift per scene (multiples of 60 keep the grid aligned); re-measure for new levels
SH = {"hook": 0, "story": 60, "wrong": 120, "figure": 120, "fix": 60, "rule": 180}
def final_frame(n, t):
    im = FUNCS[n](t); dy = SH.get(n, 0)
    if dy: im.paste(im.crop((0, 0, W, H - dy)), (0, dy))
    watermark(im)
    return im

if __name__ == "__main__":
    only = sys.argv[1:]
    for n, dd in S:
        if not only or n in only: encode(f"v3_{n}", dd, lambda t, n=n: final_frame(n, t))
    with open(f"{OUT}/list01.txt", "w") as fh:
        for n, _ in S: fh.write(f"file '{OUT}/v3_{n}.mp4'\n")
    subprocess.run(["ffmpeg", "-y", "-loglevel", "error", "-f", "concat", "-safe", "0", "-i", f"{OUT}/list01.txt",
                    "-c", "copy", f"{OUT}/v3_silent.mp4"], check=True)
    print("done", TOTAL)
