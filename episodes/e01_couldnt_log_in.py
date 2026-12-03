"""Short 1 — "I couldn't even log in"."""
import sys, os
sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "engine"))
from kit import *
SLUG = "s0"
LINES = {
    "hook": "First day of a hacking game. And I couldn't even log in.",
    "t1": "So I tried to S S H into the server. S S H is how you log in to another computer, from your terminal.",
    "t2": "Typed the password, and... permission denied.",
    "w0": "Two problems.",
    "w1": "First, S S H needs the exact username. It was dailycrack zero, not dailycrack.",
    "w2": "Second, without dash p, twenty two twenty, S S H knocks on port twenty two by default. That's the wrong door.",
    "k1": "What worked. The exact username, and the right port.",
    "k2": "And I'm in.",
    "b1": "Bonus. When you type the password, nothing shows on screen. Not even dots.",
    "b2": "That's normal. It's a security feature, not a bug.",
}
LINES["cta"] = CTA_LINE
VD, VODIR = vo_build(LINES, SLUG)

hook = Hook(VD, "hook", "ssh", [("DAY ONE.", WHITE), ("I COULDN'T", WHITE), ("EVEN LOG IN.", RED)], "…of a hacking game.")

# ---- what I tried ----
A = TermScene("tried", "// WHAT I TRIED", AMBER, fsize=40, box_h=440); T = A.T
e1 = A.say(VD, "t1", 0.3, "So I tried to SSH into the server…")
T.wait(1.2); T.cmd(f"ssh dailycrack@{HOST}", cps=13, after=0.4)
T.out(f"dailycrack@{HOST}'s password: ", DIM, gap=0.0); T.mark("pw")
t2 = max(T.t + 0.6, e1 + 0.2)
A.say(VD, "t2", t2, "Typed the password… Permission denied.")
T.t = t2 + VD["t2"] - 1.0; T.mark("err"); T.out("Permission denied, please try again.", RED, gap=0.1)
A.dur = t2 + VD["t2"] + 0.9
A.expl += [("ssh", "log in to another\ncomputer remotely", 1.6, t2, GREEN)]
A.hl.append((T.marks["err"], 99, {3: "bad"})); A.stamps.append((T.marks["err"], "x")); A.shakes.append(T.marks["err"])
A.flashes.append((T.marks["err"], RED)); A.sfx += [(T.marks["err"], "buzz", 1.0)]

# ---- why it failed ----
B = WhyScene(VD, [("ssh", True, False), ("dailycrack", False, False), (f"@{HOST}", True, False), ("-p 2220", False, True)], [
    dict(key="w1", hl=[1], label="should be: dailycrack0", title="Wrong username", sub="SSH needs the exact name.\nIt was dailycrack0."),
    dict(key="w2", hl=[3], label="missing!", title="No port", sub="Without -p 2220, SSH knocks\non port 22. Wrong door.",
         explain=("port", "a numbered door\non a server")),
], intro="w0")

# ---- what worked ----
C = TermScene("worked", "// WHAT WORKED", GREEN, fsize=40, box_h=440); F = C.T
e1 = C.say(VD, "k1", 0.3, "Exact username + the right port.")
F.wait(0.6); F.cmd(f"ssh dailycrack0@{HOST} -p 2220", cps=16, after=0.4)
F.out(f"dailycrack0@{HOST}'s password: ", DIM, gap=0.0)
F.t = max(F.t + 1.0, e1 + 0.2); F.mark("in"); F.out("", WHITE, gap=0.0); F.cmd("", prompt="dailycrack0@[server]:~$ ", after=0.1)
C.say(VD, "k2", F.marks["in"] + 0.1, "And I'm in.")
C.dur = F.marks["in"] + 0.1 + VD["k2"] + 1.0
C.expl += [("-p 2220", "use door (port) 2220", 2.4, F.marks["in"] - 0.1, GREEN),
           ("dailycrack0@[server]", "that's me, inside\nthe server", F.marks["in"] + 0.5, 99, GREEN)]
C.hl.append((F.marks["in"], 99, {3: "good"})); C.stamps.append((F.marks["in"], "ok")); C.flashes.append((F.marks["in"], GREEN))
C.sfx += [(F.marks["in"], "chime", 1.0)]

# ---- bonus ----
D = StackScene("bonus", VD, [
    ("b1", [("anton", "THE PASSWORD", WHITE, 130), ("anton", "IS INVISIBLE.", AMBER, 130), ("gap", 30), ("pwdemo",)]),
    ("b2", [("gap", 20), ("text", "Not even dots. That's normal.", WHITE), ("text", "It's a security feature, not a bug.", GREEN)]),
], heading_text="// BONUS", hcolor=AMBER)


SCENES = [hook, A, B, C, D, cta_scene(VD)]
off, _ = offsets(SCENES)
DROP = (off[1] + T.marks["err"], off[3])
if __name__ == "__main__":
    render(SLUG, SCENES, VODIR, DROP, f"{BASE}/build/zekkenjun_01_couldnt_log_in.mp4", stills="stills" in sys.argv)
