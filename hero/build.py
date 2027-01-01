"""Voices, sounds, times and mouth of a comedy episode: python3 hero/build.py hero/h01.json OUTDIR [--fake]   (run it from the root of the repository)
Each person has one Gemini file, made by voices/gemini.py ("voice N h01"), or the whole talk is one file: "take": "TAG/FILE" (voices/talk.py, a feeling for every line). --fake uses a tone in place of the voices.
"show" = the caption, word for word as many words as "say" ("say" of a poem carries vowel signs and long vowels for the voice; nobody wants to read them). "beat": 3.1 = this line lasts so many seconds (stretched by a fifth at most, the pitch stays): the half lines of a poem need the same length. "hall": 0.2 = the echo of a hall. "tempo" of an episode: 1 = as recorded (a poem), else 1.05.
"stop": "w2+0.14" = cut off inside the third word. "group": 3 = words of one caption (else 4). "vol" in a line = louder or quieter than the talk in dB, so that a shout is louder than a whisper."""
import json, os, re, subprocess, sys, wave
import numpy as np

SR = 44100
ep, out = json.load(open(sys.argv[1], encoding="utf-8")), sys.argv[2]
FPS = ep.get("fps", 30)
R = np.random.default_rng(5)


def decode(f):
    return np.frombuffer(subprocess.run(["ffmpeg", "-v", "error", "-i", f, "-ac", "1", "-ar", str(SR), "-f", "f32le", "-"], check=True, capture_output=True).stdout, dtype=np.float32).copy()


def fake(lines):
    res = []
    for l in lines:
        t, ws = 0.1, []
        for w in (l.get("show") or l["say"]).split():
            d = (len(w) + 1) / l.get("fake", 13); ws.append([w, t, d]); t += d
        a = np.zeros(int((t + 0.1) * SR))
        for _, s, d in ws:
            n = int(d * 0.8 * SR); a[int(s * SR):int(s * SR) + n] = 0.3 * np.sin(np.arange(n) * 2 * np.pi * 140 / SR) * np.hanning(n)
        res.append((ws, a))
    return res


said = {}
if "--fake" not in sys.argv:
    sys.path.insert(0, "flash")
    from voice import voiceover
if ep.get("take") and "--fake" not in sys.argv:
    all_ = iter(voiceover({"id": ep["id"], "tempo": ep.get("tempo", 1.05), "s": [{"say": l["say"]} for l in ep["lines"]]}, decode, SR)); said = {w: all_ for w in ep["voices"]}
for who in ep["voices"] if not said else ():
    ls = [l for l in ep["lines"] if l["who"] == who]
    said[who] = iter(fake(ls) if "--fake" in sys.argv else voiceover({"id": ep["id"] + who, "tempo": ep.get("tempo", 1.05), "s": [{"say": l["say"]} for l in ls]}, decode, SR))

t, S, W, V, g = 0.0, [], [], [], 0
for l in ep["lines"]:
    ws, a = next(said[l["who"]]); a = a.astype(float)
    if l.get("show"): v = l["show"].split(); assert len(v) == len(l["say"].split()) == len(ws), ("show and say differ", l["scene"]); ws = [[q, s, d] for q, (_, s, d) in zip(v, ws)]
    if l.get("cut"): continue  # recorded, but left out of the film
    if l.get("phone"):  # through a telephone
        q = np.fft.rfft(a); hz = np.fft.rfftfreq(len(a), 1 / SR); a = np.fft.irfft(q * ((hz > 420) & (hz < 3100)), len(a)); a = np.tanh(a * 4 / max(1e-6, np.abs(a).max())) * 0.3
    if l.get("crowd"):  # one shout becomes a whole street behind the wall: nine copies, higher and lower, not quite together, without the high tones
        r = np.random.default_rng(5); n9 = int(len(a) * 1.35) + SR // 3; q = np.zeros(n9)
        for f in np.linspace(0.80, 1.42, 9): b = np.interp(np.arange(0, len(a) - 1, f), np.arange(len(a)), a); i0 = int(r.uniform(0, 0.28) * SR); b = b[: n9 - i0]; q[i0:i0 + len(b)] += b * r.uniform(0.6, 1)
        F = np.fft.rfft(q); hz = np.fft.rfftfreq(n9, 1 / SR); a = np.fft.irfft(F / (1 + (hz / 1500) ** 4), n9)
    e = np.convolve(np.abs(a), np.ones(900) / 900, "same"); k = np.where(e > 0.02 * max(1e-6, e.max()) + 0.004)[0]
    c0, c1 = max(0, k[0] - int(0.05 * SR)), min(len(a), k[-1] + int(0.08 * SR)); a = a[c0:c1]; a *= 0.12 * 10 ** (l.get("vol", 0) / 20) / max(1e-6, np.sqrt(np.mean(a ** 2)))  # no silence at the ends, one loudness for all, plus the feeling
    ws = [[w, max(0.0, s - c0 / SR), d] for w, s, d in ws]
    if l.get("tight"):  # no pause inside this line is longer than so many seconds (a dead second at the start loses people)
        q = np.convolve(np.abs(a), np.ones(700) / 700, "same") < 0.02 * np.abs(a).max(); ed = np.flatnonzero(np.diff(np.r_[0, q.astype(int), 0])); keep = np.ones(len(a), bool)
        for b, c in zip(ed[::2], ed[1::2]):
            if (c - b) / SR > l["tight"]: h2 = int(l["tight"] * SR / 2); keep[b + h2:c - h2] = False
        new = np.cumsum(keep) / SR; at = lambda x: float(new[min(len(a) - 1, max(0, int(x * SR)))]); ws = [[w, at(s), at(s + d) - at(s)] for w, s, d in ws]; a = a[keep]
    if l.get("beat") and "--fake" not in sys.argv:
        q = min(1.2, max(0.82, len(a) / SR / l["beat"])); b = subprocess.run(["ffmpeg", "-v", "error", "-f", "f32le", "-ar", str(SR), "-ac", "1", "-i", "-", "-af", f"atempo={q:.4f}", "-f", "f32le", "-"], input=a.astype(np.float32).tobytes(), check=True, capture_output=True).stdout
        k = len(a); a = np.frombuffer(b, dtype=np.float32).astype(float); k = len(a) / k; ws = [[w, s * k, d * k] for w, s, d in ws]; print("BEAT", l["scene"], "was", round(len(a) / SR / k, 2), "now", round(len(a) / SR, 2))
    if l.get("stop"):  # "w2+0.14" = the sound is cut off inside the third word: a phone that dies while somebody speaks
        q = l["stop"][1:].split("+"); n = int((ws[int(q[0])][1] + float(q[1])) * SR); a = a[:n]; ws = [[w, s, min(d, n / SR - s)] for w, s, d in ws]; print("STOP", l["scene"], "at", round(n / SR, 2))
    dur = len(a) / SR; gap = l.get("after", 0.1)
    if len(ws) > 1 and max(s for _, s, _ in ws) - min(s for _, s, _ in ws) < 0.12:  # the ear did not find the words (a shout): shared out by their letters, else the caption comes too late
        q = [len(w) + 1 + 3 * (w[-1] in "!؟.") for w, _, _ in ws]; b = np.r_[0, np.cumsum(q)] / sum(q) * dur; ws = [[w, float(b[i]), float(b[i + 1] - b[i]) * 0.9] for i, (w, _, _) in enumerate(ws)]; print("SHARED", l["scene"])
    s = {"name": l["scene"], "who": l["who"], "t": round(t, 3), "len": round(dur + gap, 3), "end": round(dur, 3)}
    n = 0
    for w, b, d in ws:
        b = min(b, dur - 0.1)
        if l.get("mark") and l["mark"] in w.replace("ّ", "") and "mark" not in s:
            s["mark"] = round(b, 2)
        W.append({"w": w.strip("،:.!؟"), "p": "؟!" if "؟!" in w else "؟" if "؟" in w else "!" if "!" in w else "", "t": round(t + b, 3), "e": round(t + min(dur, b + d), 3), "g": g}); n += 1
        if w[-1] in "،:.!؟" or n == l.get("group", 4):
            g += 1; n = 0
    g += bool(n); S.append(s); V.append((t, a)); t += dur + gap
N = int(t * SR) + 1
voice, fx = np.zeros(N), np.zeros(N)
for b, a in V:
    i = int(b * SR); a = a[: N - i]; k = min(300, len(a) // 3); a[:k] *= np.linspace(0, 1, k); a[-k:] *= np.linspace(1, 0, k); voice[i:i + len(a)] += a
for l, s in zip([l for l in ep["lines"] if not l.get("cut")], S):  # the echo of a hall goes under the voice and does not move the mouth
    if l.get("hall"):
        i, j = int(s["t"] * SR), int((s["t"] + s["end"]) * SR); d = np.arange(int(1.3 * SR)) / SR; q = R.standard_normal(len(d)) * np.exp(-d * 5.2) * np.minimum(1, d * 60); m = 1 << int(np.ceil(np.log2(j - i + len(q)))); w = np.fft.irfft(np.fft.rfft(voice[i:j], m) * np.fft.rfft(q, m), m)[: min(N - i, j - i + len(q))]
        w *= l["hall"] * np.sqrt(np.mean(voice[i:j] ** 2)) / max(1e-9, np.sqrt(np.mean(w ** 2))); fx[i:i + len(w)] += w
if ep.get("room"):  # "room": 0.25 = the voices stand in a place, not in a studio: the first echoes of a wall and a tail of a fifth of a second, a quarter as loud as the voice; the mouth does not move by it
    d = np.arange(int(0.4 * SR)) / SR; q = R.standard_normal(len(d)) * np.exp(-d * 24) * (d > 0.012); q *= 1 / np.sqrt(np.sum(q ** 2))
    for ms, v in ((9, 0.6), (17, 0.45), (26, 0.35), (41, 0.2)): q[int(ms / 1000 * SR)] += v
    m = 1 << int(np.ceil(np.log2(N + len(q)))); w = np.fft.irfft(np.fft.rfft(voice, m) * np.fft.rfft(q, m), m)[:N]; w = np.convolve(w, np.ones(5) / 5, "same"); fx += w * ep["room"] * np.sqrt(np.mean(voice ** 2)) / max(1e-9, np.sqrt(np.mean(w ** 2)))
h = SR / FPS; rms = np.array([np.sqrt(np.mean(voice[int(k * h):int((k + 1) * h)] ** 2)) for k in range(int(N / h))]); m = np.clip((rms - 0.025) / 0.19, 0, 1) ** 0.75
json.dump({"total": round(t, 3), "scenes": S, "words": W, "mouth": [round(float(v), 2) for v in m]}, open(f"{out}/t.json", "w"), ensure_ascii=False)

tt = lambda d: np.arange(int(d * SR)) / SR
low = lambda a, k: np.convolve(a, np.ones(k) / k, "same")
noise = lambda x: R.standard_normal(len(x))
def tone(x, f): return np.sin(2 * np.pi * np.cumsum(np.broadcast_to(f, x.shape)) / SR)
def whistle(): x = tt(0.6); return 0.16 * tone(x, 2350 + 90 * np.sign(np.sin(x * 190))) * np.minimum(1, x * 60) * np.minimum(1, (0.6 - x) * 12)
def pop(): x = tt(0.12); return 0.5 * tone(x, 420 + 4200 * x) * np.exp(-x * 26)
def boing(): x = tt(0.5); return 0.4 * tone(x, 190 + 70 * np.sin(x * 60) + 160 * x) * np.exp(-x * 7)
def thud(): x = tt(0.4); return tone(x, 110 * np.exp(-x * 6) + 40) * np.exp(-x * 12) + low(noise(x), 12) * np.exp(-x * 50)
def kick(): x = tt(0.18); return 0.8 * tone(x, 150 * np.exp(-x * 12) + 50) * np.exp(-x * 20)
def cheer(d=1.6): x = tt(d); return (low(noise(x), 14) - low(noise(x), 90)) * 0.9 * np.minimum(1, x * 6) * np.minimum(1, (d - x) * 2) * (1 + 0.3 * np.sin(x * 31))
def flutter(): x = tt(1.3); return low(noise(x), 25) * 0.5 * (np.sin(x * 140) > 0) * np.sin(np.pi * x / 1.3)
def ta(): x = tt(1.1); return 0.13 * sum(np.sign(tone(x, f)) * 0.4 + tone(x, f) for f in (523, 659, 784)) * np.exp(-x * 3) * np.minimum(1, x * 80)
def wah():
    a = np.zeros(int(1.7 * SR))
    for k, f in enumerate((311, 294, 277, 247)):
        d = 0.3 if k < 3 else 0.75; x = tt(d); f0 = f * (1 + 0.012 * np.sin(x * (36 if k == 3 else 0))); y = sum(tone(x, f0 * q) / q for q in (1, 2, 3, 4, 5)); y = low(y, 14) * 0.17 * np.minimum(1, x * 40) * np.minimum(1, (d - x) * 12); i = int(k * 0.31 * SR); a[i:i + len(y)] += y
    return a
def snip(): x = tt(0.2); return 0.35 * low(noise(x), 7000) * (np.exp(-x * 90) + (x > 0.09) * np.exp(-np.maximum(0, x - 0.09) * 60)) + 0.05 * tone(x, 5200) * np.exp(-x * 40)  # scissors
def cricket(): x = tt(1.6); return 0.09 * tone(x, 4300) * (np.sin(x * 190) > 0) * ((x * 1.9) % 1 < 0.35)
def tweet():  # a small bird, three quick falling calls
    x = tt(0.5); q = x % 0.16; return 0.16 * tone(x, 4700 - 7500 * q) * np.sin(np.pi * np.minimum(1, q / 0.11)) ** 2 * (q < 0.11) * (x < 0.46)
def ring(): x = tt(0.5); return 0.12 * (tone(x, 880) + tone(x, 1109)) * (np.sin(x * 130) > 0) * np.minimum(1, (0.5 - x) * 9)
def rev(): x = tt(0.45); return low(noise(x), 6) * 0.7 * (x / 0.45) ** 2
def flash(): x = tt(0.35); return noise(x) * 0.5 * np.exp(-x * 90) + 0.05 * tone(x, 3000 + 5000 * x) * np.exp(-x * 8)
def off(): x = tt(1.0); return 0.4 * tone(x, 170 * np.exp(-x * 3.2) + 28) * np.exp(-x * 2) + 0.8 * noise(x) * np.exp(-x * 120)
def on(): x = tt(0.7); return 0.16 * np.sign(tone(x, 100)) * (np.sin(x * 60) > 0.2) * np.exp(-x * 3) + 0.6 * noise(x) * np.exp(-x * 120)
def kettle(): x = tt(1.6); return 0.09 * tone(x, 1500 + 900 * x + 25 * np.sin(x * 40)) * (x / 1.6) ** 1.5 + low(noise(x), 5) * 0.12 * (x / 1.6)
def zap(): x = tt(0.9); return 0.22 * np.sign(tone(x, 120 + 40 * np.sin(x * 77))) * (np.sin(x * 210 + 3 * np.sin(x * 37)) > 0.1) * np.exp(-x * 2.5) + low(noise(x), 2) * 0.2 * (np.sin(x * 160) > 0.5) * np.exp(-x * 3)


def rattle(): x = tt(1.1); return sum(tone(x, f) * 0.05 for f in (2100, 3170, 4410)) * (np.sin(x * (95 + 40 * x)) > 0.55) * (0.3 + x)
def wind(): x = tt(1.9); n = noise(x); return (low(n, 22) - low(n, 160)) * 1.5 * np.sin(np.pi * np.minimum(1, x / 1.9)) ** 0.8 * (1 + 0.35 * np.sin(x * 9))
def hum(): x = tt(2.9); return 0.10 * (tone(x, 58) + 0.6 * tone(x, 87.5)) * np.minimum(1, x * 6) * np.minimum(1, (2.9 - x) * 3)


def glint(): x = tt(0.9); return 0.07 * sum(tone(x, f) * np.exp(-x * d) for f, d in ((2637, 5), (3951, 7), (5274, 9))) * np.minimum(1, x * 300)


def bell(): x = tt(1.8); return 0.16 * sum(tone(x, f) * np.exp(-x * d) for f, d in ((740, 2.2), (1480, 3), (2093, 4), (3130, 6))) * np.minimum(1, x * 900)


def put(at, a, v=1.0):
    i = max(0, int(at * SR)); a = a[: max(0, N - i)]; fx[i:i + len(a)] += a * v


def clip(f):  # a recorded sound of our own: the name of a wav beside this file, e.g. "laugh-host"
    r = subprocess.run(["ffmpeg", "-v", "error", "-i", os.path.join(os.path.dirname(os.path.abspath(__file__)), f + ".wav"), "-ac", "1", "-ar", str(SR), "-f", "f32le", "-"], capture_output=True, check=True).stdout
    a = np.frombuffer(r, np.float32).astype(float); return a / max(1e-6, np.abs(a).max())


kinds = dict(tweet=tweet, bell=bell, whistle=whistle, pop=pop, boing=boing, thud=thud, kick=kick, cheer=cheer, flutter=flutter, ta=ta, wah=wah, cricket=cricket, snip=snip, ring=ring, rev=rev, flash=flash, off=off, on=on, kettle=kettle, zap=zap, glint=glint, rattle=rattle, wind=wind, hum=hum)
field = {"hook", "hurt", "stamp", "six", "wall"}
if not ep.get("music", True):  # a quiet room
    fx += low(noise(np.arange(N)), 200) * 0.10
for l, s in zip(ep["lines"], S):
    n = int(s["len"] * SR); i = int(s["t"] * SR); x = tt(s["len"])
    if s["name"] in field:
        put(s["t"], cheer(s["len"]), 0.30)
    if ep.get("music", True) and s["name"] != "mom" and s["name"] not in ("who", "oops"):  # a light walking bass, 120 beats in a minute
        q = (s["t"] + x) % 0.5; b = ((s["t"] + x) // 0.5).astype(int) % 8; f = np.array([98, 147, 98, 165, 110, 165, 123, 147])[b]
        put(s["t"], 0.13 * np.sin(2 * np.pi * f * q) * np.exp(-q * 7) + 0.03 * noise(x) * np.exp(-((q + 0.25) % 0.5) * 60))
    if s["name"] == "mom":
        put(s["t"], 0.05 * sum(np.sin(2 * np.pi * f * x) for f in (220, 261.6, 329.6)) * np.minimum(1, x * 3) * np.minimum(1, (s["len"] - x) * 3))
    for k, w, v in l.get("fx", []):
        if isinstance(w, str) and w[0] == "w": w = [q["t"] for q in W if s["t"] - 0.01 <= q["t"] < s["t"] + s["len"]][int(w[1:].split("+")[0])] - s["t"] + float((w + "+0").split("+")[1])  # "w3" = together with the fourth word, "w3+0.4" = a little later
        put(s["t"] + (s.get("mark", 0) if w == "m" else s["end"] + float(w[1:]) if isinstance(w, str) else w), (kinds[k] if k in kinds else lambda: clip(k))(), v)
env = low(np.abs(voice), 5000); mixd = voice * 1.6 + fx * (1 - 0.4 * np.clip(env / 0.05, 0, 1)); mixd = np.tanh(mixd * 1.1); mixd *= 0.95 / np.abs(mixd).max()
with wave.open(f"{out}/raw.wav", "wb") as f:
    f.setnchannels(1); f.setsampwidth(2); f.setframerate(SR); f.writeframes((mixd * 32767).astype("<i2").tobytes())
END = f"aresample=44100,alimiter=limit={ep.get('limit', 0.7)}:level=false"  # "limit" of an episode: lower when shouts and crashes come too near to the top
if any("vol" in l for l in ep["lines"]):  # feelings stay: a soft compressor and one gain for the whole film
    soft = "acompressor=threshold=-18dB:ratio=1.5:attack=8:release=160"; gain = 0.0
    for _ in range(3):
        m = subprocess.run(["ffmpeg", "-hide_banner", "-i", f"{out}/raw.wav", "-af", f"{soft},volume={gain:.2f}dB,{END},ebur128", "-f", "null", "-"], capture_output=True, text=True).stderr
        gain += -14.5 - float(re.findall(r"I:\s+(-?[\d.]+) LUFS", m)[-1])
    chain = f"{soft},volume={gain:.2f}dB,{END}"
else:
    chain = "acompressor=threshold=-20dB:ratio=2.5:attack=8:release=140:makeup=2,loudnorm=I=-14.5:TP=-1.5:LRA=9," + END
subprocess.run(["ffmpeg", "-v", "error", "-y", "-i", f"{out}/raw.wav", "-af", chain, "-ar", "44100", "-ac", "2", f"{out}/audio.wav"], check=True)
print(f"BUILD_OK {t:.1f} s")
