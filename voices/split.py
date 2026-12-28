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
    import difflib, re
    sys.path.insert(0, "flash"); from voice import letters, listen
    a = dec(raw); pcm = np.frombuffer(subprocess.run(["ffmpeg", "-v", "error", "-i", str(raw), "-ac", "1", "-ar", "16000", "-f", "f32le", "-"], check=True, capture_output=True).stdout, dtype=np.float32).copy()
    T = [letters(" ".join(l["say"] for l in e["lines"])) for e in eps]; heard, times, _ = listen(pcm, None); m = difflib.SequenceMatcher(None, "".join(T), heard, autojunk=False).get_matching_blocks(); xs, ys = [], []
    for q in m:
        if q.size >= 3:
            for k in range(q.size): xs.append(q.a + k); ys.append(times[q.b + k])
    out, n, b = [], 0, 0
    for e, t in zip(eps, T):
        hit = sum(n <= x < n + len(t) for x in xs) / len(t); print("FOUND", e["id"], round(hit, 2), flush=True)
        if hit < 0.5: raise SystemExit("SPLIT_FAILED: " + e["id"])
        n += len(t); c = len(a)
        if e is not eps[-1]:  # the longest silence between the last word we know and the first word of the next film
            lo, hi = max([y for x, y in zip(xs, ys) if x < n]), min([y for x, y in zip(xs, ys) if x >= n]); lo, hi = int(max(0, lo - .3) * SR), int((max(hi, lo + .2) + .3) * SR)
            q = np.convolve(np.abs(a[lo:hi]), np.ones(2205) / 2205, "same"); quiet = q < max(q.min() * 3, 0.012 * np.abs(a).max()); best, run = (0, 0), 0
            for i, z in enumerate(quiet):
                run = run + 1 if z else 0
                if run > best[0]: best = (run, i)
            c = lo + best[1] - best[0] // 2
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
