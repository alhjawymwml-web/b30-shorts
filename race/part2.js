const C = createCanvas(W, H), x = C.getContext("2d");
const rr = (X, Y, w, h, r) => { x.beginPath(); x.moveTo(X + r, Y); x.arcTo(X + w, Y, X + w, Y + h, r); x.arcTo(X + w, Y + h, X, Y + h, r); x.arcTo(X, Y + h, X, Y, r); x.arcTo(X, Y, X + w, Y, r); x.closePath(); };
const dot = (X, Y, r, c) => { x.fillStyle = c; x.beginPath(); x.arc(X, Y, r, 0, 6.2832); x.fill(); };
const tx = (s, X, Y, z, c, ar) => { x.font = `${z}px Race`; x.textAlign = "center"; x.textBaseline = "middle"; x.direction = ar ? "rtl" : "ltr"; x.fillStyle = c; x.fillText(s, X, Y); };
const cr = rng(99), conf = Array.from({ length: 150 }, (_, i) => ({ a: cr() * 6.28, v: 3 + cr() * 8, c: TEAM[i % 6][2], r: cr() * 6 }));
const glow = new Float32Array(OBS.length), SH = "rgba(28,35,64,0.18)";
let cam = 0, hi = 0;
function frame(n) {
  for (let i = 0; i < glow.length; i++) glow[i] = Math.max(0, glow[i] - 0.07);
  while (hi < hits.length && hits[hi].n <= n) glow[hits[hi++].k] = 1;
  const p = pos[n], ys = [0, 1, 2, 3, 4, 5].map((i) => p[i * 2 + 1]);
  const to = Math.max(0, Math.min(END + 130 - VH, Math.max(...ys) - VH * 0.56));
  cam += (to - cam) * 0.09;
  x.setTransform(K, 0, 0, K, 0, -cam * K);
  for (let i = Math.floor(cam / 640); i * 640 < cam + VH; i++) {
    x.fillStyle = BG[i % 5]; x.fillRect(0, i * 640, WW, 641);
    for (let j = 0; j < 7; j++) dot((j * 137 + i * 60) % 400, i * 640 + j * 95 + 30, 22 + j * 5, "rgba(255,255,255,0.35)");
  }
  for (let a = 0; a < 20; a++) for (let b = 0; b < 2; b++) { x.fillStyle = (a + b) % 2 ? "#fff" : INK; x.fillRect(a * 20, END - 6 + b * 20, 20, 20); }
  OBS.forEach((o, k) => {
    if ((o.gate && n >= GATE) || o.y < cam - 160 || o.y > cam + VH + 160) return;
    x.save(); x.translate(o.x, o.y);
    if (o.r) {
      const r = o.r * (1 + glow[k] * 0.45);
      dot(2, 5, r, SH); dot(0, 0, r, o.c); if (glow[k] > 0.3) dot(0, 0, r * 0.7, "#fff");
    } else {
      x.rotate(o.a + o.sp * n);
      x.fillStyle = SH; rr(-o.w / 2 + 2, -o.h / 2 + 6, o.w, o.h, o.h / 2); x.fill();
      x.fillStyle = o.c; rr(-o.w / 2, -o.h / 2, o.w, o.h, o.h / 2); x.fill();
      if (o.sp) dot(0, 0, 4.5, "#fff");
    }
    x.restore();
  });
  for (let i = 0; i < 6; i++) for (let t = 14; t > 0; t--) {
    const q = pos[Math.max(0, n - t)]; x.globalAlpha = (14 - t) / 60;
    dot(q[i * 2], q[i * 2 + 1], 17 * (1 - t / 15), TEAM[i][2]);
  }
  x.globalAlpha = 1;
  const prev = pos[Math.max(0, n - 4)], lim = (v) => Math.max(-2, Math.min(2, v / 6));
  for (let i = 0; i < 6; i++) {
    const X = p[i * 2], Y = p[i * 2 + 1], dx = lim(X - prev[i * 2]), dy = lim(Y - prev[i * 2 + 1]);
    dot(X + 2, Y + 5, 17, SH); dot(X, Y, 17.5, "#fff"); dot(X, Y, 15.5, TEAM[i][2]);
    [-5.5, 5.5].forEach((s) => { dot(X + s, Y - 2, 5, "#fff"); dot(X + s + dx, Y - 2 + dy, 2.6, INK); });
  }
  if (n > win) {
    const t = n - win, g = (1 - 0.97 ** t) / 0.03;
    conf.forEach((c) => {
      x.save(); x.translate(200 + Math.cos(c.a) * c.v * g, END - 160 + Math.sin(c.a) * c.v * g + 0.025 * t * t);
      x.rotate(c.r + t * 0.15); x.globalAlpha = Math.max(0, 1 - t / 190); x.fillStyle = c.c; x.fillRect(-5, -3, 10, 6); x.restore();
    });
  }
  x.setTransform(K, 0, 0, K, 0, 0);
  if (n < GATE) {
    tx("PICK A COLOR!", 200, 78, 44, INK); tx("اختار لونك!", 200, 130, 34, "#E8384F", true);
    const u = (n % 43.4) / 43.4;
    tx(String(Math.max(1, 3 - Math.floor(n / 43.4))), 200, 440, 150 * (1.25 - 0.25 * Math.min(1, u * 4)), INK);
  } else if (n <= win) {
    const o = [0, 1, 2, 3, 4, 5].sort((a, b) => ys[b] - ys[a]).slice(0, 3);
    x.fillStyle = "rgba(28,35,64,0.88)"; rr(12, 44, 376, 44, 22); x.fill();
    o.forEach((b, i) => { const X = 34 + i * 125; dot(X, 66, 11, TEAM[b][2]); tx(String(i + 1), X, 67, 13, "#fff"); tx(TEAM[b][0], X + 54, 67, 16, "#fff"); });
  } else {
    const w = TEAM[order[0]], z = Math.min(1, (n - win) / 12), q = z * (1 + 0.25 * Math.sin(z * Math.PI));
    x.translate(200, 190); x.scale(q, q);
    x.fillStyle = "#fff"; rr(-176, -96, 352, 192, 34); x.fill();
    x.fillStyle = w[2]; rr(-168, -88, 336, 176, 28); x.fill();
    tx("WINNER", 0, -52, 24, "#fff"); tx(w[0], 0, -2, 60, "#fff"); tx("فاز " + w[1], 0, 54, 28, "#fff", true);
  }
}
// END_PART2
