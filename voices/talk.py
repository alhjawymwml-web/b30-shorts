"""One recording of a whole comedy episode: every line has its own feeling, the persons answer each other.   python3 voices/talk.py hero/f04.json OUTDIR TAKES
Several films with the same two voices go into ONE request: hero/f06.json,hero/f07.json (up to about 10 minutes of sound), voices/split.py cuts them apart. Seven films = 3 files in place of 7.
"poem": 1 in a line = it is verse and is recited, not spoken. In the episode: "acts": {"f": "who he is"}, and in each line "act": "how he says it" (English, never spoken). Text is read word for word; the feeling goes into speechMetadata.style
(Gemini 3.8 TTS, Google's cookbook Get_started_TTS). One request = one of about 10 free files a day of each speech model; two models have it. The key is the GitHub secret GEMINI_API_KEY."""
import base64, json, os, sys, time, urllib.error, urllib.request
from pathlib import Path

API = "https://generativelanguage.googleapis.com/v1beta/models/"
MODELS = ["gemini-3.8-flash-tts", "gemini-3.8-flash-lite-tts"]
BASE = "Iraqi Arabic, Baghdad street dialect as in an Iraqi TV comedy sketch, real acting with big clear feelings, natural speed. "

POEM = ("Iraqi folk poetry (shi'r sha'bi) in Baghdad dialect, RECITED as verse on a stage in front of listeners: not spoken like a normal sentence, not read out, and not sung. One half line is one breath of about three seconds. Heavy and slow, a deep chest voice, "
        "an even beat like a slow drum. The first word is struck sharply. The strong noun in the middle is drawn out on its long vowel. The last word is the longest, its vowel is held for almost a second, then silence. A real poet, sure of himself. ")  # measured on real recitals, senses: how-a-verse-sounds


def join(eps):  # one talk out of several films: persons with the same voice are one speaker
    V = []; L = []
    for e in eps:
        for w, v in e["voices"].items():
            if v[0] not in V: V.append(v[0])
        for k, l in enumerate(e["lines"]): L.append({**l, "who": "S%d" % (V.index(e["voices"][l["who"]][0]) + 1), "style": e.get("acts", {}).get(l["who"], "") + (" A NEW SKETCH begins here, after a second of silence." if not k and L else "") + " NOW: " + l["act"]})
    if len(V) > 2: sys.exit("BATCH: more than two voices: " + ", ".join(V))
    return {"id": "batch", "voices": {"S%d" % (i + 1): [v, ""] for i, v in enumerate(V)}, "lines": L}


def body(e):
    who = list(e["voices"]); parts = [{"text": l["say"], "speechMetadata": {"speaker": l["who"].upper(), "style": (POEM if l.get("poem") else e.get("base") or BASE) + (l.get("style") or e.get("acts", {}).get(l["who"], "") + " NOW: " + l["act"])}} for l in e["lines"]]
    one = lambda w: {"prebuiltVoiceConfig": {"voiceName": e["voices"][w][0]}}
    cfg = {"multiSpeakerVoiceConfig": {"speakerVoiceConfigs": [{"speaker": w.upper(), "voiceConfig": one(w)} for w in who]}} if len(who) > 1 else {"voiceConfig": one(who[0])}
    return {"contents": [{"role": "user", "parts": parts}], "generationConfig": {"responseModalities": ["AUDIO"], "speechConfig": cfg}}


def ask(model, b):
    key = (os.environ.get("GEMINI_API_KEY") or "").strip() or sys.exit("The secret GEMINI_API_KEY is missing")
    q = urllib.request.Request(API + model + ":generateContent", data=json.dumps(b).encode(), headers={"x-goog-api-key": key, "Content-Type": "application/json"})
    try:
        with urllib.request.urlopen(q, timeout=280) as r: return r.status, json.loads(r.read())
    except urllib.error.HTTPError as x: return x.code, {"error": x.read().decode("utf-8", "replace").replace(key, "***")[:900]}
    except OSError as x: return 0, {"error": type(x).__name__}


if __name__ == "__main__":
    F = sys.argv[1].split(","); E = [json.load(open(f, encoding="utf-8")) for f in F]; e = E[0] if len(E) == 1 else join(E); out, want = Path(sys.argv[2]), int(sys.argv[3]); out.mkdir(parents=True, exist_ok=True); b, left, done = body(e), list(MODELS), 0
    for _ in range(want * 3 + 4):
        if done == want or not left: break
        c, d = ask(left[0], b); p = next((p["inlineData"] for x in d.get("candidates", []) for p in x.get("content", {}).get("parts", []) if "inlineData" in p), None)
        if p:
            raw = base64.b64decode(p["data"]); done += 1; f = out / f"{e['id']}-take{done}.wav"
            if raw[:4] != b"RIFF":
                import wave
                with wave.open(str(f), "wb") as w: w.setnchannels(1); w.setsampwidth(2); w.setframerate(24000); w.writeframes(raw)
            else: f.write_bytes(raw)
            if len(E) > 1:
                import subprocess; r = subprocess.run([sys.executable, "voices/split.py", str(f), str(out), f"take{done}", *F]); f.rename(out / f"batch-take{done}.raw")
                if r.returncode: print("SPLIT_FAILED", f.name, flush=True)
            print("TAKE", f.name, left[0], len(raw) // 48000, "s", flush=True); time.sleep(21); continue
        err = str(d.get("error") or d); print("HTTP", c, left[0], err[:420].replace("\n", " "), flush=True)
        if c in (400, 403, 404) or "PerDay" in err or "per day" in err: left.pop(0)
        else: time.sleep(25)
    if not done: sys.exit("NO_TAKE")
