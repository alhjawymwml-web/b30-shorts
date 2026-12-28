"""The ear for sound: hears a take or a film line by line.   python3 senses/listen.py hero/f04.json take1.wav [take2.wav ...]   (GitHub: needs numpy, faster-whisper through flash/voice.py; GEMINI_API_KEY for the blind listener)
1) measures each line: loudness, pitch, how much the pitch moves, letters in a second; 2) a listener who does not know the script says which feeling he hears; 3) compares with the "act" of the line.
Prints LINE, HEARD, TAKE; writes listen.json with the best take."""
import base64, json, os, re, subprocess, sys
from pathlib import Path
import numpy as np

SR = 44100
pcm = lambda f: np.frombuffer(subprocess.run(["ffmpeg", "-v", "error", "-i", str(f), "-ac", "1", "-ar", str(SR), "-f", "f32le", "-"], check=True, capture_output=True).stdout, dtype=np.float32).copy()


def pitch(a):
    """Middle pitch in Hz and its movement in half tones (10th to 90th percentile), by autocorrelation on the loud parts."""
    n, h, lo, hi, out = 2048, 1024, SR // 420, SR // 70, []; top = np.abs(a).max() + 1e-9
    for i in range(0, len(a) - n, h):
        x = a[i:i + n] * np.hanning(n)
        if np.abs(x).max() < 0.12 * top: continue
        c = np.fft.irfft(np.abs(np.fft.rfft(x, 2 * n)) ** 2)[:hi + 1]; k = lo + int(np.argmax(c[lo:hi]))
        if c[k] > 0.35 * c[0]: out.append(SR / k)
    if len(out) < 4: return 0, 0
    return float(np.median(out)), float(12 * np.log2(np.percentile(out, 90) / np.percentile(out, 10)))


def measure(parts, lines):
    r = []
    for (ws, a), l in zip(parts, lines):
        a = a.astype(float); e = np.convolve(np.abs(a), np.ones(900) / 900, "same"); on = np.where(e > 0.02 * max(1e-6, e.max()))[0]; b = a[on[0]:on[-1]] if len(on) else a; f, m = pitch(b)
        r.append({"say": l["say"], "who": l["who"], "act": l.get("act", ""), "s": round(len(b) / SR, 2), "dB": round(20 * np.log10(np.sqrt(np.mean(b ** 2)) + 1e-9), 1), "hz": round(f), "moves": round(m, 1), "letters_s": round(len(re.sub(r"[^\u0621-\u06d3]", "", l["say"])) / max(0.1, len(b) / SR), 1)})
    return r


BLIND = """You are a strict voice director for Iraqi TV comedy. Listen to this recording of a short sketch (Iraqi Arabic). You get no script. Judge only what you HEAR in the voice, never what the words mean.
Answer only with JSON: {"lines": [for every sentence in order: {"heard": "the words as you hear them", "feeling": "the feeling in the voice, in at most 6 English words", "strength": 0-10, "natural": 0-10}], "iraqi": 0-10 how much the accent is Iraqi, "wrong_words": ["words that sound wrong or not Iraqi"], "acting": 0-10, "problem": "the biggest problem in one sentence"}"""
MATCH = """For each line of a comedy sketch you get what the director WANTED and what a blind listener HEARD in the voice, plus measured loudness (dB), pitch (hz), pitch movement (half tones). Is the wanted feeling there? Be strict: a shout must be louder and higher than the same person's calm lines.
Answer only with JSON: {"lines": [{"n": number from 1, "fits": 0-10, "why": "at most 10 words"}], "fits": 0-10 for the whole, "fix": "the one change that helps most"}\n"""


def gemini(parts, names):
    sys.path.insert(0, "radar")
    from watch import call
    for n in list(names):
        for _ in range(2):
            c, d = call(f"models/{n}:generateContent", {"contents": [{"parts": parts}], "generationConfig": {"responseMimeType": "application/json", "temperature": 0.1}}); t = "".join(p.get("text", "") for x in d.get("candidates", []) for p in x.get("content", {}).get("parts", []))
            if c == 200 and t:
                try: return json.loads(t)
                except ValueError: pass
            else: print("HTTP", c, n, str(d.get("error", ""))[:110].replace("\n", " "), flush=True)
            if c != 503: break
    return None


def blind(f, lines, names, table):
    mp3 = subprocess.run(["ffmpeg", "-v", "error", "-i", str(f), "-vn", "-ac", "1", "-b:a", "96k", "-f", "mp3", "-"], check=True, capture_output=True).stdout
    h = gemini([{"inlineData": {"mimeType": "audio/mp3", "data": base64.b64encode(mp3).decode()}}, {"text": BLIND + f"\nThe sketch has exactly {len(lines)} lines, one after the other between {len({l['who'] for l in lines})} persons: give exactly {len(lines)} entries, a line can hold two short sentences."}], names)
    if not h: return None, None
    return h, gemini([{"text": MATCH + json.dumps({"wanted_and_measured": [{"n": i + 1, **t} for i, t in enumerate(table)], "heard": h["lines"]}, ensure_ascii=False)}], names)


if __name__ == "__main__":
    ep = json.load(open(sys.argv[1], encoding="utf-8")); sys.path.insert(0, "flash"); os.makedirs("/tmp/flash", exist_ok=True)
    from voice import voiceover
    names = []
    if os.environ.get("GEMINI_API_KEY"):
        sys.path.insert(0, "radar"); from watch import models
        names = models(); names.sort(key=lambda n: n != "gemini-3.6-flash")  # the one that answered on 28-12 when the newer two were busy
    res = []
    for k, f in enumerate(sys.argv[2:]):
        i = f"listen{k}"; subprocess.run(["ffmpeg", "-v", "error", "-y", "-i", f, "-ac", "1", f"/tmp/flash/voice-{i}.wav"], check=True)
        t = measure(voiceover({"id": i, "s": [{"say": l["say"]} for l in ep["lines"]]}, lambda p: pcm(p), SR), ep["lines"]); h, m = blind(f, ep["lines"], names, t) if names else (None, None)
        for n, x in enumerate(t):
            y = (h or {}).get("lines", []); z = next((q for q in (m or {}).get("lines", []) if q.get("n") == n + 1), {}); print("LINE", n + 1, x["who"], f"{x['dB']:.0f} dB {x['hz']} Hz moves {x['moves']} {x['letters_s']} letters/s | wanted: {x['act'][:60]} | heard: {y[n].get('feeling') if n < len(y) else '?'} | fits {z.get('fits')} {z.get('why', '')}", flush=True)
        by = {w: [x for x in t if x["who"] == w] for w in ep["voices"]}; rng = max((max(x["dB"] for x in v) - min(x["dB"] for x in v) for v in by.values() if v), default=0)
        score = (m or {}).get("fits") or 0; print("TAKE", f, "fits", score, "acting", (h or {}).get("acting"), "iraqi", (h or {}).get("iraqi"), "wrong", (h or {}).get("wrong_words"), f"loudness range {rng:.0f} dB", "| fix:", (m or {}).get("fix"), "| problem:", (h or {}).get("problem"), flush=True)
        res.append({"file": Path(f).name, "score": score + 0.3 * ((h or {}).get("acting") or 0) + 0.3 * ((h or {}).get("iraqi") or 0), "table": t, "heard": h, "match": m})
    best = max(res, key=lambda r: r["score"]); json.dump({"best": best["file"], "takes": res}, open("listen.json", "w", encoding="utf-8"), ensure_ascii=False, indent=1); print("BEST", best["file"], round(best["score"], 1))
