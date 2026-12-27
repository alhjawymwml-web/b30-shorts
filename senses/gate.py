"""The editor's gate: no film goes into a queue before it passes. python3 senses/gate.py film.mp4 [...]   (needs ffmpeg)
FAIL = do not post. WARN = look at that second. The limits are for our vertical films of 15 to 75 s."""
import json, re, subprocess, sys
from concurrent.futures import ThreadPoolExecutor

run = lambda *a: subprocess.run(a, capture_output=True, text=True)


def check(f):
    bad, warn = [], []; p = json.loads(run("ffprobe", "-v", "error", "-show_streams", "-show_format", "-of", "json", f).stdout or "{}"); st = {s["codec_type"]: s for s in p.get("streams", [])}
    if "video" not in st or "audio" not in st: return f, ["no picture or no sound"], [], {}
    v, L = st["video"], float(p["format"]["duration"]); a, b = map(int, v["r_frame_rate"].split("/"))
    e = run("ffmpeg", "-hide_banner", "-nostats", "-i", f, "-vf", "scale=270:-2,blackdetect=d=0.25:pix_th=0.08,freezedetect=n=0.0008:d=1.6", "-af", "silencedetect=n=-38dB:d=0.9,ebur128=peak=true:framelog=quiet", "-f", "null", "-").stderr
    num = lambda r: float((re.findall(r, e) or ["nan"])[-1]); I, P = num(r"I:\s+(-?[\d.]+) LUFS"), num(r"Peak:\s+(-?[\d.]+) dBFS")
    if (v["width"], v["height"]) != (1080, 1920): bad.append(f"size {v['width']}x{v['height']}")
    if v.get("pix_fmt") != "yuv420p" or v["codec_name"] != "h264": bad.append(f"format {v['codec_name']} {v.get('pix_fmt')}")
    if not 15 <= L <= 75: (bad if L > 180 or L < 8 else warn).append(f"length {L:.0f} s")
    if not -16.5 <= I <= -12.5: bad.append(f"loudness {I}")
    if not P <= -1.0: bad.append(f"peak {P}")
    for s, d in re.findall(r"black_start:([\d.]+).*?black_duration:([\d.]+)", e): (bad if float(s) < 1 or float(d) > 1 else warn).append(f"black at {float(s):.1f} s for {float(d):.1f} s")
    for s in re.findall(r"freeze_start: ([\d.]+)", e): (warn if float(s) > 1 else bad).append(f"picture stands still from {float(s):.1f} s")
    for s in re.findall(r"silence_start: (-?[\d.]+)", e): (bad if float(s) < 0.5 else warn).append(f"no sound from {max(0, float(s)):.1f} s")
    return f, bad, warn, {"s": round(L, 1), "fps": round(a / b), "LUFS": I, "peak": P}


with ThreadPoolExecutor(2) as T: R = list(T.map(check, sys.argv[1:]))
for f, bad, warn, n in R: print("GATE", "FAIL" if bad else "WARN" if warn else "PASS", f.split("/")[-1], n, "; ".join(bad), ("look: " + "; ".join(warn)) if warn else "")
sys.exit(any(b for _, b, *_ in R))
