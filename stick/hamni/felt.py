#!/usr/bin/env python3
"""The puppet theatre: one drawn felt puppet (cut out by cut.py) moves like a real hand puppet. The jaw drops and shows a felt mouth, the lids fall, brows lift, the head nods and leans on a soft neck, the body sways.
Marks of a picture (pixels of a 640 wide picture): mouth [x0, y0, xm, ym, x1, y1] = the lip line under the moustache, chin y, neck [x, y], eyes [[x0, y0, x1, y1, bottom y], ..] = lid line and lower edge, brows [[x, y], ..]."""
import cv2, numpy as np
ss = lambda t: (lambda q: q * q * (3 - 2 * q))(np.clip(t, 0, 1)); cos2 = lambda t: np.cos(np.clip(np.abs(t), 0, 1) * np.pi / 2) ** 2
class Puppet:
    def __init__(s, pic, marks, zoom=1.0):  # zoom: screen pixels per pixel of a 640 wide picture at camera 1
        im = cv2.imread(pic, -1) if isinstance(pic, str) else pic; k = min(1.0, zoom * 640 * 1.35 / im.shape[1]); im = cv2.resize(im, None, fx=k, fy=k, interpolation=cv2.INTER_AREA) if k < 1 else im
        s.u = u = im.shape[1] / 640; a = im[..., 3:].astype(np.float32) / 255; s.im = np.dstack([im[..., :3] * a, im[..., 3]]).astype(np.uint8); s.h, s.w = im.shape[:2]; s.m = marks; f = np.array(marks["mouth"], np.float32) * u
        s.mx, s.hw = (f[0] + f[4]) / 2, (f[4] - f[0]) / 2; s.lip = np.polyfit([f[0], f[2], f[4]], [f[1], f[3], f[5]], 2); s.chin = marks["chin"] * u; s.neck = np.array(marks["neck"], np.float32) * u; s.my = f[3]
        x0, x1 = int(max(0, s.mx - 170 * u)), int(min(s.w, s.mx + 170 * u)); y0, y1 = int(max(0, min([b[1] for b in marks.get("brows", [[0, marks["mouth"][1] - 120]])]) * u - 40 * u)), int(min(s.h, s.chin + 50 * u)); s.box = (x0, y0, x1, y1); s.Y, s.X = np.mgrid[y0:y1, x0:x1].astype(np.float32)
        g = cv2.cvtColor(im[..., :3], cv2.COLOR_BGR2GRAY).astype(np.float32); c = marks.get("skin", [f[0] / u - 10, f[1] / u + 22]); n = int(16 * u); cy, cx = int(c[1] * u), int(c[0] * u); p = g[max(0, cy - n):cy + n, max(0, cx - n):cx + n]; p = p - cv2.GaussianBlur(p, (0, 0), 4 * u); p = np.hstack([p, p[:, ::-1]]); p = np.vstack([p, p[::-1]])
        s.grain = np.tile(p, (s.h // p.shape[0] + 2, s.w // p.shape[1] + 2))[y0:y1, x0:x1][..., None]  # the cloth of the face, for the inside of the mouth
    def face(s, talk=0, blink=0, brow=0, smile=0):
        u, X, Y = s.u, s.X, s.Y; x0, y0, x1, y1 = s.box; lip = np.polyval(s.lip, np.clip(X, s.mx - s.hw * 1.1, s.mx + s.hw * 1.1)); wide = s.hw * s.m.get("wide", 1.16)
        H = talk * s.m.get("open", 25) * u * np.clip(1 - (np.abs(X - s.mx) / wide) ** 2.6, 0, 1) ** 0.75; D = talk * s.m.get("drop", 15) * u * cos2((X - s.mx) / (118 * u))
        y = Y.copy()
        for _ in range(3): q = (y - lip) / (s.chin - lip); y = Y - D * ss((y - lip + 14 * u) / (40 * u)) * ss((s.chin + 34 * u - y) / (34 * u)) - np.where(Y > lip + D * 0.35, H * (1 - 0.86 * np.clip(q, 0, 1)) * ss((s.chin + 34 * u - y) / (34 * u)), 0)
        top = lip + D * ss(14 / 40) ; low = top + H; hole = ss((Y - top) / (1.6 * u) + 0.5) * ss((low - Y) / (1.6 * u) + 0.5) * (H > 0.6 * u); y = np.where((hole > 0) & (y < lip), lip + 0.5 * u, y); y = np.where(Y <= top, np.minimum(y, lip), y)
        for i, b in enumerate(s.m.get("brows", [])):
            v = brow[i] if isinstance(brow, (list, tuple)) else brow
            if v: y = y + v * u * np.exp(-((X - b[0] * u) / (30 * u)) ** 2 - ((Y - b[1] * u) / (14 * u)) ** 4)
        if blink > 0.02 and not s.m.get("ink"):
            for a in s.m.get("eyes", []):
                ex0, ey0, ex1, ey1, eb = [v * u for v in a]; t = (X - ex0) / (ex1 - ex0); inside = (t > 0) & (t < 1); line = ey0 + (ey1 - ey0) * t; bot = line + (eb - (ey0 + ey1) / 2) * np.sqrt(np.clip(1 - (2 * t - 1) ** 2, 0, 1)); crease = line - 11 * u * np.sqrt(np.clip(1 - (2 * t - 1) ** 2, 0, 1)); L = line + 1.6 * u; new = L + blink * (bot - L); th = 5 * u; n = np.maximum(L - th - crease, 2 * u); v = (new - th - Y) % (2 * n); y = np.where(inside & (Y > crease) & (Y < new) & (new > L + 0.5), np.where(Y > new - th, L - (new - Y), L - th - np.where(v < n, v, 2 * n - v)), y)  # the lash line moves down as it is, cloth of the lid follows
        o = cv2.remap(s.im, X, y.astype(np.float32), cv2.INTER_LINEAR, borderMode=cv2.BORDER_CONSTANT)
        if blink > 0.02 and s.m.get("ink"):  # drawn people: the lid is a flat piece of skin with an ink line at its edge
            o = o.astype(np.float32)
            for a in s.m.get("eyes", []):
                ex0, ey0, ex1, ey1, eb = [v * u for v in a[:5]]; arch = (a[5] if len(a) > 5 else 4.5) * u; ex0 -= 2 * u; ex1 += 2 * u; t = (X - ex0) / (ex1 - ex0); r = np.sqrt(np.clip(1 - np.abs(2 * t - 1) ** 3, 0, 1)); line = ey0 + (ey1 - ey0) * t; new = line + blink * (eb + 1.5 * u - (ey0 + ey1) / 2) * r; ins = ss(t * (ex1 - ex0) / (1.5 * u)) * ss((1 - t) * (ex1 - ex0) / (1.5 * u))
                spots = [s.m["lid"]] if "lid" in s.m else [((b[0] + b[2]) / 2, (b[1] + b[3]) / 2 - 7) for b in (a, *s.m["eyes"])]; tone = [np.median(s.im[int(y * u) - int(2 * u):int(y * u) + int(2 * u) + 1, int(x * u) - int(14 * u):int(x * u) + int(14 * u), :3].reshape(-1, 3), 0) for x, y in spots]; best = max(tone, key=sum); skin = tone[0] if sum(tone[0]) > .75 * sum(best) else best;  # a sample that hits the eyebrow is dark: then the skin of the other eye (28-12: one brown lid)
                up = line - arch * r - 1 * u
                m = (ss((Y - up) / (1.2 * u)) * ss((new - Y) / (1.2 * u)) * ins)[..., None]; w = (1.0 + 1.5 * r) * u; k = (ss((w - np.abs(Y - new)) / (1.0 * u) + 0.3) * ins)[..., None]
                o[..., :3] = (o[..., :3] * (1 - m) + skin * m) * (1 - k) + np.array([20, 16, 18], np.float32) * k
            o = o.astype(np.uint8)
        if talk > 0.02:
            v = np.clip((Y - top) / np.maximum(H, 1), 0, 1)[..., None]; c = np.array([26, 12, 58], np.float32) * (0.55 + 0.75 * v) + s.grain * 0.5
            t = (((X - s.mx) / (wide * 0.62)) ** 2 + ((Y - (low + 3 * u)) / np.maximum(H * 0.52, 1)) ** 2)[..., None]; c = np.where(t < 1, (np.array([108, 92, 214], np.float32) + s.grain * 1.4) * (1 - 0.22 * t), c)
            th = bool(s.m.get("teeth", 1)) & ((Y - top) < np.minimum(H * 0.30, 7 * u))[..., None] & ((np.abs(X - s.mx) < wide * 0.62) & (H > 9 * u))[..., None]; c = np.where(th, np.array([222, 236, 240], np.float32) + s.grain * 1.2, c)
            sh = np.exp(-((Y - top) / (5 * u)).clip(0) ** 2)[..., None]; c = c * (1 - 0.38 * sh); h = hole[..., None]; o = o.astype(np.float32); o[..., :3] = o[..., :3] * (1 - h) + c.clip(0, 255) * h; o[..., 3:] = o[..., 3:] * (1 - h) + 255 * h; o = o.astype(np.uint8)
        r = s.im.copy(); r[y0:y1, x0:x1] = o; return r
    def put(s, bg, X, Y, z=1.0, base=None, tilt=0, nod=0, side=0, sway=0, squash=0, hands=(), flip=False, shadow=0.34, light=1.0, **f):
        """X, Y: where the point `base` of the picture (default: middle of its lower edge) stands on the screen; z: screen pixels per pixel of a 640 wide picture; hands: [x, y, rx, ry, dx, dy, turn]."""
        u = s.u; im = s.face(**f); H, W = bg.shape[:2]; b = np.array(base, np.float32) * u if base else np.array([s.neck[0], s.h], np.float32); k = z / u; c, d = np.cos(sway), np.sin(sway); gy, gx = np.mgrid[0:H, 0:W].astype(np.float32); gx = (gx - X) / k; gy = (gy - Y) / k; px = (c * gx + d * gy) * (1 + 0.6 * squash) * (-1 if flip else 1) + b[0]; py = (-d * gx + c * gy) * (1 - squash) + b[1]
        # head: turns about the neck, the neck itself is soft
        n = s.neck; w = lambda y: ss((n[1] + 26 * u - y) / (44 * u)); x, y = px, py
        for _ in range(2): q = w(y) * tilt; e = w(y); C, S = np.cos(q), np.sin(q); hx, hy = px - n[0] - side * u * e, py - n[1] - nod * u * e; x, y = C * hx + S * hy + n[0], -S * hx + C * hy + n[1]
        for hx, hy, rx, ry, dx, dy, t in hands:
            r = np.exp(-(((x - hx * u) / (rx * u)) ** 2 + ((y - hy * u) / (ry * u)) ** 2) ** 2); q = r * t; C, S = np.cos(q), np.sin(q); ax, ay = x - hx * u - dx * u * r, y - hy * u - dy * u * r; x, y = C * ax + S * ay + hx * u, -S * ax + C * ay + hy * u
        o = cv2.remap(im, x.astype(np.float32), y.astype(np.float32), cv2.INTER_AREA if k < 0.7 else cv2.INTER_LINEAR, borderMode=cv2.BORDER_CONSTANT).astype(np.float32); a = o[..., 3:] / 255
        if shadow: q = cv2.resize(cv2.GaussianBlur(cv2.warpAffine(a[..., 0], np.float32([[0.25, 0, -4 * z], [0, 0.25, 5 * z]]), (W // 4, H // 4)), (0, 0), 4.2 * z), (W, H)); bg = bg * (1 - shadow * q[..., None])
        return bg * (1 - a) + o[..., :3] * light
def stage(pic, W=1080, H=1920, blur=2.2, x=0.5, zoom=1.0):
    im = cv2.imread(pic); k = max(W / im.shape[1], H / im.shape[0]) * zoom; im = cv2.resize(im, None, fx=k, fy=k, interpolation=cv2.INTER_CUBIC); a, b = int((im.shape[1] - W) * x), int((im.shape[0] - H) * 0.5); im = im[b:b + H, a:a + W]; return (cv2.GaussianBlur(im, (0, 0), blur) if blur else im).astype(np.float32)
