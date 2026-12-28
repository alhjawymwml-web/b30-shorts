# python flash/prepare.py 01,02,05   (or 01-10)
# Downloads the icons (Microsoft Fluent Emoji, MIT license), then makes voice, music and timing for each episode.
import asyncio, difflib, glob, json, os, shutil, subprocess, sys
import numpy as np

src = open("scripts/prepare.py", encoding="utf-8").read().replace("\nasyncio.run(main())\n", "\n")
exec(compile(src, "base-prepare", "exec"))


def wanted(arg):
    out = []
    for part in arg.split(","):
        a, _, b = part.partition("-")
        out += [f"{k:02d}" for k in range(int(a), int(b or a) + 1)]
    return out


EPS = {}
for path in sorted(glob.glob("flash/eps/*.json")):
    for e in json.load(open(path, encoding="utf-8")):
        EPS[e["id"]] = e
ids = [i for i in wanted(sys.argv[1]) if i in EPS]
os.makedirs("public/flash/icons", exist_ok=True)
os.makedirs("/tmp/flash", exist_ok=True)


def icons():
    names = {"Speech balloon", "Red question mark", "Eyes"}
    for e in EPS.values():
        for s in e["s"]:
            names |= set(s["i"])
    repo = "/tmp/fluent"
    subprocess.run(["git", "clone", "-q", "--depth", "1", "--filter=blob:none", "--no-checkout", "https://github.com/microsoft/fluentui-emoji", repo], check=True)
    files = subprocess.run(["git", "-c", "core.quotepath=off", "-C", repo, "ls-tree", "-r", "--name-only", "HEAD", "assets"], check=True, capture_output=True, text=True).stdout.splitlines()
    svg = {}
    for style in ("Color", "Flat"):  # flat 2D wins (the owner, 28-12-2026: everything drawn in 2D); the shaded one only where there is no flat one
        for p in files:
            q = p.split("/")
            if p.endswith(".svg") and style in q and (len(q) == 4 or q[2] == "Default"):
                svg[q[1].lower()] = p
    missing = [n for n in sorted(names) if n.lower() not in svg]
    for n in missing:
        print("ICON MISSING:", n, "->", difflib.get_close_matches(n.lower(), svg, 4, 0.4))
    if missing:
        sys.exit(3)
    for n in names:
        data = subprocess.run(["git", "-C", repo, "show", "HEAD:" + svg[n.lower()]], check=True, capture_output=True).stdout
        open(f"public/flash/icons/{n.lower().replace(' ', '_')}.svg", "wb").write(data)
    print("icons ok", len(names))


from voice import voiceover

STYLES = [
    (112, [45, 41, 48, 43], [0, 7, 12, 15, 12, 7, 10, 7]),
    (120, [43, 46, 41, 38], [0, 3, 7, 10, 12, 10, 7, 3]),
    (104, [40, 43, 45, 47], [0, 12, 7, 12, 15, 12, 7, 14]),
    (126, [45, 45, 48, 40], [0, 7, 0, 10, 12, 7, 15, 12]),
]


def bed(dur, style, r):
    bpm, roots, scale = STYLES[style % len(STYLES)]
    beat, mix = 60 / bpm, np.zeros(int(dur * SR) + SR)
    k, b = kick(), 0
    while b * beat < dur:
        at, root = b * beat, roots[(b // 4) % 4]
        add(mix, k, at, 0.6)
        for q in (0.5, 0.75):
            add(mix, hat(r), at + beat * q, 0.09)
        if b % 2:
            n = r.standard_normal(int(0.16 * SR))
            add(mix, n * np.exp(-np.arange(len(n)) / SR * 26), at, 0.09)
        for j, g in ((0, 0.34), (0.5, 0.22)):
            add(mix, tone(hz(root - 5 if False else root), beat * 0.48, 6), at + beat * j, g)
        for j in range(4):
            add(mix, tone(hz(root + 24 + scale[(b * 4 + j) % 8]), 0.28, 13, "pluck"), at + j * beat / 4, 0.065)
        b += 1
    return mix[:int(dur * SR)]


def hz(m):
    return 440 * 2 ** ((m - 69) / 12)


def ding():
    return sum(tone(hz(m), 0.7, 6) for m in (76, 83, 88)) / 3


async def episode(e):
    r = np.random.default_rng(int(e["id"]))
    clips, scenes, t = [], [], 0.06
    spoken = voiceover(e, decode, SR)
    for i, sc in enumerate(e["s"]):
        sc = dict(sc)
        words, part = spoken[i]
        a, cut = trim(part)
        start = 0.0 if i == 0 else t - 0.09
        clips.append((t, a, start))
        sc["start"] = round(start * FPS)
        sc["words"] = [[w, round((t + o - cut) * FPS), round((t + o - cut + d) * FPS)] for w, o, d in words]
        t += len(a) / SR + 0.13
        scenes.append(sc)
    total = t + 0.3
    frames = round(total * FPS)
    for i, sc in enumerate(scenes):
        sc["end"] = scenes[i + 1]["start"] if i + 1 < len(scenes) else frames
    n = int(total * SR)
    voice = np.zeros(n)
    for at, a, _ in clips:
        add(voice, a, at)
    voice *= 0.88 / max(1e-6, np.abs(voice).max())
    win = int(0.1 * SR)
    env = np.convolve(np.abs(voice), np.ones(win) / win, mode="same")
    tune, w, dg, thump = bed(total, int(e["id"]), r)[:n], whoosh(r), ding(), kick()
    # The owner, 27-12: the music is much too loud. New: music 0.3 -> 0.1 (about 10 dB less), low hits and whooshes about half. "old" stays for flash/remix.py, which must find the old sound again.
    for path, music, hit, wind, bell in ((f"public/flash/{e['id']}.wav", 0.1, 0.22, 0.2, 0.12), (f"/tmp/flash/{e['id']}-old.wav", 0.3, 0.5, 0.4, 0.16)):
        mix = voice + tune * music * (1 - 0.5 * np.clip(env * 12, 0, 1))
        for i, (_, _, start) in enumerate(clips):
            add(mix, thump, start, hit)
            if i:
                add(mix, w, start - 0.12, wind)
            if "big" in scenes[i]:
                add(mix, dg, start + 0.85, bell)
        mix = np.tanh(mix * 1.1) * 0.92
        subprocess.run(["ffmpeg", "-v", "error", "-y", "-f", "s16le", "-ar", str(SR), "-ac", "1", "-i", "-", "-af", "loudnorm=I=-14:TP=-1.2:LRA=9", "-ar", str(SR), "-ac", "2", path], input=(mix * 32767).astype(np.int16).tobytes(), check=True)
    json.dump({"id": e["id"], "frames": frames, "scenes": scenes, "pal": e["pal"]}, open(f"/tmp/flash/{e['id']}.json", "w", encoding="utf-8"), ensure_ascii=False)
    open(f"/tmp/flash/{e['id']}.title", "w", encoding="utf-8").write(e["title"] + " #shorts")
    notes = f"{e['desc']}\n\n{e['src']}\nالصوت مولّد بالذكاء الاصطناعي.\n{e['tags']} #معلومات #هل_تعلم\n"
    open(f"/tmp/flash/{e['id']}.notes", "w", encoding="utf-8").write(notes)
    mids = [int(s["start"] + (s["end"] - s["start"]) * 0.7) for s in scenes]
    open(f"/tmp/flash/{e['id']}.mids", "w").write("+".join(f"eq(n\\,{m})" for m in mids))
    print(f"episode {e['id']}: {total:.1f}s, {len(scenes)} scenes", flush=True)


async def all_eps():
    for i in ids:
        await episode(EPS[i])


if "SOUND_ONLY" not in os.environ: icons()
asyncio.run(all_eps())
open("/tmp/flash/ids", "w").write(" ".join(ids))
