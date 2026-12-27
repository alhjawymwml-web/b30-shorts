"""Voices, music, sounds and times of a story: python3 floor/build.py floor/e01.json OUTDIR [--fake]   (run it from the root of the repository)
Each person has one Gemini file, made by voices/gemini.py ("voice N e01"). --fake puts a tone in place of the voices.
Times in "fx": seconds from the start of the scene, "e+0.2" from the end of the words, "w:WORD+0.2" from a word that starts with WORD."""
import json, re, subprocess, sys, wave
import numpy as np

SR, R = 44100, np.random.default_rng(5)
ep, out, FAKE = json.load(open(sys.argv[1], encoding="utf-8")), sys.argv[2], "--fake" in sys.argv
FPS = ep.get("fps", 24)
plain = lambda s: re.sub(r"[ًٌٍَُِّْـ،:.!؟]", "", s)


def decode(f):
    return np.frombuffer(subprocess.run(["ffmpeg", "-v", "error", "-i", f, "-ac", "1", "-ar", str(SR), "-f", "f32le", "-"], check=True, capture_output=True).stdout, dtype=np.float32).copy()


def fake(lines):
    res = []
    for l in lines:
        t, ws = 0.1, []
        for w in l["say"].split(): d = (len(plain(w)) + 1) / 13 + (0.22 if w[-1] in "،:.!؟" else 0); ws.append([w, t, d]); t += d
        a = np.zeros(int((t + 0.1) * SR))
        for _, s, d in ws: n = int(d * 0.8 * SR); a[int(s * SR):int(s * SR) + n] = 0.3 * np.sin(np.arange(n) * 2 * np.pi * 140 / SR) * np.hanning(n)
        res.append((ws, a))
    return res


said = {}
if not FAKE:
    sys.path.insert(0, "flash")
    from voice import voiceover
for who in ep["voices"]:
    ls = [l for l in ep["lines"] if l["who"] == who]
    if ls: said[who] = iter(fake(ls) if FAKE else voiceover({"id": ep["id"] + who, "s": [{"say": l["say"]} for l in ls]}, decode, SR))

t, S, W, V, g = 0.0, [], [], [], 0
for l in ep["lines"]:
    ws, a = next(said[l["who"]])
    if "tempo" in l: a, ws = np.frombuffer(subprocess.run(["ffmpeg", "-v", "error", "-f", "f32le", "-ar", str(SR), "-ac", "1", "-i", "-", "-af", f"atempo={l['tempo']}", "-f", "f32le", "-"], input=a.astype("<f4").tobytes(), check=True, capture_output=True).stdout, dtype="<f4"), [[w, b / l["tempo"], d / l["tempo"]] for w, b, d in ws]  # a line said a little faster
    a = a.astype(float); e = np.convolve(np.abs(a), np.ones(900) / 900, "same"); k = np.where(e > 0.02 * max(1e-6, e.max()) + 0.004)[0]
    c0, c1 = max(0, k[0] - int(0.05 * SR)), min(len(a), k[-1] + int(0.08 * SR)); a = a[c0:c1]; a *= 0.12 / max(1e-6, np.sqrt(np.mean(a ** 2)))  # no silence at the ends, one loudness for all
    ws = [[w, max(0.0, s - c0 / SR), d] for w, s, d in ws]; dur = len(a) / SR; gap = l.get("after", 0.12); s = {"name": l["scene"], "who": l["who"], "t": round(t, 3), "len": round(dur + gap, 3), "end": round(dur, 3), "w": []}; n = 0
    for w, b, d in ws:
        b = min(b, dur - 0.1); s["w"].append([plain(w), round(b, 3)]); W.append({"w": w.strip("،:.!؟"), "t": round(t + b, 3), "e": round(t + min(dur, b + d), 3), "g": g, "who": l["who"]}); n += 1
        if w[-1] in "،:.!؟" or n == 4: g += 1; n = 0
    g += bool(n); S.append(s); V.append((t, a)); t += dur + gap
N = int(t * SR) + 1; voice, fx, mus = np.zeros(N), np.zeros(N), np.zeros(N)
for b, a in V: i = int(b * SR); a = a[: N - i]; k = 300; a[:k] *= np.linspace(0, 1, k); a[-k:] *= np.linspace(1, 0, k); voice[i:i + len(a)] += a
h = SR / FPS; rms = np.array([np.sqrt(np.mean(voice[int(k * h):int((k + 1) * h)] ** 2)) for k in range(int(N / h))]); m = np.clip((rms - 0.025) / 0.19, 0, 1) ** 0.75
json.dump({"id": ep["id"], "floor": ep.get("floor"), "total": round(t, 3), "scenes": S, "words": W, "mouth": [round(float(v), 2) for v in m]}, open(f"{out}/t.json", "w"), ensure_ascii=False)

tt = lambda d: np.arange(int(d * SR)) / SR
low = lambda a, k: np.convolve(a, np.ones(k) / k, "same")
noise = lambda x: R.standard_normal(len(x))
tone = lambda x, f: np.sin(2 * np.pi * np.cumsum(np.broadcast_to(f, x.shape)) / SR)
def bell(f, d=1.4): x = tt(d); return 0.22 * (np.sin(2 * np.pi * f * x) + 0.45 * np.sin(2 * np.pi * f * 2.76 * x) * np.exp(-x * 6) + 0.2 * np.sin(2 * np.pi * f * 5.4 * x) * np.exp(-x * 12)) * np.exp(-x * 3.2)
def ding(): a = bell(1318); b = bell(1047); c = np.zeros(len(a) + int(0.2 * SR)); c[:len(a)] += a; c[int(0.2 * SR):] += b; return c * 0.8
def doors(): x = tt(0.75); return low(noise(x), 9) * 0.34 * np.sin(np.pi * x / 0.75) ** 0.7 + 0.05 * tone(x, 90 + 60 * x) * np.sin(np.pi * x / 0.75) + np.pad(low(noise(tt(0.05)), 20) * 1.3, (int(0.66 * SR), len(x) - int(0.66 * SR) - int(0.05 * SR)))
def love(): a = np.zeros(int(2.2 * SR)); [a.__setitem__(slice(int(q * SR), int(q * SR) + int(1.4 * SR)), a[int(q * SR):int(q * SR) + int(1.4 * SR)] + 0.55 * bell(f)) for q, f in ((0, 784), (0.09, 988), (0.18, 1175), (0.30, 1568))]; return a
def blip(): x = tt(0.22); return 0.20 * np.sign(tone(x, 880 + 440 * (x > 0.08))) * np.exp(-x * 14)
def pop(): x = tt(0.12); return 0.5 * tone(x, 420 + 4200 * x) * np.exp(-x * 26)
def whistle(): x = tt(0.7); return 0.12 * tone(x, 1250 + 350 * np.sin(x * 9) + 12 * np.sin(x * 40)) * np.minimum(1, x * 20) * np.minimum(1, (0.7 - x) * 8)
def thud(): x = tt(0.4); return tone(x, 110 * np.exp(-x * 6) + 40) * np.exp(-x * 12) + low(noise(x), 12) * np.exp(-x * 50)
def pour():
    a = np.zeros(int(1.9 * SR))
    for k in range(95): x = tt(0.09); i = int((k / 95) ** 0.8 * 1.75 * SR); y = (0.35 * tone(x, R.uniform(120, 260)) + 0.7 * low(noise(x), 18)) * np.exp(-x * 45) * R.uniform(0.25, 0.6); a[i:i + len(y)] += y[: len(a) - i]
    return a
def cloth(): x = tt(0.5); return low(noise(x), 7) * 0.35 * np.abs(np.sin(x * 26)) * np.exp(-x * 2)
def drop(): x = tt(0.6); return 0.3 * tone(x, 900 + 900 * np.exp(-x * 30)) * np.exp(-x * 11) + 0.12 * tone(x, 1800) * np.exp(-x * 9) * (x > 0.09)
def lowb(): x = tt(1.8); return 0.5 * tone(x, 62 * np.exp(-x * 0.5)) * np.exp(-x * 1.9) * np.minimum(1, x * 30)
def heart(): x = tt(0.5); b = lambda y: tone(y, 62 * np.exp(-y * 4) + 34) * np.exp(-y * 16) * (y >= 0); return 0.9 * b(x) + 0.6 * b(np.maximum(0, x - 0.2)) * (x > 0.2)
def buzz(): x = tt(0.42); return 0.20 * np.sign(tone(x, 165)) * (0.6 + 0.4 * np.sin(x * 260)) * np.minimum(1, x * 40) * np.minimum(1, (0.42 - x) * 30)
def click(): x = tt(0.06); return noise(x) * 0.5 * np.exp(-x * 140) + 0.3 * tone(x, 1900) * np.exp(-x * 90)
def clack(): x = tt(0.35); return low(noise(x), 3) * 0.9 * np.exp(-x * 70) + 0.55 * tone(x, 210) * np.exp(-x * 24) + 0.25 * tone(x, 1460) * np.exp(-x * 40)
def swish(): x = tt(0.4); return low(noise(x), 5) * 0.6 * np.sin(np.pi * x / 0.4) ** 2
def up(f): x = tt(0.5); c = clack(); return (0.16 * np.sign(tone(x, f)) + 0.2 * tone(x, 2 * f)) * np.exp(-x * 9) + np.pad(0.5 * c, (0, len(x) - len(c)))
def run():
    a = np.zeros(int(1.9 * SR))
    for k in range(34): x = tt(0.09); i = int(k / 34 * 1.75 * SR + R.uniform(0, 0.02) * SR); y = (0.6 * tone(x, R.uniform(80, 130)) + 0.7 * low(noise(x), 14)) * np.exp(-x * 40) * (0.25 + 0.6 * k / 34); a[i:i + len(y)] += y[: len(a) - i]
    return a
def steps():
    a = np.zeros(int(0.9 * SR))
    for k in range(5): x = tt(0.09); i = int(k * 0.15 * SR); y = (0.5 * tone(x, 105) + 0.5 * low(noise(x), 14)) * np.exp(-x * 45) * 0.5; a[i:i + len(y)] += y[: len(a) - i]
    return a
def tea(): x = tt(1.6); f = 520 + 380 * x / 1.6; return (low(noise(x), 6) * 0.16 + 0.05 * tone(x, f + 60 * np.sin(x * 90)) * (0.5 + 0.5 * np.sin(x * 57))) * np.minimum(1, x * 10) * np.minimum(1, (1.6 - x) * 5)
def off(): x = tt(0.9); return 0.28 * tone(x, 420 * np.exp(-x * 3.4) + 40) * np.exp(-x * 4) + 0.10 * tone(x, 1568) * np.exp(-x * 5) * (x > 0.25)
kinds = dict(ding=ding, doors=doors, blip=blip, pop=pop, whistle=whistle, thud=thud, pour=pour, cloth=cloth, drop=drop, low=lowb, heart=heart, buzz=buzz, click=click, clack=clack, swish=swish, love=love, up1=lambda: up(523), up2=lambda: up(659), up3=lambda: up(880), run=run, steps=steps, tea=tea, off=off)


def when(s, w):
    if not isinstance(w, str): return w
    m = re.match(r"(e|w:([^+\-]+))([+\-][\d.]+)?$", w); o = float(m[3] or 0)
    return (s["end"] if m[1] == "e" else next((b for a, b in s["w"] if a.startswith(m[2])), None) if m[2] else 0) + o
def put(x, at, a, v=1.0):
    i = int(at * SR); a = a[max(0, -i):]; i = max(0, i); a = a[: max(0, N - i)]; x[i:i + len(a)] += a * v


def oud(f, d=1.6, soft=0.5):  # a plucked string
    n = int(SR / f); b = low(R.uniform(-1, 1, n), max(1, int(2 + soft * 9))); b -= b.mean(); b /= np.abs(b).max(); m = int(d * SR); y = np.empty(m + n); y[:n] = b; k = n
    while k < m + n: j = min(n - 1, m + n - k); y[k:k + j] = 0.4985 * (y[k - n:k - n + j] + y[k - n + 1:k - n + 1 + j]) if k - n + 1 + j <= len(y) else 0; k += j
    return y[:m] * np.minimum(1, (m - np.arange(m)) / (0.05 * SR)) * 0.5
NOTE = {n: 440 * 2 ** ((k - 9) / 12) for k, n in enumerate("C Db D Eb E F Gb G Ab A Bb B".split())}
fq = lambda s: NOTE[s[:-1]] * 2.0 ** (int(s[-1]) - 4)
def drum(kind): x = tt(0.3); return tone(x, 95 * np.exp(-x * 9) + 55) * np.exp(-x * 13) * 0.9 if kind == "D" else low(noise(x), 2) * np.exp(-x * 60) * 0.35 + 0.2 * tone(x, 520) * np.exp(-x * 45)
def pad(notes, d): x = tt(d); return 0.05 * sum(np.sin(2 * np.pi * fq(n) * x) + 0.3 * np.sin(4 * np.pi * fq(n) * x) for n in notes) * np.minimum(1, x * 1.2) * np.minimum(1, (d - x) * 1.6)
TUNE = {  # tempo of one step, notes (- = silence), bass
    "play": (0.235, "D4 - Gb4 G4 A4 - G4 Gb4 Eb4 - Gb4 - D4 - - - D4 - Gb4 G4 A4 Bb4 A4 G4 Gb4 Eb4 D4 - A3 - D4 -".split(), "D2 - - - A2 - - - D2 - - - A2 - - -".split()),
    "soft": (0.42, "D4 - F4 - A4 - G4 F4 E4 - - - F4 E4 D4 -".split(), "D2 - - - - - - - A2 - - - - - - -".split()),
    "warm": (0.30, "C4 E4 G4 E4 C5 - G4 - A3 C4 F4 C4 A4 - F4 - G3 B3 D4 G4 B4 - G4 - C4 E4 G4 C5 E5 - C5 -".split(), "C3 - - - - - - - F2 - - - - - - - G2 - - - - - - - C3 - - - - - - -".split()),
    "rise": (0.155, "D4 D4 A4 - G4 Gb4 G4 A4 Bb4 - A4 - G4 Gb4 Eb4 D4".split(), "D2 - - D2 - - A2 - D2 - - D2 - A2 - -".split())}
k = 0
while k < len(S):  # one piece of music for neighbouring scenes of the same mood
    j = k
    while j + 1 < len(S) and ep["lines"][j + 1].get("mood") == ep["lines"][k].get("mood"): j += 1
    mo, a, b = ep["lines"][k].get("mood"), S[k]["t"], S[j]["t"] + S[j]["len"]
    if mo in TUNE:
        d, mel, bas = TUNE[mo]; piece = np.zeros(int((b - a + 1.4) * SR))
        for i in range(int((b - a) / d)):
            n, q = mel[i % len(mel)], bas[i % len(bas)]; at = int(i * d * SR)
            if n != "-": y = oud(fq(n), 1.3 if mo in ("soft", "warm") else 0.7, 0.55) * (0.9 if i % 4 == 0 else 0.65); y = y[: len(piece) - at]; piece[at:at + len(y)] += y
            if q != "-": y = oud(fq(q), 1.6, 0.9) * 0.9; y = y[: len(piece) - at]; piece[at:at + len(y)] += y
            c = {"play": "D-T-D-T-", "rise": "D-TTD-T-"}.get(mo, "-" * 8)[i % 8]
            if c != "-": y = drum(c)[: len(piece) - at] * (0.16 if mo == "play" else 0.34); piece[at:at + len(y)] += y
        if mo == "warm":
            for i in range(int((b - a) / (d * 8)) + 1): c = (("C3", "G3", "E4"), ("F3", "A3", "C4"), ("G3", "B3", "D4"), ("C3", "G3", "E4"))[i % 4]; y = pad(c, d * 8 + 0.8); at = int(i * d * 8 * SR); y = y[: max(0, len(piece) - at)]; piece[at:at + len(y)] += y
        e = int((b - a) * SR); piece[e:] *= np.linspace(1, 0, len(piece) - e) ** 2; f = int(0.02 * SR); piece[:f] *= np.linspace(0, 1, f); put(mus, a, piece, {"play": 0.30, "soft": 0.42, "warm": 0.40, "rise": 0.34}[mo])
    elif mo == "still": x = tt(b - a); put(mus, a, 0.05 * (np.sin(2 * np.pi * 73.4 * x) + 0.6 * np.sin(2 * np.pi * 110 * x + np.sin(x * 2))) * np.minimum(1, x * 2) * np.minimum(1, (b - a - x) * 3))
    k = j + 1
r = np.exp(-tt(1.1) * 4.5) * R.standard_normal(int(1.1 * SR)); r[: int(0.012 * SR)] = 0; r = low(r, 3); r /= np.sqrt(np.sum(r ** 2)); wet = np.fft.irfft(np.fft.rfft(mus, 2 * N) * np.fft.rfft(r, 2 * N), 2 * N)[:N]; mus = (mus * 0.85 + wet * 0.35) * 0.3  # the air of a corridor; 0.3 since 27-12 (the owner: the music is much too loud)
for l, s in zip(ep["lines"], S):
    for q, w, v in l.get("fx", []): at = when(s, w); put(fx, s["t"] + at, kinds[q](), v)
env = low(np.abs(voice), 5000); duck = 1 - 0.45 * np.clip(env / 0.05, 0, 1); mixd = voice * 1.6 + (mus + fx * 0.55) * duck; mixd = np.tanh(mixd * 1.1); mixd *= 0.95 / np.abs(mixd).max()
with wave.open(f"{out}/raw.wav", "wb") as f: f.setnchannels(1); f.setsampwidth(2); f.setframerate(SR); f.writeframes((mixd * 32767).astype("<i2").tobytes())
subprocess.run(["ffmpeg", "-v", "error", "-y", "-i", f"{out}/raw.wav", "-af", "acompressor=threshold=-20dB:ratio=2.5:attack=8:release=140:makeup=2,loudnorm=I=-14.5:TP=-1.5:LRA=9,aresample=44100,alimiter=limit=0.75:level=false", "-ar", "44100", "-ac", "2", f"{out}/audio.wav"], check=True)
q = lambda a: 20 * np.log10(max(1e-9, np.sqrt(np.mean(a ** 2)))); print(f"BUILD_OK {t:.1f} s, voice {q(voice * 1.6):.0f} dB, music {q(mus * duck):.0f} dB, sounds {q(fx * 0.55 * duck):.0f} dB")
for s in S: print(f"  {s['t']:6.2f} {s['name']:8} {s['len']:.2f}")
