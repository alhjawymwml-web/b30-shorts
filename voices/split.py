"""Several films in one recording: cuts it back into one file for each film.   python3 voices/split.py RAW.wav OUTDIR NAME ep1.json ep2.json ...
Whisper finds every sentence (flash/voice.py), the cut lies in the silence between two films. Test with a known truth: python3 voices/split.py --test ep1.json take1.wav ep2.json take2.wav ..."""
import json, subprocess, sys, wave
from pathlib import Path
import numpy as np

SR = 44100
dec = lambda f: np.frombuffer(subprocess.run(["ffmpeg", "-v", "error", "-i", str(f), "-ac", "1", "-ar", str(SR), "-f", "f32le", "-"], check=True, capture_output=True).stdout, dtype=np.float32).copy()


def save(f, a):
    with wave.open(str(f), "wb") as w: w.setnchannels(1); w.setsampwidth(2); w.setframerate(SR); w.writeframes((np.clip(a, -1, 1) * 32767).astype("<i2").tobytes())


def split(raw, eps):
    sys.path.insert(0, "flash"); from voice import voiceover
    Path("/tmp/flash").mkdir(exist_ok=True); subprocess.run(["ffmpeg", "-v", "error", "-y", "-i", str(raw), "/tmp/flash/voice-batch.wav"], check=True); a = dec(raw)
    parts = voiceover({"id": "batch", "s": [{"say": l["say"]} for e in eps for l in e["lines"]]}, dec, SR); ends = np.cumsum([len(p[1]) for p in parts]) * 1.05  # voiceover speeds up by 1.05
    out, i, b = [], 0, 0
    for e in eps:
        i += len(e["lines"]); c = len(a) if e is eps[-1] else int(ends[i - 1])
        if e is not eps[-1]:  # the quietest place near the cut
            q = np.convolve(np.abs(a[max(0, c - SR // 2):c + SR // 2]), np.ones(4410) / 4410, "same"); c = max(0, c - SR // 2) + int(np.median(np.where(q <= q[2205:-2205].min() * 1.2 + 1e-5)[0]))
        out.append(a[b:c]); b = c
    return out


if __name__ == "__main__":
    A = sys.argv[1:]
    if A[0] == "--test":
        eps = [json.load(open(f, encoding="utf-8")) for f in A[1::2]]; T = [dec(f) for f in A[2::2]]; save("/tmp/joined.wav", np.concatenate(T)); P = split("/tmp/joined.wav", eps); ok = True
        for e, t, p in zip(eps, np.cumsum([len(t) for t in T]), np.cumsum([len(p) for p in P])): ok &= abs(t - p) < SR * .6; print("CUT", e["id"], "true", round(t / SR, 2), "found", round(p / SR, 2))
        print("SPLIT_TEST", "PASS" if ok else "FAIL")
    else:
        eps = [json.load(open(f, encoding="utf-8")) for f in A[3:]]
        for e, p in zip(eps, split(A[0], eps)): save(Path(A[1]) / f"{e['id']}-{A[2]}.wav", p); print("PART", e["id"], round(len(p) / SR, 1), "s")
