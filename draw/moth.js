// The empty wallet lives (f11, "moth": 1 in a shot): a moth climbs out, flies around his head and sits down on his nose; a paper with what is left of the salary comes out of the wallet. Numbers = pixels of the small picture (576 x 1024).
const INK = "#17110f", cl = (v) => Math.max(0, Math.min(1, v)), ease = (v) => { v = cl(v); return v * v * (3 - 2 * v); };
function moth(x, X, Y, z, w, a = 0) {
  x.save(); x.translate(X, Y); x.rotate(a); x.scale(z, z); x.lineJoin = x.lineCap = "round"; x.strokeStyle = INK; x.lineWidth = 3;
  for (const k of [-1, 1]) { x.save(); x.scale(k * (0.25 + 0.75 * Math.abs(w)), 1); for (const [p, c] of [[[[3, 2], [40, 6], [34, 40], [4, 14]], "#8b93a0"], [[[3, -4], [30, -46], [66, -34], [48, 4], [4, 6]], "#a9b0bc"]]) { x.beginPath(); x.moveTo(...p[0]); for (let i = 1; i < p.length; i++) x.lineTo(...p[i]); x.closePath(); x.fillStyle = c; x.fill(); x.stroke(); } x.beginPath(); x.arc(38, -20, 6, 0, 7); x.fillStyle = "#5d6470"; x.fill(); x.restore(); }
  x.beginPath(); x.ellipse(0, 2, 6, 19, 0, 0, 7); x.fillStyle = "#6d7480"; x.fill(); x.stroke(); for (const k of [-1, 1]) { x.beginPath(); x.moveTo(k * 2, -16); x.quadraticCurveTo(k * 6, -30, k * 15, -33); x.stroke(); } for (const k of [-1, 1]) { x.beginPath(); x.arc(k * 3.4, -12, 3.6, 0, 7); x.fillStyle = "#fff"; x.fill(); x.lineWidth = 1.6; x.stroke(); x.beginPath(); x.arc(k * 3.4, -11, 1.4, 0, 7); x.fillStyle = INK; x.fill(); } x.restore();
}
function wallet(x, T, W) {  // T = seconds in the shot, W = start of every word in the shot
  const up = (T - W[2]) / 0.22, k = up <= 0 ? 0 : up >= 1 ? 1 : 1 + 2.7 * (up - 1) ** 3 + 1.7 * (up - 1) ** 2;
  if (k > 0) { x.save(); x.beginPath(); x.rect(0, 0, 576, 629); x.clip(); x.translate(281, 632 + 122 * (1 - k)); x.rotate(-0.04 + 0.015 * Math.sin(T * 5)); x.fillStyle = "#fffdf4"; x.strokeStyle = INK; x.lineWidth = 3.4; x.beginPath(); x.roundRect(-78, -126, 156, 196, 6); x.fill(); x.stroke(); x.textAlign = "center"; x.textBaseline = "middle"; x.direction = "rtl"; x.fillStyle = "#17110f"; x.font = "27px S"; x.fillText("باقي الراتب", 0, -104); x.fillStyle = "#d3211c"; x.font = "56px S"; x.direction = "ltr"; x.fillText("250", 0, -64); x.fillStyle = "#17110f"; x.direction = "rtl"; x.font = "25px S"; x.fillText("دينار", 0, -27); x.restore(); }
  const a = W[0] + 0.25, b = W[3] + 0.35, u = (T - a) / (b - a); if (u <= 0) { moth(x, 330, 612, 0.7, 0.5 + 0.3 * Math.sin(T * 9)); return; }
  if (u < 1) { const q = -0.3 + u * 7.0, r = 205 * Math.sin(Math.PI * cl(u * 0.93 + 0.05)), X = 330 + (296 - 330) * u + r * Math.sin(q), Y = 612 + (326 - 612) * ease(u * 1.15) - 60 * Math.sin(Math.PI * u) + 40 * Math.cos(q * 1.3) * Math.sin(Math.PI * u); moth(x, X, Y, 0.7 + 0.5 * ease(u * 2), Math.sin(T * 46), 0.5 * Math.cos(q)); }
  else moth(x, 296, 326 - 8 * Math.sin(Math.PI * cl((T - b) / 0.16)), 1.2, 0.62 + 0.38 * Math.sin(T * 5), 0.05 * Math.sin(T * 3));
}
module.exports = { wallet, moth };
