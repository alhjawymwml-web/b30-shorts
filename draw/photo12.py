"""f12: the bad photo goes onto the clerk's sheet and into the golden frame (the drawing model cannot draw one picture inside another). SC=... python3 draw/photo12.py (after photo12.js)"""
import cv2, numpy as np, os
S = os.environ["SC"]; P = cv2.imread(S + "/look/f1203m.png")
def save(im, name): cv2.imwrite(f"draw/pic/{name}.png", cv2.resize(im, (576, 1024), interpolation=cv2.INTER_AREA)); cv2.imwrite(f"draw/pic/{name}-hd.jpg", im, [1, 92])
def put(im, quad, crop, mul=False):
    w, h = crop.shape[1], crop.shape[0]; M = cv2.getPerspectiveTransform(np.float32([[0, 0], [w, 0], [w, h], [0, h]]), np.float32(quad)); a = cv2.warpPerspective(crop, M, im.shape[1::-1], flags=cv2.INTER_AREA); m = cv2.GaussianBlur(cv2.warpPerspective(np.ones((h, w), np.float32), M, im.shape[1::-1]), (0, 0), 1)[..., None]
    return (im * (1 - m) + a * m).astype(np.uint8)
save(P, "f12-03")
c = cv2.imread(S + "/hw35/vf12-01-7-big.png"); n, l, st, _ = cv2.connectedComponentsWithStats((c.min(2) > 244).astype(np.uint8)); i = max(range(1, n), key=lambda k: st[k, 4]); x, y, w, h, _ = st[i]; print("SHEET", x, y, w, h)
f = P[560:1500, 440:1360]; W = int(w * .8); H = int(W * f.shape[0] / f.shape[1]); X = x + (w - W) // 2; Y = y + int(h * .07)
c = put(c, [[X, Y], [X + W, Y], [X + W, Y + H], [X, Y + H]], cv2.copyMakeBorder(f, 14, 14, 14, 14, cv2.BORDER_CONSTANT, value=(10, 10, 10)))
save(c, "f12-01")
g = cv2.imread(S + "/hw35/vf12-09-7-big.png"); k = 1728 / 330; q = np.float32([[53, 222], [105, 204], [148, 318], [96, 340]]) * k; cv2.imwrite(S + "/look/frame.png", cv2.resize(g[900:2000, 0:1000], (500, 550)))
z = P[470:1570, 640:1160]
np.save(S + "/q12.npy", q); save(put(g, q, z), "f12-09")
