const { createCanvas, GlobalFonts } = require("@napi-rs/canvas"), fs = require("fs"); GlobalFonts.registerFromPath(process.argv[2], "S");
const W = 1620, H = 1100, cv = createCanvas(W, H), x = cv.getContext("2d"), INK = "#1b1622", SK = "#d99a66", SK2 = "#c07f4d"; x.lineJoin = x.lineCap = "round";
const P = (d, f, w = 9) => { const p = new (require("@napi-rs/canvas").Path2D)(d); if (f) { x.fillStyle = f; x.fill(p); } if (w) { x.lineWidth = w; x.strokeStyle = INK; x.stroke(p); } };
const E = (a, b, r, s, f, w = 9, k = 0) => { x.beginPath(); x.ellipse(a, b, r, s, k, 0, 7); if (f) { x.fillStyle = f; x.fill(); } if (w) { x.lineWidth = w; x.strokeStyle = INK; x.stroke(); } };
const limb = (d, c, w) => { const p = new (require("@napi-rs/canvas").Path2D)(d); x.lineWidth = w + 18; x.strokeStyle = INK; x.stroke(p); x.lineWidth = w; x.strokeStyle = c; x.stroke(p); };
const T = (s, X, Y, z, c = "#fff") => { x.font = `${z}px S`; x.textAlign = "center"; x.textBaseline = "middle"; x.direction = "rtl"; x.lineWidth = z * .26; x.strokeStyle = INK; x.strokeText(s, X, Y); x.fillStyle = c; x.fillText(s, X, Y); };
function head(m) { // around 0,0
  E(-150, 20, 34, 44, SK); E(150, 20, 34, 44, SK); P("M-140 -40 C-150 -170 150 -170 140 -40 C165 70 120 165 0 170 C-120 165 -165 70 -140 -40Z", SK);
  P("M-140 10 C-165 -60 -140 -100 -112 -104 C-124 -60 -122 -20 -128 20Z", "#2a2230", 7); P("M140 10 C165 -60 140 -100 112 -104 C124 -60 122 -20 128 20Z", "#2a2230", 7);
  for (const q of [-30, 0, 30]) { x.beginPath(); x.moveTo(q * .6, -132); x.quadraticCurveTo(q * 1.5, -190, q * 2.3 + 16, -176); x.lineWidth = 7; x.strokeStyle = INK; x.stroke(); }
  E(-52, -22, 44, 50, "#fff", 8); E(56, -22, 38, 43, "#fff", 8); E(-42 + m.lx, -16 + m.ly, 15, 17, INK, 0); E(50 + m.lx, -16 + m.ly, 14, 16, INK, 0); E(-37 + m.lx, -22 + m.ly, 5, 5, "#fff", 0); E(55 + m.lx, -22 + m.ly, 5, 5, "#fff", 0);
  P(`M-112 ${-86 + m.b} Q-60 ${-124 + m.b} -8 -80`, null, 24); P(`M104 ${-92 - m.b} Q60 ${-122 - m.b} 14 -82`, null, 24);
  P(m.open ? "M-52 104 Q0 92 52 104 Q46 158 0 158 Q-46 158 -52 104Z" : "M-40 118 Q0 140 40 118", m.open ? "#6d1622" : null, 8); if (m.open) P("M-40 107 Q0 98 40 107 L36 120 Q0 112 -36 120Z", "#fff", 0);
  P("M0 66 C-40 44 -92 62 -128 40 C-150 26 -178 36 -186 12 C-190 62 -160 112 -98 114 C-50 116 -18 104 0 92 C18 104 50 116 98 114 C160 112 190 62 186 12 C178 36 150 26 128 40 C92 62 40 44 0 66Z", "#2a2230", 9);
  P("M-30 40 C-50 66 -34 84 0 82 C34 84 50 66 30 40 C22 14 -22 14 -30 40Z", SK2, 8); E(-14, 48, 8, 5, "#e8b184", 0);
}
function body(c, o = {}) {
  limb("M-52 330 L-58 500", o.leg || "#5b8bd0", 56); limb("M52 330 L58 500", o.leg || "#5b8bd0", 56); P("M-100 528 Q-104 490 -56 492 Q-24 494 -26 528Z", o.shoe || "#e0553c"); P("M100 528 Q104 490 56 492 Q24 494 26 528Z", o.shoe || "#e0553c");
  P("M-112 150 C-170 200 -172 330 -122 372 C-60 396 60 396 122 372 C172 330 170 200 112 150 C60 130 -60 130 -112 150Z", c);
}
const hand = (a, b) => E(a, b, 32, 30, SK, 8);
const A = (X, bg, f) => { x.save(); x.beginPath(); x.rect(X, 0, 540, H); x.clip(); x.translate(X + 270, 0); const g = x.createRadialGradient(0, 470, 60, 0, 470, 720); g.addColorStop(0, bg[0]); g.addColorStop(1, bg[1]); x.fillStyle = g; x.fillRect(-270, 0, 540, H); E(0, 938, 190, 26, "rgba(0,0,0,.28)", 0); x.translate(0, 410); f(); x.restore(); };
A(0, ["#ffd76a", "#f29b2e"], () => { // at home: vest, striped pyjamas, slippers
  limb("M-118 190 Q-190 240 -150 300", SK, 46); body("#f7f4ec", { leg: "#6c9bd8" }); P("M-46 142 Q0 205 46 142", SK, 8); for (const q of [-66, -46, 38, 60]) { x.beginPath(); x.moveTo(q, 400); x.lineTo(q - 3, 484); x.lineWidth = 6; x.strokeStyle = "#dfeafb"; x.stroke(); }
  E(0, 330, 6, 8, "#cfc8b8", 0); hand(-140, 306); limb("M118 190 Q205 170 190 60", SK, 46); hand(190, 40); P("M190 20 L192 -40", null, 40); x.lineWidth = 24; x.strokeStyle = SK; x.beginPath(); x.moveTo(190, 20); x.lineTo(192, -40); x.stroke(); head({ lx: 6, ly: -4, b: -10, open: 1 }); });
A(540, ["#6fd68a", "#1f8f57"], () => { // coach
  limb("M-118 190 Q-205 200 -200 110", "#d5312f", 48); body("#d5312f", { leg: "#26262e", shoe: "#fff" }); P("M0 142 L0 386", null, 7); P("M-60 146 L-20 200 L0 150 L20 200 L60 146", "#fff", 7); hand(-200, 92); P("M-52 148 Q0 260 52 148", null, 6); E(0, 238, 22, 18, "#ffd54a", 7);
  limb("M118 190 Q190 240 128 286", "#d5312f", 48); P("M70 236 L190 222 L200 330 L80 344Z", "#fff"); P("M96 262 l22 22 m0 -22 l-22 22 M150 256 l22 22 m0 -22 l-22 22 M120 318 Q150 280 172 306", null, 6); hand(96, 296); head({ lx: -8, ly: 0, b: 14, open: 1 }); P("M-150 -78 C-150 -196 150 -196 150 -78 Q0 -112 -150 -78Z", "#d5312f"); P("M-150 -80 Q-70 -112 30 -104 Q-40 -58 -196 -48 Q-190 -76 -150 -80Z", "#a82323"); });
A(1080, ["#8fb6ff", "#3753a8"], () => { // his excellency, with slippers under the suit
  limb("M-118 190 Q-200 250 -120 300", "#2c3350", 50); body("#2c3350", { leg: "#2c3350" }); P("M-46 142 L0 300 L46 142 Q0 166 -46 142Z", "#fff", 7); P("M-12 160 L12 160 L20 262 L0 288 L-20 262Z", "#e0553c", 6); hand(-112, 304); P("M70 210 l44 -8 l4 26 l-44 8Z", "#ffd54a", 5);
  limb("M118 190 Q210 180 206 80", "#2c3350", 50); hand(206, 60); head({ lx: 0, ly: 6, b: 0, open: 0 }); });
[["بالبيت", 270], ["مدرب", 810], ["معالي الوزير", 1350]].forEach(([s, X]) => T(s, X, 1010, 74)); T("أبو الحلول", 810, 110, 130, "#ffe04a"); fs.writeFileSync(process.argv[3], cv.toBuffer("image/png"));
