"""Generate voiceover lines (Kokoro, am_michael) and cache durations."""
import json, os, soundfile as sf
VOICE, SPEED = "am_michael", 1.08
DIR = "/home/claude/otw/vo"
LINES = {
    "hook": "One command froze my terminal. And every fix I tried, made it worse.",
    "s1": "So I got into the server, and ran L S to list the files.",
    "s2": "There's one file, literally called dash. Easy. Cat shows what's inside a file, so, cat dash.",
    "s3": "And... nothing. No output. No error. It just sits there.",
    "s4": "So I typed into it. And it repeated me back.",
    "s5": "Control C to get out. Something's off.",
    "x0": "So I tried the obvious fixes.",
    "x1": "First, quotes. Still frozen.",
    "x2": "Then a double dash, to end the options. Still frozen.",
    "x3": "Then I escaped it. Same thing.",
    "g1": "So I stopped guessing, and ran man cat. Man is short for manual. It's the instruction book that comes with every command. So man cat, shows me how cat actually works.",
    "g2": "And there it was. When the file is a dash, cat reads standard input. Standard input just means, whatever I type on my keyboard.",
    "g3": "Cat was never opening my file. It was reading my keyboard. That's why it echoed me back.",
    "f1": "Eventually, it worked with, cat dot slash dash.",
    "f2": "Dot means this folder. Slash means, inside it. So dot slash dash means, the file called dash, right here. A real file, not my keyboard.",
    "f3": "Redirecting it in, or the full home path, works too.",
    "r1": "What I figured out. A lone dash isn't a file name. It means, read from me.",
    "r2": "So now, any file that starts with a dash, I give it a path.",
}

def build():
    os.makedirs(DIR, exist_ok=True)
    meta_p = f"{DIR}/meta.json"
    meta = json.load(open(meta_p)) if os.path.exists(meta_p) else {}
    k = None
    for key, text in LINES.items():
        if meta.get(key, {}).get("text") == text and os.path.exists(f"{DIR}/{key}.wav"): continue
        if k is None:
            from kokoro_onnx import Kokoro
            k = Kokoro("/home/claude/tts/kokoro-v1.0.onnx", "/home/claude/tts/voices-v1.0.bin")
        a, sr = k.create(text, voice=VOICE, speed=SPEED, lang="en-us")
        sf.write(f"{DIR}/{key}.wav", a, sr)
        meta[key] = {"text": text, "dur": len(a) / sr, "sr": sr}
    json.dump(meta, open(meta_p, "w"), indent=1)
    return {k2: v["dur"] for k2, v in meta.items()}

if __name__ == "__main__":
    print(build())
