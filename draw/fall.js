// The end of f11: three smiling men walk to an open hole and fall into it, one after the other; then only their eyes are open down there. node draw/fall.js draw/f11.json SHOT t.json OUT.mp4   Pictures from draw/fall.py. In the shot: "word": the word at which the first one falls.
const fs = require("fs"), { spawn } = require("child_process"), { createCanvas, loadImage } = require("@napi-rs/canvas");
const [, , EP, N, TJ, OUT] = process.argv, d = JSON.parse(fs.readFileSync(EP)), tm = JSON.parse(fs.readFileSync(TJ)), s = d.shots.find((q) => q.n === +N), F = tm.fps || 24, W = 1080, H = 1920, n = Math.round((s.to - s.from) * F), K = 1.2;
const cl = (v) => Math.max(0, Math.min(1, v)), ease = (v) => { v = cl(v); return v * v * (3 - 2 * v); }, INK = "#17110f", fall = tm.words.find((w) => w.t >= s.from - .05 && w.w.includes(s.word)).t - s.from;
const HOLE = [452, 1330, 302, 92], MEN = [[1, 452, 480, 0], [0, 372, 187, 0.42], [2, 532, 745, 0.84]];  // picture, where it falls, where it stands, how much later (900 x 1600)
(async () => {
  const bg = await loadImage("draw/pic/f11-13-bg.jpg"), men = await Promise.all([1, 2, 3].map((i) => loadImage(`draw/pic/f11-13-m${i}.png`))), c = createCanvas(W, H), x = c.getContext("2d"); x.lineJoin = x.lineCap = "round";
  const ff = process.env.STILLS ? null : spawn("ffmpeg", ["-v", "error", "-y", "-f", "image2pipe", "-c:v", "mjpeg", "-r", F, "-i", "-", "-c:v", "libx264", "-crf", "14", "-pix_fmt", "yuv420p", OUT], { stdio: ["pipe", "inherit", "inherit"] });
  const draw = (T) => {
    const hit = MEN.reduce((u, m) => u + Math.max(0, 1 - Math.abs(T - fall - m[3] - 0.62) / 0.12), 0), z = 1 + 0.05 * ease(T / 4); x.setTransform(1, 0, 0, 1, 0, 0); x.translate(540, 1400 + 9 * hit); x.scale(z, z); x.translate(-540, -1400); x.drawImage(bg, 0, 0); x.scale(K, K);
    const order = [...MEN].sort((a, b) => b[3] - a[3]);  // who falls first stands in front
    for (const [i, X1, X0, later] of order) {
      const t = T - fall - later, near = cl(T / (fall + later)), ph = T * 9 + i * 2.1, u = cl(t / 0.62); if (t >= 0.66) continue;
      const step = t < 0 ? 1 : 1 - cl(t / 0.12), sc = 0.93 + 0.07 * near, dy = -9 * Math.abs(Math.sin(ph)) * step + (t > 0 ? -70 * Math.sin(Math.PI * cl(t / 0.26)) * (t < 0.26 ? 1 : 0) + (t > 0.2 ? 1150 * ((t - 0.2) / 0.46) ** 2 : 0) : 0), dx = (X1 - X0) * ease(t / 0.3), a = 0.028 * Math.sin(ph) * step + (t > 0 ? 0.10 * Math.sin(t * 26) * (1 - u) : 0);
      if (t < 0.1) { x.fillStyle = "rgba(20,22,30,0.28)"; x.beginPath(); x.ellipse(X0, 1148, 118 * sc, 30, 0, 0, 7); x.fill(); }
      x.save(); if (t > 0.18) { x.beginPath(); x.moveTo(-50, -50); x.lineTo(950, -50); x.lineTo(950, HOLE[1]); x.lineTo(HOLE[0] + HOLE[2], HOLE[1]); x.ellipse(HOLE[0], HOLE[1], HOLE[2], HOLE[3], 0, 0, Math.PI); x.lineTo(-50, HOLE[1]); x.closePath(); x.clip(); }
      x.translate(X0 + dx, 1160 + dy); x.rotate(a); x.scale(sc, sc); x.translate(-X0, -1160); x.drawImage(men[i], 0, 0, 900, 1600); x.restore();
    }
    for (const [i, X1, , later] of MEN) { const t = T - fall - later - 0.66; if (t > 0 && t < 0.55) { const g = ease(t / 0.4), al = 1 - ease((t - 0.25) / 0.3), pf = [[-95, 0, 34], [-52, -34, 42], [0, -54, 48], [54, -32, 42], [98, 2, 32], [0, -8, 46]]; x.save(); x.globalAlpha = al; for (const [c2, e] of [[INK, 4], ["#d9d3c7", 0]]) { x.fillStyle = c2; for (const [a, b, r] of pf) { x.beginPath(); x.arc(X1 + a * (0.5 + 0.8 * g), 1290 + b * (0.4 + 1.5 * g), r * (0.55 + 0.6 * g) + e, 0, 7); x.fill(); } } x.restore(); }
      if (t > 0.45) { const o = ease((t - 0.45) / 0.12), X = 452 + (X1 - 452) * 2.05, bl = ((T * 0.9 + i * 0.37) % 1) < 0.09, lk = 5 * Math.sin(T * 2.6 + i * 1.4); for (const k of [-1, 1]) { x.fillStyle = "#fff"; if (bl) { x.strokeStyle = "#fff"; x.lineWidth = 5; x.beginPath(); x.moveTo(X + k * 33 - 23, 1362); x.lineTo(X + k * 33 + 23, 1362); x.stroke(); continue; } x.beginPath(); x.ellipse(X + k * 33, 1360, 30, 32 * o, 0, 0, 7); x.fill(); x.fillStyle = INK; x.beginPath(); x.ellipse(X + k * 33 + lk, 1360, 11, 12 * o, 0, 0, 7); x.fill(); } } }
  };
  if (!ff) { for (const t of process.env.STILLS.split(",")) { draw(+t); fs.writeFileSync(`${OUT}-${t}.jpg`, c.toBuffer("image/jpeg", 88)); } return; }
  for (let i = 0; i < n; i++) { draw(i / F); if (!ff.stdin.write(c.toBuffer("image/jpeg", 95))) await new Promise((r) => ff.stdin.once("drain", r)); }
  ff.stdin.end(); ff.on("close", (q) => console.log("FALL", s.n, n, "pictures", q));
})();
