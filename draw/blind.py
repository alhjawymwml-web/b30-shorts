"""f11: the eyes looked out over the blindfold (31-12). Skin over them, the line of the cloth again, the small tomato on the dress away."""
import sys
from PIL import Image, ImageDraw
IN, OUT = sys.argv[1:3]
def poly(d, o, pts, c): d.polygon([(x+o[0], y+o[1]) for x, y in pts], fill=c)
def line(d, o, pts, w):
    p = [(x+o[0], y+o[1]) for x, y in pts]; d.line(p, fill=(3, 3, 3), width=w, joint="curve")
    for x, y in p: d.ellipse((x-w/2, y-w/2, x+w/2, y+w/2), fill=(3, 3, 3))
a = Image.open(IN+"/r-f11-05a-7-big.png").convert("RGB"); d = ImageDraw.Draw(a); o = (345, 368); s = a.getpixel((480+o[0], 350+o[1]))
L = [(228, 411), (270, 402), (330, 394), (375, 390), (425, 387)]; R = [(560, 387), (610, 390), (660, 395), (710, 402), (758, 411)]
poly(d, o, [(226, 412), (240, 375), (270, 348), (330, 334), (390, 346), (432, 384)]+L[::-1], s); poly(d, o, [(556, 388), (585, 356), (645, 334), (705, 346), (745, 375), (762, 412)]+R[::-1], s); line(d, o, L, 13); line(d, o, R, 13)
b = a.getpixel((720, 2460)); d.ellipse((520, 2520, 745, 2765), fill=b); a.save(OUT+"/f11-05-big.png")
a = Image.open(IN+"/r-f11-09b-21-big.png").convert("RGB"); d = ImageDraw.Draw(a); o = (345, 614); s = a.getpixel((380+o[0], 285+o[1])); u = a.getpixel((470+o[0], 575+o[1]))
T = [(395, 308), (440, 311), (490, 316), (535, 323)]; U = [(395, 500), (430, 509), (470, 517), (520, 526)]
poly(d, o, [(396, 309), (405, 285), (440, 272), (490, 272), (525, 290), (540, 322)]+T[::-1], s); poly(d, o, U+[(520, 566), (460, 566), (405, 540), (397, 520)], u); line(d, o, T, 13); line(d, o, U, 13); a.save(OUT+"/f11-09-big.png")
for n in ("05", "09"): i = Image.open(f"{OUT}/f11-{n}-big.png"); i.resize((432, 768), Image.LANCZOS).save(f"{OUT}/f11-{n}.png")
