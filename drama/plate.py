"""World plate for the ball dramas: shaded relief of Natural Earth (public domain) in Web Mercator, warm land, dark blue sea.
python3 plate.py GRAY.tif countries.json OUT.jpg WIDTH"""
import json, sys
import numpy as np
from PIL import Image, ImageDraw, ImageFilter
Image.MAX_IMAGE_PIXELS = None
tif, geo, out, W = sys.argv[1], sys.argv[2], sys.argv[3], int(sys.argv[4])
LAT0, LAT1 = 78.0, -58.0
merc = lambda d: np.log(np.tan(np.pi / 4 + np.radians(d) / 2))
top, bot = merc(LAT0), merc(LAT1); S = W / (2 * np.pi); H = int((top - bot) * S)
g = np.asarray(Image.open(tif).convert("L")).astype(np.float32) / 255
h, w = g.shape
y = top - (np.arange(H) + 0.5) / S; lat = np.degrees(2 * np.arctan(np.exp(y)) - np.pi / 2)
ry = (90 - lat) / 180 * h - 0.5; rx = (np.arange(W) + 0.5) / W * w - 0.5
y0 = np.clip(ry.astype(int), 0, h - 2); fy = (ry - y0)[:, None]; x0 = np.clip(rx.astype(int), 0, w - 2); fx = (rx - x0)[None, :]
a = g[y0][:, x0] * (1 - fy) * (1 - fx) + g[y0 + 1][:, x0] * fy * (1 - fx) + g[y0][:, x0 + 1] * (1 - fy) * fx + g[y0 + 1][:, x0 + 1] * fy * fx
m = Image.new("L", (W, H), 0); d = ImageDraw.Draw(m)
P = lambda r: [((lo + 180) / 360 * W, (top - merc(max(-84, min(84, la)))) * S) for lo, la in r]
for f in json.load(open(geo))["features"]:
    q = f["geometry"]
    for poly in (q["coordinates"] if q["type"] == "MultiPolygon" else [q["coordinates"]]):
        d.polygon(P(poly[0]), fill=255)
        for r in poly[1:]: d.polygon(P(r), fill=0)
land = np.asarray(m.filter(ImageFilter.GaussianBlur(0.8))).astype(np.float32) / 255
near = np.asarray(m.resize((W // 4, H // 4)).filter(ImageFilter.GaussianBlur(9)).resize((W, H))).astype(np.float32) / 255
def ramp(v, stops):
    xs = [s[0] for s in stops]; return np.stack([np.interp(v, xs, [int(s[1][i:i + 2], 16) / 255 for s in stops]) for i in (1, 3, 5)], -1).astype(np.float32)
print("land percentiles", np.percentile(a[land > 0.9][::50], [2, 25, 50, 75, 98]), "sea", np.percentile(a[land < 0.1][::50], [2, 25, 50, 75, 98]))
L = ramp(a, [(0.46, "#24150f"), (0.56, "#4a2c1d"), (0.62, "#7d4f30"), (0.66, "#a06a3f"), (0.72, "#bd8650"), (0.86, "#e6bd82")])
O = ramp(a, [(0.305, "#071021"), (0.34, "#0b1c36"), (0.38, "#123153"), (0.42, "#1b486f")]) + near[..., None] * (1 - land[..., None]) * np.array([0.05, 0.13, 0.17], np.float32)
c = L * land[..., None] + O * (1 - land[..., None]); rng = np.random.default_rng(3); c += (rng.standard_normal((H, W, 1)) * 0.012).astype(np.float32)
edge = np.clip(1 - np.abs(land - 0.5) * 2, 0, 1)[..., None]; c = c * (1 - 0.75 * edge)
Image.fromarray((np.clip(c, 0, 1) * 255).astype(np.uint8)).save(out, quality=84, subsampling=0); print(W, H)
