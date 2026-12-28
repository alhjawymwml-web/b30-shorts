"""Puts a drawn person from a plain wall into another room: python3 draw/room.py draw/pic/f04-02 [...]   -> draw/pic/f04-02-room.png and -room-hd.jpg
The wall is one flat colour, so the colour itself cuts the person out (no model): filled from the edges down to the desk, holes between arm and body too. The room = the golden curtains of draw/guest.js, so that both persons sit in the same hall."""
import sys, cv2, numpy as np


def room(w, h):
    k = w / 1080; o = np.full((h, w, 3), (162, 205, 227), np.uint8)
    for i in range(-1, 12):
        for x, b, c in ((14, 46, (133, 185, 211)), (84, 12, (189, 223, 240))): cv2.rectangle(o, (int((i * 118 + x) * k), 0), (int((i * 118 + x + b) * k), h), c, -1)
    return o


for p in sys.argv[1:]:
    for a, b in ((p + ".png", p + "-room.png"), (p + "-hd.jpg", p + "-room-hd.jpg")):
        im = cv2.imread(a); h, w = im.shape[:2]; hsv = cv2.cvtColor(im, cv2.COLOR_BGR2HSV); brown = ((hsv[..., 0] < 20) & (hsv[..., 1] > 90) & (hsv[..., 2] < 190)).mean(1)
        y = next(i for i in range(h // 2, h) if brown[i:i + h // 70].mean() > 0.6); m = np.zeros((h + 2, w + 2), np.uint8)
        for q in ((4, 4), (w - 5, 4), (4, y - h // 90), (w - 5, y - h // 90), (w // 2, 4)): cv2.floodFill(im.copy(), m, q, 0, (9,) * 3, (9,) * 3, 4 | (255 << 8) | cv2.FLOODFILL_MASK_ONLY)
        bg = m[1:-1, 1:-1] > 0; med = np.median(im[bg], 0); bg |= np.abs(im.astype(int) - med).sum(2) < 44; bg[y + h // 60:] = False
        g = cv2.morphologyEx(bg.astype(np.uint8), cv2.MORPH_CLOSE, np.ones((3, 3), np.uint8)); g = cv2.dilate(g, np.ones((3, 3), np.uint8)); g[y + h // 60:] = 0; g = cv2.GaussianBlur(g.astype(np.float32), (0, 0), w / 1000)[..., None]
        cv2.imwrite(b, (im * (1 - g) + room(w, h) * g).astype(np.uint8), [cv2.IMWRITE_JPEG_QUALITY, 93]); print("ROOM", b, y)
