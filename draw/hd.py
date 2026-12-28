"""A drawing made big with clean lines, and a mark written on a sheet in it: hd.py IN.png OUTNAME [text X Y SIZE ANGLE]   -> OUTNAME.png (same size as before) and OUTNAME-hd.jpg (twice as big). X, Y, SIZE in pixels of the small picture. FONT = a bold font.
Clean lines: four times bigger, then seven passes that push every pixel to its darker or lighter neighbour (a shock filter)."""
import os, sys
import cv2, numpy as np
from PIL import Image, ImageDraw, ImageFont
src, out, *w = sys.argv[1:]; i = cv2.imread(src); H, W = i.shape[:2]; b = cv2.resize(i, None, fx=4, fy=4, interpolation=cv2.INTER_CUBIC); k = np.ones((3, 3), np.uint8)
for _ in range(7):
    g = cv2.GaussianBlur(cv2.cvtColor(b, cv2.COLOR_BGR2GRAY).astype(np.float32), (0, 0), 2.2); l = cv2.Laplacian(g, cv2.CV_32F, ksize=5)[..., None]; b = np.where(l > 0, cv2.erode(b, k), np.where(l < 0, cv2.dilate(b, k), b))
b = cv2.GaussianBlur(b, (0, 0), 1)
while w:
    t, x, y, s, a = w[0], *map(float, w[1:5]); w = w[5:]; T = Image.new("L", (W * 4, H * 4)); d = ImageDraw.Draw(T); f = ImageFont.truetype(os.environ["FONT"], int(s * 4)); d.text((x * 4, y * 4), t, font=f, fill=255, anchor="mm"); L, U, R, D = d.textbbox((x * 4, y * 4), t, font=f, anchor="mm")
    d.line([(L, D + s * .5), (R + s * .3, D + s * .38)], fill=255, width=int(s * .28)); m = np.asarray(T.rotate(a, center=(x * 4, y * 4), resample=Image.BICUBIC), np.float32)[..., None] / 255
    b = (b * (1 - m) + np.float32([38, 32, 200]) * m * (b.astype(np.float32).mean(2, keepdims=True) / 255) + b * 0).clip(0, 255).astype(np.uint8)
cv2.imwrite(out + "-hd.jpg", cv2.resize(b, (W * 2, H * 2), interpolation=cv2.INTER_AREA), [1, 90]); cv2.imwrite(out + ".png", cv2.resize(b, (W, H), interpolation=cv2.INTER_AREA))
