"""Short 6 — "I fought the man page and lost"."""
import sys, os
sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "engine"))
from kit import *
SLUG = "s5"
HOME = "dailycrack@zekkenjun:~$ "
M07 = "dailycrack@zekkenjun:~/maybehere07$ "

def line_of(T, needle):
    """Index of the first terminal line containing `needle` once everything is printed."""
    lines, _ = T.state(1e9)
    for i, segs in enumerate(lines):
        if needle in "".join(s for s, c in segs if s != "RED"): return i
    raise ValueError(needle)

LINES = {
    "hook": "One file, hidden in twenty folders. I knew its exact size, and it still took me seven tries.",
    "m1": "I knew the file was one thousand and thirty three bytes, and not executable. So I dug through the folders by hand, with file, dot slash star.",
    "m2": "But that's twenty folders, with six files each. Way too slow.",
    "f1": "So I switched to find. Find searches every folder inside this one, automatically.",
    "f2": "I tried, find dot, dash size, one thousand and thirty three. Nothing came back.",
    "w1": "With no unit, find counts in five hundred and twelve byte blocks. Not bytes.",
    "w2": "One thousand and thirty three blocks is about half a megabyte. No file was that big.",
    "x0": "The man page says, dash size, n, then letters in brackets. And c means bytes. So I tried:",
    "x1": "c in brackets. Invalid size type.",
    "x2": "c stuck on the front. Invalid argument.",
    "x3": "c with a space. Invalid argument, again.",
    "g1": "Then it clicked. In the man page, n is the number. The brackets mean, add one of these letters after it. You don't type the brackets.",
    "g2": "The number comes first, and the unit sticks on the end. Like one thousand and thirty three kg.",
    "k1": "The fix. Find dot, dash size, one thousand and thirty three c, exclamation mark, dash executable.",
    "k2": "The exclamation mark means, not. One result.",
    "t1": "Plot twist. I went into that folder and ran L S. Dot file two wasn't there. It starts with a dot, so it's hidden. Same trick as the empty folder.",
    "t2": "I cat'd dash file two by mistake, and got a wall of junk.",
    "t3": "Then I tried to C D into the file. Not a directory. C D is for folders. Cat is for files.",
    "s1": "What finally worked. I copied the exact path find gave me.",
    "r1": "What I figured out. Find already gives you the full path. Use it as is.",
    "r2": "And in man pages, brackets mean optional. Not literal.",
}
LINES["cta"] = CTA_LINE
VD, VODIR = vo_build(LINES, SLUG)

hook = Hook(VD, "hook", "find . -size ???", [("SEVEN TRIES", WHITE), ("FOR ONE FILE.", RED)], "20 folders. I knew its exact size.")

# ---- the mistake ----
A = TermScene("mistake", "// THE MISTAKE", AMBER, fsize=34, box_h=620); T = A.T; T.prompt = HOME
e1 = A.say(VD, "m1", 0.3, "1033 bytes. Not executable. Searching by hand…")
T.wait(1.0); T.cmd("ls", cps=8)
T.out("maybehere00  maybehere01  maybehere02", WHITE, gap=0.03); T.out("maybehere03  maybehere04  …  maybehere19", WHITE, gap=0.3)
T.cmd("cd maybehere00", cps=14, after=0.2)
T.cmd("file ./*", cps=8, prompt="dailycrack@zekkenjun:~/maybehere00$ ", after=0.3)
for n in ["-file1: ASCII text", "-file2: ASCII text", "-file3: ASCII text", "spaces file1: ASCII text", "…"]:
    T.out("./" + n if n != "…" else n, DIM, gap=0.05)
t2 = max(T.t + 0.2, e1 + 0.2); A.say(VD, "m2", t2, "20 folders × 6 files. Way too slow.")
A.dur = t2 + VD["m2"] + 0.7
A.expl += [("file", "tells you a file's type", e1 - 2.5, t2, GREEN), ("20 × 6", "= 120 files by hand", t2 + 0.3, 99, RED)]

# ---- switching to find ----
B = TermScene("find", "// SWITCHING TO FIND", AMBER, fsize=36, box_h=420); U = B.T; U.prompt = HOME
e1 = B.say(VD, "f1", 0.3, "`find` searches every folder, automatically.")
t2 = e1 + 0.2; B.say(VD, "f2", t2, "`find . -size 1033` … nothing.")
U.t = t2 + 0.3; U.cmd("find . -size 1033", cps=14, after=0.6); U.mark("none"); U.cmd("", after=0.1)
B.dur = t2 + VD["f2"] + 0.9
B.expl += [("find", "searches every folder\ninside this one", 0.9, t2, GREEN), (".", "start right here", t2 + 0.2, U.marks["none"], GREEN),
           ("(nothing)", "no file matched", U.marks["none"] + 0.2, 99, RED)]
B.shift = 240
B.stamps.append((U.marks["none"], "x")); B.shakes.append(U.marks["none"]); B.sfx += [(U.marks["none"], "freeze", 0.9)]

# ---- why it failed ----
C = WhyScene(VD, [("find", True, False), (".", True, False), ("-size", True, False), ("1033", False, False), ("c", False, True)], [
    dict(key="w1", hl=[3], label="1033 BLOCKS, not bytes", title="No unit = 512-byte blocks", sub="find counted blocks,\nnot bytes."),
    dict(key="w2", hl=[4], label="the unit was missing", title="About half a megabyte", sub="1033 × 512 bytes.\nNo file was that big."),
])

# ---- fixes I tried ----
D = TermScene("tried", "// FIXES I TRIED", RED, fsize=33, box_h=700); V = D.T; V.prompt = HOME
e0 = D.say(VD, "x0", 0.3, "man page: `-size n[cwbkMG]` and c = bytes.")
V.wait(0.8); V.cmd("man find", cps=10, after=0.3); V.out("  -size n[cwbkMG]", AMBER, gap=0.05); V.out("     `c'  for bytes", WHITE, gap=0.2)
TRY = [("find . -size c[1033]", "find: invalid -size type `]'", "x1"),
       ("find . -size c1033", "find: Invalid argument `c1033' to -size", "x2"),
       ("find . -size c 1033", "find: Invalid argument `c' to -size", "x3")]
at = e0 + 0.2; errs = []
for cmd, err, key in TRY:
    V.t = max(V.t, at); V.cmd(cmd, cps=18, after=0.3); V.mark(key); errs.append(V.t); V.out(err, RED, gap=0.2)
    at = D.say(VD, key, V.t - 0.1, None) + 0.2
D.dur = at + 0.6
D.expl += [("man", "manual: the instruction\nbook for a command", 0.9, e0, AMBER)]
for i, (cmd, err, key) in enumerate(TRY):
    D.stamps.append((errs[i], "x")); D.shakes.append(errs[i]); D.sfx.append((errs[i], "buzz", 0.9))
D.hl.append((0, 99, {line_of(V, "-size n[cwbkMG]"): "good"}))
for _, err, _ in TRY: D.hl.append((0, 99, {line_of(V, err): "bad"}))
D.narr.append((e0 + 0.2, None, "Try 1… try 2… try 3."))

# ---- how I figured it out ----
E = StackScene("clicked", VD, [
    ("g1", [("chip", "-size n[cwbkMG]"), ("text", "n  =  the number", WHITE), ("text", "[ ]  =  add ONE of these letters after it", AMBER),
            ("text", "You never type the brackets.", RED), ("gap", 20)]),
    ("g2", [("anton", "1033c", GREEN, 170), ("text", "number first, unit on the end. Like 1033 kg.", WHITE)]),
], heading_text="// HOW I FIGURED IT OUT", hcolor=AMBER)

# ---- the fix ----
F = TermScene("fix", "// THE FIX", GREEN, fsize=33, box_h=440); X = F.T; X.prompt = HOME
e1 = F.say(VD, "k1", 0.3, "`find . -size 1033c ! -executable`")
X.wait(1.0); X.cmd("find . -size 1033c ! -executable", cps=11, after=0.4); X.mark("hit"); X.out("./maybehere07/.file2", GREEN, gap=0.1); X.cmd("", after=0.1)
t2 = max(e1 + 0.2, X.marks["hit"] + 0.2); F.say(VD, "k2", t2, "`!` means NOT. One result.")
F.dur = t2 + VD["k2"] + 0.9
F.expl += [("1033c", "1033 bytes", 2.0, X.marks["hit"], GREEN), ("!", "NOT", t2 + 0.2, t2 + 1.6, AMBER), ("-executable", "files you can run", t2 + 1.6, 99, GREEN)]
F.hl.append((X.marks["hit"], 99, {line_of(X, ".file2"): "good"})); F.stamps.append((X.marks["hit"], "ok")); F.flashes.append((X.marks["hit"], GREEN))
F.sfx += [(X.marks["hit"], "chime", 1.0)]

# ---- plot twist ----
G = TermScene("twist", "// PLOT TWIST", RED, fsize=31, box_h=720); Y = G.T; Y.prompt = HOME
e1 = G.say(VD, "t1", 0.3, "Went in, ran ls… `.file2` wasn't there. Hidden.")
Y.wait(1.4); Y.cmd("cd maybehere07", cps=14, after=0.2); Y.cmd("ls", cps=8, prompt=M07, after=0.2)
Y.out("-file1  -file2  -file3", WHITE, gap=0.03); Y.out("'spaces file1'  'spaces file2'  'spaces file3'", WHITE, gap=0.2); Y.mark("ls")
t2 = e1 + 0.2; e2 = G.say(VD, "t2", t2, "`cat ./-file2` by mistake… a wall of junk.")
Y.t = max(Y.t, t2 + 0.6); Y.cmd("cat ./-file2", cps=12, prompt=M07, after=0.2); Y.mark("junk")
for j in ["xX?dK  zq:b@V ~p0f Ul9eHm  .wQ", "  sA8;r K^ jT|n  Lo#v4 aZ  e(=", "b 7Hc  qW  m!_y Rt  ,nG2 kP%  u"]:
    Y.out(j, DIM, gap=0.05)
t3 = e2 + 0.2; G.say(VD, "t3", t3, "`cd` into the file? Not a directory.")
Y.t = max(Y.t, t3 + 1.0); Y.cmd("cd .file2", cps=10, prompt=M07, after=0.2); Y.mark("nodir")
Y.out("bash: cd: .file2: Not a directory", RED, gap=0.1); Y.cmd("", prompt=M07, after=0.1)
G.dur = t3 + VD["t3"] + 0.9
G.expl += [("ls", "…skips names that\nstart with a dot", Y.marks["ls"] + 0.3, t2, AMBER),
           ("cd", "for FOLDERS", Y.marks["nodir"] + 0.5, Y.marks["nodir"] + 2.6, AMBER), ("cat", "for FILES", Y.marks["nodir"] + 2.6, 99, GREEN)]
G.stamps.append((Y.marks["nodir"], "x")); G.shakes += [Y.marks["junk"], Y.marks["nodir"]]
G.sfx += [(Y.marks["junk"] + 0.3, "glitch", 0.5), (Y.marks["nodir"], "buzz", 1.0)]
G.hl.append((Y.marks["nodir"], 99, {line_of(Y, "Not a directory"): "bad"}))

# ---- what finally worked ----
H = TermScene("worked", "// WHAT FINALLY WORKED", GREEN, fsize=30, box_h=420); Z = H.T; Z.prompt = HOME
e1 = H.say(VD, "s1", 0.3, "Copied the exact path `find` gave me.")
Z.wait(1.0); Z.cmd("cat ./maybehere07/.file2", cps=12, after=0.4); Z.mark("ok"); Z.redacted(30); Z.cmd("", after=0.1)
H.dur = max(e1, Z.t) + 1.2
H.stamps.append((Z.marks["ok"], "ok")); H.flashes.append((Z.marks["ok"], GREEN)); H.sfx += [(Z.marks["ok"], "chime", 1.0)]

R = StackScene("figured_out", VD, [
    ("r1", [("anton", "FIND GIVES YOU", WHITE, 120), ("anton", "THE FULL PATH.", GREEN, 120), ("chip", "./maybehere07/.file2"), ("text", "Use it as-is.", WHITE)]),
    ("r2", [("gap", 20), ("anton", "[ ] = OPTIONAL", AMBER, 110), ("text", "in man pages. Not something you type.", WHITE)]),
], heading_text="// WHAT I FIGURED OUT")

SCENES = [hook, A, B, C, D, E, F, G, H, R, cta_scene(VD)]
off, _ = offsets(SCENES)
DROP = (off[2] + U.marks["none"], off[6])
if __name__ == "__main__":
    render(SLUG, SCENES, VODIR, DROP, f"{BASE}/build/zekkenjun_06_fought_man_page.mp4", stills="stills" in sys.argv)
