// An Iraqi street, painted by our own code: brick houses with flat roofs, water tanks, air coolers and the wires of the generator. The hole of f11 comes from the old picture. node draw/street.js OLD.jpg OUT.jpg   (grid 900 x 1600)
const fs = require("fs"), { createCanvas, loadImage } = require("@napi-rs/canvas"), [, , OLD, OUT] = process.argv;
const VX = 450, VY = 607, INK = "#17110f";
(async () => {
  const old = await loadImage(OLD), c = createCanvas(1080, 1920), x = c.getContext("2d"); x.scale(1.2, 1.2); x.lineJoin = x.lineCap = "round";
  const poly = (q, f, lw = 3.4) => { x.beginPath(); q.forEach(([a, b], i) => (i ? x.lineTo(a, b) : x.moveTo(a, b))); x.closePath(); if (f) { x.fillStyle = f; x.fill(); } if (lw) { x.strokeStyle = INK; x.lineWidth = lw; x.stroke(); } };
  const lin = (y0, y1, a, b) => { const g = x.createLinearGradient(0, y0, 0, y1); g.addColorStop(0, a); g.addColorStop(1, b); return g; };
  x.fillStyle = lin(0, 740, "#5fd0f5", "#d6f4fb"); x.fillRect(0, 0, 900, 760);
  const cloud = (X, Y, z) => { x.fillStyle = "#fff"; x.beginPath(); for (const [a, b, r] of [[-60, 0, 30], [-22, -20, 40], [28, -12, 36], [64, 2, 26]]) { x.moveTo(X + a * z + r * z, Y + b * z); x.arc(X + a * z, Y + b * z, r * z, 0, 7); } x.rect(X - 80 * z, Y, 160 * z, 28 * z); x.fill(); }; cloud(330, 210, 0.9); cloud(600, 330, 0.7);
  // the far end of the street: low houses and two palms
  for (const [a, b, h, f] of [[285, 370, 120, "#d9b98c"], [365, 452, 88, "#c99f74"], [446, 540, 132, "#e3c79b"], [532, 625, 100, "#cfa67a"]]) { poly([[a, 745], [a, 745 - h], [b, 745 - h], [b, 745]], f, 2.4); for (let k = a + 14; k < b - 22; k += 28) poly([[k, 700 - h * 0.3], [k + 12, 700 - h * 0.3], [k + 12, 718 - h * 0.3], [k, 718 - h * 0.3]], "#5b7f93", 1.8); }
  const palm = (X, Y, z) => { x.strokeStyle = INK; x.lineWidth = 13 * z; x.beginPath(); x.moveTo(X, Y); x.quadraticCurveTo(X + 8 * z, Y - 90 * z, X, Y - 170 * z); x.stroke(); x.strokeStyle = "#8a6238"; x.lineWidth = 8 * z; x.stroke(); for (let i = 0; i < 9; i++) { const a = -Math.PI * (0.02 + i * 0.12), L = 78 * z, ex = X + Math.cos(a) * L, ey = Y - 170 * z + Math.sin(a) * L * 0.7 + 26 * z; x.beginPath(); x.moveTo(X, Y - 172 * z); x.quadraticCurveTo(X + Math.cos(a) * L * 0.6, Y - 172 * z + Math.sin(a) * L * 0.95 - 8 * z, ex, ey); x.quadraticCurveTo(X + Math.cos(a) * L * 0.45, Y - 172 * z + Math.sin(a) * L * 0.55 + 10 * z, X, Y - 172 * z); x.fillStyle = i % 2 ? "#4f8f4c" : "#5fa257"; x.fill(); x.lineWidth = 2; x.strokeStyle = INK; x.stroke(); } }; palm(408, 742, 0.95); palm(498, 742, 0.75);
  const tank = (X, Y, z, f) => { x.lineWidth = 2.8; x.strokeStyle = INK; for (const k of [-1, 1]) { x.beginPath(); x.moveTo(X + k * 26 * z, Y); x.lineTo(X + k * 26 * z, Y - 16 * z); x.stroke(); } x.beginPath(); x.roundRect(X - 38 * z, Y - 78 * z, 76 * z, 62 * z, 10 * z); x.fillStyle = f; x.fill(); x.stroke(); x.beginPath(); x.roundRect(X - 14 * z, Y - 88 * z, 28 * z, 11 * z, 4); x.fill(); x.stroke(); x.fillStyle = "rgba(255,255,255,.35)"; x.fillRect(X - 28 * z, Y - 70 * z, 9 * z, 46 * z); };
  // one side of the street; k = 1 left, -1 right. X counts from the picture edge to the middle, heights are given at the edge
  for (const k of [1, -1]) {
    const px = (u) => (k > 0 ? u : 900 - u), at = (u, y0) => [px(u), VY + (y0 - VY) * (450 - u) / 450], quad = (a, b, t, d, f, lw) => poly([at(a, t), at(b, t), at(b, d), at(a, d)], f, lw);
    const H = k > 0 ? [[232, 300, 150, "#d8a878", "#c08e60"], [120, 232, 20, "#e6cfa2", "#d2b684"], [-40, 120, 190, "#c9805c", "#ab6646"]] : [[236, 300, 60, "#c9805c", "#ab6646"], [118, 236, 170, "#ead7b0", "#d5bd8e"], [-40, 118, -10, "#d9b07c", "#c09560"]];
    for (const [a, b, top, f, dark] of H) {
      const [fx, fy] = at(a, top), gy = at(a, 930)[1]; poly([[fx, fy], [fx - k * 160, fy], [fx - k * 160, gy], [fx, gy]], dark);  // the wall that looks at us
      const m = (a + b) / 2, r = at(Math.max(m, 20), top); tank(r[0] - k * 12, r[1] - 4, (450 - Math.max(m, 20)) / 430, top < 100 ? "#3f8fd0" : "#d94f43");
      quad(a, b, top, 930, f); quad(a, b, top, top + 42, dark, 2.6); quad(a, b, 860, 930, "#9b8f80", 2.4);
      const S = (b - a) / 160; x.strokeStyle = "rgba(60,30,10,.28)"; x.lineWidth = 1.6; for (let y = top + 90, i = 0; y < 850; y += 36, i++) for (let q = 0.06 + (i % 2) * 0.17; q < 0.9; q += 0.42) { const p = at(a + (b - a) * q, y), z = at(a + (b - a) * (q + 0.1), y); if (Math.sin(i * 7 + q * 31) > 0.35) { x.beginPath(); x.moveTo(...p); x.lineTo(...z); x.stroke(); } }
      for (const y of [top + 95, top + 330]) if (y + 150 < 720) for (const [u, v] of [[0.14, 0.42], [0.58, 0.86]]) { quad(a + (b - a) * u, a + (b - a) * v, y, y + 135, "#6b4a30", 2.6); quad(a + (b - a) * (u + 0.03), a + (b - a) * (v - 0.03), y + 12, y + 123, "#7fb6cf", 2); quad(a + (b - a) * (u + 0.03), a + (b - a) * (v - 0.03), y + 62, y + 72, "#6b4a30", 0); }
      quad(a + (b - a) * 0.56, a + (b - a) * 0.86, 700, 930, "#3f6f64", 2.8); quad(a + (b - a) * 0.60, a + (b - a) * 0.82, 722, 800, "#558c7f", 1.8);
      quad(a + (b - a) * 0.12, a + (b - a) * 0.42, 672, 800, "#b9c3c4", 2.8); for (let i = 1; i < 5; i++) quad(a + (b - a) * 0.15, a + (b - a) * 0.39, 672 + i * 24, 678 + i * 24, "#6f7b7d", 0);  // the air cooler
    }
    poly([at(-20, 928), at(300, 928), at(300, 985), at(-20, 985)], "#c9c4b8", 3); poly([at(-20, 985), at(300, 985), at(300, 1012), at(-20, 1012)], "#8f8a80", 3);
  }
  // road
  x.fillStyle = lin(738, 1600, "#8d9094", "#84878d"); x.beginPath(); x.moveTo(300, 742); x.lineTo(600, 742); x.lineTo(...[900, 1012]); x.lineTo(900, 1600); x.lineTo(0, 1600); x.lineTo(0, 1012); x.closePath(); x.fill(); x.strokeStyle = INK; x.lineWidth = 2.6; x.beginPath(); x.moveTo(300, 742); x.lineTo(600, 742); x.stroke();
  for (const [a, b] of [[790, 822], [872, 924], [1000, 1080], [1170, 1290], [1420, 1600]]) { const w = (y) => (y - VY) * 0.047; x.fillStyle = "#e9e9e6"; x.beginPath(); x.moveTo(452 - w(a), a); x.lineTo(452 + w(a), a); x.lineTo(452 + w(b), b); x.lineTo(452 - w(b), b); x.fill(); }
  x.strokeStyle = "rgba(40,42,48,.45)"; x.lineWidth = 2.6; for (const q of [[[90, 1110], [150, 1128], [172, 1160], [230, 1172]], [[790, 1060], [742, 1082], [730, 1120]], [[120, 1500], [190, 1484], [224, 1510]], [[700, 1520], [760, 1500], [830, 1512]]]) { x.beginPath(); q.forEach((p, i) => (i ? x.lineTo(...p) : x.moveTo(...p))); x.stroke(); }
  // the hole of the old picture
  x.save(); x.beginPath(); x.ellipse(452, 1336.5, 354, 126, 0, 0, 7); x.clip(); x.drawImage(old, 0, 0, 900, 1600); x.restore(); x.strokeStyle = INK; x.lineWidth = 4; x.beginPath(); x.ellipse(452, 1336.5, 354, 126, 0, 0, 7); x.stroke();
  // poles and the wires of the generator
  const pole = (X, y0, y1, w) => { poly([[X - w, y1], [X - w * 0.7, y0], [X + w * 0.7, y0], [X + w, y1]], "#7a5a3c", 2.8); for (const d of [26, 58]) poly([[X - w * 7, y0 + d], [X + w * 7, y0 + d], [X + w * 7, y0 + d + w * 1.1], [X - w * 7, y0 + d + w * 1.1]], "#5f452d", 2.2); };
  pole(262, 300, 790, 6.5); pole(640, 300, 790, 6.5); x.strokeStyle = "#2a2422"; for (let i = 0; i < 9; i++) { x.lineWidth = 2.2 + (i % 3) * 0.5; const s = 30 + ((i * 37) % 60); x.beginPath(); x.moveTo(218 + i * 11, 330 + (i % 2) * 32); x.quadraticCurveTo(450, 340 + s * 1.5, 596 + i * 11, 330 + ((i + 1) % 2) * 32); x.stroke(); if (i % 2) { x.beginPath(); x.moveTo(218 + i * 11, 332); x.quadraticCurveTo(110, 250 + s, -10, 120 + i * 22); x.stroke(); x.beginPath(); x.moveTo(684 - i * 6, 332); x.quadraticCurveTo(800, 240 + s, 910, 90 + i * 24); x.stroke(); } }
  fs.writeFileSync(OUT, c.toBuffer("image/jpeg", 94));
})();
