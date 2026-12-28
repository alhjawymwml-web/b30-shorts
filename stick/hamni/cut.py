#!/usr/bin/env python3
"""Cuts a drawn felt puppet out of its plain background: cut.py IN.png OUT.png  (free model isnet-general-use, Apache 2.0, 170 MB, fetched once into models/)."""
import os, subprocess, sys, cv2, numpy as np
URL = "https://github.com/danielgatis/rembg/releases/download/v0.0.0/isnet-general-use.onnx"
def model():
    f = os.environ.get("ISNET", "models/isnet.onnx")
    if not os.path.exists(f): os.makedirs(os.path.dirname(f) or ".", exist_ok=True); subprocess.run(["curl", "-sSfL", "--retry", "5", "-o", f, URL], check=True)
    import onnxruntime as o; return o.InferenceSession(f, providers=["CPUExecutionProvider"])
def cut(im, net):
    h, w = im.shape[:2]; a = cv2.resize(im, (1024, 1024), interpolation=cv2.INTER_AREA)[:, :, ::-1].astype(np.float32) / 255 - 0.5
    m = net.run(None, {net.get_inputs()[0].name: a.transpose(2, 0, 1)[None].astype(np.float32)})[0][0, 0]; m = (m - m.min()) / (m.max() - m.min() + 1e-6); m = cv2.resize(m, (w, h), interpolation=cv2.INTER_CUBIC).clip(0, 1)
    # the background is plain, so near the edge the colour itself says how much cloth there is (thin hair)
    bg = np.median(im[m < 0.02].reshape(-1, 3), 0) if (m < 0.02).any() else np.array([200, 200, 200.]); lo = cv2.GaussianBlur(np.where(m[..., None] < 0.03, im, bg).astype(np.float32), (0, 0), w / 25); f = im.astype(np.float32)
    # near the edge: F = cloth colour from further inside, B = background; how far the pixel is on the way from B to F is how much cloth there is (thin hair, no old background shining through)
    r = max(2, w // 260); K = lambda n: cv2.getStructuringElement(cv2.MORPH_ELLIPSE, (2 * n + 1, 2 * n + 1)); hard = (m > 0.5).astype(np.uint8); inner = cv2.erode(hard, K(2 * r)); far = np.abs(f - lo).sum(2) > 90; band = (cv2.dilate(hard, K(6 * r)) > 0) & (inner == 0)
    s = ((inner > 0) | (hard > 0) & (np.abs(f - lo).sum(2) > 260)).astype(np.float32); F = f.copy(); todo = band.copy(); num = f * s[..., None]
    for q in (r, 2.5 * r, 6 * r, 16 * r): n = cv2.GaussianBlur(num, (0, 0), q); e = cv2.GaussianBlur(s, (0, 0), q); ok = todo & (e > 0.06); F[ok] = n[ok] / e[ok][:, None]; todo &= ~ok
    d = F - lo; c = ((f - lo) * d).sum(2) / np.maximum((d * d).sum(2), 1); sure = ((np.abs(d).sum(2) - 230) / 160).clip(0, 1); a = np.where(todo, 0, np.where(band, c.clip(0, 1) * sure + m * (1 - sure), m));  # light cloth on a light wall: the model decides, dark hair: the colour decides
    a = np.where(m < 0.004, np.minimum(a, 0.0), a); a = ((a - 0.12) / 0.80).clip(0, 1)
    t = (a[..., None] ** 3) * (~(band & ~(s > 0)))[..., None] + (band & ~(s > 0))[..., None] * a[..., None] ** 6; out = f * t + F * (1 - t)
    return np.dstack([out.clip(0, 255), a * 255]).astype(np.uint8)
if __name__ == "__main__":
    cv2.imwrite(sys.argv[2], cut(cv2.imread(sys.argv[1]), model())); print("CUT", sys.argv[2])
