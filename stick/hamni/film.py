#!/usr/bin/env python3
"""A puppet film from its script: film.py hNN.json t.json PICTURES   (STILLS=0.5,3: only these seconds). Captions and sound afterwards: hero/cap.js
"stage" of the script = the shots, in order: {"at": "ask" | "yes.end+0.2" (seconds counted from the words), "bg": picture of a room or colour "#ffcf4d", "blur": 2, "cam": [x, y, zoom at the start, zoom at the end],
 "who": [{"p": puppet of the bank, "x", "y" (its lower edge), "z" (screen pixels per pixel of a 640 wide picture), "act": see ACT, "talk": 1, "to": x at the end (walk), "flip"}], "front": y in the room picture (0..1) below which it stands in front of the puppets (a desk)}
The bank: stick/hamni/bank/NAME.webp (cut out by cut.py) and stick/hamni/marks.json. Body twelve pictures a second like real puppet films, mouth and camera twenty-four."""
import json, os, re, sys, cv2, numpy as np
from multiprocessing import Pool
from pathlib import Path
HERE = Path(__file__).resolve().parent; sys.path.insert(0, str(HERE)); from felt import Puppet, ss
EP, TM, DIR = json.loads(Path(sys.argv[1]).read_text(encoding="utf-8")), json.loads(Path(sys.argv[2]).read_text(encoding="utf-8")), Path(sys.argv[3]); W, H, FPS = 1080, 1920, 24; BANK = Path(os.environ.get("BANK", HERE / "bank")); MARK = json.loads((BANK / "marks.json").read_text(encoding="utf-8")); S = {s["name"]: s for s in TM["scenes"]}; M = TM["mouth"]
def when(a):  # "yes", "yes.end", "yes.end+0.18"
    n, e, p = re.fullmatch(r"(\w+?)(\.end)?([+-][\d.]+)?", a).groups(); return S[n]["t"] + (S[n]["end"] if e else 0) + float(p or 0)
shots = sorted([{**s, "t": when(s["at"])} for s in EP["stage"]], key=lambda s: s["t"])
DIR.mkdir(parents=True, exist_ok=True); (DIR / "caps.json").write_text(json.dumps([{"t": s["t"], "y": s.get("cap", 1490), "ask": s.get("ask", 0)} for s in shots]))  # "ask": 1 = the question at the end waits for this shot; "cap" of a shot: height of its captions, so they never cover a cup or a hand
for a, b in zip(shots, shots[1:] + [{"t": TM["total"]}]): a["len"] = b["t"] - a["t"]
sin, rnd = np.sin, lambda n: float((np.sin(n * 127.1 + 11.7) * 43758.5) % 1)
loud = lambda q: float(np.mean(M[max(0, int(q * 24) - 5):int(q * 24) + 1] or [0]))
def lids(q, k): c = int(q * 2.3 + k); return 1.0 if rnd(c + k * 9) > 0.78 and (q * 2.3 + k) % 1 < 0.33 else 0.0
# every way to act: q = time on twos, u = seconds since the cut, L = length of the shot, e = loudness of the last moments
ACT = {
    "calm": lambda q, u, L, e: dict(tilt=.045 * sin(q * 1.9) + .03 * (e - .3), nod=4 * e, sway=.010 * sin(q * 1.6), squash=.006 * sin(q * 3), brow=4 * (e > .5)),
    "proud": lambda q, u, L, e: dict(tilt=.06 * sin(q * 3.1), nod=-3 + 7 * e, sway=.022 * sin(q * 2.3), squash=.010 * sin(q * 4) - .012 * e, brow=3 + 5 * (e > .45), hands_up=10 * sin(q * 5)),
    "think": lambda q, u, L, e: dict(tilt=-.07 + .03 * sin(q * 2), nod=3 * e, sway=-.015, squash=.005 * sin(q * 3), brow=(8 * float(ss(u / .3)), 1), hands_up=5 * sin(q * 6)),
    "burst": lambda q, u, L, e: dict(tilt=.13 * np.exp(-u * 1.6) * sin(u * 17), nod=-5 * np.exp(-u * 2) + 5 * e, sway=.05 * np.exp(-u * 2) * sin(u * 13), squash=-.05 * np.exp(-u * 5) * np.cos(u * 20), brow=9, dy=-60 * abs(sin(min(u, .5) * 6.28)), hands_up=-22 * float(ss(u / .12)), blink=0),
    "shock": lambda q, u, L, e: dict(tilt=-.05 + .012 * sin(q * 31), nod=-4 * float(ss(u / .15)), sway=.004 * sin(q * 27), brow=10 * float(ss(u / .12)), jaw=.42 * float(ss(u / .15)), blink=0),
    "sip": lambda q, u, L, e: dict(tilt=.03 * sin(q * 1.5), nod=-2 * float(ss(u / .5)), sway=-.05 * float(ss(u / .45)) + .05 * float(ss((u - L + .3) / .3)), brow=5 * float(ss((u - .3) / .4)), blink=0, hands_up=2 * sin(q * 9)),
    "sly": lambda q, u, L, e: dict(tilt=.07 * float(ss((u - L * .45) / .5)) + .02 * sin(q * 2), nod=4 * e, sway=.012 * sin(q * 1.6) + .02 * float(ss((u - L * .45) / .5)), squash=.006 * sin(q * 3), brow=(0, 8 * float(ss((u - L * .5) / .3)))),
    "walk": lambda q, u, L, e: dict(tilt=.05 * sin(q * 9), nod=2, sway=.07 * sin(q * 9), dy=-34 * abs(sin(q * 9)), squash=.02 * sin(q * 18), blink=0),
    "still": lambda q, u, L, e: dict(squash=.005 * sin(q * 3)),
}
P, R = {}, {}
def puppet(n, z):
    if n not in P: f = next(p for p in (BANK / f"{n}.webp", BANK / f"{n}.png") if p.exists()); P[n] = Puppet(cv2.imread(str(f), -1), MARK[n], z)
    return P[n]
def room(s):
    k = (s["bg"], s.get("blur", 2))
    if k not in R:
        if s["bg"].startswith("#"):  # a wall of felt: colour, cloth grain, light from the upper left
            c = [int(s["bg"][i:i + 2], 16) for i in (5, 3, 1)]; g = np.random.default_rng(4).normal(0, 1, (H + 480, W + 270)).astype(np.float32); g = cv2.GaussianBlur(g, (0, 0), 1.6) * 5.5 + cv2.GaussianBlur(g, (0, 0), 7) * 14; y, x = np.mgrid[0:H + 480, 0:W + 270].astype(np.float32); d = np.hypot((x - 430) / 1300, (y - 700) / 1700); im = (np.array(c, np.float32) * (1.10 - 0.34 * d[..., None] ** 1.5) + g[..., None])
        else: im = cv2.imread(str(next(p for p in (BANK / f"{s['bg']}.jpg", BANK / f"{s['bg']}.png") if p.exists()))).astype(np.float32); q = max((W + 270) / im.shape[1], (H + 480) / im.shape[0]); im = cv2.resize(im, None, fx=q, fy=q, interpolation=cv2.INTER_CUBIC)
        R[k] = (im, cv2.GaussianBlur(im, (0, 0), s.get("blur", 2)) if s.get("blur", 2) else im)
    return R[k]
def view(im, Z, dx, dy, grow=1): h, w = im.shape[:2]; k = W * 1.0 / (W + 270) * Z * 1.12; A = np.float32([[k, 0, W / 2 - w / 2 * k - dx * Z], [0, k, H / 2 - h / 2 * k - dy * Z]]); return cv2.warpAffine(im, A, (W, H), flags=cv2.INTER_LINEAR, borderMode=cv2.BORDER_REPLICATE)
def draw(t):
    s = [a for a in shots if a["t"] <= t + 1e-6][-1] if t >= shots[0]["t"] else shots[0]; q = int(t * 12 + 1e-6) / 12; u, uq, L = t - s["t"], max(0, q - s["t"]), s["len"]; cx, cy, z0, z1 = s.get("cam", [540, 960, 1, 1.04]); Z = z0 + (z1 - z0) * float(ss(u / L)); shake = s.get("shake", 0) * np.exp(-u * 7); cx += shake * sin(t * 70); cy += shake * sin(t * 83 + 1)
    sharp, soft = room(s); bz = 1 + (Z - 1) * .7; bg = view(soft, bz, (cx - 540) * .7, (cy - 960) * .7); m = M[min(len(M) - 1, int(t * 24))]; e = loud(q)
    for i, w in enumerate(s["who"]):
        a = dict(ACT[w.get("act", "calm")](q, uq, L, e if w.get("talk") else 0)); up = a.pop("hands_up", 0) * w.get("hand", 1); dy = a.pop("dy", 0); jaw = a.pop("jaw", 0); a["talk"] = min(.92, m) if w.get("talk") else jaw; a.setdefault("blink", lids(q, i + 1)); a.update(w.get("set", {})); k = MARK[w["p"]]
        X = w["x"] + (w.get("to", w["x"]) - w["x"]) * min(1, uq / w.get("in", L)); a["hands"] = [[*h[:4], 0, up * h[4], .004 * up * h[5]] for h in k.get("hands", [])]
        bg = puppet(w["p"], w["z"] * Z).put(bg, W / 2 + (X - cx) * Z, H / 2 + (w["y"] + dy - cy) * Z, w["z"] * Z, flip=w.get("flip", False), **a)
        if s.get("front") and w.get("behind", 1) and i == s.get("front_after", 0):
            f = view(sharp, bz, (cx - 540) * .7, (cy - 960) * .7); h, wd = sharp.shape[:2]; mask = view(np.repeat(ss((np.arange(h, dtype=np.float32) - s["front"] * h) / 3)[:, None], wd, 1).astype(np.float32), bz, (cx - 540) * .7, (cy - 960) * .7)[..., None]; bg = bg * (1 - mask) + f * mask
    y, x = np.ogrid[0:H, 0:W]; return bg * (1.03 - .20 * (((x - 540) / 900) ** 2 + ((y - 900) / 1500) ** 2))[..., None]
def go(a): t, n = a; cv2.setNumThreads(1); cv2.imwrite(str(DIR / f"{n}.jpg"), draw(t).clip(0, 255).astype(np.uint8), [1, 94])
if __name__ == "__main__":
    DIR.mkdir(parents=True, exist_ok=True); st = os.environ.get("STILLS"); J = [(float(x), "s" + x) for x in st.split(",")] if st else [(i / FPS, f"{i:05d}") for i in range(int(TM["total"] * FPS))]
    with Pool(os.cpu_count()) as p: p.map(go, J, max(1, len(J) // 40))
    print("PICTURES", len(J))
