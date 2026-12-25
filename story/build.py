"""Voice, sounds and times of a mystery story: python3 story/build.py story/ep1.json OUTDIR [--fake]
The voice-over is one Gemini (Puck) file. Its link is in voices/flash.json under the id of the story.
--fake uses noise in place of the voice, only to test. Run it from the root of the repository."""
import json, subprocess, sys, wave
import numpy as np

SR = 44100
ep, out = json.load(open(sys.argv[1], encoding="utf-8")), sys.argv[2]
R = np.random.default_rng(7)


def decode(f):
    return np.frombuffer(subprocess.run(["ffmpeg", "-v", "error", "-i", f, "-ac", "1", "-ar", str(SR), "-f", "f32le", "-"], check=True, capture_output=True).stdout, dtype=np.float32).copy()


def fake():
    res = []
    for l in ep["lines"]:
        t, ws = 0.1, []
        for w in l["say"].split():
            d = (len(w) + 1) / 12.5
            ws.append([w, t, d]); t += d
        a = np.zeros(int((t + 0.15) * SR))
        for _, s, d in ws:
            n = int(d * 0.8 * SR); a[int(s * SR):int(s * SR) + n] = 0.25 * np.sin(np.arange(n) * 2 * np.pi * 140 / SR) * np.hanning(n)
        res.append((ws, a))
    return res


if "--fake" in sys.argv:
    said = fake()
else:
    sys.path.insert(0, "flash")
    from voice import voiceover
    said = voiceover({"id": ep["id"], "s": [{"say": l["say"]} for l in ep["lines"]]}, decode, SR)

# ---- times: the voice line by line, with a pause where the picture needs one
t, S, W, g, V = 0.0, [], [], 0, []
for l, (ws, a) in zip(ep["lines"], said):
    dur, after = len(a) / SR, l.get("after", 0)
    s = {"t": round(t, 3), "len": round(dur + after, 3), "say": round(ws[0][1], 3), "end": round(ws[-1][1] + ws[-1][2], 3), "shock": l["scene"] in ("peep", "mirror")}
    for w, b, d in ws:
        if "جرح" in w:
            s["scar"] = round(b, 2)
    n = 0
    for w, b, d in ws:
        W.append({"w": w.strip("،:.!؟"), "t": round(t + b, 3), "e": round(t + b + d, 3), "g": g}); n += 1
        if w[-1] in "،:.!؟" or n == 4:
            g += 1; n = 0
    if n:
        g += 1
    S.append(s); V.append((t, a)); t += dur + after
json.dump({"total": round(t, 3), "scenes": S, "words": W, "knocks": [0.1, 0.42, 0.74]}, open(f"{out}/t.json", "w"), ensure_ascii=False)

# ---- sound
N = int(t * SR) + 1
voice, fx = np.zeros(N), np.zeros(N)
for b, a in V:
    i = int(b * SR); a = a[: N - i].astype(float); k = min(400, len(a) // 2)
    a[:k] *= np.linspace(0, 1, k); a[-k:] *= np.linspace(1, 0, k); voice[i:i + len(a)] += a


def put(at, a, v=1.0):
    i = max(0, int(at * SR)); a = a[: max(0, N - i)]; fx[i:i + len(a)] += a * v


tt = lambda d: np.arange(int(d * SR)) / SR
low = lambda a, k: np.convolve(a, np.ones(k) / k, "same")
def knock(): x = tt(0.35); return (np.sin(2 * np.pi * 95 * x) * np.exp(-x * 24) + low(R.standard_normal(len(x)), 24) * 2.2 * np.exp(-x * 60)) * 0.9
def step(): x = tt(0.14); return low(R.standard_normal(len(x)), 40) * np.exp(-x * 40) * 1.6
def heart(): x = tt(0.5); return np.sin(2 * np.pi * 52 * x) * np.exp(-x * 16) + 0.7 * np.where(x > 0.2, np.sin(2 * np.pi * 46 * x) * np.exp(-np.maximum(0, x - 0.2) * 18), 0)
def ping(): x = tt(0.9); return 0.3 * (np.sin(2 * np.pi * 1318 * x) * np.exp(-x * 7) + np.where(x > 0.13, np.sin(2 * np.pi * 1760 * x) * np.exp(-np.maximum(0, x - 0.13) * 6), 0))
def boom(): x = tt(2.2); return np.sin(2 * np.pi * (42 * x + 5 * (1 - np.exp(-x * 9)))) * np.exp(-x * 2.2) + 0.16 * sum(np.sin(2 * np.pi * f * x) for f in (311, 329.6, 466)) * np.exp(-x * 3)
def rise(d): x = tt(d); return low(R.standard_normal(len(x)), 9) * (x / d) ** 3 * 0.8
def buzz(): x = tt(0.45); return 0.22 * np.sign(np.sin(2 * np.pi * 150 * x)) * (np.sin(2 * np.pi * 24 * x) > 0) * np.exp(-x * 2)

x = np.arange(N) / SR
bed = sum(np.sin(2 * np.pi * f * x + p + 0.6 * np.sin(2 * np.pi * 0.11 * x + p)) for f, p in ((55, 0), (82.4, 1), (110.4, 2), (130.8, 3))) * 0.035 + low(R.standard_normal(N), 160) * 0.16
fx += bed * np.minimum(1, (t - x) / 1.2)
sc = {l["scene"]: s for l, s in zip(ep["lines"], S)}
put(0, buzz(), 0.8); put(0.08, ping(), 0.9)
for k in (0.1, 0.42, 0.74):
    put(sc["door"]["t"] + sc["door"]["say"] + 0.1 + k, knock(), 0.8)
for k in np.arange(0.2, sc["walk"]["len"] - 0.2, np.pi / 5.2):
    put(sc["walk"]["t"] + k, step(), 0.5)
for n in ("peep", "mirror"):
    put(sc[n]["t"] - 1.0, rise(1.0), 0.45); put(sc[n]["t"], boom(), 0.55)
for n in ("split", "whisper", "ear"):
    for k in np.arange(0, sc[n]["len"], 0.85):
        put(sc[n]["t"] + k, heart(), 0.5)
for k in np.arange(0, sc["run"]["len"] - 0.1, 0.27):
    put(sc["run"]["t"] + k, step(), 0.9)
put(sc["end"]["t"] + sc["end"]["end"] + 0.35, boom(), 0.5); put(sc["end"]["t"] + sc["end"]["end"] + 0.5, ping(), 0.5)

env = low(np.abs(voice), 6000); duck = 1 - 0.45 * np.clip(env / 0.05, 0, 1)
mix = voice * 0.9 + fx * duck; mix = np.tanh(mix * 1.1); mix *= 0.95 / np.abs(mix).max()
with wave.open(f"{out}/raw.wav", "wb") as f:
    f.setnchannels(1); f.setsampwidth(2); f.setframerate(SR); f.writeframes((mix * 32767).astype("<i2").tobytes())
subprocess.run(["ffmpeg", "-v", "error", "-y", "-i", f"{out}/raw.wav", "-af", "acompressor=threshold=-20dB:ratio=2.5:attack=8:release=140:makeup=2,loudnorm=I=-15:TP=-1.5:LRA=9", "-ar", "44100", "-ac", "2", f"{out}/audio.wav"], check=True)
print(f"BUILD_OK {t:.1f} s", "" if 45 <= t <= 60 else "LENGTH IS NOT 45-60")
