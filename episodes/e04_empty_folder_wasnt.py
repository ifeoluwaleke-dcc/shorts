"""Short 4 — "The folder was empty. It wasn't."."""
import sys, os
sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "engine"))
from kit import *
SLUG = "s3"
HID = "...Hiding-From-You"
IN = "dailycrack@zekkenjun:~/inhere$ "
LINES = {
    "hook": "I opened a folder, and it was empty. Except, it wasn't.",
    "m1": "So I got into the server. There's one folder, called in here.",
    "m2": "I went in with C D, and ran L S, to list what's inside.",
    "m3": "Nothing. Ran it again. Still nothing.",
    "x1": "So I backed out, and tried cat in here. Linux said: is a directory. A folder isn't a file, so you can't read it.",
    "x2": "I went back in, and ran L S again. Still empty.",
    "g1": "Then I typed cat, dot slash, and pressed Tab.",
    "g2": "Tab doesn't care what's hidden. It autocompleted a file called, dot dot dot, hiding from you.",
    "w1": "In Linux, any file whose name starts with a dot, is hidden. That's not a setting. It's built into how the system works.",
    "w2": "Plain L S skips every name that starts with a dot. Config files hide this way, so they don't clutter your folders.",
    "p1": "The proper fix. L S, dash a. Dash a means all. Show everything, hidden files included.",
    "p2": "And there's the file. Plus dot, which is this folder, and dot dot, the folder above.",
    "r1": "What I figured out. Empty doesn't mean empty.",
    "r2": "If a folder looks empty, run L S dash a, before you believe it.",
}
LINES["cta"] = CTA_LINE
VD, VODIR = vo_build(LINES, SLUG)

hook = Hook(VD, "hook", "$ ls", [("EMPTY FOLDER.", WHITE), ("EXCEPT", WHITE), ("IT WASN'T.", RED)], "I opened a folder… and it was empty.", cursor=True)

# ---- the mistake ----
A = TermScene("mistake", "// THE MISTAKE", AMBER, fsize=40, box_h=500); T = A.T
e1 = A.say(VD, "m1", 0.3, "Got into the server. One folder: `inhere`")
T.wait(1.0); T.cmd("ls", cps=8); T.out("inhere", WHITE)
t2 = e1 + 0.2; e2 = A.say(VD, "m2", t2, "Went in with cd, listed it with ls…")
T.t = max(T.t, t2 + 0.6); T.cmd("cd inhere", cps=12, after=0.3)
T.t = max(T.t, e2 - 0.9); T.cmd("ls", cps=8, prompt=IN, after=0.5); T.mark("empty1")
t3 = max(T.t, e2 + 0.15); A.say(VD, "m3", t3, "Nothing. Ran it again. Still nothing.")
T.t = t3 + 1.1; T.cmd("ls", cps=8, prompt=IN, after=0.6); T.mark("empty2"); T.cmd("", prompt=IN, after=0.1)
A.dur = t3 + VD["m3"] + 0.8
A.expl += [("ls", "list what's in this folder", 1.3, t2 + 0.5, GREEN), ("cd", "go into a folder", t2 + 0.6, T.marks["empty1"], GREEN),
           ("ls", "…shows NOTHING", T.marks["empty1"] + 0.2, 99, RED)]
A.shakes += [T.marks["empty1"], T.marks["empty2"]]; A.sfx += [(T.marks["empty1"], "freeze", 0.9), (T.marks["empty2"], "glitch", 0.6)]

# ---- fixes I tried ----
B = TermScene("tried", "// FIXES I TRIED", RED, fsize=40, box_h=500); U = B.T
e1 = B.say(VD, "x1", 0.3, "Backed out and tried `cat inhere` …")
U.wait(1.2); U.cmd("cd ..", cps=8, prompt=IN, after=0.3)
U.cmd("cat inhere", cps=11, after=0.3); U.mark("err"); U.out("cat: inhere: Is a directory", RED, gap=0.1)
U.t = max(U.t, e1 + 0.2); t2 = U.t; B.say(VD, "x2", t2, "Back in. ls again. Still empty.")
U.cmd("cd inhere", cps=12, after=0.3); U.cmd("ls", cps=8, prompt=IN, after=0.4); U.mark("empty"); U.cmd("", prompt=IN, after=0.1)
B.dur = t2 + VD["x2"] + 0.8
B.expl += [("cd ..", "go back up one folder", 1.3, U.marks["err"], GREEN),
           ("Is a directory", "a folder isn't a file.\nYou can't read it.", U.marks["err"] + 0.4, t2, RED)]
B.hl.append((U.marks["err"], t2 + 1.5, {2: "bad"})); B.stamps.append((U.marks["err"], "x")); B.shakes += [U.marks["err"], U.marks["empty"]]
B.flashes.append((U.marks["err"], RED)); B.sfx += [(U.marks["err"], "buzz", 1.0), (U.marks["empty"], "buzz", 0.7)]

# ---- how I figured it out ----
C = TermScene("figured", "// HOW I FIGURED IT OUT", AMBER, fsize=40, box_h=440); G = C.T
G.prompt = IN
e1 = C.say(VD, "g1", 0.3, "Typed `cat ./` … and pressed TAB.")
G.wait(1.0); G.cmd("cat ./", cps=6, after=0.0)
tab = max(G.t + 0.3, e1 - 0.5); G.t = tab + 0.35; G.mark("tab")
G.cmdr(f"cat ./{HID}", after=0.2)
t2 = max(G.t, e1 + 0.15); C.say(VD, "g2", t2, "Tab doesn't care what's hidden.")
G.t = t2 + VD["g2"] - 0.6; G.mark("out"); G.redacted(30); G.cmd("", after=0.1)
C.dur = t2 + VD["g2"] + 1.0
C.keycaps.append(("TAB", tab, tab + 0.9, None))
C.expl += [("Tab", "autocomplete: shows\nwhat's REALLY there", G.marks["tab"] + 0.4, G.marks["out"], AMBER),
           (HID, "the hidden file", G.marks["out"] + 0.2, 99, GREEN)]
C.hl.append((G.marks["tab"], 99, {0: "good"})); C.flashes.append((G.marks["tab"], GREEN)); C.stamps.append((G.marks["out"], "ok"))
C.sfx += [(tab + 0.3, "keypress", 1.0), (G.marks["tab"], "glitch", 0.7), (G.marks["tab"], "chime", 0.8)]

# ---- why ls didn't show it ----
D = WhyScene(VD, [(".", False, False), (HID[1:], False, False)], [
    dict(key="w1", hl=[0], label="starts with a dot = hidden", title="Dot first = hidden", sub="Built into how Linux works.\nNot a setting."),
    dict(key="w2", hl=[0], label="plain ls skips it", title="Plain ls skips dot-files", sub="Config files hide this way\nso they don't clutter folders."),
], heading_text="// WHY LS DIDN'T SHOW IT")

# ---- the proper fix ----
E = TermScene("fix", "// THE PROPER FIX", GREEN, fsize=44, box_h=400); F = E.T
F.prompt = IN
e1 = E.say(VD, "p1", 0.3, "`ls -a` → a = ALL. Hidden files included.")
F.wait(1.2); F.cmd("ls -a", cps=7, after=0.0)
F.t = max(F.t + 0.3, e1 - 0.2); F.mark("out"); F.out(f".  ..  {HID}", GREEN, gap=0.1); F.cmd("", after=0.1)
t2 = e1 + 0.2; E.say(VD, "p2", t2, "There's the file. Plus `.` and `..`")
E.dur = t2 + VD["p2"] + 0.9
mid = t2 + VD["p2"] * 0.45
E.expl += [("-a", "all: show everything,\nhidden files too", 1.8, t2, GREEN),
           (".", "this folder", t2 + 1.4, mid, GREEN), ("..", "the folder above", mid, 99, GREEN)]
E.hl.append((F.marks["out"], 99, {1: "good"})); E.stamps.append((F.marks["out"], "ok")); E.flashes.append((F.marks["out"], GREEN))
E.sfx += [(F.marks["out"], "chime", 1.0)]

R = StackScene("figured_out", VD, [
    ("r1", [("anton", "EMPTY", WHITE, 140), ("anton", "DOESN'T MEAN", DIM, 140), ("anton", "EMPTY.", GREEN, 140)]),
    ("r2", [("gap", 20), ("text", "Folder looks empty? Before you believe it:", WHITE), ("gap", 10), ("chip", "ls -a")]),
], heading_text="// WHAT I FIGURED OUT")

SCENES = [hook, A, B, C, D, E, R, cta_scene(VD)]
off, _ = offsets(SCENES)
DROP = (off[1] + T.marks["empty1"], off[3] + G.marks["tab"])
if __name__ == "__main__":
    render(SLUG, SCENES, VODIR, DROP, f"{BASE}/build/zekkenjun_04_empty_folder_wasnt.mp4", stills="stills" in sys.argv)
