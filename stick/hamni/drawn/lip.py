"""Hamni 8: the drawing model leaves out his moustache whenever he sits beside the thieves (3 of 3 tries), so it is drawn by code. python3 lip.py IN OUT [X Y of the face box] (bank/thieves.jpg, 1512x2688; shelf.jpg of Hamni 11: 683 216)"""
import cv2, numpy as np, sys
im = cv2.imread(sys.argv[1]); k = 8; X, Y, W, H = (int(sys.argv[3]) if len(sys.argv) > 3 else 635), (int(sys.argv[4]) if len(sys.argv) > 4 else 1344), 272, 376  # the face; points below are in a four times larger view of it
def curve(p, n=24):
    p = np.float32(p); o = []
    for i in range(0, len(p) - 1, 3):
        a, b, c, d = p[i:i + 4]; t = np.linspace(0, 1, n)[:, None]; o.append((1 - t) ** 3 * a + 3 * (1 - t) ** 2 * t * b + 3 * (1 - t) * t * t * c + t ** 3 * d)
    return np.concatenate(o)
P = curve([(322, 938), (290, 928), (245, 952), (212, 1000), (250, 994), (295, 992), (328, 976), (375, 994), (440, 1000), (492, 990), (450, 940), (385, 922), (322, 938)])
m = np.zeros((H * k, W * k), np.uint8); cv2.fillPoly(m, [(P * k / 4).astype(np.int32)], 255); m = cv2.resize(m, (W, H), interpolation=cv2.INTER_AREA)[..., None] / 255.
r = im[Y:Y + H, X:X + W]; im[Y:Y + H, X:X + W] = (r * (1 - m) + np.array([12, 10, 14]) * m).astype(np.uint8); cv2.imwrite(sys.argv[2], im, [1, 90]); print("LIP_OK")
