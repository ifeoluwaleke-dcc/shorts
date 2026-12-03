"""Short 5 — "Tab lied to me"."""
import sys, os
sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "engine"))
from kit import *
SLUG = "s4"
FILES = [f"-file0{i}" for i in range(10)]
GARBAGE = ["▒Ã¢¶‡ÿ£Ø¥ß¤Ð§©®±", "þ¿ÆÐ×÷øµ¶·¸¹º»¼", "ç½ã¾€�▒Ù¼Ë¹¥Þ", "¤¬ÿ°¯ª©Ï¨Â«¤®Ð"]
LINES = {
    "hook": "Tab autocomplete has saved me every time. This time, it set me up.",
    "m1": "One of ten files holds the password. They're named dash file zero zero, through dash file zero nine.",
    "m2": "I typed cat, dot slash dash f, and pressed Tab. It filled in dash file zero, and stopped.",
    "m3": "I pressed Enter, and got: no such file or directory.",
    "w1": "All ten names start with dash file zero. Tab only fills in what every match has in common. Then it waits for me.",
    "w2": "Pressing Tab twice would have listed all ten.",
    "x1": "So I went brute force. I ran cat on every file, one by one.",
    "x2": "Nine of them spat out garbage symbols. Dash file zero seven printed clean text. That was the password.",
    "g1": "Those nine files are binary. Raw data that isn't meant for humans.",
    "g2": "Cat dumps the raw bytes anyway, and the terminal tries to draw them as letters.",
    "p1": "The proper fix. File, dot slash star.",
    "p2": "The file command tells you what type each file is, without opening it. Star means every file in the folder.",
    "p3": "One command, and the only one marked as text, is the answer.",
    "r1": "What I figured out. Don't open ten files, when one command can check them all.",
    "r2": "And if Tab stops early, press it twice.",
}
LINES["cta"] = CTA_LINE
VD, VODIR = vo_build(LINES, SLUG)

hook = Hook(VD, "hook", "cat ./-f ⇥", [("TAB", WHITE), ("LIED TO ME.", RED)], "It saved me every time. Not this one.")

# ---- the mistake ----
A = TermScene("mistake", "// THE MISTAKE", AMBER, fsize=38, box_h=500); T = A.T
e1 = A.say(VD, "m1", 0.3, "10 files. One holds the password.")
T.wait(1.0); T.cmd("ls", cps=8); T.out("  ".join(FILES[:4]), WHITE, gap=0.05); T.out("  ".join(FILES[4:8]), WHITE, gap=0.05); T.out("  ".join(FILES[8:]), WHITE)
t2 = e1 + 0.2; A.say(VD, "m2", t2, "Typed `cat ./-f` … pressed TAB.")
T.t = max(T.t, t2 + 1.2); T.cmd("cat ./-f", cps=7, after=0.0)
tab = T.t + 0.4; T.t = tab + 0.35; T.mark("tab"); T.cmdr("cat ./-file0", after=0.2)
t3 = max(T.t + 0.6, t2 + VD["m2"] + 0.15); A.say(VD, "m3", t3, "Enter… No such file or directory.")
T.t = t3 + 1.4; T.mark("err"); T.out("cat: ./-file0: No such file or directory", RED, gap=0.1); T.cmd("", after=0.1)
A.dur = t3 + VD["m3"] + 0.9
A.keycaps.append(("TAB", tab, tab + 0.9, None))
A.expl += [("ls", "list what's in this folder", 1.2, t2 + 0.5, GREEN), ("Tab", "autocomplete the name", T.marks["tab"] + 0.3, T.marks["err"], AMBER)]
A.hl.append((T.marks["tab"], T.marks["err"], {4: "good"})); A.hl.append((T.marks["err"], 99, {5: "bad"}))
A.stamps.append((T.marks["err"], "x")); A.shakes.append(T.marks["err"]); A.flashes.append((T.marks["err"], RED))
A.sfx += [(tab + 0.3, "keypress", 1.0), (T.marks["err"], "buzz", 1.0)]

# ---- why it failed ----
B = WhyScene(VD, [("cat", True, False), ("./-file0", False, False), ("?", False, True)], [
    dict(key="w1", hl=[1], label="all 10 names start like this", title="Tab fills the common part", sub="Every match starts with -file0,\nso Tab stops and waits for me."),
    dict(key="w2", hl=[2], label="Tab, Tab = list all ten", title="Press Tab twice", sub="Double Tab would have\nlisted every match."),
])

# ---- what I tried next ----
C = TermScene("brute", "// WHAT I TRIED NEXT", RED, fsize=38, box_h=560); U = C.T
e1 = C.say(VD, "x1", 0.3, "Brute force: cat every file, one by one.")
U.wait(1.2)
for i in range(4):
    U.cmd(f"cat ./{FILES[i]}", cps=26, after=0.15); U.out(GARBAGE[i], DIM, gap=0.25)
U.out("…", DIM, gap=0.3)
t2 = max(U.t, e1 + 0.15); C.say(VD, "x2", t2, "Nine spat out garbage. `-file07` was clean.")
U.t = t2 + 2.6; U.cmd("cat ./-file07", cps=14, after=0.2); U.mark("ok"); U.redacted(30); U.cmd("", after=0.1)
C.dur = t2 + VD["x2"] + 0.9
C.expl += [("cat", "show what's inside a file", 1.4, t2, GREEN), ("-file07", "the only clean text", U.marks["ok"] + 0.5, 99, GREEN)]
C.stamps.append((U.marks["ok"], "ok")); C.flashes.append((U.marks["ok"], GREEN)); C.sfx += [(U.marks["ok"], "chime", 0.8)]
C.sfx += [(1.2 + i * 0.95 + 0.6, "glitch", 0.35) for i in range(4)]

# ---- why the garbage ----
D = StackScene("garbage", VD, [
    ("g1", [("anton", "BINARY.", RED, 160), ("text", "Raw data. Not meant for humans.", WHITE), ("gap", 20)]),
    ("g2", [("text", "cat dumps the raw bytes anyway…", WHITE), ("text", "…and the terminal draws them as letters.", AMBER), ("gap", 20), ("chip", "▒Ã¢¶‡ÿ£Ø")]),
], heading_text="// WHY THE GARBAGE", hcolor=RED)

# ---- the proper fix ----
E = TermScene("fix", "// THE PROPER FIX", GREEN, fsize=34, box_h=760); F = E.T
e1 = E.say(VD, "p1", 0.3, "`file ./*`")
F.wait(0.8); F.cmd("file ./*", cps=7, after=0.4); F.mark("out")
for n in FILES:
    F.out(f"./{n}: {'ASCII text' if n == '-file07' else 'data'}", GREEN if n == "-file07" else WHITE, gap=0.06)
F.cmd("", after=0.1)
t2 = e1 + 0.2; e2 = E.say(VD, "p2", t2, "Checks every file's type. Opens none.")
t3 = e2 + 0.2; E.say(VD, "p3", t3, "Only one says text. That's the answer.")
E.dur = t3 + VD["p3"] + 0.9
mid = t2 + VD["p2"] * 0.55
E.expl += [("file", "tells you a file's type\nwithout opening it", t2 + 0.3, mid, GREEN), ("*", "every file in this folder", mid, t3, GREEN),
           ("ASCII text", "readable, human text", t3 + 0.4, 99, GREEN)]
E.hl.append((t3, 99, {8: "good"})); E.stamps.append((t3 + 0.2, "ok")); E.flashes.append((t3 + 0.2, GREEN))
E.sfx += [(F.marks["out"], "pop", 0.7), (t3 + 0.2, "chime", 1.0)]

R = StackScene("figured_out", VD, [
    ("r1", [("anton", "DON'T OPEN", WHITE, 130), ("anton", "TEN FILES.", WHITE, 130), ("text", "One command can check them all:", DIM), ("chip", "file ./*")]),
    ("r2", [("gap", 20), ("text", "Tab stopped early? Press it twice.", GREEN), ("keycap", "TAB TAB")]),
], heading_text="// WHAT I FIGURED OUT")

SCENES = [hook, A, B, C, D, E, R, cta_scene(VD)]
off, _ = offsets(SCENES)
DROP = (off[1] + T.marks["err"], off[5])
if __name__ == "__main__":
    render(SLUG, SCENES, VODIR, DROP, f"{BASE}/build/zekkenjun_05_tab_lied.mp4", stills="stills" in sys.argv)
