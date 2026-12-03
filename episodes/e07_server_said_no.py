"""Short 7 — "The whole server said no"."""
import sys, os
sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "engine"))
from kit import *
SLUG = "s6"
HOME = "dailycrack@zekkenjun:~$ "
HM = "dailycrack@zekkenjun:/home$ "
CMD = "find / -user dailycrack7 -group dailycrack6 -size 33c"
HIT = "/var/lib/dpkg/info/dailycrack7.password"
DENIED = ["/root", "/proc/tty/driver", "/proc/1/task/1/fd", "/proc/1/fdinfo", "/etc/ssl/private", "/var/log/apt",
          "/var/cache/ldconfig", "/home/dailycrack5/inhere", "/var/spool/cron", "/sys/kernel/debug"]

def line_of(T, needle):
    lines, _ = T.state(1e9)
    for i, segs in enumerate(lines):
        if needle in "".join(s for s, c in segs if s != "RED"): return i
    raise ValueError(needle)

LINES = {
    "hook": "I searched an entire server for one file. It told me, permission denied, over a hundred times.",
    "m1": "The file is thirty three bytes, owned by user dailycrack seven, group dailycrack six. And it's, somewhere on the server.",
    "m2": "I went into slash home, and found a folder called dailycrack seven, with data dot text inside. Jackpot?",
    "m3": "Cat said, permission denied. Wrong file.",
    "x1": "First, find dot, dash size, thirty three w. But w isn't bytes. It's two byte words. So I was looking for sixty six byte files.",
    "x2": "Then, dash exclamation mark executable. Paths must precede expression. The exclamation mark needs a space, then the full test.",
    "x3": "With that fixed, it found a hidden flag. Also, permission denied. A trap.",
    "g1": "I was only searching slash home. Somewhere on the server, means start at slash. The very top.",
    "g2": "And I had two clues I wasn't using. Who owns the file, and its group. Find has a test for each.",
    "k1": "The fix. Find slash, dash user dailycrack seven, dash group dailycrack six, dash size thirty three c.",
    "k2": "Slash searches the entire server. Dash user is who owns it. Dash group is its group. Thirty three c is thirty three bytes.",
    "t1": "Plot twist. A wall of permission denied, because most of the server isn't mine to read.",
    "t2": "But somewhere in the middle, one clean line.",
    "c1": "The clean version. Add, two, greater than, slash dev slash null.",
    "c2": "Two means error messages. Greater than means, send them to. And slash dev slash null, is Linux's black hole. All the noise disappears.",
    "r1": "What I figured out. Use every clue you're given. Each one is a filter.",
    "r2": "And when errors bury your answer, throw them in the black hole.",
}
LINES["cta"] = CTA_LINE
VD, VODIR = vo_build(LINES, SLUG)

hook = Hook(VD, "hook", "Permission denied", [("THE WHOLE SERVER", WHITE), ("SAID NO.", RED)], "…over a hundred times.")

# ---- the mistake ----
A = TermScene("mistake", "// THE MISTAKE", AMBER, fsize=34, box_h=560); T = A.T; T.prompt = HOME
e1 = A.say(VD, "m1", 0.3, "33 bytes. Owner: dailycrack7. Group: dailycrack6. Somewhere on the server.")
t2 = e1 + 0.2; e2 = A.say(VD, "m2", t2, "Found `/home/dailycrack7/data.txt` … jackpot?")
T.t = t2 + 0.3; T.cmd("cd /home", cps=12, after=0.2); T.cmd("ls", cps=8, prompt=HM, after=0.1)
T.out("dailycrack0  dailycrack1  …  dailycrack7  …", WHITE, gap=0.4)
T.cmd("ls dailycrack7", cps=12, prompt=HM, after=0.1); T.out("data.txt", GREEN, gap=0.2)
t3 = max(T.t + 0.2, e2 + 0.2); A.say(VD, "m3", t3, "Permission denied. Wrong file.")
T.t = max(T.t, t3 - 0.9); T.cmd("cat dailycrack7/data.txt", cps=20, prompt=HM, after=0.25); T.mark("err")
T.out("cat: dailycrack7/data.txt: Permission denied", RED, gap=0.1); T.cmd("", prompt=HM, after=0.1)
A.dur = t3 + VD["m3"] + 0.8
A.expl += [("33 bytes", "owner dailycrack7\ngroup dailycrack6", 0.9, t2, AMBER), ("cd", "go into a folder", t2 + 0.4, T.marks["err"] - 0.3, GREEN)]
A.hl.append((T.marks["err"], 99, {line_of(T, "Permission denied"): "bad"})); A.stamps.append((T.marks["err"], "x"))
A.shakes.append(T.marks["err"]); A.flashes.append((T.marks["err"], RED)); A.sfx += [(T.marks["err"], "buzz", 1.0)]

# ---- fixes I tried ----
B = TermScene("tried", "// FIXES I TRIED", RED, fsize=31, box_h=720); U = B.T; U.prompt = HM
at = 0.3; marks = {}
e = B.say(VD, "x1", at, "`33w` = 2-byte WORDS → I was hunting 66-byte files.")
U.wait(0.9); U.cmd("find . -size 33w", cps=14, after=0.5); marks["w"] = U.t; U.out("(nothing)", DIM, gap=0.1)
at = e + 0.2; e = B.say(VD, "x2", at, "`-!` needs a space, then the full test.")
U.t = max(U.t, at + 0.8); U.cmd("find . -size 33c -! executable", cps=20, after=0.25); marks["pmp"] = U.t
U.out("find: paths must precede expression: `-!'", RED, gap=0.2)
at = e + 0.2; e = B.say(VD, "x3", at, "A hidden flag?! … also Permission denied.")
U.t = max(U.t, at + 0.2); U.cmd("find . -size 33c ! -executable", cps=22, after=0.25); U.out("./dailycrack25/.flag", AMBER, gap=0.3)
U.cmd("cat ./dailycrack25/.flag", cps=20, after=0.25); marks["trap"] = U.t
U.out("cat: ./dailycrack25/.flag: Permission denied", RED, gap=0.1)
B.dur = e + 0.8
B.expl += [("w", "2-byte words (33w = 66 bytes)", marks["w"] + 0.2, marks["pmp"] - 0.3, AMBER), ("!", "NOT, then a space + the test", marks["pmp"] + 0.4, marks["trap"] - 0.8, AMBER),
           ("trap", "a decoy I can't read", marks["trap"] + 0.3, 99, RED)]
for k in ("w", "pmp", "trap"): B.stamps.append((marks[k], "x")); B.shakes.append(marks[k]); B.sfx.append((marks[k], "buzz", 0.9))
B.hl += [(marks["pmp"], 99, {line_of(U, "paths must precede"): "bad"}), (marks["trap"], 99, {line_of(U, ".flag: Permission"): "bad"})]

# ---- how I figured it out ----
C = StackScene("clicked", VD, [
    ("g1", [("text", "/home  =  one folder", DIM), ("chip", "/"), ("text", "=  the WHOLE server, from the very top", WHITE), ("gap", 20)]),
    ("g2", [("text", "Clues I wasn't using:", AMBER), ("text", "owner dailycrack7   →   -user", WHITE), ("text", "group dailycrack6   →   -group", WHITE)]),
], heading_text="// HOW I FIGURED IT OUT", hcolor=AMBER)

# ---- the fix ----
D = TermScene("fix", "// THE FIX", GREEN, fsize=33, box_h=300); V = D.T; V.prompt = HOME
e1 = D.say(VD, "k1", 0.3, "Every clue = a filter.")
V.wait(0.9); V.cmd(CMD, cps=13, after=0.3); V.mark("typed")
t2 = max(e1 + 0.2, V.t); D.say(VD, "k2", t2, None)
q = VD["k2"] / 4
D.expl += [("/", "search the ENTIRE server", t2, t2 + q, GREEN), ("-user", "who owns it", t2 + q, t2 + 2 * q, GREEN),
           ("-group", "which group it's in", t2 + 2 * q, t2 + 3 * q, GREEN), ("33c", "33 bytes", t2 + 3 * q, 99, GREEN)]
D.dur = t2 + VD["k2"] + 0.6

# ---- plot twist ----
E = TermScene("twist", "// PLOT TWIST", RED, fsize=29, box_h=860); X = E.T; X.prompt = HOME
e1 = E.say(VD, "t1", 0.3, "A WALL of Permission denied.")
X.wait(0.3); X.cmd(CMD, cps=200, after=0.3)
for i, d in enumerate(DENIED * 2):
    if i == 13: X.mark("hit"); X.out(HIT, GREEN, gap=0.18)
    X.out(f"find: '{d}': Permission denied", RED, gap=0.12)
t2 = max(e1 + 0.2, X.t); E.say(VD, "t2", t2, "…and ONE clean line in the middle.")
E.dur = t2 + VD["t2"] + 1.0
E.hl.append((t2, 99, {line_of(X, HIT): "good"})); E.stamps.append((t2 + 0.3, "ok")); E.flashes.append((t2 + 0.3, GREEN))
E.shakes.append(1.2); E.sfx += [(1.0 + i * 0.4, "tick", 0.6) for i in range(8)] + [(t2 + 0.3, "chime", 0.8)]

# ---- the clean version ----
F = TermScene("clean", "// THE CLEAN VERSION", GREEN, fsize=30, box_h=440); Y = F.T; Y.prompt = HOME
e1 = F.say(VD, "c1", 0.3, "Add `2>/dev/null`")
Y.wait(0.8); Y.cmd(CMD + " 2>/dev/null", cps=22, after=0.5); Y.mark("out"); Y.out(HIT, GREEN, gap=0.1); Y.cmd("", after=0.1)
t2 = max(e1 + 0.2, Y.marks["out"] + 0.3); F.say(VD, "c2", t2, "All the noise → the black hole.")
q = VD["c2"] / 3
F.expl += [("2", "error messages", t2, t2 + q, AMBER), (">", "send them to…", t2 + q, t2 + 2 * q, AMBER),
           ("/dev/null", "Linux's black hole", t2 + 2 * q, 99, GREEN)]
F.hl.append((Y.marks["out"], 99, {line_of(Y, HIT): "good"})); F.stamps.append((Y.marks["out"], "ok")); F.flashes.append((Y.marks["out"], GREEN))
F.sfx += [(Y.marks["out"], "chime", 1.0)]
F.dur = t2 + VD["c2"] + 0.8

R = StackScene("figured_out", VD, [
    ("r1", [("anton", "EVERY CLUE", WHITE, 140), ("anton", "IS A FILTER.", GREEN, 140), ("text", "owner · group · size · where to look", DIM)]),
    ("r2", [("gap", 20), ("text", "Errors burying the answer?", WHITE), ("chip", "2>/dev/null")]),
], heading_text="// WHAT I FIGURED OUT")

SCENES = [hook, A, B, C, D, E, F, R, cta_scene(VD)]
off, _ = offsets(SCENES)
DROP = (off[1] + T.marks["err"], off[6])
if __name__ == "__main__":
    render(SLUG, SCENES, VODIR, DROP, f"{BASE}/build/zekkenjun_07_server_said_no.mp4", stills="stills" in sys.argv)
