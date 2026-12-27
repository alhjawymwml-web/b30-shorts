// Long ball films (16:9): the stage for dialogues. It needs WIDE=1. A film file (l01.js) gives the places, a json (l01.json) every line:
// "at" = place (stays until another one), "cam" = w (whole place), m, c, x (closer and closer), or a name of the film's own cams, "f" = {who: mood} (moods stay inside a place).
const P = require("./play.js"), { x, S, W, H, INK, GOLD, TAU, clamp, mix, ease, out, inn, back, wob, hash, screen, prop, ball, hand, text, lines, E, poly, MX, MY } = P;
if (!P.WIDE) throw new Error("A long film needs WIDE=1");
const K = +(process.env.SCALE || 1);
function look(cx, cy, z, o = {}) { // the camera without a map
  z *= 1 + 0.05 * Math.exp(-S.u * 13); const sh = o.sh || 0; Object.assign(S, { cx, cy, z, a: o.a || 0 }); x.setTransform(K, 0, 0, K, 0, 0); x.translate(MX + Math.sin(S.T * 71) * sh, MY + Math.cos(S.T * 83) * sh); x.rotate(S.a); x.scale(z, z); x.translate(-cx, -cy);
}
const fill = (g, a = -600, b = -600, w = W + 1200, h = H + 1200) => { x.fillStyle = g; x.fillRect(a, b, w, h); };
const grad = (y0, y1, stops) => { const g = x.createLinearGradient(0, y0, 0, y1); stops.forEach(([a, c]) => g.addColorStop(a, c)); return g; };
const glow = (X, Y, r, c, al = 1) => { x.save(); x.globalAlpha *= al; const g = x.createRadialGradient(X, Y, 0, X, Y, r); g.addColorStop(0, c); g.addColorStop(1, c.replace(/[\d.]+\)$/, "0)")); x.fillStyle = g; x.fillRect(X - r, Y - r, 2 * r, 2 * r); x.restore(); };
const box = (X, Y, w, h, c, r = 14, l = 8, lc = INK) => { x.beginPath(); x.roundRect(X, Y, w, h, r); x.fillStyle = c; x.fill(); if (l) { x.lineWidth = l; x.strokeStyle = lc; x.stroke(); } };
const line = (pts, w, c) => { x.lineWidth = w; x.strokeStyle = c; x.lineCap = x.lineJoin = "round"; x.beginPath(); pts.forEach((p, i) => (i ? (p.length === 4 ? x.quadraticCurveTo(...p) : x.lineTo(...p)) : x.moveTo(...p))); x.stroke(); };
const cord = (pts, w, c) => { line(pts, w + 9, INK); line(pts, w, c); };
const cloud = (X, Y, z, al = 0.9) => { x.save(); x.globalAlpha = al; for (const [a, b, r] of [[-70, 10, 46], [-20, -18, 60], [45, -6, 52], [95, 14, 36]]) E(x, X + a * z, Y + b * z, r * z, r * 0.78 * z, "#fff", 0); x.restore(); };
const sea = (Y, c1, c2, h = 900, amp = 9) => { fill(grad(Y, Y + h, [[0, c1], [1, c2]]), -600, Y, W + 1200, h); x.save(); x.globalAlpha = 0.45; for (let k = 0; k < 7; k++) { x.lineWidth = 5 + k; x.strokeStyle = "#fff"; x.beginPath(); const y = Y + 22 + k * k * 11 + k * 14; for (let a = -600; a < W + 600; a += 30) { const q = Math.sin(a * 0.013 + k * 2.1 + S.T * (1.2 - k * 0.07)); if (Math.sin(a * 0.004 * (k + 1) + k * 5) > 0.1) x.lineTo(a, y + q * amp); else x.moveTo(a + 30, y + Math.sin((a + 30) * 0.013 + k * 2.1 + S.T * (1.2 - k * 0.07)) * amp); } x.stroke(); } x.restore(); };
const stars = (n = 70, h = 560, al = 1) => { for (let i = 0; i < n; i++) { x.save(); x.globalAlpha = al * (0.35 + 0.5 * Math.abs(Math.sin(S.T * 1.6 + i))); E(x, hash(i) * (W + 600) - 300, hash(i + 50) * h - 100, 2 + 3 * hash(i * 3), 2 + 3 * hash(i * 3), "#EAF3FF", 0); x.restore(); } };
const palm = (X, Y, z, sway = 0.03) => prop("palm", X, Y - z * 0.45, z, sway * Math.sin(S.T * 1.7 + X));
// a stick with a sign
const sign = (X, Y, s, w = 190, size = 44, c = "#F3E2BD") => { cord([[X, Y], [X, Y - 95]], 11, "#8A5A34"); box(X - w / 2, Y - 165, w, 78, c, 10, 7); text(s, X, Y - 127, size, { color: INK, line: 1, lc: c, max: w - 20 }); };
const screenOf = (X, Y, w, h, on, o = {}) => { // a television or a monitor. on: a function that draws the picture, false = dead
  box(X - w / 2 - 18, Y - h / 2 - 18, w + 36, h + 36, "#1B1A26", 26, 9); x.save(); x.beginPath(); x.roundRect(X - w / 2, Y - h / 2, w, h, 12); x.clip(); if (on) on(X - w / 2, Y - h / 2, w, h); else { fill("#0C1226", X - w / 2, Y - h / 2, w, h); for (let i = 0; i < 26; i++) { x.fillStyle = `rgba(255,255,255,${0.03 + 0.05 * hash(i + Math.floor(S.T * 14))})`; x.fillRect(X - w / 2, Y - h / 2 + hash(i * 3 + Math.floor(S.T * 14)) * h, w, 4 + 9 * hash(i)); } const f = Math.sin(S.T * 31) > -0.85; if (f) text("NO SIGNAL", X, Y, h * 0.19, { color: "#FF4B5C", line: h * 0.03, lc: "#2B0A14", max: w * 0.86 }); } x.restore(); if (o.stand) { box(X - 22, Y + h / 2 + 18, 44, o.stand, "#2A2838", 4, 7); box(X - 110, Y + h / 2 + 18 + o.stand, 220, 22, "#2A2838", 8, 7); }
};
const paper = (u, n = 60, v = 520, al = 1) => { if (u < 0) return; const COL = ["#FFD93B", "#FF4F9A", "#5BE0FF", "#7CFF6B", "#FF8A3B", "#C58BFF"]; screen(() => { x.globalAlpha = al; for (let i = 0; i < n; i++) { const Y = ((hash(i) * 1500 + u * v * (0.6 + 0.6 * hash(i + 7))) % 1250) - 90, X = hash(i + 31) * W + 40 * Math.sin(u * 4 + i); x.save(); x.translate(X, Y); x.rotate(u * 5 * (hash(i + 3) - 0.5) + i); x.fillStyle = COL[i % 6]; x.fillRect(-11, -7, 22, 14 * Math.abs(Math.cos(u * 6 + i))); x.restore(); } }); };
const card = (u, big, small, o = {}) => screen(() => { fill(o.bg || "#0B0913", 0, 0, W, H); const k = back(u / 0.22, 2.2); x.translate(MX, MY - 20); x.scale(k, k); text(big, 0, small ? -40 : 0, 168, { color: GOLD, line: 44, max: 1700 }); if (small) text(small, 0, 120, 78, { color: "#fff", line: 22, max: 1600 }); });
// who stands where, who looks at whom. The one who speaks hops a little and is looked at by the others
function crowd(st, o = {}) {
  const c = st.place.cast, sp = st.who, me = c[sp]; Object.entries(c).sort((a, b) => a[1][1] - b[1][1]).forEach(([id, [X, Y, r, b = {}]]) => {
    if (o.skip && o.skip.includes(id)) return; const talk = S.talk(id), mood = st.f[id] || "calm", dx = me && id !== sp ? clamp((me[0] - X) / 500, -1, 1) : b.face || 0, dy = me && id !== sp ? clamp((me[1] - Y) / 500, -0.6, 0.6) : 0, laugh = mood === "happy" && id !== sp && o.laugh ? Math.abs(Math.sin(S.T * 11 + X)) * r * 0.16 : 0, hop = id === sp ? Math.abs(Math.sin(S.u * 10)) * r * 0.12 * Math.exp(-S.u * 2.2) : 0;
    ball(id, X, Y - hop - laugh, r, { mood, talk, look: [dx, dy], ground: b.ground, lift: (hop + laugh) / r, ...b.o, ...(o.of || {})[id] });
  });
}
function film(o) { // o: cast, props, places, cams, over
  const fs = require("fs"), EP = JSON.parse(fs.readFileSync(process.argv[2], "utf8")), shots = {}; let at, f = {};
  for (const l of EP.lines) {
    if (l.at && l.at !== at) { at = l.at; f = {}; } f = { ...f, ...(l.f || {}) }; const place = o.places[at], st = { at, place, who: l.who, f, cam: l.cam || "c", line: l }; if (!place) throw new Error("NO PLACE " + at + " in " + l.scene); if (!"wmcx".includes(st.cam) && !o.cams[st.cam]) throw new Error("NO CAM " + st.cam);
    shots[l.scene] = (u, s) => {
      Object.assign(st, { u, s, v: u - s.say, k: clamp(u / s.len), left: s.len - u }); if (!place.cast[l.who] && "mcx".includes(st.cam)) throw new Error(l.who + " is not in " + at); const p = place.cast[l.who] || [MX, MY, 200], [X, Y, r] = p, side = X < MX ? 1 : -1, z0 = place.zoom || 1;
      x.setTransform(K, 0, 0, K, 0, 0); fill(place.sky || "#0b1c36", 0, 0, W, H);
      if (o.cams[st.cam]) return o.cams[st.cam](u, st, s);
      if (st.cam === "w") look(MX, MY, 1 + 0.035 * st.k); else { const size = { m: 0.24, c: 0.33, x: 0.46 }[st.cam], z = Math.min(size * H / r, 6) * z0 * (1 + 0.05 * st.k); look(X + side * (st.cam === "m" ? 0.30 : st.cam === "c" ? 0.20 : 0) * W / z, Y + (st.cam === "x" ? 0.10 : 0.06) * H / z, z, st.f[l.who] === "rage" ? { sh: 5 } : {}); }
      place.draw(st, u, s); if (l.card && u < l.card[2]) card(u, l.card[0], l.card[1]); if (st.cam === "x" && st.f[l.who] === "rage") lines(MX, MY, 0.28);
    };
  }
  const say = o.shots || {}; return P.show({ view: o.view || [0, 20, 200], mark: [], cast: o.cast, props: o.props, over: o.over, thumb: o.thumb, shots: { ...shots, ...say } });
}
module.exports = { ...P, K, look, fill, grad, glow, box, line, cord, cloud, sea, stars, palm, sign, screenOf, paper, card, crowd, film };
