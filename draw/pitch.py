"""Puts a football match on an empty blue TV screen of a drawing (no real match, no club, no flag): python3 draw/pitch.py IN.png OUT.png Y0 [ball 0..1 along the pitch] [whole]   (blue parts below the line Y0 are the screen; "whole" = one screen that a person divides)"""
import sys, cv2, numpy as np
from PIL import Image, ImageDraw
def field(ball=0.5, z=4):
    W, H = 240 * z, 180 * z; i = Image.new("RGB", (W, H), "#3f9d4c"); d = ImageDraw.Draw(i)
    for k in range(0, 8, 2): d.rectangle([k * W // 8, 0, (k + 1) * W // 8, H], fill="#4bb25a")
    w = 3 * z; d.line([(W // 2, 0), (W // 2, H)], fill="white", width=w); d.ellipse([W // 2 - 34 * z, H // 2 - 34 * z, W // 2 + 34 * z, H // 2 + 34 * z], outline="white", width=w); d.rectangle([6 * z, 6 * z, W - 6 * z, H - 6 * z], outline="white", width=w)
    for k in (0, 1): x = 6 * z if not k else W - 40 * z; d.rectangle([x, 50 * z, x + 34 * z, 130 * z], outline="white", width=w)
    for x, y, c in [(.16, .3, 0), (.3, .7, 0), (.36, .28, 0), (.44, .62, 0), (.58, .34, 1), (.66, .72, 1), (.74, .24, 1), (.86, .55, 1)]:
        X, Y, col = x * W, y * H, ("#ffffff", "#e2582c")[c]; d.line([(X - 4 * z, Y + 20 * z), (X, Y + 8 * z), (X + 5 * z, Y + 20 * z)], fill="#17110f", width=4 * z); d.rounded_rectangle([X - 8 * z, Y - 10 * z, X + 8 * z, Y + 10 * z], 4 * z, fill=col, outline="#17110f", width=2 * z); d.ellipse([X - 6 * z, Y - 22 * z, X + 6 * z, Y - 10 * z], fill="#b9764a", outline="#17110f", width=2 * z)
    X, Y, r = ball * W, H / 2 + 4 * z, 11 * z; d.ellipse([X - r, Y - r, X + r, Y + r], fill="white", outline="#17110f", width=3 * z); d.regular_polygon((X, Y, 4.6 * z), 5, fill="#17110f")
    return cv2.cvtColor(np.array(i.resize((720, 540), Image.LANCZOS)), cv2.COLOR_RGB2BGR)
if __name__ == "__main__":
    a = cv2.imread(sys.argv[1]); y0 = int(sys.argv[3]); ball = next((float(q) for q in sys.argv[4:] if q[0] in "01"), 0.5); h = cv2.cvtColor(a, cv2.COLOR_BGR2HSV)
    m = ((h[..., 0] > 88) & (h[..., 0] < 124) & (h[..., 1] > 60) & (h[..., 2] > 60)).astype(np.uint8); m[:y0] = 0; m = cv2.morphologyEx(m, cv2.MORPH_OPEN, np.ones((5, 5), np.uint8)); k, l, s, _ = cv2.connectedComponentsWithStats(m); keep = [i for i in range(1, k) if s[i][4] > 2500]; o = a.astype(float); f = field(ball)
    sets = [keep] if "whole" in sys.argv else [[i] for i in keep]
    for g in sets:
        q = np.isin(l, g).astype(np.uint8); q = cv2.morphologyEx(q, cv2.MORPH_CLOSE, np.ones((5, 5), np.uint8)); hull = cv2.convexHull(np.argwhere(q)[:, ::-1].astype(np.int32)); e = 0.01
        while len(p := cv2.approxPolyDP(hull, e * cv2.arcLength(hull, True), True)) > 4: e += 0.005
        p = p[:, 0].astype(np.float32); c = p.mean(0)
        if len(p) != 4: x, y, w, t = cv2.boundingRect(hull); p = np.float32([[x, y], [x + w, y], [x + w, y + t], [x, y + t]])
        else: p = np.float32(sorted(p, key=lambda v: np.arctan2(v[1] - c[1], v[0] - c[0])))
        M = cv2.getPerspectiveTransform(np.float32([[0, 0], [720, 0], [720, 540], [0, 540]]), p); w = cv2.warpPerspective(f, M, (a.shape[1], a.shape[0]), flags=cv2.INTER_AREA, borderMode=cv2.BORDER_REPLICATE).astype(float); v = h[..., 2].astype(float); sh = np.clip(0.72 + 0.35 * (v / max(1, np.median(v[q > 0]))), 0.6, 1.12)[..., None]; al = cv2.GaussianBlur(q.astype(np.float32), (3, 3), 0)[..., None]; o = o * (1 - al) + np.clip(w * sh, 0, 255) * al
    cv2.imwrite(sys.argv[2], o.astype(np.uint8)); print("PITCH", [tuple(int(z) for z in s[i][:4]) for i in keep])
