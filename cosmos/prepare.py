import asyncio, json, os, subprocess, sys
import numpy as np
import edge_tts
from PIL import Image

SR, FPS = 44100, 30
VOICE = "ar-IQ-BasselNeural"
os.makedirs("public/cosmos", exist_ok=True)
rng = np.random.default_rng(11)

# ---------- textures ----------
LAT = rng.random((64, 64, 64), dtype=np.float32)


def vnoise(x, y, z):
    xi, yi, zi = np.floor(x).astype(int), np.floor(y).astype(int), np.floor(z).astype(int)
    fx, fy, fz = x - xi, y - yi, z - zi
    fx, fy, fz = fx * fx * (3 - 2 * fx), fy * fy * (3 - 2 * fy), fz * fz * (3 - 2 * fz)
    g = lambda a, b, c: LAT[(xi + a) & 63, (yi + b) & 63, (zi + c) & 63]
    x00 = g(0, 0, 0) * (1 - fx) + g(1, 0, 0) * fx
    x10 = g(0, 1, 0) * (1 - fx) + g(1, 1, 0) * fx
    x01 = g(0, 0, 1) * (1 - fx) + g(1, 0, 1) * fx
    x11 = g(0, 1, 1) * (1 - fx) + g(1, 1, 1) * fx
    return (x00 * (1 - fy) + x10 * fy) * (1 - fz) + (x01 * (1 - fy) + x11 * fy) * fz


def fbm(x, y, z, octaves=5):
    s, a, n = 0, 0.5, 0
    for i in range(octaves):
        k = 2.03 ** i
        s = s + a * vnoise(x * k + 17 * i, y * k + 31 * i, z * k + 7 * i)
        n += a
        a *= 0.5
    return s / n


def sphere(w, h):
    u = (np.arange(w) + 0.5) / w * 2 * np.pi
    v = (np.arange(h) + 0.5) / h * np.pi
    u, v = np.meshgrid(u, v)
    return -np.cos(u) * np.sin(v), np.cos(v), np.sin(u) * np.sin(v), u, v


def norm(a):
    lo, hi = np.percentile(a, 1), np.percentile(a, 99)
    return np.clip((a - lo) / (hi - lo), 0, 1)


def save(a, name, q=93):
    Image.fromarray((np.clip(a, 0, 1) * 255).astype(np.uint8)).save(f"public/cosmos/{name}", quality=q)


def hexc(h):
    return [int(h[i:i + 2], 16) / 255 for i in (1, 3, 5)]


def jupiter():
    x, y, z, u, v = sphere(2048, 1024)
    lat = 1 - 2 * v / np.pi
    big = fbm(x * 3 + 5, y * 9 + 5, z * 3 + 5, 5) - 0.5
    curl = fbm(x * 9 + 40 + big * 5, y * 26 + 9, z * 9 + 3 + big * 5, 5) - 0.5
    l = lat + 0.055 * big + 0.05 * curl
    stops = [(-1, "#6b5a50"), (-.75, "#8b7766"), (-.55, "#c7ae93"), (-.42, "#eadcc8"), (-.31, "#b06a3e"), (-.2, "#9c5230"),
             (-.12, "#e9d8c0"), (0, "#f8efdf"), (.09, "#e2c6a2"), (.14, "#a4512b"), (.24, "#b8683c"), (.31, "#ecdcc4"),
             (.42, "#c49a72"), (.5, "#e0cdb2"), (.62, "#a78d76"), (1, "#62554d")]
    xs = [s[0] for s in stops]
    col = np.stack([np.interp(l, xs, [hexc(s[1])[c] for s in stops]) for c in range(3)], -1)
    fine = fbm(x * 14 + big * 9, y * 70, z * 14 + 20, 4) - 0.5
    col *= (1 + 0.38 * fine + 0.28 * curl)[..., None]
    dl = (u - 2 * np.pi * 0.29) * np.cos(lat * np.pi / 2)
    q = np.sqrt((dl / 0.24) ** 2 + ((lat + 0.36) / 0.085) ** 2)
    swirl = 0.5 + 0.5 * np.sin(q * 16 + 3 * np.arctan2((lat + .36) / .085, dl / .24) + 5 * curl)
    red = np.array(hexc("#b8431f")) * (0.82 + 0.3 * swirl[..., None])
    m = np.clip((1.05 - q) * 6, 0, 1)[..., None]
    halo = np.exp(-((q - 1.25) / 0.2) ** 2)[..., None]
    col = col * (1 - 0.6 * halo) + np.array(hexc("#f6e8d4")) * 0.6 * halo
    save(col * (1 - m) + red * m, "jupiter.jpg")


def star():
    x, y, z, _, _ = sphere(2048, 1024)
    w = fbm(x * 4, y * 4 + 9, z * 4, 4)
    fine = fbm(x * 22 + w * 6, y * 22 + w * 6, z * 22, 4)
    ridge = 1 - np.abs(2 * fbm(x * 7 + 3 + w * 3, y * 7 + w * 3, z * 7, 5) - 1) * 3
    cells = fbm(x * 2.2 + 50 + w * 2, y * 2.2 + w * 2, z * 2.2, 5)
    save(np.stack([norm(fine), np.clip(ridge, 0, 1), norm(cells)], -1), "star.jpg")


def nebula():
    x, y, z, _, _ = sphere(1536, 768)
    w = fbm(x * 2, y * 2, z * 2 + 8, 5)
    a = norm(fbm(x * 2.4 + w * 3, y * 2.4 + 20, z * 2.4 + w * 3, 6)) ** 2.4
    b = norm(fbm(x * 1.7 + 60, y * 1.7 + w * 3, z * 1.7 + 30, 6)) ** 2.8
    col = a[..., None] * np.array([0.10, 0.13, 0.36]) + b[..., None] * np.array([0.30, 0.09, 0.24]) + np.array([0.004, 0.005, 0.014])
    save(col, "nebula.jpg", 95)


def galaxy():
    n = 1024
    g = np.linspace(-1, 1, n)
    X, Y = np.meshgrid(g, g)
    r = np.hypot(X, Y) + 1e-4
    t = np.arctan2(Y, X)
    ph = t - np.log(r) * 3.1
    nz = fbm(X * 6 + 9, Y * 6 + 9, 0 * X + 3, 6)
    nf = fbm(X * 22 + 9, Y * 22 + 9, 0 * X + 8, 5)
    arms = (0.5 + 0.5 * np.cos(2 * ph + 3.2 * (nz - .5))) ** 2.2 + 0.4 * (0.5 + 0.5 * np.cos(4 * ph + 1.4 + 3 * (nz - .5))) ** 3
    edge = np.clip((1 - r) * 3.2, 0, 1) ** 1.5
    disk = np.exp(-r * 2.5) * (0.13 + arms * (0.35 + 1.5 * nf)) * edge
    dust = np.clip((0.5 + 0.5 * np.cos(2 * ph + 1.1 + 4 * (nz - .5))) ** 5 * 1.1, 0, 1) * np.clip(r * 5, 0, 1)
    disk *= 1 - 0.65 * dust
    core = np.exp(-(r / 0.085) ** 1.1) * 1.3 + 0.5 * np.exp(-(r / 0.2) ** 1.3)
    knots = np.clip(nf - 0.63, 0, 1) * 9 * arms * np.exp(-((r - .5) / .25) ** 2) * edge
    col = disk[..., None] * (np.array([0.62, 0.78, 1.25]) * np.clip(r * 2, 0, 1)[..., None] + np.array([1.2, .86, .56]) * np.clip(1 - r * 2, 0, 1)[..., None]) * 1.9
    col += core[..., None] * np.array([1, .84, .6]) + knots[..., None] * np.array([1, .35, .55])
    save(1 - np.exp(-1.5 * col), "galaxy.jpg", 95)


def tile():
    n = 512
    g = np.arange(n) / n * 2 * np.pi
    a, b = np.meshgrid(g, g)
    v = fbm(np.cos(a) * 1.3 + 9, np.sin(a) * 1.3 + 9 + np.cos(b) * 4, np.sin(b) * 4 + 9, 6)
    save(norm(v), "noise.png")


# ---------- audio ----------
def run_ff(args, data=None):
    return subprocess.run(["ffmpeg", "-v", "error", "-y", *args], input=data, check=True, capture_output=True).stdout


async def speak(text, path):
    for k in range(5):
        try:
            words, audio = [], b""
            async for ev in edge_tts.Communicate(text, VOICE, rate="+4%", pitch="-6Hz", boundary="WordBoundary").stream():
                if ev["type"] == "audio":
                    audio += ev["data"]
                elif ev["type"] == "WordBoundary":
                    words.append([ev["text"], ev["offset"] / 1e7, ev["duration"] / 1e7])
            if audio:
                open(path, "wb").write(audio)
                return words
        except Exception as e:
            print("tts retry", k, e, flush=True)
        await asyncio.sleep(3 * (k + 1))
    sys.exit("Speech service failed")


def add(mix, snd, at, gain):
    i = int(at * SR)
    if i < 0:
        snd, i = snd[-i:], 0
    n = min(len(snd), len(mix) - i)
    if n > 0:
        mix[i:i + n] += snd[:n] * gain


def tt(d):
    return np.arange(int(d * SR)) / SR


hz = lambda m: 440 * 2 ** ((m - 69) / 12)


def boom():
    t = tt(2.6)
    f = 32 + 70 * np.exp(-t * 9)
    s = np.sin(2 * np.pi * np.cumsum(f) / SR) * np.exp(-t * 1.9)
    n = np.cumsum(rng.standard_normal(len(t)))
    n -= np.convolve(n, np.ones(400) / 400, "same")
    return np.tanh(1.6 * (s + 0.25 * n / np.abs(n).max() * np.exp(-t * 7)))


def braam(m):
    t = tt(2.4)
    s = 0
    for det in (-.12, 0, .11):
        for k in range(1, 14):
            s = s + np.sin(2 * np.pi * hz(m + det) * k * t + k) / k * np.exp(-t * (0.5 + .22 * k))
    return np.tanh(s * .9) * np.minimum(1, t * 25)


def riser(d=1.1):
    t = tt(d)
    n = rng.standard_normal(len(t))
    n = np.diff(n, prepend=0)
    return n * (t / d) ** 3 * .5 + np.sin(2 * np.pi * np.cumsum(200 + 900 * (t / d) ** 2) / SR) * (t / d) ** 3 * .25


def pad(m, d):
    t = tt(d)
    s = 0
    for off in (0, 7, 12, 15, 19):
        for det in (-.07, .07):
            for k in (1, 2, 3):
                s = s + np.sin(2 * np.pi * hz(m + off + det) * k * t + off) / k ** 1.8
    return s / 10 * np.minimum(1, t / .5) * np.minimum(1, (d - t) / .5)


def bell(m, d=2.2):
    t = tt(d)
    return sum(np.sin(2 * np.pi * hz(m) * k * t) * a * np.exp(-t * (1.6 + k)) for k, a in ((1, 1), (2, .5), (3, .2), (4.1, .12))) * np.minimum(1, t * 200)


def reverb(a, d=2.4):
    t = tt(d)
    out = []
    for _ in range(2):
        ir = rng.standard_normal(len(t)) * np.exp(-t * 2.6)
        ir = np.convolve(ir, np.ones(6) / 6, "same")
        n = 1 << int(np.ceil(np.log2(len(a) + len(ir))))
        w = np.fft.irfft(np.fft.rfft(a, n) * np.fft.rfft(ir / np.sqrt((ir ** 2).sum()), n), n)[:len(a)]
        out.append(w)
    return np.stack(out, 1)


async def main():
    data = json.load(open("cosmos/script.json", encoding="utf-8"))
    segs, clips, t = data["scenes"], [], 0.35
    for i, s in enumerate(segs):
        words = await speak(s["say"], f"/tmp/c{i}.mp3")
        a = np.frombuffer(run_ff(["-i", f"/tmp/c{i}.mp3", "-ac", "1", "-ar", str(SR), "-f", "f32le", "-"]), np.float32).copy()
        loud = np.where(np.abs(a) > .01)[0]
        c0 = max(0, loud[0] - 900)
        a = a[c0:loud[-1] + 3000]
        at = t + (0.75 if i == len(segs) - 1 else 0.25 if i else 0)
        s["start"] = 0 if i == 0 else round((t - 0.1) * FPS)
        s["words"] = [[w, round((at + o - c0 / SR) * FPS), round((at + o - c0 / SR + d) * FPS)] for w, o, d in words]
        clips.append((at, a))
        t = at + len(a) / SR + 0.32
    total = t + 0.9
    frames = round(total * FPS)
    for i, s in enumerate(segs):
        s["end"] = segs[i + 1]["start"] if i + 1 < len(segs) else frames
    n = int(total * SR)
    voice, mus, hit = np.zeros(n), np.zeros(n), np.zeros(n)
    for at, a in clips:
        add(voice, a, at, 1)
    voice *= .9 / np.abs(voice).max()
    roots = [33, 33, 36, 38, 40, 41, 43, 45]
    for i, s in enumerate(segs):
        a, d = s["start"] / FPS, (s["end"] - s["start"]) / FPS
        add(mus, pad(roots[i] + 12, d + .5), a - .2, .5 if i < 7 else .42)
        step = .25
        if 0 < i < 7:
            for k in range(int(d / step)):
                m = roots[i] + [24, 31, 36, 31, 39, 36, 31, 36][k % 8]
                add(mus, bell(m, .5), a + k * step, .06 + .018 * i)
        if 0 < i < 7:
            T = min(1.9, .62 * d)
            r = riser()
            add(hit, r, a + T * .5 - len(r) / SR, .16)
            add(hit, boom(), a + T * .5, .5)
            add(hit, braam(roots[i]), a + T * .5, .13)
        if i == 7:
            r = riser(.8)
            add(hit, r, a - .1, .25)
            add(hit, boom(), a + .7, .55)
            for k, m in enumerate((57, 64, 69, 72, 76, 81)):
                add(mus, bell(m, 3), a + .8 + k * .42, .16)
    add(hit, boom(), 0, .45)
    wet = reverb(mus * .8 + hit * .35)
    env = np.convolve(np.abs(voice), np.ones(6000) / 6000, "same")
    duck = (1 - .5 * np.clip(env * 10, 0, 1))[:, None]
    fade = np.minimum(1, (total - np.arange(n) / SR) / .8)[:, None]
    dry = (mus * .5 + hit)[:, None]
    vr = reverb(voice, 1.2) * .05
    out = voice[:, None] * .95 + vr + (dry * .62 + wet * .5) * duck * fade
    out = np.tanh(out * 1.05) * .94
    run_ff(["-f", "s16le", "-ar", str(SR), "-ac", "2", "-i", "-", "public/cosmos/mix.wav"], (out * 32767).astype(np.int16).tobytes())
    json.dump({"frames": frames, "scenes": segs}, open("props-cosmos.json", "w", encoding="utf-8"), ensure_ascii=False)
    print("seconds", round(total, 1), "starts", [s["start"] for s in segs])


for f in (jupiter, star, nebula, galaxy, tile):
    f()
asyncio.run(main())
