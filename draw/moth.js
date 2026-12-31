// The empty wallet lives (f11, "moth": 1 in a shot): a moth climbs out, flies around his head and sits down on his cap (never on the face: it hides the look, viewers 31-12); a paper with what is left of the salary comes out of the wallet. Numbers = pixels of the small picture (432 x 768).
const INK = "#17110f", cl = (v) => Math.max(0, Math.min(1, v)), ease = (v) => { v = cl(v); return v * v * (3 - 2 * v); };
function moth(x, X, Y, z, w, a = 0) {
  x.save(); x.translate(X, Y); x.rotate(a); x.scale(z, z); x.lineJoin = x.lineCap = "round"; x.strokeStyle = INK; x.lineWidth = 3;
  for (const k of [-1, 1]) { x.save(); x.scale(k * (0.25 + 0.75 * Math.abs(w)), 1);  // round soft wings like the drawings around it
    x.beginPath(); x.moveTo(3, 2); x.bezierCurveTo(26, 0, 46, 14, 42, 32); x.bezierCurveTo(38, 50, 12, 44, 3, 14); x.closePath(); x.fillStyle = "#b79f86"; x.fill(); x.stroke();
    x.beginPath(); x.moveTo(3, -4); x.bezierCurveTo(12, -40, 50, -58, 64, -40); x.bezierCurveTo(74, -22, 44, 8, 4, 6); x.closePath(); x.fillStyle = "#d8c3a6"; x.fill(); x.stroke(); x.lineWidth = 1.6; for (const [a, b] of [[44, -30], [40, -12]]) { x.beginPath(); x.moveTo(8, -2); x.quadraticCurveTo(24, (b - 6), a, b); x.stroke(); }
    x.beginPath(); x.arc(47, -30, 6.5, 0, 7); x.fillStyle = "#8a6d50"; x.fill(); x.lineWidth = 3; x.restore(); }
  x.beginPath(); x.ellipse(0, 2, 6, 19, 0, 0, 7); x.fillStyle = "#8a6d50"; x.fill(); x.stroke(); for (const k of [-1, 1]) { x.beginPath(); x.moveTo(k * 2, -16); x.quadraticCurveTo(k * 6, -30, k * 15, -33); x.stroke(); } for (const k of [-1, 1]) { x.beginPath(); x.arc(k * 3.4, -12, 3.6, 0, 7); x.fillStyle = "#fff"; x.fill(); x.lineWidth = 1.6; x.stroke(); x.beginPath(); x.arc(k * 3.4, -11, 1.4, 0, 7); x.fillStyle = INK; x.fill(); } x.restore();
}
function wallet(x, T, W) {  // T = seconds in the shot, W = start of every word in the shot
  const up = (T - W[2]) / 0.22, k = up <= 0 ? 0 : up >= 1 ? 1 : 1 + 2.7 * (up - 1) ** 3 + 1.7 * (up - 1) ** 2;
  if (k > 0) { x.save(); x.beginPath(); x.rect(0, 0, 432, 547); x.clip(); x.translate(210, 550 + 92 * (1 - k)); x.scale(0.74, 0.74); x.rotate(-0.04 + 0.015 * Math.sin(T * 5)); x.fillStyle = "#fffdf4"; x.strokeStyle = INK; x.lineWidth = 3.4; x.beginPath(); x.roundRect(-78, -126, 156, 196, 6); x.fill(); x.stroke(); x.textAlign = "center"; x.textBaseline = "middle"; x.direction = "rtl"; x.fillStyle = "#17110f"; x.font = "27px S"; x.fillText("باقي الراتب", 0, -104); x.fillStyle = "#d3211c"; x.font = "56px S"; x.direction = "ltr"; x.fillText("250", 0, -64); x.fillStyle = "#17110f"; x.direction = "rtl"; x.font = "25px S"; x.fillText("دينار", 0, -27); x.restore(); }
  const a = W[0] + 0.25, b = W[3] + 0.35, u = (T - a) / (b - a); if (u <= 0) { moth(x, 210, 540, 0.6, 0.5 + 0.3 * Math.sin(T * 9)); return; }
  if (u < 1) { const q = -0.3 + u * 7.0, r = 205 * Math.sin(Math.PI * cl(u * 0.93 + 0.05)), X = 210 + (128 - 210) * u + r * Math.sin(q), Y = 540 + (112 - 540) * ease(u * 1.15) - 60 * Math.sin(Math.PI * u) + 40 * Math.cos(q * 1.3) * Math.sin(Math.PI * u); moth(x, X, Y, 0.6 + 0.3 * ease(u * 2), Math.sin(T * 46), 0.5 * Math.cos(q)); }
  else moth(x, 128, 112 - 8 * Math.sin(Math.PI * cl((T - b) / 0.16)), 0.9, 0.62 + 0.38 * Math.sin(T * 5), 0.05 * Math.sin(T * 3));
}
function fly(x, T, W, q) {  // "fly": {"word": 3, "from": [x, y], "to": [x, y], "z": 1.1}: it peeps out of the wallet, comes out at this word, flies one round and sits down on the nose. Pixels of the small picture
  const [X0, Y0] = q.from, [X1, Y1] = q.to, a = (W[q.word] ?? 0.6) - 0.1, u = (T - a) / 1.5, z = q.z;
  if (u <= 0) { x.save(); x.beginPath(); x.rect(0, 0, 999, Y0 + 4); x.clip(); moth(x, X0, Y0 + 14 * z - 16 * z * ease(T / 0.5), z * 0.8, 0.35 + 0.2 * Math.sin(T * 9)); x.restore(); return; }
  if (u < 1) { const e = ease(u), s = Math.sin(Math.PI * u); moth(x, X0 + (X1 - X0) * e - 95 * Math.sin(Math.PI * 2 * u) * s - 40 * s, Y0 + (Y1 - Y0) * e - 70 * s * Math.sin(Math.PI * u), z * (0.8 + 0.5 * s + 0.2 * e), Math.sin(T * 46), 0.5 * Math.cos(u * 7)); }
  else moth(x, X1, Y1 - 6 * Math.sin(Math.PI * cl((T - a - 1.5) / 0.16)), z, 0.62 + 0.38 * Math.sin(T * 5), 0.05 * Math.sin(T * 3));
}
module.exports = { wallet, moth, fly };
