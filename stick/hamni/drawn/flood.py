"""Cuts a drawn person with ink lines out of a plain wall without any model: the wall is poured full from the edges (and from the points given by hand, for a gap between arm and head). flood.py OUT.png PICTURE [x,y ...]  points in the small picture (640 wide). Faster and cleaner than prep.py whenever the outline is closed."""
import sys, cv2, numpy as np
def cut(src, pts=(), tol=5):
    im = cv2.resize(src, (1152, 2048), interpolation=cv2.INTER_AREA); g = cv2.bilateralFilter(im, 7, 22, 5); h, w = g.shape[:2]; k = np.zeros((h + 2, w + 2), np.uint8); seeds = [(x, 2) for x in range(4, w, 60)] + [(x, y) for y in range(4, 1500, 40) for x in (2, w - 3)] + [(int(x * 1.8), int(y * 1.8)) for x, y in pts]
    wall = np.median(im[:160, :160].reshape(-1, 3), 0).astype(int)
    near = (np.abs(im.astype(int) - wall).sum(2) < 26).astype(np.uint8); near = cv2.erode(near, np.ones((5, 5), np.uint8)); yy, xx = np.nonzero(near)
    for i in range(len(seeds) - len(pts), len(seeds)): j = np.argmin((xx - seeds[i][0]) ** 2 + (yy - seeds[i][1]) ** 2); seeds[i] = (int(xx[j]), int(yy[j]))  # a point by hand jumps to the nearest bit of wall
    for i, s in enumerate(seeds):
        if k[s[1] + 1, s[0] + 1] or (i < len(seeds) - len(pts) and np.abs(g[s[1], s[0]].astype(int) - wall).sum() > 70): continue
        cv2.floodFill(g, k, s, 0, (tol,) * 3, (tol,) * 3, 4 | cv2.FLOODFILL_MASK_ONLY | (255 << 8))
    b = k[1:-1, 1:-1]; b = cv2.morphologyEx(b, cv2.MORPH_CLOSE, np.ones((5, 5), np.uint8)); m = (b == 0).astype(np.uint8); m = cv2.morphologyEx(m, cv2.MORPH_OPEN, cv2.getStructuringElement(cv2.MORPH_ELLIPSE, (9, 9))); _, l, st, _ = cv2.connectedComponentsWithStats(m); m = (l == 1 + np.argmax(st[1:, 4])).astype(np.uint8)
    n, l, st, _ = cv2.connectedComponentsWithStats(1 - m)
    for i in range(1, n):
        if st[i, 4] < 400: m[l == i] = 1
    q = ((np.abs(im.astype(int) - wall).sum(2) < 40) & (m > 0)).astype(np.uint8); q[620:] = 0; n, l, st, _ = cv2.connectedComponentsWithStats(q)  # a bit of wall left between the curls
    for i in range(1, n):
        if 40 < st[i, 4] < 6000: m[cv2.dilate((l == i).astype(np.uint8), np.ones((7, 7), np.uint8)) > 0] = 0
    a = cv2.GaussianBlur(cv2.erode(m, np.ones((3, 3), np.uint8)).astype(np.float32), (0, 0), 1.1); return np.dstack([im, (a * 255).astype(np.uint8)])
def gaps(src, a):  # what still looks like wall inside the person: size and place, to choose the points
    im = cv2.resize(src, (1152, 2048), interpolation=cv2.INTER_AREA); wall = np.median(im[:160, :160].reshape(-1, 3), 0).astype(int); q = ((np.abs(im.astype(int) - wall).sum(2) < 26) & (a > 0)).astype(np.uint8); n, l, st, c = cv2.connectedComponentsWithStats(cv2.erode(q, np.ones((3, 3), np.uint8)))
    return sorted([(int(st[i, 4]), round(c[i][0] / 1.8), round(c[i][1] / 1.8)) for i in range(1, n) if st[i, 4] > 150], reverse=True)[:9]
if __name__ == "__main__":
    s = cv2.imread(sys.argv[2]); r = cut(s, [tuple(map(float, q.split(","))) for q in sys.argv[3:]]); print("GAPS", sys.argv[1].split("/")[-1], gaps(s, r[..., 3])); cv2.imwrite(sys.argv[1], r)
