"""Short 2 — "This file broke my terminal"."""
import sys, os
sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "engine"))
from kit import *
SLUG = "s1"
LINES = {
    "hook": "A file named just a dash, froze my terminal.",
    "t1": "So I listed the files with L S. There was one file, called dash.",
    "t2": "Cat shows what's inside a file. So, cat dash.",
    "t3": "And... nothing. It just sat there.",
    "w1": "In Linux, a lone dash doesn't mean a file called dash. It means, read from the keyboard.",
    "w2": "So cat sat there, waiting for me to type something.",
    "k1": "What worked. Cat, dot slash dash.",
    "i1": "The dot slash means, in this folder. So now Linux sees a file path, not a special symbol.",
}
LINES["cta"] = CTA_LINE
VD, VODIR = vo_build(LINES, SLUG)

hook = Hook(VD, "hook", "cat -", [("ONE DASH", WHITE), ("FROZE MY", WHITE), ("TERMINAL.", RED)], "…a file named just  -", cursor=True)

A = TermScene("tried", "// WHAT I TRIED", AMBER, fsize=44, box_h=480); T = A.T
e1 = A.say(VD, "t1", 0.3, "Listed the files… just one, called `-`")
T.wait(1.4); T.cmd("ls", cps=8); T.out("-", WHITE)
t2 = e1 + 0.2; e2 = A.say(VD, "t2", t2, "cat shows what's inside a file. So…")
T.t = max(T.t, e2 - 1.0); T.cmd("cat -", cps=7, after=0.2); T.out(""); T.mark("hang")
t3 = max(T.t + 0.3, e2 + 0.2); A.say(VD, "t3", t3, "…nothing. It just sat there.")
ctrlc = t3 + VD["t3"] + 1.0; T.t = ctrlc; T.out("^C", DIM, gap=0.1); T.cmd("", after=0.1)
A.dur = ctrlc + 1.6
A.expl += [("ls", "list what's in this folder", 1.6, t2 + 0.5, GREEN), ("cat", "show what's inside a file", t2 + 0.6, T.marks["hang"], GREEN),
           ("Ctrl+C", "stop whatever is running", ctrlc + 0.3, 99, AMBER)]
A.hl.append((T.marks["hang"], ctrlc + 0.5, {2: "bad"})); A.timer = (T.marks["hang"], ctrlc)
A.shakes.append(T.marks["hang"]); A.keycaps.append(("Ctrl + C", ctrlc - 0.4, ctrlc + 0.25, None))
A.sfx += [(T.marks["hang"], "freeze", 1.0), (ctrlc - 0.05, "keypress", 1.0)]
A.sfx += [(T.marks["hang"] + k, "tick", 1.0) for k in range(1, int(ctrlc - T.marks["hang"]) + 1)]

B = WhyScene(VD, [("cat", True, False), ("-", False, False)], [
    dict(key="w1", hl=[1], label="= read from the keyboard", title="A lone - isn't a file", sub="In Linux it means:\nread from the keyboard.",
         explain=("stdin", "whatever I type\non my keyboard")),
    dict(key="w2", hl=[0], label="waiting for me…", title="cat waited for me", sub="It never opened the file.\nIt waited for me to type."),
])

C = TermScene("worked", "// WHAT WORKED", GREEN, fsize=48, box_h=420); F = C.T
e1 = C.say(VD, "k1", 0.3, "cat dot-slash-dash.")
F.wait(0.9); F.cmd("cat ./-", cps=8, after=0.3); F.mark("out"); F.redacted(30); F.cmd("", after=0.1)
C.dur = max(F.t, e1) + 1.2
C.hl.append((F.marks["out"], 99, {0: "good"})); C.stamps.append((F.marks["out"], "ok")); C.flashes.append((F.marks["out"], GREEN))
C.sfx += [(F.marks["out"], "chime", 1.0)]
C.expl += [("./-", "the file named -\nin this folder", F.marks["out"] + 0.4, 99, GREEN)]

D = StackScene("works", VD, [("i1", [("chip", "./"), ("anton", "= IN THIS FOLDER", WHITE, 120), ("gap", 20),
                                      ("text", "Now Linux sees a file path,", WHITE), ("text", "not a special symbol.", GREEN)])],
               heading_text="// WHY IT WORKS")

SCENES = [hook, A, B, C, D, cta_scene(VD)]
off, _ = offsets(SCENES)
DROP = (off[1] + T.marks["hang"], off[3])
if __name__ == "__main__":
    render(SLUG, SCENES, VODIR, DROP, f"{BASE}/build/zekkenjun_02_dash_froze_terminal.mp4", stills="stills" in sys.argv)
