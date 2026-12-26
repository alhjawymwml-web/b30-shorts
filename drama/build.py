"""Voices, music, sounds and times of a ball drama: python3 drama/build.py drama/d01.json OUTDIR   (pip install numpy pocketsphinx, ffmpeg)
Each ball has one Gemini file (voices/gemini.py, "voice N d01"), kept in a pre-release of this repository. pocketsphinx finds the words.
"voices": who -> [voice, directions]. Some files read the directions aloud too: that is found and cut.
Of a line: "after" = seconds of action behind the words, "with" = spoken together with that scene, "use" = only the words [first, last + 1] of it, "mood" = music from here on, "fx" = [sound, when, volume];
when: seconds from the start of the scene, "e+0.2" from the end of the words, "w:tomato-0.1" from a word."""
import hashlib, json, re, subprocess, sys, urllib.request, wave
from pathlib import Path
import numpy as np
from pocketsphinx import Decoder

SR, R, REPO, WANT = 44100, np.random.default_rng(7), "https://github.com/alhjawymwml-web/b30-shorts/releases/download/", "gemini-3.8-flash-tts"
ep, out = json.load(open(sys.argv[1], encoding="utf-8")), Path(sys.argv[2]); FPS, TEMPO = ep.get("fps", 60), ep.get("tempo", 1.08)
key = lambda w: re.sub(r"(.)\1{2,}", r"\1", re.sub(r"[^a-z']", "", w.lower()))


def pcm(f, sr, skip, af):
    return np.frombuffer(subprocess.run(["ffmpeg", "-v", "error", "-ss", str(skip), "-i", str(f), "-af", af, "-ac", "1", "-ar", str(sr), "-f", "s16le", "-"], check=True, capture_output=True).stdout, dtype="<i2")


def lines(who):  # every line of one ball: its words with their times, and its sound
    voice, how = ep["voices"][who]; say = [l["say"] for l in ep["lines"] if l["who"] == who]; name = f"{ep['id']}{who}"; f = out / f"voice-{name}.wav"
    tag = f"voice-{name}-" + hashlib.sha256((WANT + voice + how + "\n\n".join(say)).encode()).hexdigest()[:8]
    if not f.exists() or (out / f"{name}.tag").read_text() != tag: urllib.request.urlretrieve(f"{REPO}{tag}/voice-{name}.wav", f); (out / f"{name}.tag").write_text(tag)
    ws = [(i, w) for i, l in enumerate(say) for w in l.split() if key(w)]; b = pcm(f, 16000, 0, "apad=pad_dur=0.6").tobytes()
    def align(words):
        d = Decoder(samprate=16000, bestpath=False, loglevel="ERROR"); bad = [w for w in words if d.lookup_word(w) is None]
        if bad: raise SystemExit(f"Words the aligner does not know: {bad}")
        d.set_align_text(" ".join(words)); d.start_utt(); d.process_raw(b, full_utt=True); d.end_utt(); g = [s for s in d.seg() or [] if not s.word.startswith(("<", "["))]
        return (d.hyp().score, [(s.start_frame / 100, (s.end_frame + 1) / 100) for s in g]) if len(g) == len(words) else (-1e18, [])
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
    if "use" in l:  # only these words of the line: [first, last + 1]
        i, j = l["use"]; c0 = max(0, int((ws[i][1] - 0.04) * SR)) if i else 0; c1 = int(min((ws[j - 1][1] + ws[j - 1][2] + 0.10), ws[j][1] - 0.01) * SR) if j < len(ws) else len(a); ws = [[w, b - c0 / SR, d] for w, b, d in ws[i:j]]; a = a[c0:c1].copy(); a[:300] *= np.linspace(0, 1, 300); a[-900:] *= np.linspace(1, 0, 900)
    dur = len(a) / SR; w8 = l.get("with"); t0 = base[w8] + 0.16 * sum(s.get("with") == w8 for s in S) + 0.14 if w8 else t + l.get("before", 0)
    s = {"name": l["scene"], "who": l["who"], "t": round(t if not w8 else t0, 3), "say": round(t0 - t, 3) if not w8 else 0, "end": round(dur + (0 if w8 else t0 - t), 3), "w": [[re.sub(r"[^A-Za-z']", "", w), round(b + (0 if w8 else t0 - t), 3)] for w, b, _ in ws]}
    if w8: s["with"] = w8; s["len"] = s["end"]; t = max(t, t0 + dur + 0.15)
    else:
        s["len"] = round(t0 - t + dur + l.get("after", 0.08), 3); base[l["scene"]] = t; k = 0
        while k < len(ws):  # captions: a sentence in even groups of at most four words
            j = next((i for i in range(k, len(ws)) if ws[i][0][-1] in ",.!?"), len(ws) - 1) + 1; m = -(-(j - k) // 4)
            for i in range(k, j): w, b, d = ws[i]; W.append({"w": re.sub(r"[.…]+$|^[.…]+", "", w), "t": round(t0 + b, 3), "e": round(t0 + b + d, 3), "g": g + (i - k) * m // (j - k), "who": l["who"]})
            g += m; k = j
        t += s["len"]
    S.append(s); V.append((t0, a, l["who"], 0.62 if w8 else 1.0))
for a, b in zip([s for s in S if not s.get("with")], [s for s in S if not s.get("with")][1:]): a["len"] = round(b["t"] - a["t"], 3)
N = int(t * SR) + 1; voice, fx, mus, each = np.zeros(N), np.zeros(N), np.zeros(N), {}
for b, a, who, v in V: i = int(b * SR); a = a[: N - i] * v; voice[i:i + len(a)] += a; each.setdefault(who, np.zeros(N))[i:i + len(a)] += a / v
h = SR / FPS; F = int(round(t * FPS)) + 1
def mouth(x): r = np.array([np.sqrt(np.mean(x[int(k * h):int((k + 1.6) * h)] ** 2)) if int(k * h) < N - 9 else 0 for k in range(F)]); return [round(float(v), 2) for v in np.convolve(np.clip((r - 0.02) / 0.2, 0, 1) ** 0.7, [0.25, 0.5, 0.25], "same")]
json.dump({"id": ep["id"], "total": round(t, 3), "scenes": S, "words": W, "mouth": {w: mouth(x) for w, x in each.items()}}, open(out / "t.json", "w"), ensure_ascii=False)

tt = lambda d: np.arange(int(d * SR)) / SR
low = lambda a, k: np.convolve(a, np.ones(k) / k, "same")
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
kinds = dict(boom=boom, hit=hit, whip=whip, whoosh=whoosh, spin=spin, pull=pull, pop=pop, squish=squish, fire=fire, splash=splash, drip=drip, corn=corn, tink=tink, cricket=cricket, boing=boing, scratch=scratch, heart=heart, cheer=cheer, slurp=slurp, tumble=tumble, star=star)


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
def kick(): x = tt(0.3); return tone(x, 120 * np.exp(-x * 18) + 48) * np.exp(-x * 12)
def clap(): x = tt(0.16); return (noise(x) - low(noise(x), 9)) * np.exp(-x * 38) * 0.4
def shake(): x = tt(0.05); return (noise(x) - low(noise(x), 3)) * np.exp(-x * 90) * 0.18
P = lambda s: s.replace("|", " ").split()
TUNE = {  # one step in seconds, tune, bass, chords on the off-beat
    "fun": (0.108, P("A4 - - C5 - - B4 - A4 - Ab4 - A4 - E4 - | F4 - - A4 - - G4 - F4 - E4 - D4 - E4 - | A4 - - C5 - - E5 - D5 - C5 - B4 - A4 - | Ab4 - B4 - E4 - Ab4 - A4 - - - - - - -"), P("A2 - - - E3 - - - A2 - - - E3 - - - | F2 - - - C3 - - - D3 - - - E2 - - - | A2 - - - E3 - - - A2 - - - C3 - - - | E2 - - - Ab2 - - - A2 - - - E2 - - -"), "K--sC--sK-KsC--s"),
    "fiesta": (0.15, P("D5 - D5 B4 D5 - G5 - - - Gb5 E5 D5 - B4 - | C5 - C5 A4 C5 - E5 - - - D5 C5 B4 - G4 - | D5 - D5 B4 D5 - G5 - - - A5 G5 Gb5 - E5 - | D5 - Gb5 - A5 - G5 - - - - - D5 - G5 -"), P("G2 - - - D3 - - - G2 - - - D3 - - - | A2 - - - E3 - - - D3 - - - A2 - - - | G2 - - - D3 - - - C3 - - - E3 - - - | D3 - - - A2 - - - G2 - - - D3 - G2 -"), "K-CsK-CsK-CsK-Cs")}
third = {"D5": "B4", "B4": "G4", "G5": "D5", "Gb5": "D5", "E5": "C5", "C5": "A4", "A4": "Gb4", "G4": "D4", "A5": "Gb5"}
main = [(l, s) for l, s in zip(ep["lines"], S) if not s.get("with")]; k = 0
while k < len(main):  # music: the same mood goes on until another one is named
    j = k
    while j + 1 < len(main) and main[j + 1][0].get("mood") is None: j += 1
    mo, a, b = main[k][0].get("mood"), main[k][1]["t"], main[j][1]["t"] + main[j][1]["len"]
    if mo in TUNE:
        d, mel, bas, dr = TUNE[mo]; n0 = main[k][0].get("bar", 0) * 16; piece = np.zeros(int((b - a + 1.2) * SR))
        def P1(at, y, v): y = y[: max(0, len(piece) - at)] * v; piece[at:at + len(y)] += y
        for i in range(int((b - a) / d)):
            n, q, c, at = mel[(i + n0) % len(mel)], bas[(i + n0) % len(bas)], dr[i % 16], int(i * d * SR)
            if n != "-":
                if mo == "fun": P1(at, pluck(fq(n), 0.5, 0.25), 0.9); P1(at, pluck(fq(n) * 2, 0.3, 0.1), 0.25)
                else: P1(at, horn(fq(n), d * 1.8), 0.85); P1(at, horn(fq(third.get(n, n)), d * 1.8), 0.55)
            if q != "-": P1(at, pluck(fq(q), 0.7, 0.9), 1.15); x = tt(0.3); P1(at, tone(x, fq(q)) * np.exp(-x * 9), 0.32)
            if c != "-": P1(at, {"K": kick, "C": clap, "s": shake}[c](), {"K": 0.55, "C": 0.5, "s": 0.8}[c])
        e = int((b - a) * SR); piece[e:] *= np.linspace(1, 0, len(piece) - e) ** 3; put(mus, a, piece, {"fun": 0.33, "fiesta": 0.42}[mo])
    elif mo == "duel":  # Mexico looks up: one whistle and one string in the wind
        for at, y, v in ((0.0, pluck(fq("E2"), 2.2, 0.9), 0.9), (0.02, pluck(fq("B2"), 2.0, 0.8), 0.6), (0.06, whistle(fq("B5"), 0.16), 0.5), (0.24, whistle(fq("E6"), 0.55), 0.5)): put(mus, a + at, y, v)
    elif mo == "sad":
        for i, (n, dd) in enumerate((("A4", 0.6), ("G4", 0.6), ("F4", 0.6), ("E4", 1.4), ("F4", 0.6), ("E4", 1.6))): put(mus, a + sum((0.6, 0.6, 0.6, 1.4, 0.6, 1.6)[:i]), fiddle(fq(n), dd), 0.5) if a + sum((0.6, 0.6, 0.6, 1.4, 0.6, 1.6)[:i]) < b - 0.2 else None
    elif mo == "dark": x = tt(b - a); put(mus, a, (0.10 * tone(x, 55) + 0.07 * tone(x, 82.4 + 0.6 * np.sin(x * 3)) + 0.05 * tone(x, 58.3)) * np.minimum(1, x * 2.5) * np.minimum(1, (b - a - x) * 12), 1.0)
    k = j + 1
twang = {"tomato": ("E3", "B3"), "chili": ("G3", "D4"), "choc": ("A3", "E4"), "corn": ("B3", "Gb4"), "mybeans": ("C4", "G4")}  # each time a step higher
for l, s in zip(ep["lines"], S):
    for i, n in enumerate(twang.get(s["name"], ())): put(mus, s["t"] + 0.02 + 0.09 * i, pluck(fq(n) / 2, 1.3, 0.7), 0.75); put(mus, s["t"] + 0.02 + 0.09 * i, pluck(fq(n), 1.1, 0.3), 0.45)
    for q, w, *v in l.get("fx", []): put(fx, s["t"] + when(s, w), kinds[q](), v[0] if v else 1.0)
r = np.exp(-tt(0.9) * 6) * R.standard_normal(int(0.9 * SR)); r[: int(0.01 * SR)] = 0; r = low(r, 3); r /= np.sqrt(np.sum(r ** 2)); wet = np.fft.irfft(np.fft.rfft(mus + fx * 0.35, 2 * N) * np.fft.rfft(r, 2 * N), 2 * N)[:N]; mus = mus * 0.9 + wet * 0.22
env = low(np.abs(voice), 4000); duck = 1 - 0.5 * np.clip(env / 0.05, 0, 1); mixd = np.tanh((voice * 1.6 + (mus * 1.05 + fx * 0.62) * duck) * 1.1); mixd *= 0.95 / np.abs(mixd).max()
with wave.open(str(out / "raw.wav"), "wb") as f: f.setnchannels(1); f.setsampwidth(2); f.setframerate(SR); f.writeframes((mixd * 32767).astype("<i2").tobytes())
subprocess.run(["ffmpeg", "-v", "error", "-y", "-i", str(out / "raw.wav"), "-af", "acompressor=threshold=-20dB:ratio=2.5:attack=6:release=120:makeup=2,loudnorm=I=-14:TP=-1.5:LRA=9,aresample=44100,alimiter=limit=0.77:level=false", "-ar", "44100", "-ac", "2", str(out / "audio.wav")], check=True)
q = lambda a: 20 * np.log10(max(1e-9, np.sqrt(np.mean(a ** 2)))); print(f"BUILD_OK {t:.1f} s, {len(W)} words, voice {q(voice * 1.6):.0f} dB, music {q(mus * 1.05 * duck):.0f} dB, sounds {q(fx * 0.62 * duck):.0f} dB")
for s in S: print(f"  {s['t']:6.2f} {s['name']:8} {s['len']:.2f}")
