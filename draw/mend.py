"""Abu Farhan's black moustache touches his open mouth, so no program can part them (31-12: a grey one was stuck on top). The shot says where they part, in thousandths of the picture's WIDTH:
"mend": {"low": underside of the moustache [[x, y], ..], "ink": teeth that show through it, "gone": the old mouth, "skin": [x, y], "mouth": [x, y, w, h], "eyes": [[x, y, r], ..], "lid": colour of the closed eyes, if not "skin"}
mend(pic, hd, spec, outdir) -> (small picture without the mouth, the big one, numbers for draw/puppet.js with the moustache as a cut-out)"""
import sys, json
from pathlib import Path
from PIL import Image, ImageDraw, ImageFilter
import numpy as np, cv2


def mend(pic, hd, s, out):
    out = Path(out); out.mkdir(parents=True, exist_ok=True); n = Path(pic).stem; w = Image.open(pic).size[0]; h = Image.open(pic).size[1]; im = Image.open(hd).convert("RGB"); W, H = im.size; k = W / 1000
    P = lambda q: [(x * k, y * k) for x, y in q]
    def shape(q, soft=1.0, rim=0): m = Image.new("L", im.size, 0); d = ImageDraw.Draw(m); d.polygon(P(q), fill=255); rim and d.line(P([*q, q[0]]), fill=255, width=int(rim * k), joint="curve"); return m.filter(ImageFilter.GaussianBlur(soft))
    if s.get("ink"): im.paste((2, 2, 3), (0, 0), shape(s["ink"]))
    low = s["low"]; top = min(y for _, y in low) - 72; a = np.array(im).astype(int); zone = np.array(shape([(low[0][0], top), *low, (low[-1][0], top)], 0.6)) / 255
    dark = np.clip((150 - a.sum(2)) / 60, 0, 1); al = Image.fromarray((zone * dark * 255).astype("uint8")); over = im.convert("RGBA"); over.putalpha(al); f = str(out / f"{n}-over.png"); over.save(f)
    for x, y, bw, bh in s.get("wipe", []):  # a small thing on a plain sky: its box is filled with what lies left and right of it
        x, y, bw, bh = (int(v * k) for v in (x, y, bw, bh)); b = np.array(im).astype(float); u = np.linspace(0, 1, bw)[None, :, None]; b[y:y + bh, x:x + bw] = b[y:y + bh, x - 3:x - 2] * (1 - u) + b[y:y + bh, x + bw + 2:x + bw + 3] * u; im = Image.fromarray(b.astype("uint8"))
    skin = np.array(im.getpixel((int(s["skin"][0] * k), int(s["skin"][1] * k))), float); bb = np.array(im).astype(float); hole = np.array(shape(s["gone"], 1, 26)) / 255.0  # the light on the face goes on over the patch: every pixel takes the skin around it, near skin counts more
    X0, X1, Y0, Y1 = int(min(x for x, _ in s["gone"]) * k) - 160, int(max(x for x, _ in s["gone"]) * k) + 160, int(min(y for _, y in s["gone"]) * k) - 160, int(max(y for _, y in s["gone"]) * k) + 160; q = bb[Y0:Y1, X0:X1]; good = ((np.abs(q - skin).sum(2) < s.get("near", 70)) & (hole[Y0:Y1, X0:X1] < 0.02)).astype(float); num, den = skin * 1e-4, 1e-4
    for r in (12, 30, 70):
        blur = lambda a: cv2.GaussianBlur(a, (0, 0), r); wg = blur(good)[..., None]; num = num + np.dstack([blur(q[..., c] * good) for c in range(3)]) * (12 / r) ** 2; den = den + wg * (12 / r) ** 2
    bb[Y0:Y1, X0:X1] = num / den; im.paste(Image.fromarray(np.clip(bb, 0, 255).astype("uint8")), (0, 0), shape(s["gone"], 3, 14)); b = str(out / f"{n}-m-big.png"); im.save(b); p = str(out / f"{n}-m.png"); im.resize((w, h), Image.LANCZOS).save(p)
    q = w / 1000; R = lambda v: [round(x * q, 1) for x in v]; X, Y, mw, mh = s["mouth"]
    return p, b, {"mouth": R(s["mouth"]), "cover": R([X, Y + 2, 2, 2]), "skin": [round(x * q) for x in s["skin"]], "eyes": [R(e) + ([[round(x * q) for x in s["lid"]]] if s.get("lid") else []) for e in s.get("eyes", [])], "over": f, "lw": round(8 * q, 1), "zoom": [1, 1.06, round(X * q), round(Y * q)]}
