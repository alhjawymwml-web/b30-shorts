"""Channel picture and banner of «أبو فرحان» in the new look (31-12): farhan-new.py LAUGH-big.png SAD-big.png BOLD.ttf OUTDIR
The figure is cut along its own thick outline: the background is flooded from the edges and stops at black."""
import sys, math
import numpy as np, cv2
from PIL import Image, ImageDraw, ImageFont, ImageFilter
A, B, FONT, OUT = sys.argv[1:5]
def cut(p, bottom, seeds=(), keep=()):  # keep: shapes whose outline is lit, so the flood ran in
    a = cv2.imread(p)[:, :, ::-1].copy(); a = a[:int(a.shape[0]*bottom)]; h, w = a.shape[:2]
    wall = (a.astype(int).sum(2) < 75).astype(np.uint8); m = np.zeros((h+2, w+2), np.uint8); m[1:-1, 1:-1] = wall; f = np.zeros((h, w), np.uint8)
    for x, y in [(3, 3), (w-4, 3), (3, h//2), (w-4, h//2), *[(int(q[0]*w), int(q[1]*h)) for q in seeds]]:
        if m[y+1, x+1] == 0: cv2.floodFill(f, m, (x, y), 255)
    al = np.where(f == 255, 0, 255).astype(np.uint8); [cv2.fillPoly(al, [np.array(k)+(520, 300)], 255) for k in keep]; n, lab, st, _ = cv2.connectedComponentsWithStats(al, connectivity=4); al = np.where(lab == 1+np.argmax(st[1:, 4]), 255, 0).astype(np.uint8)
    im = Image.fromarray(np.dstack([a, al])); im.putalpha(Image.fromarray(al).filter(ImageFilter.GaussianBlur(1.2))); return im
def rays(w, h, cx, cy, n=20):
    i = Image.new("RGB", (w, h), "#ffc928"); d = ImageDraw.Draw(i)
    for k in range(n): q = (k+.25)/n*2*math.pi; d.polygon([(cx, cy)]+[(cx+math.cos(q+e)*4000, cy+math.sin(q+e)*4000) for e in (0, .157)], fill="#ffb80f")
    return i
def put(bg, im, x, y, w, rim=14):
    k = w/im.width; im = im.resize((int(w), int(im.height*k)), Image.LANCZOS); p = Image.new("RGBA", bg.size); p.paste(im, (int(x), int(y)), im); a = np.array(p.getchannel("A"))
    a = cv2.dilate(a, cv2.getStructuringElement(cv2.MORPH_ELLIPSE, (2*rim+1, 2*rim+1))); r = Image.new("RGB", bg.size, "white"); bg.paste(r, (0, 0), Image.fromarray(a)); bg.paste(p, (0, 0), p)
a, b = cut(A, .6, [(.5, .05), (.84, .85), (.24, .98), (.26, .8)], [[(42,490),(47,420),(82,332),(132,252),(200,188),(300,142),(370,135),(450,142),(530,167),(600,212),(658,290),(698,380),(705,480),(690,590),(600,420),(420,320),(200,330),(100,430)], [(530,167),(570,112),(620,72),(700,50),(780,57),(838,76),(800,133),(750,178),(700,203),(600,211)], [(700,522),(720,510),(800,512),(880,537),(963,577),(958,600),(945,615),(935,650),(920,678),(905,665),(893,696),(830,658),(760,613),(700,593)]]), cut(B, .635)
v = rays(1600, 1600, 800, 800); q = a.crop((int(a.width*.0), int(a.height*.12), a.width, a.height)); w = 1700; put(v, q, 800-w*.5+15, 1600-q.height*w/q.width+4, w, 22); v.resize((800, 800), Image.LANCZOS).save(OUT+"/farhan-new-avatar.png")
W, H = 2560, 1440; i = rays(W, H, 1280, 720); q = a.crop((0, int(a.height*.12), a.width, a.height)); w = 470; put(i, q, 520, 931-q.height*w/q.width, w, 9); q = b; w = 430; put(i, q, 1590, 931-q.height*w/q.width, w, 9)
d = ImageDraw.Draw(i); d.rectangle((0, 936, W, H), fill="#8a5434"); d.rectangle((0, 930, W, 938), fill="#1b1210"); d.rectangle((0, 990, W, 998), fill="#74452b")
def T(s, x, y, z, c): d.text((x, y), s, font=ImageFont.truetype(FONT, z, layout_engine=ImageFont.Layout.RAQM), fill=c, anchor="mm", direction="rtl", stroke_width=int(z*.1), stroke_fill="#1b1210")
T("أبو فرحان", 1285, 640, 150, "#fff"); T(sys.argv[5], 1270, 808, 62, "#7fd0ff"); i.save(OUT+"/farhan-new-banner.png")
