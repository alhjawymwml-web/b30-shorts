"""The clips of an episode on its sound -> pictures for hero/cap.js: python3 draw/join.py draw/f03.json WORKDIR   (WORKDIR/in = files already there; the rest comes from the releases)
A shot without a clip uses its picture with a slow push; a shot without a picture stops the film, unless DRAFT=1 (then grey)."""
import json, os, subprocess, sys
e = json.load(open(sys.argv[1], encoding="utf-8")); D = sys.argv[2]; F = 24; os.makedirs(D + "/f", exist_ok=True)


def asset(a):
    if os.path.exists(a): return a  # draw/pic: corrected by hand
    tag, name = a.split("/"); d = f"{D}/in/{tag}"; os.makedirs(d, exist_ok=True)
    if not os.path.exists(f"{d}/{name}"): subprocess.run(["gh", "release", "download", tag, "-p", name, "-D", d], check=True)
    return f"{d}/{name}"


tm = json.load(open(asset(e["sound"] + "/t.json"))); asset(e["sound"] + "/audio.wav"); N = int(tm["total"] * F); at = 0
fit = "scale=1080:1920:force_original_aspect_ratio=increase:flags=lanczos,crop=1080:1920,setsar=1"
for s in e["shots"]:
    a, b = round(s["from"] * F), min(N, round(s["to"] * F)); n = b - a; assert a == at, ("hole or overlap before shot", s["n"], a, at); at = b
    if s.get("clip"): src = ["-ss", str(s.get("skip", 0)), "-i", asset(s["clip"])]; vf = f"fps={F},{fit},unsharp=5:5:0.4,tpad=stop_mode=clone:stop_duration=3"; how = "clip"
    elif s.get("pic"): src = ["-i", asset(s["pic"])]; vf = f"scale=2160:3840:force_original_aspect_ratio=increase:flags=lanczos,crop=2160:3840,zoompan=z='1+0.05*on/{n}':x='iw/2-iw/zoom/2':y='ih/2.4-ih/zoom/2.4':d={n}:s=1080x1920:fps={F}"; how = "still"
    else: assert os.environ.get("DRAFT"), ("no picture for shot", s["n"]); src = ["-f", "lavfi", "-i", f"color=gray:s=1080x1920:r={F}"]; vf = "null"; how = "EMPTY"
    subprocess.run(["ffmpeg", "-v", "error", "-y", *src, "-vf", vf, "-frames:v", str(n), "-start_number", str(a), "-q:v", "2", f"{D}/f/%05d.jpg"], check=True)
    print("SHOT", s["n"], how, a, b, flush=True)
if any("cap" in s for s in e["shots"]): json.dump([{"t": s["from"], "y": s.get("cap", 1490), "now": 1} for s in e["shots"]], open(D + "/f/caps.json", "w"))  # "cap" of a shot = height of its words, so that they never cover a mouth
assert at == N, ("the end is missing", at, N); assert all(os.path.exists(f"{D}/f/{i:05d}.jpg") for i in range(N)); print("PICTURES", N)
