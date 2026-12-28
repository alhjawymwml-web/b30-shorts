// The two guests of f10 (a famous public talk show, their own words), drawn by our own code: node draw/debate.js draw/f10.json SHOT t.json OUT.mp4      STILLS=0.5,1.2 = only these seconds, as OUT-0.5.jpg
// Real persons are never given to a picture or moving model. In the shot: "view": w | m | two | host | glow (all is dark, only eyes, and the red face of the host), "gag": hands | book | books | dark | seat, "sink": how deep the man has slid into his chair (0 to 1).
// Kind to both: her joke is that her hands never rest, his joke is that nothing can hurry him.
const { createCanvas, loadImage } = require("@napi-rs/canvas"), fs = require("fs"), { spawn } = require("child_process"), [EP, N, TM, OUT] = process.argv.slice(2);
const e = JSON.parse(fs.readFileSync(EP)), s = e.shots.find((q) => q.n === +N), tm = JSON.parse(fs.readFileSync(TM)), F = 24, W = 1080, H = 1920, INK = "#120d18", a = Math.round(s.from * F), n = Math.round(s.to * F) - a;
const C = { cloth: "#1d1926", fold: "#38314a", rim: "#6d5f99", inner: "#2a2436", skinW: "#efc6a4", skinW2: "#dba883", skinM: "#d8a27a", skinM2: "#c28a62", hair: "#eceaf0", hair2: "#c9c5d3", suit: "#767c88", suit2: "#5f6571", shirt: "#cfe0ee", desk: "#1c2a57", desk2: "#142044" };
const c = createCanvas(W, H), x = c.getContext("2d"); x.lineJoin = x.lineCap = "round";
const cl = (v, l = 0, h = 1) => Math.max(l, Math.min(h, v)), ease = (t) => { t = cl(t); return t * t * (3 - 2 * t); }, hash = (k) => { const v = Math.sin(k * 127.1 + 11.7) * 43758.5; return v - Math.floor(v); }, SC = tm.scenes.findLast((q) => q.t <= s.from + 0.05);
const mouthOf = (T, who) => { const q = tm.scenes.findLast((z) => z.t <= T + 0.001); return q && q.who === who ? tm.mouth[Math.round(T * F)] || 0 : 0; };
const P = (q, close = 1) => { x.beginPath(); x.moveTo(q[0][0], q[0][1]); for (const p of q.slice(1)) p.length === 2 ? x.lineTo(...p) : p.length === 4 ? x.quadraticCurveTo(...p) : x.bezierCurveTo(...p); if (close) x.closePath(); };
const D = (q, fill, lw = 7, shade, ink = INK) => { P(q); x.fillStyle = fill; x.fill(); if (shade) { x.save(); x.clip(); shade(); x.restore(); P(q); } if (lw) { x.strokeStyle = ink; x.lineWidth = lw; x.stroke(); } };
const L = (q, lw = 6, col = INK) => { P(q, 0); x.strokeStyle = col; x.lineWidth = lw; x.stroke(); }, E = (X, Y, p, q, fill, lw = 7, rot = 0, ink = INK) => { x.beginPath(); x.ellipse(X, Y, p, q, rot, 0, 7); if (fill) { x.fillStyle = fill; x.fill(); } if (lw) { x.strokeStyle = ink; x.lineWidth = lw; x.stroke(); } };

function studio(t, k = 1) {  // a town at night behind glass, soft lights, one coloured column
  const g = x.createLinearGradient(0, 200, 0, 1650); g.addColorStop(0, "#1f0f45"); g.addColorStop(0.55, "#55288f"); g.addColorStop(1, "#7b3fae"); x.fillStyle = g; x.fillRect(-900, -900, W + 1800, H + 1800);
  for (let i = 0; i < 26; i++) { const X = hash(i) * 1500 - 210, Y = 560 + hash(i + 50) * 760, r = 26 + 60 * hash(i + 9); x.globalAlpha = 0.10 + 0.10 * hash(i + 3) + 0.03 * Math.sin(t * 1.5 + i); E(X, Y, r, r, i % 3 ? "#c79bff" : "#ffd9a0", 0); } x.globalAlpha = 1;
  for (let i = 0; i < 9; i++) { x.fillStyle = "#2a1458"; x.globalAlpha = 0.55; x.fillRect(-160 + i * 160, 980 - 210 * hash(i + 20), 118, 900); } x.globalAlpha = 1;
  if (k > 0) { x.fillStyle = "#e07b9a"; x.fillRect(964, -900, 60, 3600); x.fillStyle = "#4aa7e8"; x.fillRect(1024, -900, 1000, 3600); x.fillStyle = "#7cc6f7"; x.fillRect(1064, -900, 40, 3600); }
}
function desk() { x.fillStyle = C.desk; x.fillRect(-900, 1590, W + 1800, 900); x.fillStyle = "#5a7df0"; x.fillRect(-900, 1590, W + 1800, 20); L([[-900, 1586], [W + 900, 1586]], 8); x.fillStyle = C.desk2; x.fillRect(-900, 1690, W + 1800, 900); }

function hand(X, Y, r, kind, sk, z = 1) {  // a simple hand: open (a chop), point, flat, five
  x.save(); x.translate(X, Y); x.rotate(r); x.scale(z, Math.abs(z)); const f = (p, q, h, rot) => { x.save(); x.translate(p, q); x.rotate(rot); D([[-19, 26], [-19, -h], [-19, -h - 24, 0, -h - 24], [19, -h - 24, 19, -h], [19, 26]], sk, 6); x.restore(); };
  if (kind === "point") f(-52, -30, 112, -0.20);  // next to the thumb, never in the middle
   else [[-46, -34, 84, -0.18], [-14, -48, 104, -0.04], [20, -46, 98, 0.08], [50, -30, 74, 0.22]].forEach((q) => f(...q));
  D([[-68, 90], [-82, 0, -64, -44], [0, -66, 66, -42], [84, 10, 62, 90], [0, 104, -68, 90]], sk, 6); if (kind === "point") for (const q of [-18, 14, 44]) D([[q - 17, 8], [q - 19, -52, q, -58], [q + 19, -52, q + 17, 8], [q, 20, q - 17, 8]], sk, 5); D([[-72, 46], [-112, 8, -96, -34], [-78, -52, -62, -26], [-52, 4, -44, 34]], sk, 6);
  x.restore();
}
function arm(X0, Y0, X, Y, col, w = 74) { const dx = X - X0, dy = Y - Y0, l = Math.hypot(dx, dy) || 1, p = -dy / l, q = dx / l; D([[X0 - p * w * 1.7, Y0 - q * w * 1.7], [X - p * w, Y - q * w], [X + p * w, Y + q * w], [X0 + p * w * 1.7, Y0 + q * w * 1.7]], col, 7, null, "#0a0810"); }

function woman(t, m, o = {}) {
  const br = Math.sin(t * 2.4) * 4, live = o.live ?? 1, tilt = 0.035 * Math.sin(t * 5.1) * live;
  D([[540, 268], [742, 268, 848, 420, 872, 640], [900, 850, 1010, 985, 1070, 1220], [1110, 1420, 1112, 1800], [-32, 1800], [-30, 1420, 10, 1220], [70, 985, 180, 850, 208, 640], [232, 420, 338, 268, 540, 268]], C.cloth, 10, () => {
    for (const k of [-1, 1]) { L([[540 + k * 300, 560], [540 + k * 350, 900, 540 + k * 470, 1240]], 12, C.fold); L([[540 + k * 210, 1040], [540 + k * 250, 1240, 540 + k * 330, 1600]], 10, C.fold); L([[540 + k * 392, 1180], [540 + k * 430, 1330, 540 + k * 440, 1600]], 9, C.fold); }
  }, "#0a0810"); L([[224, 640], [250, 436, 350, 290, 540, 286]], 7, C.rim); L([[34, 1222], [92, 996, 204, 852]], 7, C.rim);
  x.save(); x.translate(540, 960); x.rotate(tilt); x.translate(-540, -960 + br + m * 5);
  D([[540, 372], [716, 372, 770, 520, 768, 690], [762, 900, 668, 1030, 540, 1080], [412, 1030, 318, 900, 312, 690], [310, 520, 364, 372, 540, 372]], C.inner, 7, () => { L([[400, 960], [540, 1050, 690, 950]], 8, "#40384f"); }, "#0a0810");
  D([[372, 640], [372, 500, 452, 462, 540, 462], [628, 462, 708, 500, 708, 640], [706, 800, 640, 936, 540, 952], [440, 936, 374, 800, 372, 640]], C.skinW, 7, () => {
    x.fillStyle = C.skinW2; x.globalAlpha = 0.5; P([[668, 500], [690, 760, 590, 960], [760, 960], [760, 500]]); x.fill(); x.globalAlpha = 0.38; E(436, 782, 42, 28, "#e58b78", 0); E(644, 782, 42, 28, "#e58b78", 0); x.globalAlpha = 1;
  });
  const bl = hash(Math.floor(t * 0.9) + s.n * 3) > 0.5 && (t * 0.9) % 1 < 0.09, up = o.brow ?? 1, lk = (o.look ?? 0) * 12;
  for (const k of [-1, 1]) {
    const X = 540 + k * 82, Y = 664; if (bl) L([[X - 42, Y + 4], [X, Y + 18, X + 42, Y + 4]], 7); else { E(X, Y, 49, 37 + 5 * m * live, "#fff", 6); E(X + lk, Y + 3, 20, 21, "#2c1a14", 0); E(X + lk - 7, Y - 5, 6, 6, "#fff", 0); L([[X - 50, Y - 12], [X, Y - 56, X + 50, Y - 12]], 8); }
    x.save(); x.translate(X + k * 6, 588 - 14 * m * up); x.scale(k, 1); x.rotate(0.10 * (up - 0.3) + 0.22 * m * up); D([[-62, 18], [-60, -2, -40, -8], [14, -34, 70, -12], [76, -4, 68, 4], [8, -8, -50, 26], [-62, 28, -62, 18]], "#2b1b17", 3); x.restore();
  }
  L([[534, 690], [552, 742, 542, 766], [526, 778, 508, 768]], 6, "#a5714f");
  if (o.glass) { for (const k of [-1, 1]) { x.beginPath(); x.roundRect(540 + k * 80 - 60, 712, 120, 56, 24); x.fillStyle = "rgba(255,255,255,0.28)"; x.fill(); x.strokeStyle = "#8a5a2c"; x.lineWidth = 7; x.stroke(); } L([[520, 730], [540, 720, 560, 730]], 7, "#8a5a2c"); }
  if (m < 0.08) L([[494, 852], [540, 862 - 14 * (o.shut ?? 0), 586, 852]], 7, "#93424a"); else { const h = 16 + 88 * m; D([[474, 836], [540, 820, 606, 836], [610, 836 + h, 540, 838 + h], [470, 836 + h, 478, 836]], "#4a0d18", 7, () => { x.fillStyle = "#fff"; x.fillRect(486, 826, 108, 9 + 10 * m); E(540, 842 + h, 44, h * 0.42, "#dd6a72", 0); }); }
  x.restore();
}
function womanHands(t, v, T, o = {}) {  // v = how hard she talks (0 to 1), T = seconds of talking: every two seconds one more pair of hands
  const pairs = o.pairs || 1, sk = C.skinW;
  for (let i = pairs - 1; i >= 0; i--) for (const k of [-1, 1]) {
    const w = 7.2 + i * 1.7, ph = i * 1.9 + (k > 0 ? 1.1 : 0), up = 0.5 + 0.5 * Math.sin(t * w + ph), X = 540 + k * (330 + i * 74 + 40 * Math.sin(t * w * 0.6 + ph)), Y = 1330 - (o.lift || 0) - i * 210 - (90 + 190 * up) * v; x.globalAlpha = 1; arm(540 + k * 330, 1560, X, Y + 62, C.cloth, 58); hand(X, Y, k * (0.15 + 0.35 * up) * v, i % 2 ? "point" : "open", sk, k * (1.02 - 0.1 * i));
  }
}
function man(t, m, o = {}) {
  const br = Math.sin(t * 1.6) * 4, sk = (o.sink || 0) * 470; x.save(); x.translate(0, sk);
  D([[372, 1000], [380, 1080, 320, 1116], [150, 1180, 96, 1250, 66, 1440], [40, 2200], [1040, 2200], [1014, 1440], [984, 1250, 930, 1180, 760, 1116], [700, 1080, 708, 1000]], C.suit, 8, () => { x.fillStyle = C.suit2; P([[860, 1130], [970, 1300, 910, 2200], [1100, 2200], [1100, 1130]]); x.fill(); });
  D([[402, 1066], [540, 1560], [678, 1066]], C.shirt, 7); L([[540, 1200], [540, 1560]], 5, "#9fb6c9"); for (const Y of [1290, 1390]) E(540, Y, 7, 7, "#9fb6c9", 3);
  D([[440, 940], [440, 1080], [540, 1186], [640, 1080], [640, 940]], C.skinM2, 7); D([[430, 1040], [378, 1080], [470, 1230], [540, 1180]], C.shirt, 7); D([[650, 1040], [702, 1080], [610, 1230], [540, 1180]], C.shirt, 7);
  D([[378, 1080], [300, 1122], [266, 1250], [326, 1268], [304, 1326], [540, 1640], [470, 1350]], C.suit, 7); D([[702, 1080], [780, 1122], [814, 1250], [754, 1268], [776, 1326], [540, 1640], [610, 1350]], C.suit2, 7);
  x.save(); x.translate(540, 1060); x.rotate((o.turn || 0) + 0.012 * Math.sin(t * 1.3)); x.translate(-540, -1060 + br + m * 4);
  E(286, 706, 44, 74, C.skinM, 7, -0.1); E(794, 706, 44, 74, C.skinM2, 7, 0.1); L([[276, 670], [254, 706, 280, 742]], 5); L([[804, 670], [826, 706, 800, 742]], 5);
  D([[312, 540], [302, 720, 318, 830], [350, 990, 452, 1050], [540, 1076, 628, 1050], [730, 990, 762, 830], [778, 720, 768, 540], [736, 366, 540, 356], [344, 366, 312, 540]], C.skinM, 8, () => { x.globalAlpha = 0.5; x.fillStyle = C.skinM2; P([[720, 480], [742, 800, 650, 1080], [820, 1080], [820, 480]]); x.fill(); x.globalAlpha = 1; });
  // short white beard, open at the mouth; white hair combed to the side
  D([[306, 730], [352, 800, 402, 822], [470, 836, 540, 826], [610, 836, 678, 822], [728, 800, 774, 730], [782, 900, 712, 1020], [630, 1112, 540, 1112], [450, 1112, 368, 1020], [298, 900, 306, 730]], C.hair, 7, () => { x.fillStyle = C.hair2; P([[690, 780], [720, 980, 560, 1120], [800, 1120], [800, 740]]); x.fill(); for (let i = 0; i < 9; i++) L([[380 + i * 40, 1010 + 26 * Math.sin(i * 2)], [384 + i * 39, 1046 + 20 * Math.sin(i * 2)]], 4, "#b9b4c6"); });
  D([[300, 640], [262, 470, 330, 362], [400, 262, 560, 258], [716, 262, 776, 378], [820, 480, 780, 640], [764, 560, 742, 500], [690, 432, 610, 428], [520, 420, 440, 446], [366, 470, 336, 520], [312, 570, 300, 640]], C.hair, 8, () => { for (let i = 0; i < 6; i++) L([[350 + i * 66, 420 - 40 * Math.sin(i * 0.6)], [390 + i * 66, 330 - 30 * Math.sin(i * 0.6), 470 + i * 60, 300 + i * 10]], 5, "#c3bfcf"); });
  L([[440, 506], [540, 486, 640, 506]], 5, "#b07a55"); L([[462, 540], [540, 524, 618, 540]], 5, "#b07a55");
  const bl = o.shutEyes ? 1 : hash(Math.floor(t * 0.7) + s.n * 7) > 0.35 && (t * 0.7) % 1 < 0.12, lk = (o.look ?? 0) * 13, up = o.brow || 0;
  for (const k of [-1, 1]) {
    const X = 540 + k * 112, Y = 680; if (bl) L([[X - 40, Y + 2], [X, Y + 16, X + 40, Y + 2]], 7); else { E(X, Y, 46, 34 + 14 * up, "#fff", 0); E(X + lk, Y + 4, 18, 19, "#2a1a12", 0); E(X + lk - 6, Y - 3, 5, 5, "#fff", 0); x.save(); x.beginPath(); x.ellipse(X, Y, 46, 34 + 14 * up, 0, 0, 7); x.clip(); x.fillStyle = C.skinM2; x.fillRect(X - 60, Y - 60, 120, 48 - 46 * up); x.restore(); L([[X - 46, Y - 12 - 20 * up], [X, Y - 16 - 30 * up, X + 46, Y - 12 - 20 * up]], 6); }
    x.beginPath(); x.roundRect(X - 78, Y - 46, 156, 92, 26); x.fillStyle = "rgba(170,150,255,0.16)"; x.fill(); x.strokeStyle = "#2b2734"; x.lineWidth = 8; x.stroke(); L([[X - 42, Y + 66], [X, Y + 84, X + 40, Y + 66]], 5, "#a97350");
    x.save(); x.translate(X, 604 - 40 * up); x.scale(k, 1); D([[-66, 14], [-60, -14, -34, -18], [20, -36, 74, -8], [70, 6, 50, 6], [0, -8, -56, 24]], C.hair, 6); x.restore();
  }
  L([[506, 676], [540, 662, 574, 676]], 8, "#2b2734"); D([[508, 720], [490, 780, 486, 800], [500, 838, 540, 838], [580, 838, 594, 800], [590, 780, 572, 720]], C.skinM, 0); L([[504, 716], [492, 776, 486, 800], [494, 832, 520, 830]], 6, "#94603c"); L([[594, 800], [588, 832, 562, 830]], 6, "#94603c");
  if (m > 0.08) { const h = 10 + 56 * m; D([[478, 918], [540, 906, 602, 918], [604, 918 + h, 540, 922 + h], [476, 918 + h, 478, 918]], "#3d0a12", 6, () => { x.fillStyle = "#fff"; x.fillRect(490, 906, 100, 14); E(540, 926 + h, 40, h * 0.4, "#c9606a", 0); }); } else L([[488, 926], [540, 930 - 16 * (o.smile || 0), 592, 926 - 14 * (o.smile || 0)]], 7, "#7b3f3a");
  D([[540, 862], [476, 838, 424, 884], [404, 906, 398, 926], [450, 934, 500, 908], [540, 898, 580, 908], [630, 934, 682, 926], [676, 906, 656, 884], [604, 838, 540, 862]], C.hair, 6);
  x.restore();
  if (o.pen) { const q = Math.sin(t * 2) * 6; x.save(); x.translate(300, 1470 + q); x.rotate(-0.5); D([[-10, -150], [10, -150], [10, 60], [0, 86], [-10, 60]], "#3f7ff0", 5); x.restore(); hand(300, 1500 + q, 0.5, "point", C.skinM, 1.05); }
  x.restore();
}
function book(X, Y, z, r, title, sub, col = "#b3243c", col2 = "#7e1428", ink = "#ffd65a", bolt = 0) {  // a book as thick as its joke
  x.save(); x.translate(X, Y); x.rotate(r); x.scale(z, z); D([[-250, -330], [210, -330], [320, -290], [320, 370], [210, 330], [-250, 330]], "#f4ead2", 8, () => { for (let i = 0; i < 9; i++) L([[216 + i * 12, -330 + i * 5], [216 + i * 12, 340 + i * 5]], 3, "#cdbd94"); }); D([[-250, -330], [210, -330], [210, 330], [-250, 330]], col, 8); L([[-206, -330], [-206, 330]], 8, col2); x.strokeStyle = ink; x.lineWidth = 7; x.strokeRect(-176, -290, 346, 580);
  x.fillStyle = ink; x.textAlign = "center"; x.textBaseline = "middle"; x.direction = "rtl"; if (bolt) { D([[36, -262], [-96, -40], [-14, -40], [-52, 128], [92, -112], [6, -112], [66, -262]], "#fff", 8); x.fillStyle = ink; x.font = "118px S"; x.fillText(title, -4, 208); } else { x.font = "150px S"; x.fillText(title, -4, -70); x.font = "76px S"; x.fillText(sub, -4, 60); } x.restore();
}
let HOST = {};
function host(X, Y, w, mood) { const im = HOST[mood], h = (w * im.height) / im.width; x.drawImage(im, X - w / 2, Y - h, w, h); }  // Y = the edge of the desk
function cam(z, X, Y, sx = 540, sy = 820) { x.translate(sx, sy); x.scale(z, z); x.translate(-X, -Y); }

function draw(i) {
  const t = i / F, T = s.from + t, W1 = mouthOf(T, "w"), M1 = mouthOf(T, "m"); let v = 0; for (let k = Math.max(0, i - 14); k <= i; k++) v += (mouthOf(s.from + k / F, "w") - v) * 0.18; v = cl(v * 1.7 + (s.gag === "hands" ? 0.25 : 0)); const g = s.gag, p = i / n;
  x.setTransform(1, 0, 0, 1, 0, 0); x.fillStyle = "#000"; x.fillRect(0, 0, W, H);
  if (s.view === "w") {
    const jump = 1 - ease(t / 0.18); cam(0.92 + 0.10 * ease(p) + 0.25 * jump, 540, 760, 540 + (v > 0.5 ? 5 * Math.sin(t * 60) * v : 0), 800); studio(t); woman(t, W1, { glass: s.glass, brow: 1, look: s.look ?? 0.4 });
    desk(); if (g === "book") { const q = ease((T - (s.show || s.from + 0.2)) / 0.22); book(820, 1330 + 1100 * (1 - q), 0.78, 0.09 + 0.02 * Math.sin(t * 9), "750", "صفحة"); if (s.show2) { const q2 = ease((T - s.show2) / 0.2); if (q2 > 0) book(790, 1290 - 900 * (1 - q2), 0.86, -0.06 + 0.02 * Math.sin(t * 9), "750", "", "#ffc928", "#d99a00", "#1b1210", 1); } arm(210, 1560, 300, 1180 - 60 * v, C.cloth, 58); hand(300, 1118 - 60 * v, -0.2 + 0.3 * Math.sin(t * 7), "point", C.skinW, -1.05); } else womanHands(t, v, t, { pairs: s.pairs || 1 });
  } else if (s.view === "m") {
    cam(0.94 + 0.08 * ease(p), 540, 760, 540, 800); studio(t + 9, 0); man(t, M1, { sink: s.sink || 0, look: s.look ?? -0.3, brow: s.brow ? ease((t - 0.15) / 0.25) : 0, smile: s.smile, pen: s.pen, shutEyes: s.shut }); desk();
  } else if (s.view === "two") {  // the picture everybody knows from the show: both of them, she above, he below
    x.save(); x.beginPath(); x.rect(0, 0, W, 930); x.clip(); x.translate(0, -40); x.save(); cam(0.80, 540, 700, 540, 560); studio(t); woman(t, W1, { glass: s.glass, brow: s.shut ? 0 : 1, look: -0.2, live: W1 > 0.03 || !s.shut ? 1 : 0.1, shut: s.shut }); desk(); womanHands(t, s.shut ? 0 : v, t, { pairs: s.pairs || 1, lift: s.shut ? -120 : 230 }); x.restore(); x.restore();
    x.save(); x.beginPath(); x.rect(0, 942, W, H); x.clip(); x.translate(0, 820); cam(0.74, 540, 700, 540, 560); studio(t + 9, 0); man(t, M1, { sink: (s.sink || 0) + (s.slide || 0) * ease(p), look: 0, brow: s.brow || 0, smile: s.smile, pen: s.pen }); desk(); x.restore(); x.fillStyle = INK; x.fillRect(0, 926, W, 18);
  } else if (s.view === "glow") {  // no light any more: two pairs of eyes, and between them a face so red that it is the lamp
    const up = ease((t - (s.delay ?? 0.5)) / 0.7), sh = up > 0.9 ? 1 : 0; x.fillStyle = "#05030d"; x.fillRect(0, 0, W, H); x.save(); cam(1 + 0.10 * ease(p), 540, 1150, 540 + sh * 6 * Math.sin(t * 70), 1150 + sh * 4 * Math.cos(t * 83));
    const g2 = x.createRadialGradient(540, 1150, 60, 540, 1150, 820); g2.addColorStop(0, `rgba(255,70,40,${0.75 * up})`); g2.addColorStop(0.5, `rgba(200,30,40,${0.32 * up})`); g2.addColorStop(1, "rgba(120,10,40,0)"); x.fillStyle = g2; x.fillRect(-200, 0, W + 400, H);
    x.globalAlpha = up; host(540, 1604, 900, up < 0.75 ? "sweat" : "boom"); x.globalAlpha = 1; x.fillStyle = "#0b0716"; x.fillRect(-300, 1600, W + 600, 700); x.fillStyle = `rgba(255,90,60,${0.7 * up})`; x.fillRect(-300, 1600, W + 600, 8); x.restore();
    for (const [X, d] of [[190, 1], [890, -1]]) for (const k of [-1, 1]) { const Y = 450, b = (t * 0.9 + X) % 1 < 0.07; if (b) { L([[X + k * 58 - 32, Y], [X + k * 58 + 32, Y]], 8, "#fff"); continue; } E(X + k * 58, Y, 40, 36 + 10 * up, "#fff", 0); E(X + k * 58 + d * 14 * up, Y + 18 * up, 17 - 4 * up, 17 - 4 * up, "#120d18", 0); }
  } else {  // the host between two storms: our own figure, he never says a word
    cam(1 + 0.12 * ease(p), 540, 900, 540, 900); studio(t); host(540, 1604, 1040, s.mood || "calm"); desk(); for (let k = 0; k < (s.tea || 0); k++) glass(150 + (k % 6) * 156, 1580 - Math.floor(k / 6) * 118 + (k % 2) * 6);
  }
  if (g === "dark") { const q = T - (s.show || s.from); if (q > 0) { const f = q < 0.12 ? 0.6 : q < 0.2 ? 0.2 : 0.89; x.setTransform(1, 0, 0, 1, 0, 0); x.fillStyle = `rgba(4,3,12,${f})`; x.fillRect(0, 0, W, H); if (q > 0.2) eyes(t, W1, M1); } }
}
function glass(X, Y) { D([[X - 34, Y - 104], [X - 22, Y - 60], [X - 34, Y - 4], [X + 34, Y - 4], [X + 22, Y - 60], [X + 34, Y - 104]], "rgba(255,255,255,0.25)", 6); D([[X - 24, Y - 50], [X - 32, Y - 7], [X + 32, Y - 7], [X + 24, Y - 50]], "#a8481a", 0); E(X, Y, 50, 11, "#e9e6f2", 5); }
function eyes(t, w, m) {  // the light is gone: only eyes are left, on both halves of the picture
  const b = (t * 1.1) % 1 < 0.08; for (const [X, Y, d, r] of s.view === "two" ? [[540, 495, 66, 34 + 14 * w], [540, 1365, 84, 34 + 14 * m]] : [[540, 720, 82, 44]]) for (const k of [-1, 1]) { if (b) { L([[X + k * d - r, Y], [X + k * d + r, Y]], 8, "#fff"); continue; } E(X + k * d, Y, r, r * 0.86, "#fff", 0); E(X + k * d + 8 * Math.sin(t * 2.2), Y + 2, r * 0.42, r * 0.42, "#120d18", 0); }
}
(async () => {
  const { GlobalFonts } = require("@napi-rs/canvas"); if (process.env.FONT) GlobalFonts.registerFromPath(process.env.FONT, "S");
  for (const q of ["calm", "sweat", "boom"]) if (fs.existsSync(`draw/pic/host-${q}.png`)) HOST[q] = await loadImage(`draw/pic/host-${q}.png`);
  if (process.env.STILLS) { for (const t of process.env.STILLS.split(",")) { draw(Math.min(n - 1, Math.round(+t * F))); fs.writeFileSync(`${OUT}-${t}.jpg`, c.toBuffer("image/jpeg", 90)); } return; }
  const ff = spawn("ffmpeg", ["-v", "error", "-y", "-f", "image2pipe", "-c:v", "mjpeg", "-r", F, "-i", "-", "-c:v", "libx264", "-crf", "14", "-pix_fmt", "yuv420p", OUT], { stdio: ["pipe", "inherit", "inherit"] });
  for (let i = 0; i < n; i++) { draw(i); if (!ff.stdin.write(c.toBuffer("image/jpeg", 95))) await new Promise((r) => ff.stdin.once("drain", r)); }
  ff.stdin.end(); ff.on("close", (q) => console.log("OWN", s.n, n, "pictures", q));
})();
