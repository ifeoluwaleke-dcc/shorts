"""Short 3 — "Spaces will ruin your day"."""
import sys, os
sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "engine"))
from kit import *
SLUG = "s2"
FN = "--spaces in this filename--"
LINES = {
    "hook": "This file name has spaces, and two dashes. Linux hated it.",
    "t1": "So I tried to cat it, like any other file.",
    "t2": "Unrecognized option? It's a file, not an option.",
    "w0": "Two problems.",
    "w1": "First, Linux splits commands on spaces. So it thought I meant four separate files.",
    "w2": "Second, anything starting with dash dash, gets read as an option. Not a file name.",
    "k1": "What worked. I typed cat, dot slash, dash dash spac. Then pressed Tab.",
    "k2": "And Tab filled in the rest.",
    "i1": "Dot slash fixes the dash problem. And Tab autocompletes the name, and escapes the spaces for you.",
    "i2": "Lesson. Press Tab. Always press Tab.",
}
LINES["cta"] = CTA_LINE
VD, VODIR = vo_build(LINES, SLUG)

hook = Hook(VD, "hook", FN, [("SPACES WILL", WHITE), ("RUIN YOUR DAY.", RED)], "Spaces + two dashes. Linux hated it.")

A = TermScene("tried", "// WHAT I TRIED", AMBER, fsize=38, box_h=520); T = A.T
e1 = A.say(VD, "t1", 0.3, "Tried to cat it like any other file…")
T.wait(0.7); T.cmd(f"cat {FN}", cps=20, after=0.35); T.mark("err")
T.out("cat: unrecognized option '--spaces'", RED, gap=0.1)
T.out("Try 'cat --help' for more information.", DIM, gap=0.1); T.cmd("", after=0.1)
t2 = max(T.t + 0.3, e1 + 0.2); A.say(VD, "t2", t2, "Unrecognized option?! It's a FILE.")
A.dur = t2 + VD["t2"] + 0.8
A.expl += [("cat", "show what's inside a file", 1.0, T.marks["err"] + 0.2, GREEN)]
A.hl.append((T.marks["err"], 99, {2: "bad"})); A.stamps.append((T.marks["err"], "x")); A.shakes.append(T.marks["err"])
A.flashes.append((T.marks["err"], RED)); A.sfx += [(T.marks["err"], "buzz", 1.0)]

B = WhyScene(VD, [("cat", True, False), ("--spaces", True, False), ("in", True, False), ("this", True, False), ("filename--", False, False)], [
    dict(key="w1", hl=[1, 2, 3, 4], label="4 separate things?!", title="Spaces split it", sub="Linux split the name on spaces:\n4 separate files."),
    dict(key="w2", hl=[1], label="read as an option", title="-- means option", sub="Anything starting with --\nis read as an option, not a file."),
], intro="w0")

C = TermScene("worked", "// WHAT WORKED", GREEN, fsize=38, box_h=520); F = C.T
e1 = C.say(VD, "k1", 0.3, "Typed `./--spac` … then hit TAB.")
F.wait(1.6); F.cmd("cat ./--spac", cps=6, after=0.0)
tab = max(F.t + 0.3, e1 - 0.4); F.t = tab + 0.35; F.mark("tab")
F.cmdr("cat ./--spaces\\ in\\ this\\ filename--", after=0.9); F.mark("out"); F.redacted(30); F.cmd("", after=0.1)
C.say(VD, "k2", max(F.marks["tab"] + 0.3, e1 + 0.15), "…and Tab filled in the rest.")
C.dur = max(F.t, F.marks["tab"] + 0.3 + VD["k2"]) + 1.2
C.keycaps.append(("TAB", tab, tab + 0.9, None))
C.expl += [("Tab", "autocomplete: finishes\nthe name for you", tab + 1.0, F.marks["out"] + 1.2, AMBER),
           ("\\ ", "escaped space =\npart of the name", F.marks["out"] + 1.3, 99, GREEN)]
C.hl.append((F.marks["out"], 99, {0: "good", 1: "good"})); C.stamps.append((F.marks["out"], "ok")); C.flashes.append((F.marks["out"], GREEN))
C.sfx += [(tab + 0.3, "keypress", 1.0), (F.marks["tab"], "glitch", 0.5), (F.marks["out"], "chime", 1.0)]

D = StackScene("works", VD, [
    ("i1", [("text", "./  fixes the dash problem", WHITE), ("text", "Tab autocompletes + escapes the spaces", GREEN), ("gap", 30)]),
    ("i2", [("anton", "PRESS TAB.", WHITE, 150), ("anton", "ALWAYS.", GREEN, 150), ("gap", 20), ("keycap", "TAB")]),
], heading_text="// WHY IT WORKS")

SCENES = [hook, A, B, C, D, cta_scene(VD)]
off, _ = offsets(SCENES)
DROP = (off[1] + T.marks["err"], off[3])
if __name__ == "__main__":
    render(SLUG, SCENES, VODIR, DROP, f"{BASE}/build/zekkenjun_03_spaces_ruin_your_day.mp4", stills="stills" in sys.argv)
