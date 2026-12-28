"""Drawn 2D people for the bank: prep.py OUTDIR PICTURE.png...  cuts the person out of the plain grey wall (cut.py), keeps one clean piece with a smooth line, 1152x2048, saved as webp without loss of the line."""
import os, sys, cv2, numpy as np
sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), "..")); import cut
E = lambda n: cv2.getStructuringElement(cv2.MORPH_ELLIPSE, (n, n))
def clean(src, net):
    im = cut.cut(src, net); im = cv2.resize(im, (1152, 2048), interpolation=cv2.INTER_AREA); src = cv2.resize(src, (1152, 2048), interpolation=cv2.INTER_AREA); al = im[..., 3]
    m = cv2.morphologyEx((al > 120).astype(np.uint8), cv2.MORPH_OPEN, E(25)); _, l, st, _ = cv2.connectedComponentsWithStats(m); m = (l == 1 + np.argmax(st[1:, 4])).astype(np.uint8)
    m = cv2.dilate(m, E(11)) & (al > 90); m = cv2.morphologyEx(m.astype(np.uint8), cv2.MORPH_CLOSE, E(15)); full = m.copy(); c, h = cv2.findContours(m, cv2.RETR_CCOMP, cv2.CHAIN_APPROX_NONE); m = np.zeros_like(m); big = max((k for k in range(len(c)) if h[0][k][3] < 0), key=lambda k: cv2.contourArea(c[k])); cv2.drawContours(m, c, big, 1, -1)
    # a hole between arm and body stays open when the wall is really seen through it
    wall = np.median(src[:200, :200].reshape(-1, 3), 0); grey = (np.abs(src.astype(int) - wall).sum(2) < 60)
    for k in range(len(c)):
        if h[0][k][3] == big and cv2.contourArea(c[k]) > 900:
            q = np.zeros_like(m); cv2.drawContours(q, c, k, 1, -1)
            if grey[q > 0].mean() > .6: m[q > 0] = 0
    # a bit of wall left in the curls (upper third)
    n, l, st, _ = cv2.connectedComponentsWithStats((((np.abs(src.astype(int) - wall).sum(2) < 36) & (m > 0))[:700]).astype(np.uint8))
    for k in range(1, n):
        if 60 < st[k, 4] < 6000: q = cv2.dilate((l == k).astype(np.uint8), E(9)); m[:700][q > 0] = 0
    m = cv2.morphologyEx(m, cv2.MORPH_OPEN, E(13)); m = (cv2.GaussianBlur(m.astype(np.float32), (0, 0), 3.5) > .52).astype(np.uint8); core = cv2.erode(m, np.ones((9, 9))) > 0
    a = cv2.GaussianBlur(np.where(core, 255, al * m).astype(np.uint8), (3, 3), 0); return np.dstack([np.where(core[..., None], src, im[..., :3]), a])
if __name__ == "__main__":
    cv2.setNumThreads(1); net = cut.model(); os.makedirs(sys.argv[1], exist_ok=True)
    for f in sys.argv[2:]: cv2.imwrite(f"{sys.argv[1]}/{os.path.basename(f).replace('-big', '').rsplit('.', 1)[0]}.png", clean(cv2.imread(f), net)); print("PREP", f, flush=True)
