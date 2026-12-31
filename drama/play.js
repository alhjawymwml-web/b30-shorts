// Ball dramas for Who Wins?: the stage. Balls with flags, hats, props, a relief map, captions, camera. A story file (d01.js) only says what happens.
// node drama/d01.js drama/d01.json t.json audio.wav OUT.mp4     (STILLS=0.5,3.2 writes pictures instead, SCALE=0.5 is a quick preview)
// Needs in NODE_PATH: @napi-rs/canvas, flag-icons, @lobehub/fluent-emoji-flat (MIT). Map: Natural Earth (public domain). Font: bold.ttf (FONT=path).
const { createCanvas, loadImage, GlobalFonts, Path2D } = require("@napi-rs/canvas"), fs = require("fs"), path = require("path"), { spawn } = require("child_process");
const WIDE = !!process.env.WIDE, W = WIDE ? 1920 : 1080, H = WIDE ? 1080 : 1920, MX = W / 2, MY = H / 2, INK = "#0d0a12", GOLD = "#FFD93B", TAU = 6.283185;
// The owner's fixed rule: no flag with the name of God or a religious text, anywhere. Such a country is a plain ball with its name.
const NO_FLAG = ["iq", "sa", "ir", "af", "bn", "sv", "do"];
const clamp = (v, a = 0, b = 1) => Math.max(a, Math.min(b, v)), mix = (a, b, k) => a + (b - a) * k, ease = (t) => { t = clamp(t); return t * t * (3 - 2 * t); }, out = (t) => 1 - (1 - clamp(t)) ** 3, inn = (t) => clamp(t) ** 3;
const back = (t, c = 1.9) => { t = clamp(t); return 1 + (c + 1) * (t - 1) ** 3 + c * (t - 1) ** 2; }, wob = (t, f = 22, d = 7) => (t < 0 ? 0 : Math.sin(t * f) * Math.exp(-t * d)), hash = (n) => { const s = Math.sin(n * 127.1 + 11.7) * 43758.5453; return s - Math.floor(s); };
const K = +(process.env.SCALE || 1), C = createCanvas(W * K, H * K), x = C.getContext("2d");
const still = (c) => loadImage(c.toBuffer("image/png")); // a canvas drawn into another one again and again eats the memory, a picture does not
const S = { cx: MX, cy: MY, z: 1, a: 0, T: 0 }, SKIN = {}, SPR = {}; let MAP, LAND, VIEW, MARK, EP, TL;

// ---- the map: a plate in Web Mercator, 78 north to 58 south
const PW = 8192, PS = PW / TAU, PT = Math.log(Math.tan(Math.PI / 4 + (78 * Math.PI) / 360)), plate = (lo, la) => [((lo + 180) / 360) * PW, (PT - Math.log(Math.tan(Math.PI / 4 + (la * Math.PI) / 360))) * PS];
const onStage = (lo, la) => { const [a, b] = plate(lo, la), [c, d] = plate(VIEW[0], VIEW[1]), k = W / ((VIEW[2] / 360) * PW); return [MX + (a - c) * k, MY + (b - d) * k]; };
function cam(cx, cy, z, o = {}) { // the middle of the action stands a little above the middle of the picture: below it are the captions
  cy += o.dy ?? (WIDE ? 40 : 125); z *= 1 + 0.075 * Math.exp(-S.u * 13); // each cut comes with a small push
  Object.assign(S, { cx, cy, z, a: o.a || 0 }); const sh = o.sh || 0, T = S.T, dx = Math.sin(T * 71) * sh, dy = Math.cos(T * 83) * sh;
  x.setTransform(K, 0, 0, K, 0, 0); x.translate(MX + dx, MY + dy); x.rotate(S.a); x.scale(z, z); x.translate(-cx, -cy);
  const [px, py] = plate(VIEW[0], VIEW[1]), k = W / ((VIEW[2] / 360) * PW), m = 1.12, w = (W / z) * m, h = (H / z) * m, X = cx - w / 2, Y = cy - h / 2;
  x.fillStyle = "#0b1c36"; x.fillRect(X - 200, Y - 200, w + 400, h + 400); const sx = px + (X - MX) / k, sy = py + (Y - MY) / k; x.imageSmoothingQuality = "medium"; x.drawImage(MAP, sx, sy, w / k, h / k, X, Y, w, h); if (sx + w / k > PW) x.drawImage(MAP, sx - PW, sy, w / k, h / k, X, Y, w, h); // over the date line
  x.fillStyle = "rgba(8,6,20,0.20)"; x.fillRect(X, Y, w, h);
  for (const m of MARK) if (m.x1 > X - 50 && m.x0 < X + w + 50 && m.y1 > Y - 50 && m.y0 < Y + h + 50) { x.fillStyle = m.col + "38"; x.fill(m.path); x.lineJoin = "round"; x.strokeStyle = "rgba(255,255,255,0.8)"; x.lineWidth = 4 / Math.sqrt(z); x.stroke(m.path); }
  if (o.dim) { x.fillStyle = `rgba(6,4,14,${o.dim})`; x.fillRect(X - 200, Y - 200, w + 400, h + 400); }
}
const screen = (f) => { x.save(); x.setTransform(K, 0, 0, K, 0, 0); f(); x.restore(); };

// ---- sprites
const svg = (code, swap = {}, px = 512) => { let s = fs.readFileSync(require.resolve(`@lobehub/fluent-emoji-flat/assets/${code}.svg`), "utf8").replace(/width="[^"]*"/, `width="${px}"`).replace(/height="[^"]*"/, `height="${px}"`); for (const [a, b] of Object.entries(swap)) s = b === null ? s.replace(new RegExp(`<path[^>]*fill="${a}"[^>]*/>`, "g"), "") : s.replaceAll(a, b); return loadImage(Buffer.from(s)); };
function sticker(img, line = 13, S0 = 460) { // a black line around the picture, like everything else here
  const n = S0 + 60, c = createCanvas(n, n), g = c.getContext("2d"), d = createCanvas(n, n), q = d.getContext("2d"); q.drawImage(img, 30, 30, S0, S0); q.globalCompositeOperation = "source-in"; q.fillStyle = INK; q.fillRect(0, 0, n, n);
  for (let k = 0; k < 28; k++) g.drawImage(d, Math.cos((k / 28) * TAU) * line, Math.sin((k / 28) * TAU) * line); g.drawImage(img, 30, 30, S0, S0); return c;
}
const prop = (name, X, Y, size, a = 0, al = 1) => { const c = SPR[name]; if (!c) throw new Error("NO PROP " + name); x.save(); x.translate(X, Y); x.rotate(a); if (al < 1) x.globalAlpha = al; x.drawImage(c, (-size * c.width) / 920, (-size * c.height) / 920, (size * c.width) / 460, (size * c.height) / 460); x.restore(); };

// ---- balls
const ring = (g, r, seed, w = 1.03, h = 0.975) => { g.beginPath(); for (let k = 0; k <= 80; k++) { const a = (k / 80) * TAU, q = r * (1 + 0.009 * Math.sin(3 * a + seed) + 0.006 * Math.sin(5 * a + seed * 2.1)); g[k ? "lineTo" : "moveTo"](Math.cos(a) * q * w, Math.sin(a) * q * h); } g.closePath(); };
async function skin(id, o) {
  if (!o.text && NO_FLAG.includes(o.flag)) throw new Error("FORBIDDEN FLAG " + o.flag);
  const n = 800, r = 340, c = createCanvas(n, n), g = c.getContext("2d"), seed = id.charCodeAt(0) + id.charCodeAt(1) * 1.7; g.translate(n / 2, n / 2); g.save(); ring(g, r, seed); g.clip();
  if (o.text) { g.fillStyle = o.color; g.fillRect(-n, -n, 2 * n, 2 * n); g.fillStyle = "#fff"; g.textAlign = "center"; g.font = "120px Race"; g.fillText(o.text, 0, 250); }
  else { const f = fs.readFileSync(require.resolve(`flag-icons/flags/1x1/${o.flag}.svg`), "utf8"), im = await loadImage(Buffer.from(f.replace(/<svg /, '<svg width="760" height="760" '))); if (!im.width) throw new Error("FLAG " + o.flag); g.drawImage(im, -r * 1.05, -r * 1.05, r * 2.1, r * 2.1); }
  let q = g.createRadialGradient(-r * 0.35, -r * 0.45, r * 0.1, 0, 0, r * 1.08); q.addColorStop(0, "rgba(255,255,255,0.34)"); q.addColorStop(0.35, "rgba(255,255,255,0.05)"); q.addColorStop(0.7, "rgba(10,0,30,0.05)"); q.addColorStop(1, "rgba(10,0,30,0.52)"); g.fillStyle = q; g.fillRect(-n, -n, 2 * n, 2 * n); g.restore();
  ring(g, r, seed); g.lineWidth = 25; g.lineJoin = "round"; g.strokeStyle = INK; g.stroke(); SKIN[id] = { c: await still(c), r, seed, ...o };
}
let SH = createCanvas(300, 300); { const g = SH.getContext("2d"), q = g.createRadialGradient(150, 150, 20, 150, 150, 150); q.addColorStop(0, "rgba(4,2,12,0.62)"); q.addColorStop(0.6, "rgba(4,2,12,0.42)"); q.addColorStop(1, "rgba(4,2,12,0)"); g.fillStyle = q; g.fillRect(0, 0, 300, 300); }
const shadow = (X, Y, rx, ry = rx, al = 1) => { x.save(); x.globalAlpha *= al; x.drawImage(SH, X - rx, Y - ry, 2 * rx, 2 * ry); x.restore(); };
// eyes: width, height, how far the upper lid comes down, its slope (+ = angry), the lower lid, arc (1 = happy, -1 = asleep)
const EYE = { calm: [0.19, 0.27, 0.08, 0, 0, 0], flat: [0.2, 0.26, 0.5, 0, 0, 0], angry: [0.215, 0.27, 0.4, 0.55, 0, 0], rage: [0.235, 0.29, 0.34, 0.8, 0, 0], smug: [0.2, 0.25, 0.52, -0.14, 0, 0], sly: [0.21, 0.25, 0.46, 0.25, 0.14, 0], shock: [0.235, 0.35, 0, 0, 0, 0], tiny: [0.12, 0.16, 0, 0, 0, 0], worry: [0.185, 0.27, 0.12, -0.4, 0, 0], sad: [0.195, 0.27, 0.3, -0.6, 0, 0], cry: [0.2, 0.26, 0.36, -0.7, 0, 0], happy: [0.2, 0.2, 0, 0, 0, 1], asleep: [0.2, 0.12, 0, 0, 0, -1] };
const feel = (u, list) => { let i = list.length - 1; while (i > 0 && u < list[i][0]) i--; const d = u - list[i][0], n = list[i + 1] ? list[i + 1][0] - u : 9; return { m: list[i][1], shut: i && d < 0.07 ? 1 - d / 0.07 : n < 0.05 ? 1 - n / 0.05 : 0 }; };
function ball(id, X, Y, r, o = {}) {
  const s = SKIN[id], T = S.T, v = o.talk || 0, f = typeof o.mood === "object" ? o.mood : { m: o.mood || "calm", shut: 0 }, m = EYE[f.m]; if (!m) throw new Error("MOOD " + f.m);
  const q = (o.q || 0) + 0.012 * Math.sin(T * 3.1 + s.seed) - 0.07 * v, a = (o.a || 0) + Math.sin(T * 17 + s.seed) * 0.035 * v, jx = f.m === "shock" || f.m === "rage" ? Math.sin(T * 60 + s.seed) * r * 0.012 : 0, look = o.look || [0, 0];
  if (o.ground !== false) shadow(X + r * 0.08, Y + r * (0.98 + (o.lift || 0) * 0.5), r * 1.15 * (1 - clamp(o.lift || 0) * 0.4), r * 0.34, 1 - clamp(o.lift || 0) * 0.5);
  x.save(); if (o.al !== undefined) x.globalAlpha = o.al; x.translate(X + jx, Y - r * 0.13 * v + r * q * 0.9); x.rotate(a); x.scale(1 + q * 0.75, 1 - q); const c = s.c, n = (c.width * r) / s.r; x.drawImage(c, -n / 2, -n / 2, n, n); x.scale(r, r);
  const lw = 0.052, ex = 0.27, dx = look[0] * 0.2, dy = -0.04 + look[1] * 0.18, bl = (T + s.seed * 1.7) % 3.3, blink = bl < 0.13 && T > 0.4 && !m[5] && f.m !== "shock" ? Math.sin((bl / 0.13) * Math.PI) : 0, shut = Math.max(blink, f.shut);
  x.strokeStyle = INK; x.lineJoin = x.lineCap = "round";
  for (const e of o.noeyes ? [] : [-1, 1]) {
    x.save(); x.translate(e * ex * (1 - 0.12 * Math.abs(look[0])) + dx, dy); const [rx, ry0, tc, ts, bc, arc] = m, ry = ry0 * (1 - 0.92 * shut);
    if (arc) { x.lineWidth = lw * 1.55; x.beginPath(); if (arc > 0) x.ellipse(0, ry * 0.5, rx, ry * 1.15, 0, Math.PI * 1.06, Math.PI * 1.94); else x.ellipse(0, -ry * 0.4, rx, ry, 0, Math.PI * 0.08, Math.PI * 0.92); x.stroke(); }
    else {
      const y0 = -ry + 2 * ry * tc, lid = (X0) => y0 + ts * (-e * X0) * (1 - shut); x.beginPath();
      for (let i = 0; i <= 48; i++) { const w = (i / 48) * TAU, X0 = Math.cos(w) * rx, b = Math.sqrt(Math.max(0, 1 - (X0 / rx) ** 2)) * ry; let Y0 = Math.sin(w) * ry; if (tc || ts) Y0 = Math.min(Math.max(Y0, lid(X0)), b); if (bc) Y0 = Math.min(Y0, ry - 2 * ry * bc); x[i ? "lineTo" : "moveTo"](X0, Y0); }
      x.closePath(); x.fillStyle = "#fff"; x.fill(); x.lineWidth = lw; x.stroke();
      if (tc > 0.2 && !shut) { x.lineWidth = lw * 1.75; x.beginPath(); let on = 0; for (let i = -10; i <= 10; i++) { const X0 = (i / 10) * rx, b = Math.sqrt(Math.max(0, 1 - (X0 / rx) ** 2)) * ry, Y0 = lid(X0); if (Y0 > -b && Y0 < b) { x[on ? "lineTo" : "moveTo"](X0, Y0); on = 1; } } x.stroke(); }
    }
    if (f.m === "shock") { x.lineWidth = lw * 0.7; for (const k of [0, 1]) { x.beginPath(); x.ellipse(0, 0, rx * (1.42 + k * 0.32), ry * (1.1 + k * 0.1), 0, e > 0 ? -0.5 : Math.PI - 0.5, e > 0 ? 0.5 : Math.PI + 0.5); x.stroke(); } }
    x.restore();
  }
  if (f.m === "rage") { x.lineWidth = lw * 0.8; for (const e of [-1, 1]) { x.beginPath(); x.moveTo(dx + e * 0.05, dy - 0.38); x.lineTo(dx + e * 0.1, dy - 0.27); x.stroke(); } }
  if (s.eye && o.eye !== false) s.eye(x, dx, dy, ex, o);
  if (s.hat && o.hat !== false) { x.save(); if (o.hat) { x.translate(o.hat[0], o.hat[1]); x.rotate(o.hat[2] || 0); } HAT[s.hat](x); x.restore(); }
  const drop = (X0, Y0, z) => { x.fillStyle = "#79dcff"; x.lineWidth = lw * 0.6; x.beginPath(); x.moveTo(X0, Y0 - z * 1.6); x.quadraticCurveTo(X0 + z * 1.2, Y0 + z * 0.2, X0, Y0 + z); x.quadraticCurveTo(X0 - z * 1.2, Y0 + z * 0.2, X0, Y0 - z * 1.6); x.fill(); x.stroke(); };
  if (f.m === "worry" || o.sweat) { const u = (T * 0.9 + s.seed) % 1; drop(0.72 + 0.05 * u, -0.5 + u * 0.5, 0.075 * (1 - u * 0.3)); }
  if (f.m === "cry" || o.tears) for (const e of [-1, 1]) for (const k of [0, 0.33, 0.66]) { const u = (T * 1.6 + k + (e > 0 ? 0.15 : 0)) % 1; drop(dx + e * (0.34 + 0.55 * u), dy + 0.2 - 0.35 * Math.sin(u * 2.2) + 0.95 * u * u, 0.07 * (1 - 0.35 * u)); }
  x.restore();
}
const hand = (id, X, Y, r) => { x.fillStyle = SKIN[id].hand || "#fff"; x.strokeStyle = INK; x.lineWidth = r * 0.3; x.beginPath(); x.arc(X, Y, r, 0, TAU); x.fill(); x.stroke(); const q = x.createRadialGradient(X - r * 0.3, Y - r * 0.4, r * 0.1, X, Y, r); q.addColorStop(0, "rgba(255,255,255,0.45)"); q.addColorStop(1, "rgba(10,0,30,0.25)"); x.fillStyle = q; x.beginPath(); x.arc(X, Y, r * 0.86, 0, TAU); x.fill(); };
const E = (g, X, Y, a, b, c, line = 0.05) => { g.beginPath(); g.ellipse(X, Y, a, b, 0, 0, TAU); g.fillStyle = c; g.fill(); if (line) { g.lineWidth = line; g.strokeStyle = INK; g.stroke(); } };
const poly = (g, d, c, line = 0.05) => { g.beginPath(); d.forEach((p, i) => (i ? (p.length === 6 ? g.bezierCurveTo(...p) : p.length === 4 ? g.quadraticCurveTo(...p) : g.lineTo(...p)) : g.moveTo(...p))); g.closePath(); g.fillStyle = c; g.fill(); if (line) { g.lineWidth = line; g.lineJoin = "round"; g.strokeStyle = INK; g.stroke(); } };
const HAT = { // in sizes of the ball
  sombrero(g) {
    poly(g, [[-1.42, -0.86], [-1.2, -0.42, 0, -0.34], [1.2, -0.42, 1.42, -0.86], [0.9, -0.74, 0, -0.76], [-0.9, -0.74, -1.42, -0.86]], "#DDA23A", 0.055); E(g, 0, -0.74, 0.62, 0.13, "#8f5f1c", 0);
    for (let k = -5; k <= 5; k++) { const X = k * 0.21, Y = -0.475 - 0.017 * k * k; g.fillStyle = k % 2 ? "#C8202F" : "#0E8A4A"; g.beginPath(); g.moveTo(X - 0.085, Y - 0.05); g.lineTo(X + 0.085, Y - 0.05); g.lineTo(X, Y + 0.055); g.fill(); }
    poly(g, [[-0.56, -0.76], [-0.52, -1.2, -0.34, -1.66, 0, -1.68], [0.34, -1.66, 0.52, -1.2, 0.56, -0.76], [0, -0.58, -0.56, -0.76]], "#F0BC55", 0.055); poly(g, [[-0.55, -0.92], [0, -0.74, 0.55, -0.92], [0.56, -0.76], [0, -0.58, -0.56, -0.76]], "#C8202F", 0.035);
    g.fillStyle = "rgba(255,255,255,0.35)"; g.beginPath(); g.ellipse(-0.2, -1.28, 0.07, 0.24, 0.25, 0, TAU); g.fill();
  },
  chef(g) { poly(g, [[-0.44, -0.82], [-0.5, -1.16], [-0.98, -1.2, -0.92, -1.72, -0.46, -1.62], [-0.3, -1.98, 0.3, -1.98, 0.46, -1.62], [0.92, -1.72, 0.98, -1.2, 0.5, -1.16], [0.44, -0.82], [0, -0.68, -0.44, -0.82]], "#fff", 0.055); g.lineWidth = 0.03; g.strokeStyle = "#b9bccb"; for (const X of [-0.22, 0.02, 0.26]) { g.beginPath(); g.moveTo(X, -1.12); g.lineTo(X * 1.25, -1.46); g.stroke(); } poly(g, [[-0.5, -1.16], [0, -1.0, 0.5, -1.16], [0.44, -0.82], [0, -0.68, -0.44, -0.82]], "#eef0f7", 0.045); },
  tophat(g) { poly(g, [[-0.8, -0.86], [0, -0.66, 0.8, -0.86], [0.78, -0.98], [0, -0.8, -0.78, -0.98]], "#23212e", 0.05); poly(g, [[-0.5, -0.9], [-0.55, -1.62], [0, -1.74, 0.55, -1.62], [0.5, -0.9], [0, -0.76, -0.5, -0.9]], "#2c2a3a", 0.05); poly(g, [[-0.51, -1.08], [0, -0.94, 0.51, -1.08], [0.5, -0.9], [0, -0.76, -0.5, -0.9]], "#B3202C", 0.03); g.fillStyle = "rgba(255,255,255,0.18)"; g.beginPath(); g.ellipse(-0.3, -1.34, 0.05, 0.22, 0.05, 0, TAU); g.fill(); },
  cap(g) { poly(g, [[-0.66, -0.86], [-0.86, -1.18], [-0.6, -1.5, 0.6, -1.5, 0.86, -1.18], [0.66, -0.86], [0, -0.70, -0.66, -0.86]], "#23305E", 0.055); poly(g, [[-0.68, -1.0], [0, -0.82, 0.68, -1.0], [0.66, -0.84], [0, -0.66, -0.66, -0.84]], "#C8202F", 0.035); poly(g, [[-0.58, -0.80], [0, -0.62, 0.58, -0.80], [0.52, -0.58], [0, -0.42, -0.52, -0.58]], "#15131d", 0.045); E(g, 0, -1.08, 0.13, 0.13, "#F2C14B", 0.035); g.fillStyle = "rgba(255,255,255,0.22)"; g.beginPath(); g.ellipse(-0.42, -1.24, 0.16, 0.05, -0.35, 0, TAU); g.fill(); },
  chullo(g) { // the knitted hat of the Andes, with ear flaps and tassels
    for (const e of [-1, 1]) { g.lineCap = "round"; for (const [l, c] of [[0.13, INK], [0.07, "#F2C14B"]]) { g.lineWidth = l; g.strokeStyle = c; g.beginPath(); g.moveTo(e * 0.98, 0.02); g.quadraticCurveTo(e * 1.10, 0.30, e * 1.03, 0.52); g.stroke(); } E(g, e * 1.03, 0.62, 0.11, 0.14, "#E8384F", 0.045); poly(g, [[e * 0.62, -0.80], [e * 1.10, -0.62, e * 1.12, -0.10], [e * 1.00, 0.16, e * 0.92, 0.02], [e * 0.84, -0.30, e * 0.62, -0.46]], "#D8325A", 0.055); }
    poly(g, [[-0.86, -0.52], [-0.88, -1.12, -0.40, -1.56, 0, -1.72], [0.40, -1.56, 0.88, -1.12, 0.86, -0.52], [0, -0.84, -0.86, -0.52]], "#D8325A", 0.055); g.save(); g.beginPath(); g.moveTo(-0.86, -0.52); g.bezierCurveTo(-0.88, -1.12, -0.40, -1.56, 0, -1.72); g.bezierCurveTo(0.40, -1.56, 0.88, -1.12, 0.86, -0.52); g.quadraticCurveTo(0, -0.84, -0.86, -0.52); g.clip();
    for (const [y, c, w] of [[-0.94, "#F2C14B", 0.17], [-1.20, "#2BB6A8", 0.13], [-1.40, "#F2C14B", 0.07]]) { g.lineWidth = w; g.strokeStyle = c; g.beginPath(); g.moveTo(-1, y + 0.24); g.quadraticCurveTo(0, y - 0.10, 1, y + 0.24); g.stroke(); } g.fillStyle = "#3A2C7A"; for (let k = -4; k <= 4; k++) { const X = k * 0.2, Y = -0.87 + 0.012 * k * k; g.beginPath(); g.moveTo(X, Y - 0.08); g.lineTo(X + 0.08, Y); g.lineTo(X, Y + 0.08); g.lineTo(X - 0.08, Y); g.fill(); } g.restore();
    for (let i = 0; i < 9; i++) { const a = (i / 9) * TAU; E(g, Math.cos(a) * 0.11, -1.78 + Math.sin(a) * 0.11, 0.10, 0.10, i % 2 ? "#F2C14B" : "#2BB6A8", 0.035); } E(g, 0, -1.78, 0.11, 0.11, "#E8384F", 0);
  },
  roman(g) { // the helmet of a centurion
    poly(g, [[-0.92, -0.92], [-1.12, -1.98, 1.12, -1.98, 0.92, -0.92], [0, -1.30, -0.92, -0.92]], "#D3202C", 0.055); g.lineWidth = 0.028; g.strokeStyle = "#8E1220"; for (let k = -6; k <= 6; k++) { const a = k * 0.155; g.beginPath(); g.moveTo(Math.sin(a) * 0.88, -0.36 - Math.cos(a) * 0.76); g.lineTo(Math.sin(a) * 1.16, -0.42 - Math.cos(a) * 1.18); g.stroke(); }
    poly(g, [[-0.90, -0.48], [-0.92, -1.26, 0.92, -1.26, 0.90, -0.48], [0, -0.80, -0.90, -0.48]], "#D9A23B", 0.055); g.fillStyle = "rgba(255,255,255,0.35)"; g.beginPath(); g.ellipse(-0.42, -0.90, 0.13, 0.05, -0.5, 0, TAU); g.fill();
    for (const e of [-1, 1]) poly(g, [[e * 0.90, -0.50], [e * 1.06, -0.05, e * 1.0, 0.36, e * 0.66, 0.60], [e * 0.62, 0.30, e * 0.76, 0.02, e * 0.66, -0.46]], "#D9A23B", 0.05); poly(g, [[-0.97, -0.62], [0, -0.96, 0.97, -0.62], [0.94, -0.40], [0, -0.74, -0.94, -0.40]], "#F4CF63", 0.05); for (let k = -3; k <= 3; k++) E(g, k * 0.26, -0.68 + 0.020 * k * k, 0.035, 0.035, "#A8741F", 0);
  },
  headset(g) { g.lineCap = "round"; for (const [l, c] of [[0.17, INK], [0.09, "#4A5270"]]) { g.lineWidth = l; g.strokeStyle = c; g.beginPath(); g.arc(0, 0, 1.06, Math.PI * 1.08, Math.PI * 1.92); g.stroke(); g.beginPath(); g.moveTo(-1.0, 0.16); g.quadraticCurveTo(-0.92, 0.62, -0.50, 0.60); g.stroke(); } for (const e of [-1, 1]) { E(g, e * 1.02, -0.04, 0.17, 0.30, "#2F3654", 0.055); E(g, e * 1.06, -0.04, 0.07, 0.18, "#FF5A4E", 0); } E(g, -0.46, 0.60, 0.12, 0.085, "#2F3654", 0.045); },
  party(g) { poly(g, [[-0.46, -0.84], [0.06, -1.86], [0.46, -0.84], [0, -0.68, -0.46, -0.84]], "#FF4F9A", 0.055); g.save(); g.beginPath(); g.moveTo(-0.46, -0.84); g.lineTo(0.06, -1.86); g.lineTo(0.46, -0.84); g.quadraticCurveTo(0, -0.68, -0.46, -0.84); g.clip(); g.strokeStyle = "#FFD93B"; g.lineWidth = 0.13; for (const Y of [-0.86, -1.2, -1.54]) { g.beginPath(); g.moveTo(-0.6, Y + 0.12); g.lineTo(0.6, Y - 0.12); g.stroke(); } g.restore(); E(g, 0.06, -1.88, 0.15, 0.15, "#5BE0FF", 0.045); },
  sidara(g) { poly(g, [[-0.70, -0.72], [-0.74, -1.12, -0.52, -1.42], [0, -1.62, 0.52, -1.42], [0.74, -1.12, 0.70, -0.72], [0, -0.98, -0.70, -0.72]], "#1d1a26", 0.055); poly(g, [[-0.70, -0.72], [-0.40, -1.12, 0, -1.16], [0.40, -1.12, 0.70, -0.72], [0, -0.96, -0.70, -0.72]], "#34303f", 0.045); g.lineWidth = 0.035; g.strokeStyle = "rgba(255,255,255,0.30)"; g.beginPath(); g.moveTo(-0.46, -1.32); g.quadraticCurveTo(0, -1.50, 0.46, -1.32); g.stroke(); }, // the folded black cap of old Baghdad
  fala(g) { const C = ["#FF5A7A", "#FFD23B", "#fff", "#FF8A3B", "#FF5A7A", "#fff", "#FFD23B"]; for (const e of [-1, 1]) for (let k = 0; k < 4; k++) { g.save(); g.translate(e * (0.16 + 0.24 * k), -0.93 + 0.045 * k * k); g.rotate(e * (0.5 + 0.2 * k)); E(g, 0, 0, 0.17, 0.08, "#2E9E4F", 0.035); g.restore(); } for (let k = -3; k <= 3; k++) { const X = k * 0.27, Y = -0.98 + 0.045 * k * k; for (let i = 0; i < 5; i++) { const a = (i / 5) * TAU + k; E(g, X + Math.cos(a) * 0.085, Y + Math.sin(a) * 0.085, 0.075, 0.075, C[k + 3], 0.028); } E(g, X, Y, 0.055, 0.055, k % 2 ? "#F2A91F" : "#C8283C", 0.02); } }, // the flower crown of Tuvalu
  oranje(g) { poly(g, [[-0.78, -0.66], [-0.86, -1.30, -0.44, -1.56, 0, -1.58], [0.44, -1.56, 0.86, -1.30, 0.78, -0.66], [0, -0.92, -0.78, -0.66]], "#FF8A1F", 0.055); poly(g, [[-0.84, -0.80], [0, -1.08, 0.84, -0.80], [0.80, -0.56], [0, -0.84, -0.80, -0.56]], "#FFA648", 0.05); g.lineWidth = 0.03; g.strokeStyle = "rgba(120,50,0,0.45)"; for (let k = -3; k <= 3; k++) { g.beginPath(); g.moveTo(k * 0.2, -0.90 + 0.018 * k * k); g.lineTo(k * 0.15, -1.46 + 0.02 * k * k); g.stroke(); } E(g, 0, -1.62, 0.17, 0.17, "#FFC27A", 0.05); },
  nemes(g) { poly(g, [[-0.92, -0.50], [-0.80, -1.30, 0, -1.34], [0.80, -1.30, 0.92, -0.50], [1.18, 0.10, 1.10, 0.62], [0.80, 0.66], [0.92, 0.0, 0.74, -0.56], [0, -0.96, -0.74, -0.56], [-0.92, 0.0, -0.80, 0.66], [-1.10, 0.62], [-1.18, 0.10, -0.92, -0.50]], "#E9B22F", 0.055); g.lineWidth = 0.07; g.strokeStyle = "#2B58B8"; for (const e of [-1, 1]) for (let k = 0; k < 5; k++) { g.beginPath(); g.moveTo(e * (0.95 + 0.03 * k), -0.28 + 0.2 * k); g.lineTo(e * (1.10 + 0.0 * k), -0.34 + 0.2 * k); g.stroke(); } for (const [w, y] of [[0.40, -1.20], [0.62, -1.02]]) { g.beginPath(); g.moveTo(-w, y + 0.10); g.quadraticCurveTo(0, y - 0.10, w, y + 0.10); g.stroke(); } E(g, 0, -0.98, 0.10, 0.13, "#2BB6A8", 0.04); },
  salakot(g) { poly(g, [[-1.12, -0.62], [-0.50, -1.10, 0, -1.62], [0.50, -1.10, 1.12, -0.62], [0, -0.42, -1.12, -0.62]], "#D9A860", 0.055); g.lineWidth = 0.028; g.strokeStyle = "rgba(110,65,20,0.6)"; for (let k = -4; k <= 4; k++) { g.beginPath(); g.moveTo(0, -1.56); g.lineTo(k * 0.24, -0.55 - 0.004 * k * k); g.stroke(); } poly(g, [[-1.12, -0.62], [0, -0.42, 1.12, -0.62], [0, -0.60, -1.12, -0.62]], "#B47F3A", 0.03); E(g, 0, -1.62, 0.08, 0.08, "#C8283C", 0.035); },
  alpine(g) { poly(g, [[0.36, -1.1], [0.62, -1.5, 0.86, -1.82], [0.9, -1.4, 0.5, -0.98]], "#E9E2D0", 0.04); poly(g, [[-0.5, -0.86], [-0.48, -1.26, -0.2, -1.44], [0.05, -1.3, 0.24, -1.42], [0.5, -1.24, 0.5, -0.86], [0, -0.72, -0.5, -0.86]], "#3E7B4C", 0.05); poly(g, [[-0.5, -1.0], [0, -0.86, 0.5, -1.0], [0.5, -0.86], [0, -0.72, -0.5, -0.86]], "#2a2233", 0.03); poly(g, [[-0.86, -0.92], [0, -0.62, 0.86, -0.92], [0.8, -0.74], [0, -0.5, -0.8, -0.74]], "#356B41", 0.05); },
};
const FACE = { // things on the eyes
  shades(g, dx, dy, ex, o) { if (o.shades === false) return; const [ox, oy, oa] = o.shades || [0, 0, 0]; g.save(); g.translate(dx + ox, dy + oy); g.rotate(oa); g.lineWidth = 0.05; g.strokeStyle = INK; g.beginPath(); g.moveTo(-1.0, -0.16); g.lineTo(1.0, -0.16); g.stroke(); for (const e of [-1, 1]) { poly(g, [[e * 0.03, -0.22], [e * 0.58, -0.2], [e * 0.6, 0.18, e * 0.3, 0.24], [e * 0.06, 0.2, e * 0.03, -0.22]], "#15131d", 0.05); g.fillStyle = "rgba(255,255,255,0.55)"; g.beginPath(); g.moveTo(e * 0.3 - 0.12, -0.13); g.lineTo(e * 0.3 - 0.02, -0.13); g.lineTo(e * 0.3 - 0.12, 0.08); g.lineTo(e * 0.3 - 0.2, 0.06); g.fill(); } g.restore(); },
  glasses(g, dx, dy, ex, o) { // round ones. o.glasses: [x, y, turn] = they fly away
    if (o.glasses === false) return; const [ox, oy, oa] = o.glasses || [0, 0, 0]; g.save(); g.translate(dx + ox, dy + oy); g.rotate(oa); for (const e of [-1, 1]) { g.fillStyle = "rgba(190,225,255,0.20)"; g.beginPath(); g.arc(e * 0.285, 0, 0.27, 0, TAU); g.fill(); for (const [l, c] of [[0.10, INK], [0.045, "#F2C14B"]]) { g.lineWidth = l; g.strokeStyle = c; g.beginPath(); g.arc(e * 0.285, 0, 0.27, 0, TAU); g.stroke(); g.beginPath(); g.moveTo(e * 0.555, -0.04); g.lineTo(e * 0.90, -0.13); g.stroke(); } g.strokeStyle = "rgba(255,255,255,0.75)"; g.lineWidth = 0.035; g.beginPath(); g.arc(e * 0.285, 0, 0.19, Math.PI * 1.05, Math.PI * 1.35); g.stroke(); } g.restore(); },
  monocle(g, dx, dy, ex, o) { if (o.monocle === false) return; const f = o.monocle || 0; g.save(); g.translate(dx + ex, dy + f); g.lineWidth = 0.09; g.strokeStyle = INK; g.beginPath(); g.arc(0, 0, 0.31, 0, TAU); g.stroke(); g.lineWidth = 0.045; g.strokeStyle = "#F2C14B"; g.stroke(); g.lineWidth = 0.03; g.beginPath(); g.moveTo(0.28, 0.12); g.quadraticCurveTo(0.6, 0.5 - f * 0.4, 0.5, 0.86 - f); g.stroke(); g.restore(); },
};

// ---- food that changes
function pizza(X, Y, r, o = {}) { // red: 1 = sauce and tomatoes, 0 = white
  const red = o.red ?? 1; x.save(); x.translate(X, Y); x.rotate(o.a || 0); x.scale(1, o.flat || 1); E(x, 0, 0, r, r, "#D9943F", r * 0.07); E(x, 0, 0, r * 0.93, r * 0.93, "#EDB765", 0); E(x, 0, 0, r * 0.8, r * 0.8, red > 0.5 ? "#D62B1F" : "#F2E2C4", 0);
  for (let k = 0; k < 15; k++) { const a = k * 2.4, d = r * 0.7 * Math.sqrt((k + 0.4) / 15); E(x, Math.cos(a) * d, Math.sin(a) * d, r * (0.14 + 0.05 * hash(k)), r * (0.12 + 0.04 * hash(k + 9)), red > 0.5 ? "#FFD25A" : "#FFF6E0", 0); }
  if (red > 0.5) for (let k = 0; k < 7; k++) { const a = k * 1.05 + 0.4, d = k ? r * 0.5 : 0; E(x, Math.cos(a) * d, Math.sin(a) * d, r * 0.17, r * 0.17, "#E8372B", r * 0.03); E(x, Math.cos(a) * d, Math.sin(a) * d, r * 0.1, r * 0.1, "#FF7A5C", 0); }
  for (let k = 0; k < 5; k++) { x.save(); x.rotate(k * 1.27 + 0.9); x.translate(r * 0.4, 0); x.rotate(0.6); E(x, 0, 0, r * 0.13, r * 0.06, "#3DA447", r * 0.025); x.restore(); }
  x.restore();
}
function toast(X, Y, r, o = {}) { // beans: 1 = full, 0 = only the bread; dx: where the beans are
  x.save(); x.translate(X, Y); x.rotate(o.a || 0); E(x, 0, r * 0.28, r * 1.3, r * 0.98, "#E9EDF5", r * 0.06); E(x, 0, r * 0.28, r * 1.0, r * 0.72, "#D3DAE8", 0);
  const b = (k, c, l) => poly(x, [[-0.72 * k * r, 0.72 * k * r], [-0.72 * k * r, -0.18 * r], [-1.04 * k * r, -0.3 * r, -0.9 * k * r, -0.78 * k * r, -0.42 * k * r, -0.74 * k * r], [0.42 * k * r, -0.74 * k * r], [0.9 * k * r, -0.78 * k * r, 1.04 * k * r, -0.3 * r, 0.72 * k * r, -0.18 * r], [0.72 * k * r, 0.72 * k * r]], c, l); b(1, "#B9702F", r * 0.06); b(0.86, "#F0C27A", 0);
  if (o.beans !== 0) { x.save(); x.globalAlpha *= o.beans ?? 1; E(x, 0, 0.02 * r, r * 0.6, r * 0.5, "#D9541E", r * 0.05); for (let k = 0; k < 24; k++) { const a = k * 2.4, d = Math.sqrt((k + 0.5) / 24) * 0.5; x.save(); x.translate(Math.cos(a) * d * r * 1.05, 0.02 * r + Math.sin(a) * d * r * 0.86); x.rotate(k * 1.3); E(x, 0, 0, r * 0.115, r * 0.075, k % 3 ? "#F0813A" : "#F7A057", r * 0.02); x.restore(); } x.restore(); }
  x.restore();
}
// The goat of Ethiopia. It looks to the left (flip: to the right). wild 0..1 = how much coffee it had, mouth 0..1, nod = the head down, run = steps
function goat(X, Y, s, o = {}) {
  const T = S.T, w = o.wild || 0, j = w * w * 0.03, L = 0.065, box = (X0, Y0, W0, H0, r, c, l = L) => { x.beginPath(); x.roundRect(X0, Y0, W0, H0, r); x.fillStyle = c; x.fill(); if (l) { x.lineWidth = l; x.strokeStyle = INK; x.stroke(); } };
  if (o.ground !== false) shadow(X, Y + s * 0.98, s * 1.25, s * 0.3, o.al ?? 1); x.save(); if (o.al !== undefined) x.globalAlpha = o.al; x.translate(X + Math.sin(T * 83) * j * s, Y + Math.cos(T * 97) * j * s); if (o.flip) x.scale(-1, 1); x.rotate(o.a || 0); x.scale(s * (1 + (o.q || 0) * 0.6), s * (1 - (o.q || 0))); x.lineJoin = x.lineCap = "round";
  const leg = (lx, ph, c) => { x.save(); x.translate(lx, 0.36); x.rotate(o.run ? Math.sin(T * 34 + ph) * 0.75 * o.run : (o.dance || 0) * Math.sin(T * 14 + ph) * 0.5); box(-0.1, -0.1, 0.2, 0.68, 0.09, c); box(-0.12, 0.46, 0.24, 0.17, 0.05, "#4A3A36"); x.restore(); };
  leg(-0.38, 1.6, "#D9CDBB"); leg(0.55, 4.4, "#D9CDBB"); poly(x, [[0.84, -0.22], [1.0, -0.62 - 0.1 * Math.sin(T * 13), 1.22, -0.7 - 0.12 * Math.sin(T * 13)], [1.24, -0.4, 1.0, -0.06]], "#F6EFE2", L);
  x.save(); x.translate(-0.78, -0.42); x.rotate(-(o.nod || 0)); poly(x, [[0.52, 0.42], [0.34, -0.1, 0.10, -0.42], [-0.44, -0.3], [-0.3, 0.2, 0.0, 0.62]], "#F6EFE2", L); x.restore();
  x.beginPath(); for (let k = 0; k <= 60; k++) { const b = (k / 60) * TAU, u = 1 + 0.035 * Math.abs(Math.sin(b * 7)); x[k ? "lineTo" : "moveTo"](Math.cos(b) * 0.98 * u, Math.sin(b) * 0.6 * u); } x.closePath(); x.fillStyle = "#F6EFE2"; x.fill(); x.lineWidth = L; x.strokeStyle = INK; x.stroke();
  x.save(); x.beginPath(); x.ellipse(0, 0, 0.94, 0.57, 0, 0, TAU); x.clip(); x.fillStyle = "rgba(70,40,60,0.20)"; x.beginPath(); x.ellipse(0.08, 0.52, 1.15, 0.42, 0, 0, TAU); x.fill(); x.restore(); leg(-0.62, 0, "#F6EFE2"); leg(0.34, 3.1, "#F6EFE2");
  x.translate(-0.78, -0.42); x.rotate(-(o.nod || 0)); x.translate(-0.16, -0.5); x.rotate(-(o.nod || 0) * 0.5 + 0.03 * Math.sin(T * 5));
  for (const [hx, c] of [[0.24, "#7E6C58"], [0.02, "#A08C73"]]) { poly(x, [[hx - 0.1, -0.24], [hx - 0.08, -0.9, hx + 0.36, -1.16, hx + 0.72, -0.98], [hx + 0.42, -0.94, hx + 0.16, -0.68, hx + 0.15, -0.24]], c, L); x.lineWidth = 0.035; for (const k of [0.2, 0.42, 0.62]) { x.beginPath(); x.moveTo(hx - 0.06 + k * 0.25, -0.32 - k * 0.8); x.lineTo(hx + 0.14 + k * 0.22, -0.28 - k * 0.72); x.stroke(); } }
  x.save(); x.translate(0.34, -0.06); x.rotate(0.45 + 0.12 * Math.sin(T * 6) + 0.5 * w * Math.sin(T * 41)); E(x, 0.18, 0, 0.27, 0.115, "#E9CDB4", L); E(x, 0.19, 0.01, 0.16, 0.05, "#D99A8E", 0); x.restore();
  poly(x, [[-0.3, 0.26], [-0.34, 0.62, -0.1, 0.86 + 0.03 * Math.sin(T * 7)], [0.1, 0.6, 0.06, 0.24]], "#DCD0BE", L); E(x, 0, 0, 0.42, 0.38, "#F6EFE2", L); const m = clamp(o.mouth || 0); if (m > 0.02) E(x, -0.36, 0.3 + 0.08 * m, 0.24, 0.06 + 0.2 * m, "#7A2433", L); E(x, -0.36, 0.14 - 0.03 * m, 0.33, 0.21, "#EBD9C4", L); E(x, -0.52, 0.07, 0.035, 0.045, INK, 0); E(x, -0.36, 0.05, 0.035, 0.045, INK, 0); if (m <= 0.02) { x.lineWidth = 0.045; x.beginPath(); x.moveTo(-0.6, 0.2); x.quadraticCurveTo(-0.4, 0.3, -0.18, 0.2); x.stroke(); }
  for (const [ex, k] of [[-0.24, 0], [0.12, 1]]) { const r = 0.135 + 0.135 * w + (o.pop || 0) * 0.08, ry = r * 1.18; x.save(); x.translate(ex, -0.18 - 0.1 * w); E(x, 0, 0, r, ry, "#fff", L); if (w > 0.6) { x.strokeStyle = "#E2483F"; x.lineWidth = 0.02; for (let q = 0; q < 6; q++) { const b = q * 1.05 + k; x.beginPath(); x.moveTo(Math.cos(b) * r * 0.92, Math.sin(b) * ry * 0.92); x.lineTo(Math.cos(b + 0.2) * r * 0.58, Math.sin(b + 0.2) * ry * 0.58); x.stroke(); } } const lk = o.look || [0, 0], pw = r * (1.0 - 0.45 * w); x.fillStyle = INK; x.beginPath(); x.roundRect(-pw / 2 + lk[0] * r * 0.4 + Math.sin(T * 61 + k * 2) * r * 0.22 * w, -0.035 + lk[1] * ry * 0.4 + Math.cos(T * 53 + k) * r * 0.2 * w, pw, 0.07, 0.03); x.fill(); x.restore(); }
  x.restore();
}
// the lasso: from the hand A to the loop B. open: size of the loop, sag: how loose the rope is
function rope(ax, ay, bx, by, o = {}) {
  const w = o.w || 60, h = o.h || w * 0.42, sag = o.sag ?? 60, a = o.a || 0, mx = (ax + bx) / 2, my = (ay + by) / 2 + sag; x.save(); x.lineCap = "round";
  const draw = () => { x.beginPath(); x.moveTo(ax, ay); x.quadraticCurveTo(mx, my, bx - Math.cos(a) * w * (bx > ax ? 1 : -1), by); x.stroke(); x.beginPath(); x.ellipse(bx, by, w, h, a, 0, TAU); x.stroke(); };
  for (const [l, c] of [[19, INK], [11, "#C98A48"], [4, "#EBC189"]]) { x.lineWidth = l; x.strokeStyle = c; if (l === 4) x.setLineDash([9, 13]); draw(); } x.restore();
}

// ---- signs of a comic
function text(s, X, Y, size, o = {}) { x.font = `${size}px Race`; x.textAlign = o.align || "center"; x.textBaseline = "middle"; x.lineJoin = "round"; x.lineWidth = o.line || size * 0.26; x.strokeStyle = o.lc || INK; if (o.max) { const w = x.measureText(s).width; if (w > o.max) { x.font = `${(size * o.max) / w}px Race`; } } x.strokeText(s, X, Y + size * 0.05); x.strokeText(s, X, Y); x.fillStyle = o.color || "#fff"; x.fillText(s, X, Y); }
const pow = (s, X, Y, size, u, o = {}) => { const d = o.d || 0.75; if (u < 0 || u > d) return; const k = back(u / 0.16, 2.6) * (u > d - 0.1 ? (d - u) / 0.1 : 1); x.save(); x.translate(X, Y); x.rotate(o.a ?? -0.1); x.scale(Math.max(0.01, k), Math.max(0.01, k)); text(s, 0, 0, size, { color: o.color || GOLD, line: size * 0.3 }); x.restore(); };
const lines = (X, Y, al = 0.5, c = "255,255,255") => screen(() => { const sd = Math.floor(S.T * 20); x.fillStyle = `rgba(${c},${al})`; for (let k = 0; k < 46; k++) { const a = ((k + hash(sd + k) * 0.8) / 46) * TAU, r0 = 560 + 330 * hash(sd * 3 + k), w = 0.008 + 0.018 * hash(k * 7 + sd); x.beginPath(); x.moveTo(X + Math.cos(a) * r0, Y + Math.sin(a) * r0 * 1.3); x.lineTo(X + Math.cos(a - w) * 1700, Y + Math.sin(a - w) * 1700); x.lineTo(X + Math.cos(a + w) * 1700, Y + Math.sin(a + w) * 1700); x.fill(); } });
const flash = (al, c = "255,255,255") => { if (al > 0.01) screen(() => { x.fillStyle = `rgba(${c},${al})`; x.fillRect(0, 0, W, H); }); };
const puff = (X, Y, u, o = {}) => { const d = o.d || 0.55; if (u < 0 || u > d) return; const k = u / d, n = o.n || 9; for (let i = 0; i < n; i++) { const a = (i / n) * TAU + hash(i) * 0.8, r = (o.r || 150) * out(k) * (0.6 + 0.5 * hash(i + 3)), z = (o.size || 42) * (1 - k * 0.75) * (0.7 + 0.6 * hash(i + 5)); x.save(); x.globalAlpha = 1 - k ** 3; E(x, X + Math.cos(a) * r, Y + Math.sin(a) * r * 0.55, z, z, o.c || "#F4E9D8", 6); x.restore(); } };
const vein = (X, Y, s, a = 0.2) => { x.save(); x.translate(X, Y); x.rotate(a); const p = 1 + 0.1 * Math.sin(S.T * 22); x.scale(s * p, s * p); x.lineCap = "round"; for (const [l, c] of [[0.34, INK], [0.17, "#FF2B2B"]]) { x.strokeStyle = c; x.lineWidth = l; for (let k = 0; k < 4; k++) { x.save(); x.rotate((k * TAU) / 4); x.beginPath(); x.moveTo(0.22, 0.8); x.quadraticCurveTo(0.25, 0.25, 0.8, 0.22); x.stroke(); x.restore(); } } x.restore(); };
const spark = (X, Y, s, u) => { const k = Math.sin(clamp(u) * Math.PI); if (k <= 0) return; x.save(); x.translate(X, Y); x.rotate(u); x.scale(s * k, s * k); poly(x, [[0, -1], [0.12, -0.12, 1, 0], [0.12, 0.12, 0, 1], [-0.12, 0.12, -1, 0], [-0.12, -0.12, 0, -1]], "#FFF3B0", 0.1); x.restore(); };
// captions: the words of the line, three or four at a time
function captions(T) {
  const w = TL.words.filter((q) => T >= q.t - 0.02), l = w[w.length - 1]; if (!l) return; const g = TL.words.filter((q) => q.g === l.g), end = g[g.length - 1].e + 0.32, nxt = TL.words.find((q) => q.g > l.g); if (T > Math.min(end, nxt ? nxt.t - 0.02 : 1e9)) return;
  const t0 = g[0].t, k = back((T - t0 + 0.02) / 0.13, 2.2), Y = S.capY || (WIDE ? 965 : 1425), CW = WIDE ? 1500 : 930, big = (s) => EP.gold && EP.gold.includes(s.toUpperCase().replace(/[^A-Z]/g, "")); x.save(); x.translate(MX, Y); x.scale(0.7 + 0.3 * k, 0.7 + 0.3 * k);
  let z = WIDE ? 78 : 104; x.font = `${z}px Race`; const gap = 26, full = (l0) => l0.reduce((a, q) => a + x.measureText(q.w.toUpperCase()).width, 0) + gap * (l0.length - 1), rows = full(g) > CW && g.length > 1 ? [g.slice(0, Math.ceil(g.length / 2)), g.slice(Math.ceil(g.length / 2))] : [g], m = Math.max(...rows.map(full)); if (m > CW) { z *= CW / m; }
  rows.forEach((r, i) => { x.font = `${z}px Race`; let X = -full(r) / 2; r.forEach((q) => { const s = q.w.toUpperCase(), ww = x.measureText(s).width, on = T >= q.t - 0.03, d = back((T - q.t + 0.03) / 0.12, 2.5); if (on) { x.save(); x.translate(X + ww / 2, (i - (rows.length - 1) / 2) * z * 1.16); x.scale(0.8 + 0.2 * d, 0.8 + 0.2 * d); text(s, 0, 0, z, { color: big(q.w) ? GOLD : "#fff", line: z * 0.24 }); x.restore(); } X += ww + gap; }); }); x.restore();
}
let VIG = createCanvas(W / 4, H / 4); { const g = VIG.getContext("2d"), q = WIDE ? g.createRadialGradient(240, 125, 150, 240, 135, 330) : g.createRadialGradient(135, 225, 120, 135, 240, 300); q.addColorStop(0, "rgba(5,2,14,0)"); q.addColorStop(1, "rgba(5,2,14,0.62)"); g.fillStyle = q; g.fillRect(0, 0, W / 4, H / 4); }

async function show(o) {
  const [, , ej, tj, audio, outf] = process.argv; EP = JSON.parse(fs.readFileSync(ej, "utf8")); TL = JSON.parse(fs.readFileSync(tj, "utf8"));
  if (!GlobalFonts.registerFromPath(process.env.FONT || "bold.ttf", "Race")) throw new Error("FONT MISSING");
  SH = await still(SH); VIG = await still(VIG); MAP = await loadImage(fs.readFileSync(path.join(__dirname, "world.jpg"))); LAND = JSON.parse(fs.readFileSync(path.join(__dirname, "land.json"), "utf8")); VIEW = o.view; MARK = (o.mark || []).map(([c, col]) => { const q = { col, path: new Path2D(), x0: 1e9, x1: -1e9, y0: 1e9, y1: -1e9 }; for (const r of LAND[c]) { r.forEach((p, i) => { const [a, b] = onStage(p[0], p[1]); q.path[i ? "lineTo" : "moveTo"](a, b); if (r.length > 60) { q.x0 = Math.min(q.x0, a); q.x1 = Math.max(q.x1, a); q.y0 = Math.min(q.y0, b); q.y1 = Math.max(q.y1, b); } }); q.path.closePath(); } return q; });
  for (const [id, c] of Object.entries(o.cast)) await skin(id, { ...c, eye: FACE[c.face] });
  for (const [n, [code, swap]] of Object.entries(o.props || {})) SPR[n] = await still(sticker(await svg(code, swap)));
  const FPS = EP.fps || 60, N = Math.round(TL.total * FPS), at = (n) => TL.scenes.find((s) => s.name === n);
  const talk = (who) => (TL.mouth[who] || [])[Math.floor(S.T * FPS)] || 0, main = TL.scenes.filter((s) => !s.with), scene = (T) => { let c = main[0]; for (const s of main) if (T >= s.t - 1e-6) c = s; return c; };
  S.talk = talk; S.u = 9; const frame = (i) => {
    const T = (S.T = i / FPS), s = scene(T), u = T - s.t, word = (w, d = 0) => { const q = s.w.find((e) => e[0].toLowerCase().startsWith(w)); return (q ? q[1] : 0) + d; }; S.capY = 0; S.u = u;
    x.setTransform(K, 0, 0, K, 0, 0); x.globalAlpha = 1; const f = o.shots[s.name]; if (!f) throw new Error("NO SHOT " + s.name); f(u, { ...s, word, at, T, talk });
    screen(() => { x.drawImage(VIG, 0, 0, W, H); x.globalAlpha = 0.34; WIDE ? text("WHO WINS?", 1770, 1032, 34, { line: 7 }) : text("WHO WINS?", 540, 1582, 36, { line: 7 }); x.globalAlpha = 1; if (o.over) o.over(T, { at, total: TL.total }); captions(T); });
  };
  fs.writeFileSync(path.join(path.dirname(outf), "cast.json"), JSON.stringify({ flags: Object.values(o.cast).map((c) => c.flag || "").filter(Boolean) }));
  if (process.env.THUMB) { S.T = S.u = 2.3; S.talk = () => 0; x.setTransform(K, 0, 0, K, 0, 0); o.thumb[process.env.THUMB](); fs.writeFileSync(outf, C.toBuffer("image/jpeg", 92)); return; } // THUMB=a: the picture on the outside of the film
  if (process.env.STILLS) { for (const q of process.env.STILLS.split(",")) { const [n, k] = q.split(":"), s = at(n), T = s ? s.t + (+k || 0) * s.len : +n; frame(Math.min(N - 1, Math.round(T * FPS))); fs.writeFileSync(`${outf}-${q.replace(":", "_")}.jpg`, C.toBuffer("image/jpeg", 90)); } return; }
  // PART=2/4 makes the third of four pieces without sound: make.sh runs one for each core and joins them
  const [pk, pn] = (process.env.PART || "0/1").split("/").map(Number), i0 = Math.round((N * pk) / pn), i1 = Math.round((N * (pk + 1)) / pn), v = ["-c:v", "libx264", "-preset", "veryfast", "-crf", "18", "-pix_fmt", "yuv420p"];
  const ff = spawn("ffmpeg", ["-v", "error", "-y", "-f", "rawvideo", "-pix_fmt", "rgba", "-s", `${W * K}x${H * K}`, "-r", `${FPS}`, "-i", "-", ...(pn > 1 ? ["-an", ...v] : ["-i", audio, ...v, "-c:a", "aac", "-b:a", "192k", "-shortest"]), "-movflags", "+faststart", outf], { stdio: ["pipe", "inherit", "inherit"] }), fin = new Promise((ok, no) => ff.on("close", (c) => (c ? no(new Error("ffmpeg " + c)) : ok())));
  require("v8").setFlagsFromString("--expose_gc"); const gc = require("vm").runInNewContext("gc");
  for (let i = i0; i < i1; i++) { frame(i); const d = x.getImageData(0, 0, W * K, H * K).data; if (!ff.stdin.write(Buffer.from(d.buffer, d.byteOffset, d.byteLength))) await new Promise((r) => ff.stdin.once("drain", r)); if (i % 20 === 0) { await new Promise((r) => setImmediate(r)); gc(); } }
  ff.stdin.end(); await fin; console.log("DRAMA_OK", ((i1 - i0) / FPS).toFixed(1), "s,", Math.round(process.memoryUsage().rss / 1e6), "MB");
}
module.exports = { x, S, goat, hatOn: HAT, captions, WIDE, MX, MY, W, H, INK, GOLD, TAU, clamp, mix, ease, out, inn, back, wob, hash, cam, screen, prop, ball, hand, feel, pizza, toast, rope, text, pow, lines, flash, puff, vein, spark, shadow, E, poly, show, onStage, NO_FLAG };
