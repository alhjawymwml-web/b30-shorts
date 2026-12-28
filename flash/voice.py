# The voice-over of one episode is one Gemini audio file (link in voices/flash.json).
# Whisper finds the word times, the script text is aligned to them, and the audio is cut into scenes at quiet points.
import difflib, json, os, re, subprocess, sys, urllib.request
import numpy as np

subprocess.run([sys.executable, "-m", "pip", "install", "-q", "faster-whisper"], check=True)
from faster_whisper import WhisperModel

MODEL = WhisperModel("small", device="cpu", compute_type="int8")
TOK = MODEL.hf_tokenizer
DIGITS = [i for i in range(TOK.get_vocab_size()) if re.search(r"[0-9٠-٩%]", TOK.decode([i]))]
SAME = str.maketrans({"أ": "ا", "إ": "ا", "آ": "ا", "ى": "ي", "ة": "ه", "گ": "ق", "ك": "ق", "غ": "ق", "چ": "ش", "ج": "ش", "ؤ": "و", "ئ": "ي", "ث": "ت", "ذ": "د", "ظ": "ض", "ط": "ت"})


def letters(s):
    return re.sub(r"[^ء-ي]", "", s.replace("گ", "ق").replace("چ", "ش").translate(SAME)).replace("ـ", "")


def listen(pcm, hint):
    segs, _ = MODEL.transcribe(pcm, language="ar", word_timestamps=True, beam_size=5, initial_prompt=hint, suppress_tokens=[-1] + DIGITS, condition_on_previous_text=False)
    heard, times, said = "", [], []
    for sg in segs:
        for w in sg.words or []:
            said.append(w.word)
            c = letters(w.word)
            for k in range(len(c)):
                times.append(w.start + (w.end - w.start) * k / len(c))
            heard += c
    return heard, times, said


def voiceover(e, decode, sr):
    os.makedirs("flash/out", exist_ok=True)
    mp3 = f"flash/out/voice-{e['id']}.mp3"
    links = json.load(open("voices/flash.json", encoding="utf-8"))
    raw = f"/tmp/flash/voice-{e['id']}.wav"  # made by voices/gemini.py just before
    if e["id"] in links:
        raw = f"/tmp/flash/raw-{e['id']}"
        urllib.request.urlretrieve(links[e["id"]], raw)
    subprocess.run(["ffmpeg", "-v", "error", "-y", "-i", raw, "-af", f"atempo={e.get('tempo', 1.05)}", "-ar", "44100", "-b:a", "160k", mp3], check=True)
    a = decode(mp3)
    a = a * (0.9 / max(1e-6, np.abs(a).max()))
    dur = len(a) / sr
    text = " ".join(s["say"] for s in e["s"])
    out16 = subprocess.run(["ffmpeg", "-v", "error", "-i", mp3, "-ac", "1", "-ar", "16000", "-f", "f32le", "-"], check=True, capture_output=True).stdout
    pcm = np.frombuffer(out16, dtype=np.float32).copy()
    words = [(i, w) for i, s in enumerate(e["s"]) for w in s["say"].split()]
    script, spans = "", []
    for i, w in words:
        c = letters(w)
        spans.append((len(script), len(script) + len(c)))
        script += c
    # With the whole script as a hint, Whisper sometimes skips to the last sentence. Without a hint it is an independent check.
    best = None
    for name, hint in (("hint", text), ("no hint", None)):
        heard, times, said = listen(pcm, hint)
        m = difflib.SequenceMatcher(None, script, heard, autojunk=False)
        score = m.ratio()
        print(f"heard {e['id']} ({name}): {score:.2f} | {' '.join(x.strip() for x in said)}", flush=True)
        if best is None or score > best[0]:
            best = (score, m, times, name)
    score, m, times, name = best
    print(f"voice {e['id']}: {dur:.1f}s match {score:.2f} ({name}){'  LOW' if score < 0.75 else ''}", flush=True)
    xs, ys = [0], [times[0] if times else 0.0]
    for b in m.get_matching_blocks():
        if b.size >= 2:
            for k in range(b.size):
                if b.a + k > xs[-1] and times[b.b + k] >= ys[-1]:
                    xs.append(b.a + k)
                    ys.append(times[b.b + k])
    loud = np.where(np.abs(a) > 0.02)[0]
    xs.append(max(len(script), xs[-1] + 1))
    ys.append(max(ys[-1], loud[-1] / sr if len(loud) else dur))
    at = lambda c: float(np.interp(c, xs, ys))
    timed = [(i, w, at(s), at(t)) for (i, w), (s, t) in zip(words, spans)]
    hop = int(0.02 * sr)
    power = np.array([np.sqrt(np.mean(a[k:k + 3 * hop] ** 2)) for k in range(0, max(1, len(a) - 3 * hop), hop)])
    cuts = [0.0]
    for i in range(1, len(e["s"])):
        end = [x for x in timed if x[0] == i - 1][-1]
        start = [x for x in timed if x[0] == i][0]
        lo, hi = max(cuts[-1] + 0.3, min(end[2] + 0.1, start[2] - 0.45)), min(dur - 0.3, start[2] + 0.25)
        p, q = int(lo * sr / hop), max(int(lo * sr / hop) + 1, int(hi * sr / hop))
        part = power[p:q]
        quiet = np.where(part <= part.min() * 1.6 + 1e-4)[0]
        cuts.append((p + float(np.median(quiet)) + 1.5) * hop / sr if len(part) else start[2])
    cuts.append(dur)
    out = []
    for i in range(len(e["s"])):
        c0, c1 = cuts[i], cuts[i + 1]
        mine = [[w, max(0.0, s - c0), max(0.05, min(t, c1) - s)] for k, w, s, t in timed if k == i]
        out.append((mine, a[int(c0 * sr):int(c1 * sr)]))
    return out
