import asyncio, glob, json, os, subprocess, sys
import numpy as np
import edge_tts

SR = 44100
FPS = 30
VOICE = "ar-IQ-BasselNeural"


def pick():
    state = json.load(open("state.json", encoding="utf-8"))
    ids = sorted(os.path.basename(p)[:-5] for p in glob.glob("episodes/*.json"))
    if os.environ.get("EVENT") == "push":
        want = open("run.txt", encoding="utf-8").read().split()[0]
        return want if want in ids else None
    left = [i for i in ids if i not in state["done"]]
    return left[0] if left else None


async def speak(text, path):
    for attempt in range(4):
        try:
            words, audio = [], b""
            com = edge_tts.Communicate(text, VOICE, rate="+10%", boundary="WordBoundary")
            async for ev in com.stream():
                if ev["type"] == "audio":
                    audio += ev["data"]
                elif ev["type"] == "WordBoundary":
                    words.append([ev["text"], ev["offset"] / 1e7, ev["duration"] / 1e7])
            if audio:
                open(path, "wb").write(audio)
                return words
        except Exception as e:
            print("tts retry", attempt, e, flush=True)
        await asyncio.sleep(3 * (attempt + 1))
    sys.exit("Speech service failed")


def decode(path):
    raw = subprocess.run(["ffmpeg", "-v", "error", "-i", path, "-ac", "1", "-ar", str(SR), "-f", "f32le", "-"],
                         check=True, capture_output=True).stdout
    return np.frombuffer(raw, dtype=np.float32).copy()


def trim(a):
    loud = np.where(np.abs(a) > 0.01)[0]
    if len(loud) == 0:
        return a, 0.0
    s = max(0, loud[0] - int(0.03 * SR))
    e = min(len(a), loud[-1] + int(0.08 * SR))
    return a[s:e], s / SR


def add(mix, snd, at, gain=1.0):
    i = int(at * SR)
    if i >= len(mix):
        return
    n = min(len(snd), len(mix) - i)
    mix[i:i + n] += snd[:n] * gain


def tone(freq, dur, decay, kind="sine"):
    t = np.arange(int(dur * SR)) / SR
    w = np.sin(2 * np.pi * freq * t)
    if kind == "pluck":
        w = w + 0.5 * np.sin(4 * np.pi * freq * t) + 0.25 * np.sin(6 * np.pi * freq * t)
    return w * np.exp(-t * decay) * np.minimum(1, t * 300)


def kick():
    t = np.arange(int(0.28 * SR)) / SR
    f = 45 + 110 * np.exp(-t * 28)
    return np.sin(2 * np.pi * np.cumsum(f) / SR) * np.exp(-t * 14)


def hat(rng):
    n = rng.standard_normal(int(0.05 * SR))
    n = np.diff(n, prepend=0)
    return n * np.exp(-np.arange(len(n)) / SR * 90)


def whoosh(rng):
    n = int(0.36 * SR)
    x = rng.standard_normal(n)
    out, y = np.zeros(n), 0.0
    env = np.sin(np.pi * np.arange(n) / n) ** 2
    cut = 0.03 + 0.35 * env
    for i in range(n):
        y += cut[i] * (x[i] - y)
        out[i] = y
    return out * env


def music(dur, rng):
    mix = np.zeros(int(dur * SR) + SR)
    beat = 60 / 104
    roots = [45, 41, 48, 43]
    scale = [0, 7, 12, 15, 12, 7, 10, 7]
    hz = lambda m: 440 * 2 ** ((m - 69) / 12)
    k, b = kick(), 0
    while b * beat < dur:
        at, root = b * beat, roots[(b // 4) % 4]
        if b >= 4:
            add(mix, k, at, 0.55)
        add(mix, hat(rng), at + beat / 2, 0.10)
        add(mix, tone(hz(root), beat * 0.9, 4), at, 0.35)
        for j in range(2):
            note = root + 24 + scale[(b * 2 + j) % 8]
            add(mix, tone(hz(note), 0.4, 9, "pluck"), at + j * beat / 2, 0.10)
        b += 1
    return mix[:int(dur * SR)]


async def main():
    ep = pick()
    out = open("env.sh", "w", encoding="utf-8")
    if ep is None:
        out.write("SKIP=1\n")
        print("No episode left")
        return
    data = json.load(open(f"episodes/{ep}.json", encoding="utf-8"))
    os.makedirs("public", exist_ok=True)
    clips, scenes, t = [], [], 0.25
    for i, sc in enumerate(data["scenes"]):
        words = await speak(sc["say"], f"tmp{i}.mp3")
        a, cut = trim(decode(f"tmp{i}.mp3"))
        start = 0.0 if i == 0 else t - 0.12
        clips.append((t, a, start))
        sc["start"] = round(start * FPS)
        sc["words"] = [[w, round((t + o - cut) * FPS), round((t + o - cut + d) * FPS)] for w, o, d in words]
        t += len(a) / SR + 0.22
        scenes.append(sc)
    total = t + 0.7
    for i, sc in enumerate(scenes):
        sc["end"] = scenes[i + 1]["start"] if i + 1 < len(scenes) else round(total * FPS)
    rng = np.random.default_rng(7)
    voice = np.zeros(int(total * SR))
    for at, a, _ in clips:
        add(voice, a, at)
    voice *= 0.85 / max(1e-6, np.abs(voice).max())
    bed = music(total, rng)
    win = int(0.12 * SR)
    env = np.convolve(np.abs(voice), np.ones(win) / win, mode="same")
    duck = 1 - 0.55 * np.clip(env * 12, 0, 1)
    fade = np.minimum(1, (total - np.arange(len(voice)) / SR) / 0.6)
    mix = voice + bed[:len(voice)] * 0.32 * duck * fade
    w = whoosh(rng)
    pop = tone(620, 0.12, 40)
    for i, (_, _, start) in enumerate(clips):
        if i:
            add(mix, w, start - 0.1, 0.35)
        if "big" in scenes[i]:
            add(mix, pop, start + 0.75, 0.25)
    mix = np.tanh(mix * 1.1)
    pcm = (mix * 0.92 * 32767).astype(np.int16).tobytes()
    subprocess.run(["ffmpeg", "-v", "error", "-y", "-f", "s16le", "-ar", str(SR), "-ac", "1", "-i", "-", "public/mix.wav"],
                   input=pcm, check=True)
    json.dump({"frames": round(total * FPS), "scenes": scenes}, open("props.json", "w", encoding="utf-8"), ensure_ascii=False)
    open("title.txt", "w", encoding="utf-8").write(data["title"])
    open("notes.txt", "w", encoding="utf-8").write(data["description"])
    out.write(f"SKIP=0\nEP={ep}\n")
    print(f"Episode {ep}: {total:.1f}s")


asyncio.run(main())
