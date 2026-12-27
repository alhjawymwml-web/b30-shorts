"""Puts a quieter mix under a finished film of channel 1. The pictures are copied, not made again: python3 flash/remix.py TAG   -> new pre-release TAGm
1) makes the sound twice from the saved voice: as it was, and new; 2) "as it was" must match the sound in the film everywhere (else stop: the times would not fit); 3) swaps the sound."""
import glob, hashlib, json, os, re, subprocess, sys
import numpy as np

TAG = sys.argv[1]; SR = 44100; D = f"/tmp/rx/{TAG}"; os.makedirs(D, exist_ok=True); os.makedirs("/tmp/flash", exist_ok=True)
run = lambda *a, **k: subprocess.run(list(a), check=True, **k)
text = lambda *a: run(*a, capture_output=True, text=True).stdout.strip()
pcm = lambda f: np.frombuffer(run("ffmpeg", "-v", "error", "-i", f, "-ac", "1", "-ar", str(SR), "-f", "f32le", "-", capture_output=True).stdout, dtype=np.float32).astype(float)
run("gh", "release", "download", TAG, "-D", D, "--clobber"); film = glob.glob(D + "/*.mp4")[0]
kind, ID, hook = re.match(r"(flash|story)-(\w+)-\d+(h?)$", TAG).groups()


def voice(who, words):  # the saved voice of this text; made by voices/gemini.py
    t = f"voice-{who}-" + hashlib.sha256(("gemini-3.8-flash-tts" + "Puck" + words).encode()).hexdigest()[:8]
    return subprocess.run(["gh", "release", "download", t, "-D", "/tmp/flash", "--clobber"], stderr=subprocess.DEVNULL).returncode == 0


if kind == "flash":
    e = next(e for p in glob.glob("flash/eps/*.json") for e in json.load(open(p, encoding="utf-8")) if e["id"] == ID)
    links = json.load(open("voices/flash.json", encoding="utf-8"))
    if voice(ID, " ".join(s["say"] for s in e["s"])): links.pop(ID, None); json.dump(links, open("voices/flash.json", "w", encoding="utf-8")); print("VOICE from the release")  # 09 to 12 have an older voice behind the link; only this machine's copy of the list is changed
    elif ID not in links: sys.exit("REMIX_STOP no voice for " + TAG)
    os.makedirs("public/flash", exist_ok=True); run(sys.executable, "flash/prepare.py", ID, env={**os.environ, "SOUND_ONLY": "1"}); new, old = f"public/flash/{ID}.wav", f"/tmp/flash/{ID}-old.wav"
else:
    p = next(p for p in glob.glob("story/ep*.json") if json.load(open(p, encoding="utf-8"))["id"] == ID); e = json.load(open(p, encoding="utf-8"))
    voice(ID, " ".join(l["say"] for l in e["lines"])); was = json.load(open(D + "/t.json")); run(sys.executable, "story/build.py", p, D); new, old = D + "/audio.wav", D + "/audio-old.wav"
if kind == "story":  # full of random noise, so here the start of each spoken line is compared, not the waves (the voice file is the same)
    now = json.load(open(D + "/t.json")); off = [abs(x["t"] - y["t"]) for x, y in zip(was["scenes"], now["scenes"])]
    print(f"LINES {TAG} {len(was['scenes'])} and {len(now['scenes'])}, largest difference {max(off):.3f} s")
    if len(was["scenes"]) != len(now["scenes"]) or max(off) > 0.06 or abs(was["total"] - now["total"]) > 0.08: sys.exit("REMIX_STOP the words stand at other times " + TAG)
a, b = pcm(film), pcm(old); worst = 1; hop = 2 * SR; lag = int(0.05 * SR); lags = []
for i in range(SR if hook else 0, min(len(a), len(b)) - hop - lag, hop):
    x = a[i:i + hop]; best = (-1, 0)
    y = b[max(0, i - lag):i + hop + lag]; n = 1 << int(np.ceil(np.log2(len(x) + len(y)))); c = np.fft.irfft(np.fft.rfft(y, n) * np.conj(np.fft.rfft(x, n)), n)[: len(y) - len(x) + 1]
    k = int(np.argmax(c)); z = y[k:k + hop]; q = float(np.sum(x * z) / np.sqrt(np.sum(x * x) * np.sum(z * z) + 1e-12)); worst = min(worst, q); lags.append((k - min(i, lag)) / SR * 1000)
print(f"MATCH {TAG} worst {worst:.3f} shift {min(lags):.0f} to {max(lags):.0f} ms, film {len(a) / SR:.2f} s, sound {len(b) / SR:.2f} s")
if (worst < 0.7 and kind == "flash") or max(map(abs, lags)) > 20 or abs(len(a) - len(b)) > 0.12 * SR: sys.exit("REMIX_STOP the old sound does not match " + TAG)
if hook:  # the low hit of scripts/modes/hook.sh, at a third of its strength
    run("ffmpeg", "-v", "error", "-y", "-i", new, "-f", "lavfi", "-i", "aevalsrc='0.17*sin(2*PI*(58*t+4*(1-exp(-t*18))))*exp(-t*9)+0.03*(random(0)-0.5)*exp(-t*14)':s=44100:d=0.6", "-filter_complex", "[0:a][1:a]amix=inputs=2:duration=first:normalize=0,alimiter=limit=0.8:level=0:latency=1", "-ac", "2", D + "/h.wav"); new = D + "/h.wav"
out = f"{D}/{TAG}m.mp4"; run("ffmpeg", "-v", "error", "-y", "-i", film, "-i", new, "-map", "0:v", "-map", "1:a", "-c:v", "copy", "-c:a", "aac", "-b:a", "192k", "-movflags", "+faststart", out)
dur = lambda f: float(text("ffprobe", "-v", "error", "-show_entries", "format=duration", "-of", "csv=p=0", f)); assert abs(dur(out) - dur(film)) < 0.12, (dur(out), dur(film))


def quiet(x):  # how far the music alone lies under the loud part, in dB
    n = SR // 10; d = 20 * np.log10(np.array([np.sqrt(np.mean(x[i:i + n] ** 2)) for i in range(0, len(x) - n, n)]) + 1e-6); return np.percentile(d, 80) - np.percentile(d, 10)


print(f"QUIET {TAG} before {quiet(a):.0f} dB, now {quiet(pcm(out)):.0f} dB")
open(D + "/body.txt", "w", encoding="utf-8").write(text("gh", "release", "view", TAG, "--json", "body", "--jq", ".body"))
run("gh", "release", "create", TAG + "m", out, "--prerelease", "--title", text("gh", "release", "view", TAG, "--json", "name", "--jq", ".name"), "--notes-file", D + "/body.txt", stdout=subprocess.DEVNULL); print("REMIX_OK", TAG + "m", round(dur(out), 2), "s")
