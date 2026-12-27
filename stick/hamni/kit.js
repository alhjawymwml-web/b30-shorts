// حمني: the stick figure of channel 1 and the people around him. All by code, no pictures. NODE_PATH: @napi-rs/canvas, FONT: bold.ttf
// person(x, {X, Y, z, ...}) draws somebody whose feet stand at X,Y. Units: feet 0, hip -300, shoulders -530, middle of the head -690, radius 128.
const INK = "#17131c", clamp = (v, a = 0, b = 1) => Math.max(a, Math.min(b, v));
const P = (x) => {
  const path = (p) => { x.beginPath(); p.forEach((q, i) => i ? (q.length === 6 ? x.bezierCurveTo(...q) : q.length === 4 ? x.quadraticCurveTo(...q) : x.lineTo(...q)) : x.moveTo(...q)); };
  const line = (p, w = 18, c = INK) => { path(p); x.lineWidth = w; x.strokeStyle = c; x.lineCap = x.lineJoin = "round"; x.stroke(); };
  const fill = (p, c, l = 11) => { path(p); x.closePath(); if (c) { x.fillStyle = c; x.fill(); } if (l) { x.lineWidth = l; x.strokeStyle = INK; x.lineJoin = "round"; x.stroke(); } };
  const E = (X, Y, a, b, c, l = 0, r = 0) => { x.beginPath(); x.ellipse(X, Y, Math.max(0.1, a), Math.max(0.1, b), r, 0, 7); if (c) { x.fillStyle = c; x.fill(); } if (l) { x.lineWidth = l; x.strokeStyle = INK; x.stroke(); } };
  const text = (s, X, Y, z, c = INK, o = {}) => { x.save(); x.font = `${z}px S`; x.textAlign = o.align || "center"; x.textBaseline = "middle"; x.direction = o.dir || "rtl"; if (o.line) { x.lineWidth = o.line; x.strokeStyle = o.lc || INK; x.lineJoin = "round"; x.strokeText(s, X, Y); } x.fillStyle = c; x.fillText(s, X, Y); x.restore(); };
  return { path, line, fill, E, text };
};
// an arm or a leg: from a to b with two bones, side = where the elbow goes
const bend = (a, b, l, side) => { const dx = b[0] - a[0], dy = b[1] - a[1], d = Math.min(Math.hypot(dx, dy) || 1, l * 1.98), h = Math.sqrt(Math.max(0, l * l - d * d / 4)), n = Math.hypot(dx, dy) || 1; return [a[0] + dx / 2 - side * h * dy / n, a[1] + dy / 2 + side * h * dx / n]; };
const FACES = { // lid 0 open .. 1 shut, brow [left angle, right angle, height], mouth, look [x, y], big = size of the eyes
  calm: { lid: 0.46, brow: [0.05, -0.16, 0], mouth: "side", look: [0.4, 0.1] }, bored: { lid: 0.56, brow: [0.02, -0.02, 6], mouth: "flat", look: [0, 0.2] },
  shock: { lid: 0, brow: [-0.18, 0.18, -34], mouth: "o", look: [0, 0], big: 1.22, dot: 0.6 }, laugh: { lid: 1, brow: [-0.12, 0.12, -14], mouth: "laugh", look: [0, 0] },
  angry: { lid: 0.22, brow: [0.38, -0.38, 12], mouth: "teeth", look: [0, 0.1] }, sad: { lid: 0.25, brow: [-0.36, 0.36, -4], mouth: "sad", look: [0, 0.5] }, sly: { lid: 0.5, brow: [0.12, -0.3, -4], mouth: "smile", look: [0.6, 0] }, happy: { lid: 0.05, brow: [-0.1, 0.1, -16], mouth: "smile", look: [0, 0] } };
const HAIR = {
  hamni: ({ fill, line }) => { fill([[-118, -36], [-140, -118, -84, -172], [-96, -214, -36, -196], [-10, -246, 44, -204], [104, -222, 112, -160], [156, -124, 118, -34], [96, -86, 40, -92], [-20, -70, -58, -98], [-98, -84, -118, -36]], INK, 6); line([[-40, -150], [-10, -172, 26, -150]], 8, "#4a4356"); line([[44, -146], [70, -158, 88, -128]], 8, "#4a4356"); },
  side: ({ fill }) => fill([[-126, -10], [-150, -130, -20, -160], [110, -176, 128, -6], [112, -74, 30, -92], [-70, -96, -126, -10]], "#3a2a22", 6),
  bald: ({ line }) => { line([[-126, 10], [-140, -20], [-124, -44]], 14); line([[126, 10], [140, -20], [124, -44]], 14); line([[-20, -128], [6, -166, 34, -140]], 7); },
  long: ({ fill }) => fill([[-128, 40], [-170, -150, 0, -160], [170, -150, 128, 40], [150, 120, 118, 150], [120, 20, 96, -50], [20, -70, -60, -96], [-100, -40, -118, 150], [-150, 120, -128, 40]], "#2a1c16", 6),
};
function person(x, o) {
  const { path, line, fill, E, text } = P(x), z = o.z || 1, d = o.dir || 1, f = { ...FACES[o.face || "calm"], ...(o.f || {}) }, skin = o.skin || "#fff", up = o.up || 0, top = o.top || "#e8472f", lean = o.lean || 0, by = -(o.breath || 0) * 5;
  x.save(); x.translate(o.X, o.Y); x.scale(z * d, z);
  if (o.shadow !== 0) E(0, 12, 170, 22, "rgba(0,0,0,0.16)");
  x.translate(0, -up);
  // legs
  const w = o.walk, sw = w == null ? 0 : Math.sin(w), hip = -300 + (w == null ? 0 : -8 * Math.abs(Math.cos(w)));
  const L = [w == null ? -58 : -110 * sw, w == null ? 0 : -50 * Math.max(0, Math.cos(w))], R = [w == null ? 58 : 110 * sw, w == null ? 0 : -50 * Math.max(0, -Math.cos(w))];
  for (const [q, s] of [[L, -1], [R, 1]]) { const a = [s * 14, hip], b = [q[0], q[1] - 22], k = w == null ? [q[0] * 0.72, (hip + b[1]) / 2] : bend(a, b, 152, -1); line([a, k, b]); const e = s < 0 && w == null ? -1 : 1; if (o.shoe === "slipper") { line([b, [q[0], q[1] - 12]], 18); fill([[q[0] - 26 * e, q[1] - 10], [q[0] + 64 * e, q[1] - 10], [q[0] + 72 * e, q[1] + 8], [q[0] - 32 * e, q[1] + 8]], "#2f9e63", 8); line([[q[0] + 6 * e, q[1] - 12], [q[0] + 26 * e, q[1] - 34, q[0] + 48 * e, q[1] - 12]], 11, "#2f9e63"); } else fill([[q[0] - 18 * e, q[1] - 26], [q[0] + 34 * e, q[1] - 28, q[0] + 64 * e, q[1] + 6], [q[0] - 22 * e, q[1] + 6]], o.shoe || INK, 8); }
  if (o.pants) o.pants(P(x), hip, x);
  x.save(); x.translate(0, hip); x.rotate(lean); x.translate(0, by);
  const back = (s) => { const h = (o.hands || [])[s < 0 ? 0 : 1]; const a = [s * (o.thin ? 3 : 50), -206], b = h ? [h[0], h[1]] : [s * 104, -14], k = bend(a, b, 118, h && h[2] != null ? h[2] : -s); line([a, k, b], 18); if (o.sleeve !== 0) line([a, [a[0] + (k[0] - a[0]) * 0.72, a[1] + (k[1] - a[1]) * 0.72]], 40, INK), line([a, [a[0] + (k[0] - a[0]) * 0.7, a[1] + (k[1] - a[1]) * 0.7]], 24, top); const p = (o.hold || [])[s < 0 ? 0 : 1]; if (p) { x.save(); x.translate(...b); x.scale(d, 1); p(P(x), x); x.restore(); } E(b[0], b[1], 18, 18, skin, 9); };
  if (!o.front) { back(-1); back(1); }
  // body
  const B = [[-34, -244], [34, -244], [66, -240, 64, -196], [50, -4], [50, 8, 38, 8], [-38, 8], [-50, 8, -50, -4], [-64, -196], [-66, -240, -34, -244]];
  if (o.thin) line([[0, -270], [0, 0]], 20); else {
  fill(B, top, 0); x.save(); path(B); x.closePath(); x.clip();
  if (o.wear === "track") { line([[-46, -250], [-32, 10]], 9, "#fff"); line([[-30, -250], [-18, 10]], 9, "#fff"); line([[46, -250], [32, 10]], 9, "#fff"); line([[30, -250], [18, 10]], 9, "#fff"); line([[0, -240], [0, 10]], 7, "#2b1a1a"); }
  if (o.wear === "suit") { fill([[-26, -244], [26, -244], [0, -70]], "#fff", 6); fill([[-9, -232], [9, -232], [16, -120], [0, -92], [-16, -120]], o.tie || "#c9281f", 5); }
  if (o.wear === "shirt") { line([[0, -230], [0, 10]], 5, "rgba(0,0,0,0.35)"); E(0, -160, 5, 5, INK); E(0, -100, 5, 5, INK); E(0, -40, 5, 5, INK); }
  x.restore(); fill(B, null, 11); line([[0, -250], [0, -276]], 22); if (o.wear === "track") fill([[-34, -262], [34, -262], [26, -230], [-26, -230]], top, 9);
  }
  if (o.dress) o.dress(P(x), x);
  if (o.front) { back(-1); if (!o.over) back(1); }
  // head
  x.save(); x.translate(0, -388 + (o.nod || 0)); x.translate(0, 120); x.rotate(o.tilt || 0); x.translate(0, -120); E(0, 0, 126, 130, skin, 14); (HAIR[o.hair || "hamni"] || (() => {}))(P(x)); if (o.hat) o.hat(P(x), x);
  const eye = (X, l) => { const r = 37 * (f.big || 1), lid = clamp(Math.max(f.lid, o.blink || 0)); if (lid > 0.92) { line(f.mouth === "laugh" ? [[X - 30, 4], [X, -30, X + 30, 4]] : [[X - 30, -4], [X, 10, X + 30, -4]], 11); return; } x.save(); x.beginPath(); x.ellipse(X, -6, r * 0.86, r, 0, 0, 7); x.clip(); x.fillStyle = "#fff"; x.fillRect(X - 60, -70, 120, 130); E(X + f.look[0] * r * 0.42, -6 + f.look[1] * r * 0.42, r * 0.42 * (f.dot || 1), r * 0.48 * (f.dot || 1), INK); x.fillStyle = skin; x.fillRect(X - 60, -80, 120, 80 - 6 - r + 2 * r * lid); if (lid > 0.02) { x.fillStyle = INK; x.fillRect(X - 60, -6 - r + 2 * r * lid - 4, 120, 9); } x.restore(); E(X, -6, r * 0.86, r, null, 8); };
  eye(-44); eye(48); for (const [X, a] of [[-46, f.brow[0]], [50, f.brow[1]]]) { x.save(); x.translate(X, -58 + f.brow[2]); x.rotate(a); line([[-38, 0], [38, 0]], 19); x.restore(); }
  if (o.glasses) { E(-44, -6, 47, 45, null, 9); E(48, -6, 47, 45, null, 9); line([[-2, -10], [6, -10]], 9); }
  const m = o.talk == null ? null : clamp(o.talk), Y = 70; // talk 0..1 = open mouth of the voice
  if (m != null && m > 0.08) { fill([[-34, Y - 6], [0, Y - 16, 38, Y - 8], [44, Y + 20 + 40 * m, 2, Y + 14 + 58 * m], [-42, Y + 20 + 40 * m, -34, Y - 6]], "#5b1020", 9); if (m > 0.45) E(2, Y + 40 * m, 17, 11 * m, "#e8647a"); }
  else ({ side: () => { line([[-28, Y + 6], [18, Y + 10, 46, Y - 8]], 12); }, flat: () => line([[-30, Y + 4], [36, Y + 2]], 12), smile: () => line([[-40, Y - 6], [4, Y + 38, 50, Y - 12]], 12), sad: () => line([[-36, Y + 20], [2, Y - 14, 42, Y + 20]], 12), o: () => E(4, Y + 14, 22, 28, "#5b1020", 9), laugh: () => { fill([[-54, Y - 14], [4, Y + 2, 60, Y - 16], [54, Y + 56, 4, Y + 54], [-46, Y + 54, -54, Y - 14]], "#5b1020", 10); E(6, Y + 34, 24, 13, "#e8647a"); }, teeth: () => { fill([[-46, Y - 4], [2, Y - 18, 52, Y - 6], [54, Y + 30], [2, Y + 20, -48, Y + 32]], "#fff", 9); line([[-14, Y - 10], [-16, Y + 24]], 6); line([[20, Y - 12], [20, Y + 22]], 6); } })[f.mouth]();
  if (o.stache) fill([[4, 40], [-40, 26, -78, 66], [-40, 74, 4, 60], [48, 74, 86, 66], [48, 26, 4, 40]], o.stache, 6);
  x.restore(); if (o.over) back(1); // the hand in front of the face
  x.restore(); x.restore();
}
// things for the hands, drawn around the hand
const paper = ({ fill, line }) => { fill([[-60, -150], [44, -156], [54, 6], [-52, 12]], "#fff", 8); line([[-34, -118], [18, -121]], 9, "#17131c"); for (const q of [-86, -60, -34]) line([[-36, q], [30, q - 4]], 6, "#9aa1b3"); };
const tea = ({ fill, line, E }) => { fill([[-22, -62], [22, -62], [10, -30, 22, -2], [-22, -2], [-10, -30, -22, -62]], "#fff", 7); fill([[-17, -46], [17, -46], [8, -28, 18, -7], [-18, -7], [-8, -28, -17, -46]], "#b4431c", 0); E(0, 4, 40, 8, "#fff", 7); };
const HAMNI = { hair: "hamni", top: "#f0542d", wear: "track", shoe: "slipper" };
module.exports = { INK, P, person, FACES, HAIR, HAMNI, tea, paper, clamp };
