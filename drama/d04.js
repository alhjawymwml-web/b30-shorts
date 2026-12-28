// "China only makes cheap junk": China pulls back everything with its sticker. Phones, shoes, a German car, a tower, even a rock. Words and times: d04.json, drawing: play.js, kit.js.
// No outline of China on the map: the border lines are disputed.
const { x, S, INK, GOLD, TAU, clamp, mix, ease, out, inn, back, wob, hash, cam, screen, prop, ball, hand, feel, text, lines, flash, puff, vein, spark, shadow, E, poly, show, onStage } = require("./play.js");
const { jump, rays, next, steam } = require("./kit.js");
const LAND = { cn: [104, 33], us: [-98, 39.5], de: [10.5, 51], fr: [2.5, 46.6], it: [12.4, 42.6] }, at = (id) => onStage(...LAND[id]);
const BARE = { shades: false };

// ---- things of this story
function made(X, Y, s, a = -0.08) { // the sticker
  x.save(); x.translate(X, Y); x.rotate(a); x.scale(s / 100, s / 100); x.lineWidth = 9 / Math.max(1, s / 200); x.strokeStyle = INK; x.fillStyle = "#fff"; x.beginPath(); x.roundRect(-88, -46, 176, 92, 14); x.fill(); x.stroke(); text("MADE IN", 0, -19, 27, { color: "#E02A2A", line: 1, lc: "#E02A2A" }); text("CHINA", 0, 15, 45, { color: "#E02A2A", line: 1, lc: "#E02A2A" }); x.restore();
}
function price(X, Y, s, t, a = 0) { // the new price
  x.save(); x.translate(X, Y); x.rotate(a); x.scale(s / 100, s / 100); poly(x, [[-150, 0], [-105, -56], [150, -56], [150, 56], [-105, 56]], GOLD, 10); E(x, -108, 0, 11, 11, INK, 0); text(t, 24, 2, 64, { color: "#D8232A", line: 1, lc: "#D8232A", max: 220 }); x.restore();
}
function magnet(X, Y, s, a = 0, on = 0) { // the mouth looks to the left when a = 0
  x.save(); x.translate(X, Y); x.rotate(a); x.scale(s, s); x.lineCap = "butt"; x.lineJoin = "round";
  if (on > 0) for (let k = 0; k < 3; k++) { const q = 1 - ((S.T * 2.4 + k / 3) % 1); x.save(); x.globalAlpha = on * (1 - q) * 0.95; x.lineWidth = 0.09; x.strokeStyle = "#8FE7FF"; x.beginPath(); x.arc(-0.75, 0, 0.35 + 1.5 * q, Math.PI * 0.72, Math.PI * 1.28); x.stroke(); x.restore(); }
  const u = () => { x.beginPath(); x.moveTo(-0.85, -0.55); x.lineTo(0, -0.55); x.arc(0, 0, 0.55, -Math.PI / 2, Math.PI / 2); x.lineTo(-0.85, 0.55); }; x.lineWidth = 0.56; x.strokeStyle = INK; u(); x.stroke(); x.lineWidth = 0.44; x.strokeStyle = "#E3262E"; u(); x.stroke();
  for (const e of [-0.55, 0.55]) { x.fillStyle = INK; x.fillRect(-1.02, e - 0.28, 0.42, 0.56); x.fillStyle = "#EEF1F8"; x.fillRect(-0.96, e - 0.22, 0.30, 0.44); } x.lineWidth = 0.06; x.strokeStyle = "rgba(255,255,255,0.55)"; x.beginPath(); x.moveTo(-0.55, -0.67); x.lineTo(0, -0.67); x.arc(0, 0, 0.67, -Math.PI / 2, -0.3); x.stroke(); x.restore();
}
function usflag(X, Y, s, a = 0) { // on a little stick, X, Y = the lower end of the stick
  x.save(); x.translate(X, Y); x.rotate(a); x.scale(s, s); x.lineCap = "round"; for (const [l, c] of [[0.13, INK], [0.06, "#D9A23B"]]) { x.lineWidth = l; x.strokeStyle = c; x.beginPath(); x.moveTo(0, 0); x.lineTo(0, -1.5); x.stroke(); }
  x.fillStyle = "#fff"; x.fillRect(0.03, -1.5, 1.3, 0.82); x.fillStyle = "#C8202F"; for (let i = 0; i < 7; i += 2) x.fillRect(0.03, -1.5 + i * 0.117, 1.3, 0.117); x.fillStyle = "#23305E"; x.fillRect(0.03, -1.5, 0.58, 0.47); for (let i = 0; i < 12; i++) E(x, 0.12 + 0.13 * (i % 4), -1.42 + 0.15 * Math.floor(i / 4), 0.028, 0.028, "#fff", 0); x.lineWidth = 0.055; x.strokeStyle = INK; x.strokeRect(0.03, -1.5, 1.3, 0.82); x.restore();
}
function tower(X, Y, s, a = 0) { // the tower of Paris, Y = its feet
  x.save(); x.translate(X, Y); x.rotate(a); x.scale(s, s); const c = "#A9774A", d = "#7E5532";
  poly(x, [[-0.72, 0], [-0.36, -0.95], [0.36, -0.95], [0.72, 0], [0.42, 0], [0.30, -0.42, 0, -0.46], [-0.30, -0.42, -0.42, 0]], c, 0.055); poly(x, [[-0.30, -1.02], [-0.10, -2.1], [0.10, -2.1], [0.30, -1.02]], c, 0.055); poly(x, [[-0.09, -2.15], [-0.035, -3.0], [0.035, -3.0], [0.09, -2.15]], c, 0.055);
  x.lineWidth = 0.032; x.strokeStyle = d; for (let i = 0; i < 5; i++) { const q = i / 5, r = (i + 1) / 5, w = (k) => mix(0.27, 0.10, k), h = (k) => mix(-1.05, -2.07, k); x.beginPath(); x.moveTo(-w(q), h(q)); x.lineTo(w(r), h(r)); x.moveTo(w(q), h(q)); x.lineTo(-w(r), h(r)); x.stroke(); }
  for (const e of [-1, 1]) { x.beginPath(); x.moveTo(e * 0.62, -0.06); x.lineTo(e * 0.36, -0.42); x.lineTo(e * 0.50, -0.46); x.lineTo(e * 0.32, -0.86); x.stroke(); }
  for (const [w, h] of [[0.45, -0.95], [0.19, -2.08]]) { x.fillStyle = "#C08A58"; x.lineWidth = 0.055; x.strokeStyle = INK; x.beginPath(); x.roundRect(-w, h - 0.09, 2 * w, 0.14, 0.03); x.fill(); x.stroke(); } x.lineWidth = 0.05; x.beginPath(); x.moveTo(0, -3.0); x.lineTo(0, -3.3); x.stroke(); x.restore();
}
function fork(X, Y, s, a = 0) { // X, Y = the points
  x.save(); x.translate(X, Y); x.rotate(a); x.scale(s, s); x.lineCap = x.lineJoin = "round"; for (const [l, c] of [[0.17, INK], [0.09, "#D5DAE6"]]) { x.lineWidth = l; x.strokeStyle = c; for (const e of [-0.17, 0, 0.17]) { x.beginPath(); x.moveTo(e, 0); x.lineTo(e, -0.42); x.stroke(); } x.beginPath(); x.moveTo(-0.17, -0.42); x.quadraticCurveTo(-0.15, -0.62, 0, -0.66); x.quadraticCurveTo(0.15, -0.62, 0.17, -0.42); x.moveTo(0, -0.66); x.lineTo(0, -1.9); x.stroke(); } x.restore();
}
function wheel(X, Y, s, a) { x.save(); x.translate(X, Y); x.rotate(a); for (const [l, c] of [[0.36, INK], [0.22, "#3B3F55"]]) { x.lineWidth = l * s; x.strokeStyle = c; x.beginPath(); x.arc(0, 0, s, 0, TAU); x.stroke(); for (const b of [Math.PI / 2, Math.PI * 1.12, Math.PI * 1.88]) { x.beginPath(); x.moveTo(0, 0); x.lineTo(Math.cos(b) * s, Math.sin(b) * s); x.stroke(); } } E(x, 0, 0, s * 0.27, s * 0.27, "#C9CEDC", s * 0.07); x.restore(); }
// something is pulled from a to b, k = 0..1. draw(X, Y, turn, size)
const pullTo = (a, b, k, draw) => { if (k >= 1) return; const q = inn(k); draw(mix(a[0], b[0], q), mix(a[1], b[1], q) - 60 * Math.sin(q * Math.PI), 5 * q, 1 - 0.35 * q); };
const wind = (dx, dy, al = 0.5) => { x.save(); x.strokeStyle = `rgba(143,231,255,${al})`; x.lineWidth = 9; x.lineCap = "round"; for (let i = 0; i < 12; i++) { const q = (S.T * 2.6 + hash(i)) % 1, X = 540 + (hash(i + 20) - 0.5) * 1000 + dx * (q - 0.5), Y = 800 + (hash(i + 40) - 0.5) * 1100 + dy * (q - 0.5); screen(() => { x.strokeStyle = `rgba(143,231,255,${al * Math.sin(q * Math.PI)})`; x.lineWidth = 9; x.lineCap = "round"; x.beginPath(); x.moveTo(X, Y); x.lineTo(X + dx * 0.10, Y + dy * 0.10); x.stroke(); }); } x.restore(); };
const THINGS = ["phone", "shoe", "tv", "bear", "laptop", "headset", "lamp", "watch", "guitar", "bike", "camera", "chair", "torch", "pad"];
const heap = (X, Y, n, s = 1) => { for (let i = 0; i < THINGS.length; i++) if (i < n) { const row = i < 6 ? 0 : i < 11 ? 1 : 2, c = i - [0, 6, 11][row]; prop(THINGS[i], X + (c - [2.5, 2, 1][row]) * 100 * s, Y - row * 95 * s + 12 * hash(i), 150 * s * back((n - i) / 1.5), 0.5 * (hash(i + 3) - 0.5)); } };

const shots = {
  hook(u, s) {
    const [X, Y] = at("cn"), p = s.word("junk"), k = u > p ? Math.exp(-(u - p) * 5) : 0, b = Math.exp(-u * 9); cam(X, Y, 1.0 + 0.03 * u + 0.10 * k, { dy: 55, sh: 16 * k + 12 * b, a: 0.03 * k }); if (u > p && u < p + 0.5) lines(640, 600, 0.55);
    const ax = X + 60, ay = Y - 300 + 26 * wob(u, 30, 6), sh = 12 * Math.sin(u * 30) * (0.3 + k); prop("shoe", ax - 185, ay + 268, 170, 0.1); prop("shoe", ax + 125, ay + 275, 170, 0.1); ball("us", ax, ay, 285, { mood: u < s.end ? "rage" : "smug", look: [-0.5, 0.9], a: -0.10 - 0.12 * k, q: 0.10 * wob(u, 26, 7) + 0.05 * k, talk: s.talk("us"), ground: false }); vein(ax + 190, ay - 180, 52, 0.6);
    usflag(ax - 300, ay + 100 + sh, 170, -0.22 + 0.10 * Math.sin(u * 14)); hand("us", ax - 300, ay + 70 + sh, 48); prop("phone", ax + 345, ay - 10 - sh, 230, 0.2); hand("us", ax + 330, ay + 75 - sh, 48);
    ball("cn", X - 130, Y + 330, 215, { mood: "flat", look: [0.4, -0.8] }); prop("tea", X + 135, Y + 330, 165); steam(X + 135, Y + 245, u, 0.6); hand("cn", X + 85, Y + 385, 38);
  },
  junk(u, s) {
    const [X, Y] = at("cn"), f = s.word("fine", -0.03); cam(X, Y - 10, 1.14 + 0.12 * ease(u / 0.9), { dim: 0.45, dy: 60 }); lines(540, 860, 0.16, "255,217,59"); ball("cn", X - 30, Y + 30, 300, { mood: feel(u, [[0, "flat"], [f, "sly"]]), look: u < f ? [0.1, -0.35] : [0.3, -0.1], talk: s.talk("cn") }); prop("tea", X + 275, Y + 190 + 40 * ease((u - f) / 0.3), 200, 0); if (u < f) steam(X + 275, Y + 95, u, 0.7); hand("cn", X + 215, Y + 250 + 40 * ease((u - f) / 0.3), 48);
  },
  back(u, s) {
    const [X, Y] = at("cn"), e = s.end; if (u < e) { cam(X, Y - 10, 1.42 + 0.18 * ease(u / 0.8), { dim: 0.55, dy: 40, a: 0.03 }); lines(540, 860, 0.2, "255,217,59"); ball("cn", X - 20, Y + 30, 290, { mood: feel(u, [[0, "flat"], [s.word("take") - 0.05, "sly"]]), look: [0.1, -0.1], talk: s.talk("cn") }); return; }
    const v = (S.u = u - e), up = back(v / 0.22, 1.5), on = clamp((v - 0.18) / 0.15); cam(X, Y + 10, 0.98 + 0.05 * v, { dy: 80, sh: 9 * on, dim: 0.15 }); lines(540, 640, 0.25 * on, "143,231,255"); ball("cn", X + 190, Y + 265, 235, { mood: "sly", look: [-0.6, -0.7], a: -0.06 }); const mx = X + 60, my = Y - 60 + 500 * (1 - up); magnet(mx, my, 230, 0.35 + 0.02 * Math.sin(v * 60) * on, on); hand("cn", mx + 170, my + 70, 50); hand("cn", mx + 60, my + 200, 50);
    THINGS.forEach((n, i) => { const k = (v - 0.25 - 0.055 * i) / 0.42, b = i / 14 * Math.PI * 0.95 + Math.PI * 0.62; if (k > 0 && k < 1) { const q = inn(k), r = 1100 * (1 - q) + 150; prop(n, mx - 90 + Math.cos(b) * r, my + Math.sin(b) * r * 1.1, 190, k * 5 + i); } });
  },
  mine(u, s) {
    const [X, Y] = at("us"), a = s.word("phone", 0.12), b = s.word("shoes", 0.12), f = s.word("flag"), e = s.end, gone = clamp((u - f + 0.30) / 0.42), z = [X + 1100, Y - 700]; cam(X, Y + 5, 1.02 + 0.045 * u, { sh: 5 + 9 * (u > f), dim: 0.2 }); wind(420, -260, 0.55); const g = clamp((u - e - 0.05) / 0.28);
    if (u < b) { prop("shoe", X - 190, Y + 330, 180); prop("shoe", X + 130, Y + 335, 180); } else for (const [dx, d] of [[-190, 0.07], [130, 0]]) pullTo([X + dx, Y + 332], z, (u - b - d) / 0.32, (p, q, t, w) => prop("shoe", p, q, 180 * w, t));
    ball("us", X, Y + 60 - (u > b ? 30 * Math.exp(-(u - b) * 6) : 0), 285, { mood: feel(u, [[0, "shock"], [f - 0.45, "worry"], [f - 0.08, "shock"], [e + 0.35, "cry"]]), look: u < a ? [0.8, -0.2] : u < b + 0.2 ? [0, 0.9] : [-0.8, -0.4], a: 0.10 + 0.03 * Math.sin(u * 35), talk: s.talk("us"), shades: g > 0.98 ? false : [3.2 * inn(g), -2.4 * inn(g), 2 * g] });
    if (u < a) { prop("phone", X + 345, Y + 40, 230, 0.3 + 0.05 * Math.sin(u * 60)); } else pullTo([X + 345, Y + 40], z, (u - a) / 0.3, (p, q, t, w) => prop("phone", p, q, 230 * w, 0.3 + t)); hand("us", X + 330 + 20 * (u > a), Y + 110, 48);
    const st = clamp((u - f + 0.45) / 0.25), hx = X - 345 + 20 * st, hy = Y + 120 - 50 * st; if (u < f + 0.18) { usflag(hx, hy, 190, 0.25 + 0.35 * st + 0.10 * Math.sin(u * 30)); if (u > f - 0.35) made(hx + 180, hy - 205, 100 * back((u - f + 0.35) / 0.18), 0.45); } else pullTo([hx, hy], z, (u - f - 0.18) / 0.34, (p, q, t, w) => usflag(p, q, 190 * w, 0.6 + t)); hand("us", hx, hy - 30, 48);
  },
  car(u, s) {
    const [X, Y] = at("de"), e = s.end, v = u - e, k = clamp((v - 0.10) / 0.36), fall = inn((v - 0.22) / 0.30), w = v - 0.52, wh = (v - 0.74) / 0.28; cam(X, Y + 20, 1.03 + 0.045 * u, { sh: 8 * (v > 0 && v < 0.4) + 12 * (w > 0 ? Math.exp(-w * 8) : 0) }); if (v > -0.1) wind(500, -160, 0.5);
    const bx = X - 10, by = Y - 90 + 370 * fall - 6 * jump(u, 14) * (v < 0); ball("de", bx, by, 250, { mood: feel(u, [[0, "smug"], [e + 0.02, "calm"], [e + 0.16, "shock"], [e + 0.62, "tiny"]]), look: v < 0 ? [0.1, 0] : [0.5, 0.6], talk: s.talk("de"), q: 0.16 * Math.max(0, wob(w, 24, 7)), ground: v > 0.3 }); puff(bx, by + 230, w, { r: 300 });
    if (k < 1) { const q = inn(k), cx = X + 20 + 1400 * q, cy = Y + 235 - 260 * q; prop("car", cx, cy, 800, 0.05 * Math.sin(v * 60) * (v > 0) - 0.5 * q); if (v > -0.05) made(cx + 60, cy + 70, 150 * back((v + 0.05) / 0.14), -0.06 - 0.5 * q); }
    const hx = bx - 60, hy = by + 195; if (v > 0.12) { if (wh < 0) wheel(hx, hy, 88, 0.2 * Math.sin(v * 24)); else pullTo([hx, hy], [X + 1100, Y - 300], wh, (p, q, t) => wheel(p, q, 88, t * 2)); hand("de", hx - 95, hy, 42); hand("de", hx + 95, hy, 42); }
  },
  tower(u, s) {
    const [X, Y] = at("fr"), e = s.end, v = u - e, k = clamp((v - 0.30) / 0.75), sh = v > 0.05 ? 8 * clamp(v * 3) : 0, tx = X + 200 + sh * Math.sin(u * 70), ty = Y + 420 - 1900 * inn(k); cam(X, Y + 20, 0.98 + 0.05 * u, { sh: sh * 0.9 }); if (v > 0.1) wind(200, -600, 0.5); if (v < 0.3) shadow(X + 200, Y + 425, 260, 60); tower(tx, ty, 255, 0.10 * inn(k)); if (v > -0.05) made(tx, ty - 250, 160 * back((v + 0.05) / 0.16), -0.08); for (let i = 0; i < 3; i++) puff(X + 200 + (i - 1) * 130, Y + 420, v - 0.30 - 0.04 * i, { r: 200, d: 0.7 });
    ball("fr", X - 215, Y + 230, 225, { mood: feel(u, [[0, "smug"], [e + 0.02, "calm"], [e + 0.25, "shock"], [e + 0.85, "cry"]]), look: v < 0 ? [0.5, -0.4] : [0.8, -0.3 - 0.7 * k], talk: s.talk("fr"), a: 0.05 * Math.sin(u * 6) }); const hx = X + 15 + 40 * clamp(v * 4), hy = Y + 270 - 210 * clamp((v - 0.3) / 0.3); hand("fr", hx, hy, 42);
  },
  rock(u, s) {
    const [X, Y] = at("us"), r = s.word("rock"), e = s.end, v = u - e, t = clamp((v - 0.22) / 0.22), k = (v - 0.92) / 0.34, up = ease((u - r + 0.1) / 0.3); cam(X, Y + 10, 1.0 + 0.05 * u + 0.12 * ease(v / 0.5), { dim: 0.42, sh: 7 * Math.exp(-Math.abs(u - r) * 8) }); if (v < 0.25) lines(540, 700, 0.10 + 0.12 * up, "255,217,59"); else if (k > -0.3) wind(420, -300, 0.5);
    for (let i = 0; i < 3; i++) { x.save(); x.globalAlpha = 0.55; x.lineCap = "round"; x.lineWidth = 9; x.strokeStyle = "#D9C6A0"; const gx = X + [-380, 330, -250][i], gy = Y + [380, 420, 500][i]; for (const d of [-1, 0, 1]) { x.beginPath(); x.moveTo(gx, gy); x.lineTo(gx + d * 30, gy - 55 + 14 * Math.abs(d)); x.stroke(); } x.restore(); }
    ball("us", X, Y + 180, 265, { mood: feel(u, [[0, "worry"], [0.25, "shock"], [s.word("still", -0.05), "happy"], [e + 0.34, "tiny"], [e + 0.98, "flat"]]), look: [0, v > 0.95 ? -0.1 : -0.85], talk: s.talk("us"), a: 0.05 * Math.sin(u * 12) * (v < 0.2), ...BARE }); const rx = X, ry = Y - 60 - 200 * up; const d = (p, q, a, w) => { prop("rock", p, q, 330 * w * 1, a); if (t > 0.5) made(p, q + 10, 150 * w * clamp((t - 0.5) * 2, 0.05), a - 0.08); };
    if (k < 0) { x.save(); x.translate(rx, 0); x.scale(Math.max(0.06, Math.abs(Math.cos(t * Math.PI))), 1); x.translate(-rx, 0); d(rx, ry, 0.03 * Math.sin(u * 20), 1); x.restore(); } else pullTo([rx, ry], [X + 1000, Y - 900], k, (p, q, a, w) => d(p, q, a, w)); for (const g of [-1, 1]) hand("us", rx + g * 165, ry + 70 + 30 * clamp(k * 3), 48);
  },
  please(u, s) {
    const [X, Y] = at("cn"), k = clamp(u / s.end); cam(X, Y + 10 - 12 * u, 1.05 + 0.07 * u, { dim: 0.42 }); for (const [id, dx, dy, r] of [["de", -290, -170, 165], ["fr", 300, -180, 165]]) ball(id, X + dx, Y + dy, r, { mood: "sad", look: [0, -0.3], tears: 1, a: 0.05 * Math.sin(u * 2 + dx) }); ball("us", X, Y + 90, 275, { mood: "sad", tears: 1, look: [0.15, -0.7], talk: s.talk("us"), a: 0.05 * Math.sin(u * 2.4), ...BARE }); hand("us", X - 45, Y + 330 - 30 * k, 48); hand("us", X + 45, Y + 330 - 30 * k, 48);
  },
  what(u, s) {
    const [X, Y] = at("cn"); cam(X, Y + 20, 1.02 + 0.16 * ease(u / 1.4), { a: 0.02, dim: 0.35 }); lines(540, 800, 0.2, "255,217,59"); heap(X + 60, Y - 190, 14, 1.0); ball("cn", X - 60, Y + 110, 290, { mood: feel(u, [[0, "flat"], [s.word("make"), "sly"]]), look: [-0.1, 0.2], talk: s.talk("cn") }); magnet(X + 285, Y + 205, 105, 1.2); hand("cn", X + 235, Y + 285, 46);
  },
  all(u, s) { const [X, Y] = at("cn"), k = Math.exp(-u * 4); cam(X, Y + 20, 1.05 + 0.07 * u, { sh: 18 * k + 4 }); lines(540, 790, 0.35 * k + 0.12, "255,217,59"); [["de", -265, -95, 195], ["fr", 265, -110, 195], ["us", 0, 170, 245]].forEach(([id, dx, dy, r], i) => { const h = jump(u + i * 0.21, 10, 44); ball(id, X + dx, Y + dy - h, r, { mood: i < 2 ? "cry" : "worry", tears: 1, look: [-dx / 900, -0.6], talk: s.talk(id), a: 0.07 * Math.sin(u * 20 + i), lift: h / 120, ...BARE }); for (const d of [-1, 1]) hand(id, X + dx + d * r * 0.95, Y + dy - h - r * 0.42, r * 0.17); }); },
  take(u, s) {
    const [X, Y] = at("cn"), e = s.end, v = u - e; if (v < 0.30) { cam(X, Y + 20, 1.06 + 0.05 * u, { dim: 0.25, sh: 16 * (v > 0) }); lines(540, 800, 0.25, "255,217,59"); heap(X + 60, Y - 190 - 700 * inn(Math.max(0, v) / 0.4), 14, 1 + 1.4 * inn(Math.max(0, v) / 0.4)); ball("cn", X - 60, Y + 110, 290, { mood: feel(u, [[0, "flat"], [s.word("take") - 0.04, "sly"]]), look: [-0.1, 0], talk: s.talk("cn") }); magnet(X + 285, Y + 205, 105, 1.2 + 2.6 * ease((v + 0.1) / 0.15)); hand("cn", X + 235, Y + 285, 46); flash(0.9 * ease((v - 0.20) / 0.10)); return; }
    const q = (S.u = v - 0.30), d = (i, f = 1) => Math.sin(q * 26.6 * f + i * 1.7), J = (i, h = 46) => jump(q + i * 0.13, 13.3, h); cam(X, Y + 10, 0.92 + 0.05 * q, { sh: 5 }); rays(540, 760, 1, "#E8452A", "#FFB52E"); tower(X - 300, Y + 110 - 1500 * (1 - ease(q / 0.35)), 215, 0.03 * d(1, 0.5)); price(X - 325, Y - 40 - 1500 * (1 - ease(q / 0.35)), 105, "$900M", -0.1);
    ball("fr", X - 15, Y - 90 - J(1), 140, { mood: "happy", a: 0.13 * d(1), lift: J(1) / 120 }); const cx = X + 270, cy = Y + 60 - J(2, 30) - 1300 * (1 - ease((q - 0.1) / 0.35)); ball("de", cx, cy - 150, 145, { mood: "happy", a: 0.08 * d(3), ground: false }); prop("car", cx, cy, 430, 0.04 * d(2)); price(cx + 30, cy + 50, 95, "$700K", 0.08);
    const h = J(3); ball("us", X - 230, Y + 380 - h, 190, { mood: "happy", a: 0.12 * d(4), lift: h / 120 }); usflag(X - 435, Y + 420 - h, 125, -0.2 + 0.2 * d(1, 0.5)); hand("us", X - 435, Y + 400 - h, 34); prop("phone", X - 5, Y + 350 - h, 150, 0.2 + 0.1 * d(2)); hand("us", X - 20, Y + 405 - h, 34); const g = J(0, 64); ball("cn", X + 235, Y + 380 - g, 215, { mood: "happy", a: 0.16 * d(0, 0.5), lift: g / 150 }); for (const m of [-1, 1]) hand("cn", X + 235 + m * 215, Y + 250 - g + m * 60 * d(0, 0.5), 40);
    for (let i = 0; i < 22; i++) { const t = q * 1.05 - 0.035 * i, zy = Y - 1050 + 1800 * t * (0.5 + 0.5 * hash(i * 3)); if (t > 0) { const zx = X + (hash(i) - 0.5) * 1150; prop(THINGS[i % 14], zx, zy, 135, t * 3 + i); if (i % 3 === 0) price(zx + 50, zy + 50, 55, "$$$", 0.2); } } flash(0.8 * (1 - q / 0.14));
  },
  much(u, s) {
    const [X, Y] = at("cn"), h = s.word("how", -0.05); cam(X, Y + 10, 1.14 + 0.08 * u + 0.16 * ease((u - h) / 0.12), { dim: 0.4, sh: 14 * (u > h ? Math.exp(-(u - h) * 4) : 0) }); if (u > h) lines(540, 760, 0.35); ball("us", X - 90, Y + 20, 290, { mood: feel(u, [[0, "calm"], [h, "shock"]]), look: [0.8, 0.45], talk: s.talk("us"), ...BARE }); prop("phone", X + 230, Y + 80, 290, 0.12 + 0.05 * Math.sin(u * 40) * (u > h)); price(X + 170, Y + 285 + 14 * Math.sin(u * 9), 150, "$99,999", 0.06 * Math.sin(u * 8)); hand("us", X + 150, Y + 175, 48);
  },
  cheap(u, s) {
    const [X, Y] = at("cn"), g = back(u / 0.22, 1.4); cam(X, Y + 10, 1.12 + 0.12 * ease(u / 1.2), { dim: 0.4, a: -0.03 }); lines(540, 800, 0.22, "255,217,59"); ball("cool", X, Y + 30, 310, { mood: "flat", look: [0, 0], talk: s.talk("cn"), a: 0.05, shades: [0, -3.2 * (1 - g), 0] }); for (let i = 0; i < 4; i++) spark(X + 260 * Math.cos(i * 1.6 + 0.4), Y - 60 + 250 * Math.sin(i * 1.6 + 0.4), 50, (u - s.end) * 1.8 - i * 0.12); const v = u - s.end - 0.30, f = clamp(v / 0.25), hold = v < 0; if (hold) { prop("tea", X + 300, Y + 255, 170); hand("cn", X + 250, Y + 305, 46); } else { prop("tea", X - 300, Y + 255, 150); hand("cn", X - 262, Y + 305, 44); hand("cn", X + 250 + 60 * f, Y + 200 - 150 * Math.sin(Math.min(1, f * 1.4) * Math.PI), 50); }
    if (v > 0) screen(() => {  // he throws his sticker on the glass of the viewer's own phone; then the first word of the film comes again
      const w = v - 0.25, sh = w > 0 ? 16 * Math.exp(-w * 9) : 0, k = mix(60, 500, inn(f)); made(mix(800, 540, f) + sh * Math.sin(v * 90), mix(900, 700, f) + sh * Math.cos(v * 80), k, mix(-2.6, -0.09, f) + 0.02 * Math.exp(-Math.max(0, w) * 4) * Math.sin(w * 22)); if (w > 0 && w < 0.12) flash(0.5 * (1 - w / 0.12));
      if (w > 0.28) { const z = back(clamp((w - 0.28) / 0.22), 1.8); x.save(); x.translate(540, 1130); x.scale(z, z); x.rotate(-0.03); text("YOUR PHONE TOO?", 0, 0, 104, { color: GOLD, max: 940 }); x.restore(); }
    });
  },
  pasta(u, s) {
    const [X, Y] = at("cn"), k = back(u / 0.26, 1.7), p = s.word("pasta"), t = clamp((u - p + 0.05) / 0.3); cam(X, Y + 20, 1.03 + 0.05 * u, { dim: 0.3, sh: 6 * Math.exp(-u * 7) }); ball("it", X + 245 + 500 * (1 - k), Y - 110, 225, { mood: feel(u, [[0, "shock"], [0.22, "happy"]]), look: [-0.6, 0.6], talk: s.talk("it"), a: -0.12 }); ball("cn", X - 250, Y + 130, 230, { mood: feel(u, [[0, "calm"], [p + 0.05, "flat"]]), look: [0.7, 0.1] }); const by = Y + 340; prop("bowl", X + 30, by, 330); steam(X + 30, by - 150, u, 0.8); const fy = by - 260 + 200 * ease(t); fork(X + 95, fy, 150, 0.75 + 0.18 * Math.sin(u * 22) * (t >= 1)); hand("it", X + 275, fy - 165, 44); hand("cn", X - 125, by + 40, 42);
  },
  excuse(u, s) {
    const [X, Y] = at("cn"), e = s.end, v = u - e, g = inn((v - 0.05) / 0.35); cam(X, Y + 30, 1.12 + 0.08 * ease(u / 0.6) + 0.02 * u, { dim: 0.55, sh: 5 + 14 * Math.exp(-Math.max(0, v - 0.4) * 6) * (v > 0.4) }); const c = x.createRadialGradient(X, Y - 60, 60, X, Y - 60, 760); c.addColorStop(0, "rgba(255,70,50,0.45)"); c.addColorStop(1, "rgba(255,70,50,0)"); x.fillStyle = c; x.fillRect(X - 900, Y - 1100, 1800, 2000);
    ball("cn", X - 60, Y + 20, 285, { mood: feel(u, [[0, "flat"], [s.word("me") - 0.04, "rage"]]), look: [0.35, 0.15 - 0.5 * g], talk: s.talk("cn") }); if (u > s.word("me")) vein(X - 235, Y - 170, 58, 0.2); const bx = X + 235 + 900 * g, by = Y + 215 - 260 * g; prop("bowl", bx, by, 290, 0.4 * g); fork(bx + 60, by - 70, 135, 0.75); hand("it", bx + 220, by - 215, 42); hand("cn", X + 60 + 60 * g, Y + 255, 46); next(v - 0.42, 300);
  },
};

show({
  view: [104, 35, 40], mark: [["us", "#4F7BFF"], ["de", "#FFC53A"], ["fr", "#5E8BFF"], ["it", "#35B36B"]],
  cast: { us: { flag: "us", hand: "#3551A4", face: "shades" }, cn: { flag: "cn", hand: "#D8232A" }, cool: { flag: "cn", hand: "#D8232A", face: "shades" }, de: { flag: "de", hand: "#F2C230" }, fr: { flag: "fr", hand: "#E9ECF5" }, it: { flag: "it", hand: "#E9ECF5" } },
  props: { phone: ["1f4f1"], shoe: ["1f45f"], tv: ["1f4fa"], bear: ["1f9f8"], laptop: ["1f4bb"], headset: ["1f3a7"], lamp: ["1f4a1"], watch: ["231a"], guitar: ["1f3b8"], bike: ["1f6b2"], camera: ["1f4f7"], chair: ["1fa91"], torch: ["1f526"], pad: ["1f50c"], tea: ["1f375"], car: ["1f697"], rock: ["1faa8"], bowl: ["1f35c"] },
  shots,
}).catch((e) => { console.error(e); process.exit(1); });
