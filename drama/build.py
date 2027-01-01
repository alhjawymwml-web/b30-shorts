"""Voices, music, sounds and times of a ball drama: python3 drama/build.py drama/d01.json OUTDIR [--fake]   (pip install numpy pocketsphinx, ffmpeg; --fake = tones in place of the voices)
Each ball has one Gemini file (voices/gemini.py, "voice N d01"), kept in a pre-release of this repository. pocketsphinx finds the words.
"voices": who -> [voice, directions]. Some files read the directions aloud too: that is found and cut.
Of a line: "after" = seconds of action behind the words, "with" = spoken together with that scene, "cut": 1 = recorded, but left out of the film, "use" = only the words [first, last + 1] of it, "mood" = music from here on, "at", "cam", "f" = picture only (long films, drama/wide.js), "tape" = [speed at its start, at its end] (slow = deep, like a tape that runs down), "fx" = [sound, when, volume];
when: seconds from the start of the scene, "e+0.2" from the end of the words, "w:tomato-0.1" from a word."""
import hashlib, json, math, re, subprocess, sys, urllib.request, wave
from pathlib import Path
import numpy as np
from pocketsphinx import Decoder

SR, R, REPO, WANT = 44100, np.random.default_rng(7), "https://github.com/alhjawymwml-web/b30-shorts/releases/download/", "gemini-3.8-flash-tts"
ep, out = json.load(open(sys.argv[1], encoding="utf-8")), Path(sys.argv[2]); FPS, TEMPO = ep.get("fps", 60), ep.get("tempo", 1.08)
SPELL = ep.get("spell", {})  # words that the aligner does not know: "tuvalu": "T UW V AH L UW"
key = lambda w: re.sub(r"(.)\1{2,}", r"\1", re.sub(r"[^a-z']", "", w.lower()))


def pcm(f, sr, skip, af):
    return np.frombuffer(subprocess.run(["ffmpeg", "-v", "error", "-ss", str(skip), "-i", str(f), "-af", af, "-ac", "1", "-ar", str(sr), "-f", "s16le", "-"], check=True, capture_output=True).stdout, dtype="<i2")


def lines(who):  # every line of one ball: its words with their times, and its sound
    voice, how = ep["voices"][who]; say = [l["say"] for l in ep["lines"] if l["who"] == who]; name = f"{ep['id']}{who}"; f = out / f"voice-{name}.wav"
    if "--fake" in sys.argv:
        res = []
        for l in say:
            q, c = [], 0.04
            for w in l.split(): d = 0.10 + 0.05 * len(key(w)); q.append([w, c, d]); c += d + (0.30 if w.endswith("...") else 0.14 if w[-1] in ",.!?" else 0.04)
            y = np.zeros(int((c + 0.05) * SR)); [y.__setitem__(slice(int(b * SR), int(b * SR) + int(d * SR)), 0.18 * np.sin(np.arange(int(d * SR)) * 2 * np.pi * (110 + 25 * (sum(map(ord, who)) % 7)) / SR) * np.hanning(int(d * SR))) for _, b, d in q]; res.append((q, y))
        return iter(res)
    tag = f"voice-{name}-" + hashlib.sha256((WANT + voice + how + "\n\n".join(say)).encode()).hexdigest()[:8]
    if not f.exists() or (out / f"{name}.tag").read_text() != tag: urllib.request.urlretrieve(f"{REPO}{tag}/voice-{name}.wav", f); (out / f"{name}.tag").write_text(tag)
    ws = [(i, w) for i, l in enumerate(say) for w in l.split() if key(w)]; b = pcm(f, 16000, 0, "apad=pad_dur=0.6").tobytes()
    d = Decoder(samprate=16000, bestpath=False, loglevel="FATAL"); [d.add_word(w, p, True) for w, p in SPELL.items() if d.lookup_word(w) is None]
    def align(words, b=b):
        bad = [w for w in words if d.lookup_word(w) is None]
        if bad: raise SystemExit(f"Words the aligner does not know: {bad}")
        d.set_align_text(" ".join(words)); d.start_utt(); d.process_raw(b, full_utt=True); d.end_utt(); g = [s for s in d.seg() or [] if not s.word.startswith(("<", "["))]
        return (d.hyp().score, [(s.start_frame / 100, (s.end_frame + 1) / 100) for s in g]) if len(g) == len(words) else (-1e18, [])
    raw = np.frombuffer(b, dtype="<i2"); z = np.flatnonzero(np.diff(np.r_[0, raw == 0, 0])).reshape(-1, 2); z = [(p, q) for p, q in z if q - p > 8000 and p and q < len(raw)]
    if len(say) > 1 and len(z) == len(say) - 1:  # acted voices: between two lines stands true silence, so every line is timed alone (1-1: 317 words at once found none and took 18 minutes)
        t, edge, guess = [], [0, *[(p + q) // 2 for p, q in z], len(raw)], []
        for i in range(len(say)):
            y = raw[edge[i]:edge[i + 1]]; w = [key(v) for j, v in ws if j == i]; g = align(w, np.r_[y, np.zeros(9600, "<i2")].astype("<i2").tobytes())[1]
            if not g:  # not found: the words are spread over the sounding part by their length
                on = np.flatnonzero(np.abs(y.astype(int)) > 0.05 * np.abs(y.astype(int)).max()) / 16000; n = np.cumsum([0] + [2 + len(v) for v in w]) / sum(2 + len(v) for v in w); g = [(on[0] + (on[-1] - on[0]) * p, on[0] + (on[-1] - on[0]) * q) for p, q in zip(n, n[1:])]; guess.append(say[i])
            t += [(edge[i] / 16000 + p, edge[i] / 16000 + q) for p, q in g]
        print(f"  {who}: {len(t)} words in {len(say)} lines{', not heard exactly: ' + ' | '.join(guess) if guess else ''}", end="")
    else:
        mine, pre = [key(w) for _, w in ws], [key(w) for w in re.findall(r"[A-Za-z']+", how)]; tries = [align(mine)] + ([align(pre + mine)] if pre else [])
        k = max(range(len(tries)), key=lambda i: tries[i][0]); t = tries[k][1][len(pre) * k:]; print(f"  {who}: {len(t)} words{', the directions are read aloud and cut' if k else ''}", end="")
    if len(t) != len(ws): raise SystemExit(f"{name}: {len(t)} words found, {len(ws)} written")
    t = [(p / TEMPO, q / TEMPO) for p, q in t]; a = pcm(f, SR, 0, f"atempo={TEMPO}").astype(float) / 32768; res = []
    for i in range(len(say)):
        k = [j for j, w in enumerate(ws) if w[0] == i]; lo = (t[k[0] - 1][1] + t[k[0]][0]) / 2 if k[0] else max(0, t[0][0] - 0.12); hi = (t[k[-1]][1] + t[k[-1] + 1][0]) / 2 if k[-1] + 1 < len(t) else len(a) / SR
        lo, hi = max(lo, t[k[0]][0] - 0.12), min(hi, t[k[-1]][1] + 0.35); y = a[int(lo * SR):int(hi * SR)].copy(); e = np.convolve(np.abs(y), np.ones(600) / 600, "same"); on = np.where(e > 0.03 * e.max())[0]; c0, c1 = max(0, on[0] - 900), min(len(y), on[-1] + 2200)
        y = y[c0:c1]; y *= 0.13 / np.sqrt(np.mean(y[np.abs(y) > 0.01 * np.abs(y).max()] ** 2)); n = 260; y[:n] *= np.linspace(0, 1, n); y[-n:] *= np.linspace(1, 0, n); o = lo + c0 / SR
        q = [[ws[j][1], max(0.0, t[j][0] - o), t[j][1] - t[j][0]] for j in k]
        for m in range(len(q) - 1, 0, -1):  # a long pause inside a line is made short, "..." keeps a little more
            gap, keep = q[m][1] - q[m - 1][1] - q[m - 1][2], 0.30 if q[m - 1][0].endswith("...") else 0.10
            if gap > keep + 0.05:
                c = q[m - 1][1] + q[m - 1][2] + keep / 2; i0, i1 = int(c * SR), int((c + gap - keep) * SR); u = np.linspace(0, 1, 200); y[i0:i0 + 200] = y[i0:i0 + 200] * (1 - u) + y[i1:i1 + 200] * u; y = np.concatenate([y[: i0 + 200], y[i1 + 200:]])
                for x in q[m:]: x[1] -= gap - keep
        res.append((q, y))
    sp = [t[j + 1][0] - t[j][1] for j in range(len(t) - 1) if ws[j][0] != ws[j + 1][0]]; print(", pauses between lines", " ".join(f"{x:.2f}" for x in sp)); return iter(res)


said = {w: lines(w) for w in ep["voices"] if any(l["who"] == w for l in ep["lines"])}; t, S, W, V, g, base = 0.0, [], [], [], 0, {}
for l in ep["lines"]:
    ws, a = next(said[l["who"]])
    if l.get("cut"): continue  # recorded, but left out of the film
    if "use" in l:  # only these words of the line: [first, last + 1]
        i, j = l["use"]; c0 = max(0, int((ws[i][1] - 0.04) * SR)) if i else 0; c1 = int(min((ws[j - 1][1] + ws[j - 1][2] + 0.10), ws[j][1] - 0.01) * SR) if j < len(ws) else len(a); ws = [[w, b - c0 / SR, d] for w, b, d in ws[i:j]]; a = a[c0:c1].copy(); a[:300] *= np.linspace(0, 1, 300); a[-900:] *= np.linspace(1, 0, 900)
    if "tape" in l:  # it runs down (or up): the speed goes from v0 to v1, the voice sinks with it
        v0, v1 = l["tape"]; L = len(a) / SR; dv = (v1 - v0) / L if abs(v1 - v0) > 1e-3 else 1e-6; U = math.log((v0 + dv * L) / v0) / dv; u = np.arange(int(U * SR)) / SR; a = np.interp(v0 / dv * (np.exp(dv * u) - 1) * SR, np.arange(len(a)), a); to = lambda b: math.log((v0 + dv * min(L, b)) / v0) / dv; ws = [[w, to(b), to(b + d) - to(b)] for w, b, d in ws]
    dur = len(a) / SR; w8 = l.get("with"); t0 = base[w8] + 0.16 * sum(s.get("with") == w8 for s in S) + 0.14 if w8 else t + l.get("before", 0)
    s = {"name": l["scene"], "who": l["who"], "t": round(t if not w8 else t0, 3), "say": round(t0 - t, 3) if not w8 else 0, "end": round(dur + (0 if w8 else t0 - t), 3), "w": [[re.sub(r"[^A-Za-z']", "", w), round(b + (0 if w8 else t0 - t), 3)] for w, b, _ in ws]}
    if w8: s["with"] = w8; s["len"] = s["end"]; t = max(t, t0 + dur + 0.15)
    else:
        s["len"] = round(t0 - t + dur + l.get("after", 0.08), 3); base[l["scene"]] = t; k = 0
        cap = {tuple(a.split()): b for a, b in {**ep.get("cap", {}), **l.get("cap", {})}.items()}; ws, o = [[re.sub(r"[.…]+$|^[.…]+", "", w) or w, b, d, w[-1]] for w, b, d in ws], 0
        while o < len(ws):  # "cap": {"dot t v": ".TV"} = said in letters, written as one word
            for a_, b_ in cap.items():
                if tuple(re.sub(r"[^a-z']", "", q[0].lower()) for q in ws[o:o + len(a_)]) == a_: e = ws[o + len(a_) - 1]; ws[o:o + len(a_)] = [[b_ + re.sub(r"^.*?([,!?]*)$", r"\1", e[0]), ws[o][1], e[1] + e[2] - ws[o][1], e[3]]]; break
            o += 1
        while k < len(ws):  # captions: a sentence in even groups of at most four words
            j = next((i for i in range(k, len(ws)) if ws[i][3] in ",.!?"), len(ws) - 1) + 1; m = -(-(j - k) // 4)
            for i in range(k, j): w, b, d, _ = ws[i]; W.append({"w": w, "t": round(t0 + b, 3), "e": round(t0 + b + d, 3), "g": g + (i - k) * m // (j - k), "who": l["who"]})
            g += m; k = j
        t += s["len"]
    S.append(s); V.append((t0, a, l["who"], 0.62 if w8 else 1.0))
ep["lines"] = [l for l in ep["lines"] if not l.get("cut")]
for a, b in zip([s for s in S if not s.get("with")], [s for s in S if not s.get("with")][1:]): a["len"] = round(b["t"] - a["t"], 3)
N = int(t * SR) + 1; voice, fx, mus, each = np.zeros(N), np.zeros(N), np.zeros(N), {}
for b, a, who, v in V: i = int(b * SR); a = a[: N - i] * v; voice[i:i + len(a)] += a; each.setdefault(who, np.zeros(N, np.float32))[i:i + len(a)] += a / v
h = SR / FPS; F = int(round(t * FPS)) + 1
def mouth(x): r = np.array([np.sqrt(np.mean(x[int(k * h):int((k + 1.6) * h)] ** 2)) if int(k * h) < N - 9 else 0 for k in range(F)]); return [round(float(v), 2) for v in np.convolve(np.clip((r - 0.02) / 0.2, 0, 1) ** 0.7, [0.25, 0.5, 0.25], "same")]
json.dump({"id": ep["id"], "total": round(t, 3), "scenes": S, "words": W, "mouth": {w: mouth(x) for w, x in each.items()}}, open(out / "t.json", "w"), ensure_ascii=False)

tt = lambda d: np.arange(int(d * SR)) / SR
def low(a, k):
    if len(a) < 3e6 or k < 64: return np.convolve(a, np.ones(k) / k, "same")
    c = np.cumsum(np.concatenate([np.zeros(k // 2 + 1), a, np.zeros(k)])); return (c[k:k + len(a)] - c[:len(a)]) / k  # a long film
noise = lambda x: R.standard_normal(len(x))
tone = lambda x, f: np.sin(2 * np.pi * np.cumsum(np.broadcast_to(f, x.shape)) / SR)
def lay(d, parts):
    a = np.zeros(int(d * SR))
    for at, y in parts: i = int(at * SR); y = y[: max(0, len(a) - i)]; a[i:i + len(y)] += y
    return a
def boom(): x = tt(1.1); return tone(x, 95 * np.exp(-x * 9) + 42) * np.exp(-x * 4.5) * 0.95 + low(noise(x), 14) * np.exp(-x * 30) * 1.2
def hit(): x = tt(0.45); return tone(x, 150 * np.exp(-x * 14) + 55) * np.exp(-x * 11) + low(noise(x), 4) * np.exp(-x * 45) * 0.8
def whip(): x = tt(0.42); s = noise(x) - low(noise(x), 5); return s * 0.10 * np.clip(x / 0.2, 0, 1) ** 3 * (x < 0.2) + np.where(x >= 0.2, s * 0.9 * np.exp(-(x - 0.2) * 55) + 0.6 * tone(x, 2400 * np.exp(-np.maximum(0, x - 0.2) * 30) + 300) * np.exp(-np.maximum(0, x - 0.2) * 40), 0)
def whoosh(d=0.5): x = tt(d); y = noise(x); k = x / d; return (low(y, 12) * (1 - k) + low(y, 4) * k * 0.7) * 1.1 * np.sin(np.pi * k) ** 1.6
def spin(): x = tt(0.9); return (low(noise(x), 5)) * 0.5 * np.abs(np.sin(x * 19)) ** 3 * np.minimum(1, x * 6) * np.minimum(1, (0.9 - x) * 8)
def pull(): x = tt(0.38); return 0.28 * tone(x, 180 + 900 * (x / 0.38) ** 2) * np.sin(np.pi * x / 0.38) + low(noise(x), 6) * 0.3 * np.sin(np.pi * x / 0.38)
def pop(f=420): x = tt(0.12); return 0.6 * tone(x, f + 4200 * x) * np.exp(-x * 26)
def squish(): x = tt(0.3); return low(noise(x), 9) * 1.2 * np.exp(-x * 14) * (0.5 + 0.5 * np.sin(x * 90)) + 0.35 * tone(x, 260 - 380 * x) * np.exp(-x * 12)
def fire(): x = tt(1.0); a = low(noise(x), 16) * 0.8 * np.sin(np.pi * x) ** 0.5; return a + lay(1.0, [(R.uniform(0, 0.9), noise(tt(0.02)) * 0.4 * np.exp(-tt(0.02) * 200)) for _ in range(26)])
def splash(): x = tt(0.7); return low(noise(x), 3) * 0.7 * np.exp(-x * 9) + lay(0.7, [(R.uniform(0.05, 0.5), 0.25 * tone(tt(0.09), R.uniform(700, 1500) + 5000 * tt(0.09)) * np.exp(-tt(0.09) * 40)) for _ in range(12)])
def drip(): x = tt(0.35); return 0.4 * tone(x, 700 + 900 * np.minimum(1, x * 14)) * np.exp(-x * 16)
def corn(): return lay(1.0, [((k / 26) ** 0.8 * 0.85 + R.uniform(0, 0.03), 0.6 * tone(tt(0.06), R.uniform(300, 700) + 6000 * tt(0.06)) * np.exp(-tt(0.06) * 60)) for k in range(26)])
def tink(): x = tt(0.9); return lay(0.9, [(0, 0.3 * tone(x, 2960) * np.exp(-x * 9)), (0.16, 0.22 * tone(x, 3320) * np.exp(-x * 12)), (0.27, 0.15 * tone(x, 3100) * np.exp(-x * 16))])
def cricket(): x = tt(1.1); return 0.10 * tone(x, 4300) * (np.sin(x * 2 * np.pi * 34) > 0) * ((x % 0.5) < 0.26)
def boing(): x = tt(0.6); return 0.42 * tone(x, 190 + 130 * np.sin(x * 46) * np.exp(-x * 5) + 160 * x) * np.exp(-x * 5)
def scratch(): x = tt(0.45); return (noise(x) - low(noise(x), 3)) * 0.25 * np.abs(np.sin(x * 30)) * np.exp(-x * 4) + 0.35 * tone(x, 900 * np.abs(np.sin(x * 16)) + 100) * np.exp(-x * 6)
def heart(): b = lambda: tone(tt(0.3), 62 * np.exp(-tt(0.3) * 4) + 34) * np.exp(-tt(0.3) * 16); return lay(1.6, [(0, b()), (0.2, 0.65 * b()), (0.8, b()), (1.0, 0.65 * b())])
def cheer(): x = tt(1.6); return sum(low(noise(x), k) * a for k, a in ((3, 0.12), (9, 0.5))) * np.minimum(1, x * 9) * np.minimum(1, (1.6 - x) * 1.6) + sum(0.03 * tone(x, f * (1 + 0.05 * np.sin(x * 7 + f))) for f in (430, 510, 640, 720)) * np.minimum(1, x * 9) * np.minimum(1, (1.6 - x) * 1.6)
def slurp(): x = tt(0.5); return low(noise(x), 4) * 0.4 * np.sin(np.pi * x / 0.5) * (0.6 + 0.4 * np.sin(x * 130))
def tumble(): return lay(0.8, [(R.uniform(0, 0.55), 0.35 * tone(tt(0.08), R.uniform(240, 420)) * np.exp(-tt(0.08) * 50)) for _ in range(22)])
def star(): return lay(1.0, [(i * 0.055, 0.12 * tone(tt(0.5), f) * np.exp(-tt(0.5) * 8)) for i, f in enumerate((1568, 1976, 2349, 3136))])
def voiced(src, forms):  # a throat: the sound src through the mouth forms [middle, width, strength]
    fr = np.fft.rfftfreq(2 * len(src), 1 / SR); y = np.fft.irfft(np.fft.rfft(src, 2 * len(src)) * sum(g / (1 + ((fr - c) / b) ** 2) for c, b, g in forms))[: len(src)]; return y / np.abs(y).max()
def bleat(n):  # the goat: with every coffee higher, longer and wilder
    f0, d, sh = ((285, 0.62, 8.5), (340, 0.60, 10), (410, 0.70, 12), (500, 0.75, 15), (640, 1.05, 19))[n - 1]; x = tt(d); tr = 0.5 + 0.5 * np.sin(2 * np.pi * sh * x - 1.2); f = f0 * (0.86 + 0.18 * np.minimum(1, x * 11) - 0.16 * (x / d) ** 2 + 0.06 * tr + 0.012 * R.standard_normal(len(x)).cumsum() / np.sqrt(np.arange(1, len(x) + 1)))
    s = 2 * ((np.cumsum(f) / SR) % 1) - 1 + 0.30 * noise(x) * tr; m = np.clip((x - 0.05) / 0.07, 0, 1)  # first "m", then "eh"
    return 0.62 * (voiced(s, ((260, 90, 1.0), (1100, 200, 0.12))) * (1 - m) * 0.6 + voiced(s, ((640, 120, 1.0), (1780, 200, 0.85), (2650, 300, 0.6), (3800, 600, 0.25))) * m) * np.minimum(1, x * 40) * np.minimum(1, (d - x) * 10) * (0.28 + 0.72 * tr)
def gulp(): g = lambda f: (lambda x: 0.75 * tone(x, f + 330 * (x / 0.13) ** 2) * np.sin(np.pi * np.minimum(1, x / 0.13)) ** 0.7 + low(noise(x), 14) * 0.7 * np.exp(-x * 60))(tt(0.13)); return lay(0.62, [(0, g(120)), (0.16, g(145)), (0.32, g(175)), (0.46, 0.6 * pop(300))])
def sip(): x = tt(0.34); k = x / 0.34; return (low(noise(x), 3) - low(noise(x), 12)) * 0.55 * k ** 1.5 * np.minimum(1, (0.34 - x) * 30) * (0.7 + 0.3 * np.sin(x * 210)) + 0.10 * tone(x, 700 + 1500 * k) * k ** 2 * np.minimum(1, (0.34 - x) * 30)
def down(): x = tt(0.85); f = 640 * np.exp(-x * 2.6) * (1 + 0.03 * np.sin(x * 40)); return 0.26 * (tone(x, f) + 0.35 * tone(x, 2 * f) + 0.2 * tone(x, 3 * f)) * np.minimum(1, x * 30) * np.minimum(1, (0.85 - x) * 8)
def thud(): x = tt(0.5); return tone(x, 100 * np.exp(-x * 9) + 40) * np.exp(-x * 9) * 1.05 + low(noise(x), 22) * np.exp(-x * 26) * 1.6 + np.pad(0.35 * low(noise(tt(0.12)), 9) * np.exp(-tt(0.12) * 40), (int(0.14 * SR), len(x) - int(0.14 * SR) - int(0.12 * SR)))
def snore(): x = tt(0.62); y = tt(0.55); return lay(1.25, [(0, voiced(noise(x) * (0.15 + 0.85 * (np.sin(2 * np.pi * 27 * x) > 0.2)), ((190, 60, 1.0), (430, 110, 0.6), (1000, 260, 0.2))) * 0.6 * np.sin(np.pi * x / 0.62) ** 0.7), (0.68, (0.07 * tone(y, 980 - 420 * y / 0.55) + 0.12 * low(noise(y), 6)) * np.sin(np.pi * y / 0.55))])
def train(): x = tt(1.2); k = np.exp(-((x - 0.45) / 0.33) ** 2); ch = np.maximum(0, np.sin(2 * np.pi * 11 * x)) ** 3; return (low(noise(x), 7) * (0.5 + 0.9 * ch) * k * 0.9 + 0.10 * (tone(x, 415 - 60 * (x > 0.5)) + tone(x, 523 - 75 * (x > 0.5))) * np.minimum(1, x * 25) * ((x % 0.3) < 0.2) * (x < 0.56))
def trainslow():
    a, q, i = np.zeros(int(1.9 * SR)), 0.0, 0
    while q < 1.75: y = tt(0.13); z = low(noise(y), 8) * np.exp(-y * 28) * (0.9 - 0.3 * q); j = int(q * SR); a[j:j + len(z)] += z[: len(a) - j]; i += 1; q += 0.07 * 1.24 ** i
    x = tt(1.9); return a + 0.05 * (tone(x, 2350 - 420 * x) + 0.6 * tone(x, 3110 - 500 * x)) * np.minimum(1, x * 3) * np.clip((1.5 - x) * 3, 0, 1)
def horn1(): x = tt(0.55); return sum(0.16 * tone(x, f * k) / k for f in (392, 494, 587) for k in (1, 2, 3)) * np.minimum(1, x * 40) * np.minimum(1, (0.55 - x) * 12)
def tick(): x = tt(0.09); return 0.55 * tone(x, 2100) * np.exp(-x * 120) + 0.4 * tone(x, 820) * np.exp(-x * 80) + 0.3 * noise(x) * np.exp(-x * 260)
def chomp(): c = lambda: (lambda x: (low(noise(x), 2) * 0.55 + low(noise(x), 10) * 0.8) * np.exp(-x * 30) * (0.5 + 0.5 * np.sin(x * 420)))(tt(0.13)); return lay(0.8, [(k * 0.15 + R.uniform(0, 0.02), c()) for k in range(5)])
def zipp(): x = tt(0.34); k = x / 0.34; return (low(noise(x), 4) * 0.6 + 0.16 * tone(x, 500 + 1900 * np.sin(np.pi * k) ** 2)) * np.sin(np.pi * k) ** 1.4 + 0.25 * np.sin(np.pi * k) * low(noise(x), 3) * (np.sin(2 * np.pi * 34 * x) > 0.3)
def birds(): c = lambda f, n: lay(0.6, [(0.09 * i, 0.10 * tone(tt(0.07), f + 900 * np.sin(np.pi * tt(0.07) / 0.07) * (1 if i % 2 else -0.6)) * np.sin(np.pi * tt(0.07) / 0.07)) for i in range(n)]); return lay(1.9, [(0.0, c(3400, 4)), (0.42, c(4300, 3)), (0.80, c(2900, 5)), (1.25, c(3900, 4))])
def gong(): x = tt(2.4); return sum(a * tone(x, f * (1 + 0.004 * np.exp(-x * 3))) * np.exp(-x * dd) * np.minimum(1, x * r) for f, a, dd, r in ((98, 0.42, 1.1, 300), (147, 0.22, 1.4, 120), (211, 0.20, 1.7, 60), (286, 0.16, 2.0, 40), (377, 0.13, 2.4, 25), (512, 0.10, 3.0, 18), (690, 0.07, 3.6, 14))) + low(noise(x), 20) * np.exp(-x * 40) * 0.8
def clack(): c = lambda f: (lambda x: (0.5 * tone(x, f) + 0.3 * tone(x, f * 1.62)) * np.exp(-x * 75) + 0.25 * noise(x) * np.exp(-x * 220))(tt(0.12)); return lay(0.36, [(0, c(1050)), (0.13, c(1320))])
def suck(n=6):  # zeros are pulled away, one after the other, each a little higher
    d = 0.35 + 0.11 * n; x = tt(d); k = x / d; return (low(noise(x), 9) * (1 - k) + low(noise(x), 3) * k) * 0.8 * np.sin(np.pi * k) ** 0.8 * k + lay(d, [(0.10 + 0.11 * i, 0.75 * pop(330 * 1.12 ** i)) for i in range(n)])
def suck1(): x = tt(0.36); k = x / 0.36; return (low(noise(x), 5) * 0.7 * k ** 2 + 0.30 * tone(x, 260 + 1100 * k ** 2) * k) * np.minimum(1, (0.36 - x) * 40) + lay(0.36, [(0.24, 0.8 * pop(520))])
def spit(n=9): return lay(1.2, [(0.0, 0.8 * boom()), *[(0.02 + 0.055 * i, 0.7 * pop(900 * 0.92 ** i)) for i in range(n)]]) + lay(1.2, [(0, 0.8 * whoosh(0.7))])
def blip(): return lay(0.4, [(0, 0.30 * tone(tt(0.12), 1175) * np.exp(-tt(0.12) * 18)), (0.10, 0.30 * tone(tt(0.25), 1568) * np.exp(-tt(0.25) * 14))])
def alarm(): b = lambda: (lambda x: 0.22 * np.sign(tone(x, 988)) * np.minimum(1, x * 200) * np.minimum(1, (0.09 - x) * 200))(tt(0.09)); return lay(0.9, [(0.13 * i + 0.17 * (i // 3), low(b(), 3)) for i in range(6)])
def off(): return lay(0.8, [(0.10 * i, 0.26 * (tone(tt(0.22), f) + 0.4 * tone(tt(0.22), 2 * f)) * np.exp(-tt(0.22) * 11)) for i, f in enumerate((784, 587, 440, 294))]) + lay(0.8, [(0.42, 0.7 * thud())])
def stomp(): f = lambda: (lambda x: tone(x, 85 * np.exp(-x * 12) + 38) * np.exp(-x * 15) * 0.9 + low(noise(x), 10) * np.exp(-x * 30) * 0.9 + (noise(x) - low(noise(x), 3)) * np.exp(-x * 45) * 0.12 + 0.05 * tone(x, 3100) * np.exp(-x * 30))(tt(0.24)); return lay(1.25, [(0.27 * i, f()) for i in range(4)])
def launch(): x = tt(1.7); k = np.minimum(1, x * 5) * np.minimum(1, (1.7 - x) * 1.5); return (low(noise(x), 26) * 1.7 + low(noise(x), 5) * 0.35 * (0.7 + 0.3 * np.sin(x * 170))) * k + 0.16 * tone(x, 120 + 420 * (x / 1.7) ** 2) * k
def clank(): c = lambda v: (lambda x: v * sum(a * tone(x, f) * np.exp(-x * e) for f, a, e in ((743, 0.30, 9), (1287, 0.24, 11), (2110, 0.18, 15), (3370, 0.12, 22))) + v * 0.3 * noise(x) * np.exp(-x * 200))(tt(0.5)); return lay(1.0, [(0, c(1.0)), (0.21, c(0.6)), (0.36, c(0.35)), (0.46, c(0.2))])
def magnet(): x = tt(1.25); f = 70 + 150 * (x / 1.25) ** 1.5; return (0.24 * np.tanh(3 * tone(x, f)) + 0.14 * tone(x, 3 * f) * (0.6 + 0.4 * np.sin(2 * np.pi * 13 * x)) + 0.35 * low(noise(x), 6) * (x / 1.25) ** 2) * np.minimum(1, x * 12) * np.minimum(1, (1.25 - x) * 9)
def kaching(): b = lambda f: 0.26 * (tone(tt(0.7), f) + 0.5 * tone(tt(0.7), 2.76 * f)) * np.exp(-tt(0.7) * 8); return lay(0.95, [(0, 0.6 * tick()), (0.05, 0.6 * clank()[: int(0.2 * SR)]), (0.15, b(2093)), (0.22, b(2637))])
def shutter(): return lay(0.4, [(0, 0.5 * tick()), (0.03, 0.35 * noise(tt(0.05)) * np.exp(-tt(0.05) * 60)), (0.10, 0.4 * tick()), (0.12, 0.10 * tone(tt(0.26), 5200) * np.exp(-tt(0.26) * 10))])  # an old press camera with its flash
def ring(): x = tt(0.62); return 0.20 * (tone(x, 1310) + 0.8 * tone(x, 1720)) * (0.55 + 0.45 * np.sin(2 * np.pi * 22 * x)) * np.minimum(1, x * 60) * np.minimum(1, (0.62 - x) * 9)
def ding(): x = tt(0.9); return (0.34 * tone(x, 2093) + 0.16 * tone(x, 5274)) * np.exp(-x * 6)
def thunder(): x = tt(2.4); return (low(noise(x), 60) * 5.0 + low(noise(x), 18) * 1.2) * np.exp(-x * 1.6) * (0.6 + 0.4 * np.sin(x * 11 + 2 * np.sin(x * 5))) * np.minimum(1, x * 30) + 0.35 * noise(x) * np.exp(-x * 26)
def crunch(): return lay(0.45, [(0.09 * i, 0.8 * low(noise(tt(0.09)), 2) * np.exp(-tt(0.09) * 34)) for i in range(4)])
kinds = dict(shutter=shutter, ring=ring, ding=ding, thunder=thunder, crunch=crunch, bleat=lambda: bleat(1), horn1=horn1, magnet=magnet, kaching=kaching, suck=suck, suck1=suck1, spit=spit, blip=blip, alarm=alarm, off=off, stomp=stomp, launch=launch, clank=clank, bleat1=lambda: bleat(1), bleat2=lambda: bleat(2), bleat3=lambda: bleat(3), bleat4=lambda: bleat(4), bleat5=lambda: bleat(5), gulp=gulp, sip=sip, down=down, thud=thud, snore=snore, train=train, trainslow=trainslow, tick=tick, chomp=chomp, zip=zipp, birds=birds, gong=gong, clack=clack, boom=boom, hit=hit, whip=whip, whoosh=whoosh, spin=spin, pull=pull, pop=pop, squish=squish, fire=fire, splash=splash, drip=drip, corn=corn, tink=tink, cricket=cricket, boing=boing, scratch=scratch, heart=heart, cheer=cheer, slurp=slurp, tumble=tumble, star=star)


def when(s, w):
    if not isinstance(w, str): return w
    m = re.match(r"(e|w:([a-z']+))([+\-][\d.]+)?$", w); o = float(m[3] or 0); return (s["end"] if m[1] == "e" else next(b for a, b in s["w"] if a.lower().startswith(m[2]))) + o
def put(x, at, a, v=1.0):
    i = int(at * SR); a = a[max(0, -i):]; i = max(0, i); a = a[: max(0, N - i)]; x[i:i + len(a)] += a * v


NOTE = {n: 440 * 2 ** ((k - 9) / 12) for k, n in enumerate("C Db D Eb E F Gb G Ab A Bb B".split())}; fq = lambda s: NOTE[s[:-1]] * 2.0 ** (int(s[-1]) - 4)
def pluck(f, d=1.2, soft=0.4):  # a guitar string
    n = int(SR / f); b = low(R.uniform(-1, 1, n), max(1, int(2 + soft * 9))); b -= b.mean(); b /= np.abs(b).max(); m = int(d * SR); y = np.empty(m + n); y[:n] = b; k = n
    while k < m + n: j = min(n - 1, m + n - k); y[k:k + j] = 0.4982 * (y[k - n:k - n + j] + y[k - n + 1:k - n + 1 + j]); k += j
    return y[:m] * np.minimum(1, (m - np.arange(m)) / (0.05 * SR)) * 0.5
def horn(f, d): x = tt(d); v = f * (1 + 0.006 * np.sin(x * 34) * np.minimum(1, x * 5)); return sum(tone(x, v * k) * a for k, a in ((1, 0.5), (2, 0.42), (3, 0.34), (4, 0.2), (5, 0.12), (6, 0.07))) * np.minimum(1, x * 45) * np.minimum(1, (d - x) * 22) * 0.22
def whistle(f, d): x = tt(d); return 0.24 * tone(x, f * (1 + 0.012 * np.sin(x * 36) * np.minimum(1, x * 4) - 0.06 * np.exp(-x * 30))) * np.minimum(1, x * 25) * np.minimum(1, (d - x) * 12)
def fiddle(f, d): x = tt(d); v = f * (1 + 0.008 * np.sin(x * 37)); return low(sum(tone(x, v * k) / k for k in range(1, 8)), 5) * 0.16 * np.minimum(1, x * 9) * np.minimum(1, (d - x) * 9)
def buzz(f, d): x = tt(d); y = pluck(f, d, 0.12); return y * 0.8 + np.tanh(y * 9) * 0.10 * np.exp(-x * 3) + 0.10 * tone(x, 2 * f) * np.exp(-x * 7)  # the krar, a lyre of Ethiopia
def musette(f, d): x = tt(d); return low(sum(np.tanh(2.5 * tone(x, f * k)) for k in (0.993, 1.0, 1.007)), 5) * 0.12 * np.minimum(1, x * 30) * np.minimum(1, (d - x) * 14)  # an accordion: three reeds that are not quite in tune
def sitar(f, d):  # slides up into its note, and buzzes
    y = pluck(f, d + 0.1, 0.06) + 0.22 * pluck(2 * f, d + 0.1, 0.05); m = int(d * SR); x = np.arange(m) / SR; q = np.interp(np.cumsum(1 - 0.075 * np.exp(-x * 16)), np.arange(len(y)), y); return (q * 0.75 + (np.tanh(q * 14) - low(np.tanh(q * 14), 9)) * 0.20 * np.exp(-x * 2.4)) * np.minimum(1, (d - x) * 14)
def tumbi(f, d): x = tt(d); y = pluck(f, d, 0.02); return np.tanh(y * 5) * 0.42 * np.exp(-x * 5)
def pan(f, d): x = tt(d); return (tone(x, f * (1 - 0.03 * np.exp(-x * 60))) + 0.28 * tone(x, 3 * f) * np.exp(-x * 5) + 0.10 * tone(x, 2 * f) + (low(noise(x), 3) - low(noise(x), 12)) * (0.10 + 0.55 * np.exp(-x * 45))) * np.minimum(1, x * 90) * np.minimum(1, (d - x) * 25) * 0.26
def ge(): x = tt(0.3); return tone(x, 88 + 55 * np.minimum(1, x * 7)) * np.exp(-x * 9) * np.minimum(1, x * 300) * 1.2
def na(): x = tt(0.14); return (0.55 * tone(x, 415) + 0.3 * tone(x, 1245) + 0.2 * noise(x) * np.exp(-x * 200)) * np.exp(-x * 34)
def tin(): x = tt(0.3); return (0.45 * tone(x, 311) + 0.2 * tone(x, 622)) * np.exp(-x * 13)
def dha(): x = tt(0.34); return tone(x, 110 * np.exp(-x * 7) + 55) * np.exp(-x * 9) * 1.25 + low(noise(x), 4) * np.exp(-x * 60) * 0.7
def chak(): x = tt(0.12); return (0.5 * tone(x, 760) + 0.5 * (noise(x) - low(noise(x), 4))) * np.exp(-x * 48)
def timp(): x = tt(0.7); return tone(x, 98 * (1 + 0.25 * np.exp(-x * 30))) * np.exp(-x * 5) * 1.1 + low(noise(x), 12) * np.exp(-x * 40) * 0.8
def kick(): x = tt(0.3); return tone(x, 120 * np.exp(-x * 18) + 48) * np.exp(-x * 12)
def clap(): x = tt(0.16); return (noise(x) - low(noise(x), 9)) * np.exp(-x * 38) * 0.4
def shake(): x = tt(0.05); return (noise(x) - low(noise(x), 3)) * np.exp(-x * 90) * 0.18
P = lambda s: s.replace("|", " ").split()
TUNE = {  # one step in seconds, tune, bass, chords on the off-beat
    "fun": (0.108, P("A4 - - C5 - - B4 - A4 - Ab4 - A4 - E4 - | F4 - - A4 - - G4 - F4 - E4 - D4 - E4 - | A4 - - C5 - - E5 - D5 - C5 - B4 - A4 - | Ab4 - B4 - E4 - Ab4 - A4 - - - - - - -"), P("A2 - - - E3 - - - A2 - - - E3 - - - | F2 - - - C3 - - - D3 - - - E2 - - - | A2 - - - E3 - - - A2 - - - C3 - - - | E2 - - - Ab2 - - - A2 - - - E2 - - -"), "K--sC--sK-KsC--s"),
    "fiesta": (0.15, P("D5 - D5 B4 D5 - G5 - - - Gb5 E5 D5 - B4 - | C5 - C5 A4 C5 - E5 - - - D5 C5 B4 - G4 - | D5 - D5 B4 D5 - G5 - - - A5 G5 Gb5 - E5 - | D5 - Gb5 - A5 - G5 - - - - - D5 - G5 -"), P("G2 - - - D3 - - - G2 - - - D3 - - - | A2 - - - E3 - - - D3 - - - A2 - - - | G2 - - - D3 - - - C3 - - - E3 - - - | D3 - - - A2 - - - G2 - - - D3 - G2 -"), "K-CsK-CsK-CsK-Cs"),
    "krar": (0.150, P("A3 - E4 - F4 E4 C4 - B3 - C4 - A3 - - - | A3 - E4 - F4 E4 A4 - F4 - E4 - C4 - B3 -"), P("A2 - - - - - A2 - A2 - - - - - E2 -"), "K-s-s-K-s-s-K-s-"),
    "eskista": (0.138, P("G4 - A4 C5 - A4 G4 - E4 D4 - E4 | G4 - A4 C5 - D5 E5 - D5 C5 - A4 | C5 - C5 E5 - D5 C5 - A4 G4 - A4 | C5 - A4 G4 - E4 D4 E4 G4 C5 - -"), P("C3 - - - - G2 C3 - - - - G2 | C3 - - - - G2 A2 - - - - E2"), "K-CKsCK-CssC"),
    "sitar": (0.135, P("D4 - F4 G4 A4 - G4 F4 G4 - - - D4 - - - | A4 - C5 A4 G4 F4 G4 - F4 - D4 C4 D4 - - -"), P("D2 - - - A2 - - - D2 - - - A2 - - - | D2 - - - A2 - - - D2 - - - A2 - - -"), "K-ssK-C-K-sKs-C-"),
    "dhol": (0.118, P("A4 - A4 C5 A4 - G4 A4 - A4 D5 - C5 A4 G4 - | A4 - A4 C5 A4 - G4 A4 - E4 G4 - A4 - - - | D5 - D5 E5 D5 - C5 D5 - D5 F5 - E5 D5 C5 - | A4 C5 D5 C5 A4 - G4 E4 - G4 A4 - A4 - - -"), P("A2 - - - - - A2 - - - E2 - A2 - - - | A2 - - - - - A2 - - - E2 - A2 - - - | D3 - - - - - D3 - - - A2 - D3 - - - | A2 - - - - - A2 - - - E2 - A2 - - -"), "K-CsK-C-K-CKs-C-"),
    "zheng": (0.145, P("A4 - C5 D5 E5 - - G5 E5 - D5 - C5 - A4 - | G4 - A4 C5 D5 - - E5 D5 - C5 - A4 - - -"), P("A2 - - - E3 - - - A2 - - - E3 - - - | G2 - - - D3 - - - A2 - - - E2 - - -"), "K---C---K--sC---"),
    "lion": (0.112, P("A4 A4 C5 - D5 - E5 - G5 - E5 D5 C5 - D5 - | E5 E5 G5 - A5 - G5 - E5 - D5 C5 A4 - - - | C5 C5 D5 - E5 - G5 - A5 - G5 E5 D5 - E5 - | G5 - E5 - D5 - C5 - D5 C5 A4 G4 A4 - - -"), P("A2 - - - A2 - E3 - A2 - - - G2 - - - | A2 - - - A2 - E3 - A2 - - - A2 - - - | F2 - - - F2 - C3 - G2 - - - G2 - - - | A2 - - - E2 - - - A2 - - - A2 - - -"), "KsCKsKC-KKCKsKC-"),
    "andes": (0.112, P("A4 - - C5 D5 - E5 - - G5 E5 - D5 - C5 - | D5 - - E5 D5 - C5 - A4 - - - G4 - - - | A4 - - C5 D5 - E5 - - G5 A5 - G5 - E5 - | D5 - C5 - A4 - G4 - A4 - - - A4 - - -"), P("A2 - - - E3 - A2 - - - E3 - A2 - - - | G2 - - - D3 - G2 - A2 - - - E3 - - - | A2 - - - E3 - A2 - C3 - - - G3 - - - | G2 - - - D3 - G2 - A2 - - - A2 - - -"), "K--sC-s-K--sC-ss"),
    "island": (0.150, P("G4 - E5 - D5 - C5 - - E5 - C5 A4 - G4 - | A4 - C5 - E5 - D5 - - C5 - A4 G4 - - - | G4 - E5 - G5 - E5 - - D5 - C5 A4 - C5 - | D5 - C5 - A4 - G4 - C5 - - - - - - -"), P("C3 - - - G2 - - - C3 - - - G2 - - - | F2 - - - C3 - - - F2 - - - C3 - - - | C3 - - - G2 - - - A2 - - - E3 - - - | G2 - - - D3 - - - C3 - - - G2 - - -"), "K--s--s-K--s--s-"),
    "heart": (0.300, P("E4 - G4 - C5 - B4 - A4 - G4 - E4 - - - | F4 - A4 - C5 - A4 - G4 - E4 - D4 - - - | E4 - G4 - C5 - E5 - D5 - C5 - A4 - - - | F4 - A4 - G4 - E4 - C4 - - - - - - -"), P("C3 - G3 - - - G3 - A2 - E3 - - - E3 - | F2 - C3 - - - C3 - G2 - D3 - - - D3 - | C3 - G3 - - - G3 - A2 - E3 - - - E3 - | F2 - C3 - G2 - D3 - C3 - G3 - - - - -"), "----------------"),
    "rise": (0.125, P("C5 - C5 - E5 - G5 - - - E5 - C5 - D5 - | E5 - E5 - G5 - A5 - - - G5 - E5 - - - | C5 - C5 - E5 - G5 - - - A5 - G5 - E5 - | D5 - D5 - E5 - D5 - C5 - - - - - G4 - | A4 - C5 - D5 - E5 - G5 - - - E5 - D5 - | C5 - D5 - E5 - G5 - A5 - - - - - G5 - | E5 - G5 - A5 - G5 - E5 - D5 - C5 - D5 - | G5 - - - G5 - - - C5 - - - - - - -"), P("C3 - C3 - G2 - C3 - C3 - C3 - G2 - C3 - | A2 - A2 - E3 - A2 - A2 - A2 - E3 - A2 - | F2 - F2 - C3 - F2 - F2 - F2 - C3 - F2 - | G2 - G2 - D3 - G2 - G2 - G2 - D3 - G2 -"), "K-s-C-s-K-sKC-ss"),
    "valse": (0.118, P("E5 - - - C5 - - - A4 - - - | B4 - - - D5 - - - C5 - B4 - | A4 - - - E4 - - - A4 - - - | Ab4 - - - - - - - E4 - - - | F5 - - - D5 - - - A4 - - - | E5 - - - C5 - - - A4 - - - | B4 - - - C5 - B4 - Ab4 - - - | A4 - - - - - - - - - - -"), P("A2 - - - E3 - - - E3 - - - | E2 - - - B2 - - - B2 - - - | A2 - - - E3 - - - E3 - - - | E2 - - - Ab2 - - - B2 - - - | D3 - - - A3 - - - A3 - - - | A2 - - - E3 - - - E3 - - - | E2 - - - B2 - - - B2 - - - | A2 - - - E3 - - - A2 - - -"), "K---s---s---"),
    "sneak": (0.170, P("A3 - - C4 - - E4 - Eb4 - - D4 - - C4 - | A3 - - C4 - - E4 - F4 - E4 - Eb4 - - - | A3 - - C4 - - E4 - Eb4 - - D4 - - C4 - | B3 - - D4 - - Ab3 - A3 - - - - - - -"), P("A2 - - - - - E2 - A2 - - - - - E2 - | A2 - - - - - E2 - F2 - - - E2 - - - "), "s---s---s---s-s-"),
    "rome": (0.150, P("G4 - G4 G4 C5 - - - E5 - - D5 C5 - D5 - | G5 - - - - - E5 - C5 - - - - - - -"), P("C3 - - - G2 - - - C3 - - - G2 - - - | C3 - - - G2 - - - C3 - - - C3 - - -"), "K---K-K-K---KKKK")}
DRUM = {"sitar": {"K": ge, "C": tin, "s": na}, "dhol": {"K": dha, "C": chak, "s": shake}, "rome": {"K": timp}, "zheng": {"K": kick, "C": tin, "s": shake}, "lion": {"K": dha, "C": lambda: clank()[: int(0.35 * SR)] * 0.55, "s": chak}}
third = {"D5": "B4", "B4": "G4", "G5": "D5", "Gb5": "D5", "E5": "C5", "C5": "A4", "A4": "Gb4", "G4": "D4", "A5": "Gb5"}
main = [(l, s) for l, s in zip(ep["lines"], S) if not s.get("with")]; k = 0
while k < len(main):  # music: the same mood goes on until another one is named
    j = k
    while j + 1 < len(main) and main[j + 1][0].get("mood") is None: j += 1
    mo, a, b = main[k][0].get("mood"), main[k][1]["t"], main[j][1]["t"] + main[j][1]["len"]
    if mo in TUNE:
        d, mel, bas, dr = TUNE[mo]; n0 = main[k][0].get("bar", 0) * len(dr); piece = np.zeros(int((b - a + 1.2) * SR))
        def P1(at, y, v): y = y[: max(0, len(piece) - at)] * v; piece[at:at + len(y)] += y
        for i in range(int((b - a) / d)):
            n, q, c, at = mel[(i + n0) % len(mel)], bas[(i + n0) % len(bas)], dr[i % len(dr)], int(i * d * SR)
            if n != "-":
                if mo == "fun": P1(at, pluck(fq(n), 0.5, 0.25), 0.9); P1(at, pluck(fq(n) * 2, 0.3, 0.1), 0.25)
                elif mo == "krar": P1(at, buzz(fq(n), 0.9), 1.0)
                elif mo == "sitar": P1(at, sitar(fq(n), 1.1), 1.15)
                elif mo == "dhol": P1(at, tumbi(fq(n) * 2, 0.4), 0.55); P1(at, horn(fq(n), d * 1.6), 0.60); P1(at, tumbi(fq(n), 0.5), 0.45)
                elif mo == "zheng": P1(at, sitar(fq(n), 1.2), 0.7); P1(at, pluck(fq(n) * 2, 0.9, 0.05), 0.7)
                elif mo == "lion": P1(at, fiddle(fq(n), d * 1.8), 0.9); P1(at, tumbi(fq(n), 0.4), 0.55); P1(at, horn(fq(n) / 2, d * 1.6), 0.5)
                elif mo == "andes": P1(at, pan(fq(n), d * 2.0), 0.9); P1(at, pluck(fq(n) * 2, 0.35, 0.05), 0.45); P1(at + int(0.035 * SR), pluck(fq(n) * 1.5, 0.3, 0.05), 0.25)  # pan pipes and a charango
                elif mo == "rome": P1(at, horn(fq(n), d * 1.9 + 0.25), 0.9); P1(at, horn(fq(n) / 2, d * 1.9 + 0.25), 0.6); P1(at, horn(fq(n) * 0.75, d * 1.9 + 0.25), 0.45)
                elif mo == "eskista": P1(at, horn(fq(n), d * 1.7), 0.75); P1(at, buzz(fq(n) * 2, 0.4), 0.45); P1(at, horn(fq(n) / 2, d * 1.7), 0.35)
                elif mo == "island": P1(at, pluck(fq(n), 0.8, 0.45), 0.9); P1(at, pluck(fq(n) * 2, 0.4, 0.3), 0.35)  # a small guitar of the islands
                elif mo == "heart": x = tt(1.9); f = fq(n); P1(at, (tone(x, f) + 0.35 * tone(x, 2 * f) * np.exp(-x * 3) + 0.12 * tone(x, 3 * f) * np.exp(-x * 6)) * np.exp(-x * 1.9) * np.minimum(1, x * 200) * 0.34, 1.0); P1(at, fiddle(f / 2, d * 2.0), 0.28)  # a soft piano
                elif mo == "rise": P1(at, horn(fq(n), d * 1.8), 0.7); P1(at, pluck(fq(n), 0.5, 0.2), 0.6); P1(at, fiddle(fq(n), d * 2.0), 0.35)
                elif mo == "valse": P1(at, musette(fq(n), d * 3.7), 1.0); P1(at, musette(fq(n) / 2, d * 3.7), 0.35)  # a small café in the rain
                elif mo == "sneak": P1(at, pluck(fq(n), 0.35, 0.7), 1.1); P1(at, pluck(fq(n) / 2, 0.35, 0.8), 0.6)
                else: P1(at, horn(fq(n), d * 1.8), 0.85); P1(at, horn(fq(third.get(n, n)), d * 1.8), 0.55)
            if q != "-": P1(at, pluck(fq(q), 0.7, 0.9), 1.15); x = tt(0.3); P1(at, tone(x, fq(q)) * np.exp(-x * 9), 0.32)
            if c != "-": P1(at, DRUM.get(mo, {"K": kick, "C": clap, "s": shake})[c](), {"K": 0.55, "C": 0.5, "s": 0.8}[c])
        e = int((b - a) * SR); piece[e:] *= np.linspace(1, 0, len(piece) - e) ** 3; put(mus, a, piece, {"fun": 0.33, "fiesta": 0.42, "krar": 0.46, "eskista": 0.42, "sitar": 0.46, "dhol": 0.42, "rome": 0.44, "zheng": 0.46, "lion": 0.42, "andes": 0.48, "island": 0.44, "heart": 0.50, "rise": 0.42, "sneak": 0.44, "valse": 0.46}[mo])
    elif mo == "lull":  # Brahms' lullaby from a music box that runs down
        q = 0.0
        for i, (n, dd) in enumerate((("E5", 1), ("E5", 1), ("G5", 3), ("E5", 1), ("E5", 1), ("G5", 3), ("E5", 1), ("G5", 1), ("C6", 2), ("B5", 2), ("A5", 2), ("A5", 1), ("G5", 3))):
            if a + q > b - 0.1: break
            x = tt(1.1); f = fq(n) * 2 ** (-0.04 * i / 12); put(mus, a + q, (tone(x, f) + 0.45 * tone(x, 3.01 * f) * np.exp(-x * 9) + 0.2 * tone(x, 6.2 * f) * np.exp(-x * 20)) * np.exp(-x * 4.5) * 0.20, 1.0); q += dd * 0.17 * (1 + 0.05 * i)
    elif mo == "count":  # the clock runs, until something is missing (the fourth word)
        w = main[k][1]["w"]; stop = w[3][1] if len(w) > 3 else b - a
        for i in range(int(stop / 0.21)): put(mus, a + i * 0.21, tone(tt(0.18), 55 * 2 ** (i / 12)) * np.exp(-tt(0.18) * 14) + 0.25 * tone(tt(0.18), 220 * 2 ** (i / 12)) * np.exp(-tt(0.18) * 22), 0.42)
        x = tt(stop); put(mus, a, 0.05 * (tone(x, 110 + 60 * x / stop) + tone(x, 165 + 92 * x / stop)) * np.minimum(1, x * 4) * np.minimum(1, (stop - x) * 40), 1.0)
    elif mo == "duel":  # Mexico looks up: one whistle and one string in the wind
        for at, y, v in ((0.0, pluck(fq("E2"), 2.2, 0.9), 0.9), (0.02, pluck(fq("B2"), 2.0, 0.8), 0.6), (0.06, whistle(fq("B5"), 0.16), 0.5), (0.24, whistle(fq("E6"), 0.55), 0.5)): put(mus, a + at, y, v)
    elif mo == "sad":
        for i, (n, dd) in enumerate((("A4", 0.6), ("G4", 0.6), ("F4", 0.6), ("E4", 1.4), ("F4", 0.6), ("E4", 1.6))): put(mus, a + sum((0.6, 0.6, 0.6, 1.4, 0.6, 1.6)[:i]), fiddle(fq(n), dd), 0.5) if a + sum((0.6, 0.6, 0.6, 1.4, 0.6, 1.6)[:i]) < b - 0.2 else None
    elif mo == "dark": x = tt(b - a); put(mus, a, (0.10 * tone(x, 55) + 0.07 * tone(x, 82.4 + 0.6 * np.sin(x * 3)) + 0.05 * tone(x, 58.3)) * np.minimum(1, x * 2.5) * np.minimum(1, (b - a - x) * 12), 1.0)
    k = j + 1
twang = ep.get("twang", {})  # two strings at the start of a scene, each time a step higher
for l, s in zip(ep["lines"], S):
    for i, n in enumerate(twang.get(s["name"], ())): put(mus, s["t"] + 0.02 + 0.09 * i, pluck(fq(n) / 2, 1.3, 0.7), 0.75); put(mus, s["t"] + 0.02 + 0.09 * i, pluck(fq(n), 1.1, 0.3), 0.45)
    for q, w, *v in l.get("fx", []): put(fx, s["t"] + when(s, w), kinds[q](), v[0] if v else 1.0)
r = np.exp(-tt(0.9) * 6) * R.standard_normal(int(0.9 * SR)); r[: int(0.01 * SR)] = 0; r = low(r, 3); r /= np.sqrt(np.sum(r ** 2)); wet = np.fft.irfft(np.fft.rfft(mus + fx * 0.35, 2 * N) * np.fft.rfft(r, 2 * N), 2 * N)[:N]; mus = mus * 0.9 + wet * 0.22
env = low(np.abs(voice), 4000); duck = 1 - 0.5 * np.clip(env / 0.05, 0, 1); mixd = np.tanh((voice * 1.6 + (mus * 1.05 + fx * 0.62) * duck) * 1.1); mixd *= 0.95 / np.abs(mixd).max()
with wave.open(str(out / "raw.wav"), "wb") as f: f.setnchannels(1); f.setsampwidth(2); f.setframerate(SR); f.writeframes((mixd * 32767).astype("<i2").tobytes())
subprocess.run(["ffmpeg", "-v", "error", "-y", "-i", str(out / "raw.wav"), "-af", "acompressor=threshold=-20dB:ratio=2.5:attack=6:release=120:makeup=2,loudnorm=I=-14:TP=-1.5:LRA=9,aresample=44100,alimiter=limit=0.77:level=false", "-ar", "44100", "-ac", "2", str(out / "audio.wav")], check=True)
q = lambda a: 20 * np.log10(max(1e-9, np.sqrt(np.mean(a ** 2)))); print(f"BUILD_OK {t:.1f} s, {len(W)} words, voice {q(voice * 1.6):.0f} dB, music {q(mus * 1.05 * duck):.0f} dB, sounds {q(fx * 0.62 * duck):.0f} dB")
for s in S: print(f"  {s['t']:6.2f} {s['name']:8} {s['len']:.2f}")
