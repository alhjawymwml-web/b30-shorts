"""Makes the Gemini (Puck) voice-overs that run.txt needs, before the render: python3 voices/gemini.py

"story N ep1" and "flash N 09-12": every id without a link in voices/flash.json. Each voice is made once and kept
in a pre-release voice-ID-HASH (HASH = of the text), so a second render does not use the free day limit again (10 files a day).
The key is the GitHub secret GEMINI_API_KEY. Only this step gets it. It is never printed.
"""
import base64, hashlib, json, os, re, subprocess, sys, time, urllib.error, urllib.request, wave
from pathlib import Path

API = "https://generativelanguage.googleapis.com/v1beta/"
WANT, VOICE = "gemini-3.8-flash-tts", "Puck"
OUT, MORE = Path("/tmp/flash"), []  # MORE: other free speech models, each has its own day limit. Only for a person of a comedy episode


def stop(m):
    print("::error::" + m); sys.exit(1)


def call(path, body=None):
    key = (os.environ.get("GEMINI_API_KEY") or "").strip() or stop("The secret GEMINI_API_KEY is missing")
    q = urllib.request.Request(API + path, data=json.dumps(body).encode() if body else None, headers={"x-goog-api-key": key, "Content-Type": "application/json"})
    try:
        with urllib.request.urlopen(q, timeout=240) as r:
            return r.status, json.loads(r.read())
    except urllib.error.HTTPError as e:
        return e.code, {"error": e.read().decode("utf-8", "replace").replace(key, "***")[:700]}
    except OSError as e:
        return 0, {"error": type(e).__name__}


def model():
    c, d = call("models?pageSize=1000")
    if c != 200:
        stop(f"Gemini refused the key: HTTP {c} {d['error']}")
    names = [m["name"].split("/")[-1] for m in d["models"]]
    hit = sorted((n for n in names if n.startswith(WANT)), key=len)
    MORE.extend(sorted((n for n in names if "flash" in n and "tts" in n and not n.startswith(WANT)), reverse=True))
    print("Gemini key works. Speech models:", ", ".join(n for n in names if "tts" in n))
    return hit[0] if hit else stop("No model " + WANT)


def make(name, text, f, voice=VOICE, how=None):
    for k in range(3 + len(MORE)):
        c, d = call(f"models/{name}:generateContent", {"contents": [{"parts": [{"text": (how + "\n\n" if how else "") + text}]}], "generationConfig": {"responseModalities": ["AUDIO"], "speechConfig": {"voiceConfig": {"prebuiltVoiceConfig": {"voiceName": voice}}}}})
        part = next((p["inlineData"] for x in d.get("candidates", []) for p in x.get("content", {}).get("parts", []) if "inlineData" in p), None)
        if part:
            raw, rate = base64.b64decode(part["data"]), int((re.search(r"rate=(\d+)", part["mimeType"]) or [0, 24000])[1])
            if raw[:4] == b"RIFF":
                f.write_bytes(raw)
            else:
                with wave.open(str(f), "wb") as w:
                    w.setnchannels(1); w.setsampwidth(2); w.setframerate(rate); w.writeframes(raw)
            return
        if c in (404, 429) and how is not None and MORE and ("PerDay" in d["error"] or "per day" in d["error"] or c == 404):
            name = MORE.pop(0); print("Day limit, next model:", name); continue
        if c == 429 and "PerDay" in d.get("error", ""):
            stop("The free day limit of Gemini is used up. It resets at about 11:00 Baghdad")
        print("Gemini HTTP", c, str(d.get("error") or d)[:500]); time.sleep(25)
    stop("Gemini made no voice")


def jobs():
    a = Path("run.txt").read_text().split("\n")[0].split()
    who = next((f for f in (Path(f"{d}/{a[2]}.json") for d in ("floor", "hero", "drama")) if f.exists()), None) if a[:1] == ["voice"] else None
    if who:  # "voice N e01": one file for each person of an episode
        e = json.loads(who.read_text(encoding="utf-8"))
        return [(f"{e['id']}{w}", "\n\n".join(l["say"] for l in e["lines"] if l["who"] == w), v, how) for w, (v, how, *_) in e["voices"].items()]
    if a[:1] in (["story"], ["voice"]):  # "voice N ep2" makes only the voice of a story
        e = json.loads(Path(f"story/{a[2]}.json").read_text(encoding="utf-8"))
        return [(e["id"], " ".join(l["say"] for l in e["lines"]))]
    if a[:1] == ["flash"]:
        eps = {}
        for f in sorted(Path("flash/eps").glob("*.json")):
            d = json.loads(f.read_text(encoding="utf-8"))
            for e in d if isinstance(d, list) else d.get("episodes", []):
                eps[e["id"]] = " ".join(s["say"] for s in e["s"])
        ids = []
        for p in a[2].split(","):
            x, _, y = p.partition("-"); ids += [f"{n:02d}" for n in range(int(x), int(y or x) + 1)]
        return [(i, eps[i]) for i in ids if i in eps]
    return []


def main():
    links, name = json.loads(Path("voices/flash.json").read_text()), None
    OUT.mkdir(parents=True, exist_ok=True)
    for i, text, *role in jobs():
        if i in links:
            continue
        f, tag = OUT / f"voice-{i}.wav", f"voice-{i}-" + hashlib.sha256((WANT + (role[0] + role[1] if role else VOICE) + text).encode()).hexdigest()[:8]
        if subprocess.run(["gh", "release", "download", tag, "-p", f.name, "-D", str(OUT), "--clobber"], capture_output=True).returncode == 0:
            print("VOICE_OK (made before)", tag); continue
        name = name or model()
        for go in range(3):  # a file that is much too long has read the directions aloud: once more, the last time without them
            make(name, text, f, *(role if go < 2 or not role else (role[0], "")))
            with wave.open(str(f)) as w:
                sec = w.getnframes() / w.getframerate()
            if len(text) / 25 < sec < (len(text) / 5 + 1.3 * text.count("\n\n") + 2 if role and role[1] else len(text) / (3 if role else 5)):
                break
            print(f"Voice {i} has a strange length: {sec:.1f} s for {len(text)} letters")
            if not role or not role[1] or go == 2:
                stop(f"Voice {i} has a strange length")
        subprocess.run(["gh", "release", "create", tag, str(f), "--prerelease", "--title", f"Voice {i}", "--notes", "Voice-over only. Not posted."], check=True, stdout=subprocess.DEVNULL)
        print(f"VOICE_OK {tag} {sec:.1f} s")


main()
