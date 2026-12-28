// The guest of f04, drawn by our own code in the look of the 2D films (a drawn caricature; no model ever gets his picture): node draw/guest.js draw/f04.json SHOT t.json OUT.mp4      STILLS=0.5,1.2 = only these seconds, as OUT-0.5.jpg
// In the shot: "face": ask | smile | list | flip. The joke is that nothing in this face ever changes: only the mouth, one eyebrow and the fingers move.
const { createCanvas } = require("@napi-rs/canvas"), fs = require("fs"), { spawn } = require("child_process"), [EP, N, TM, OUT] = process.argv.slice(2);
const e = JSON.parse(fs.readFileSync(EP)), s = e.shots.find((q) => q.n === +N), tm = JSON.parse(fs.readFileSync(TM)), F = 24, W = 1080, H = 1920, INK = "#17110f", a = Math.round(s.from * F), n = Math.round(s.to * F) - a, C = { wall: "#a9cfc9", wall2: "#9cc4be", desk: "#8a5434", desk2: "#6f4128", chair: "#8b4a33", chair2: "#733a28", suit: "#2f3a56", suit2: "#252e46", skin: "#d59b72", skin2: "#c2875f", jaw: "#b98a6c", hair: "#221d1f", shine: "#3d3638", ...(e.guest || {}) };
const c = createCanvas(W, H), x = c.getContext("2d"); x.lineJoin = x.lineCap = "round";
const ease = (t) => { t = Math.max(0, Math.min(1, t)); return t * t * (3 - 2 * t); }, hash = (k) => { const v = Math.sin(k * 127.1 + 11.7) * 43758.5; return v - Math.floor(v); }, SC = tm.scenes.findLast((q) => q.t <= s.from + 0.05), WD = tm.words.filter((w) => w.t >= SC.t - 0.02 && w.t < SC.t + SC.len - 0.02);
// a shape from numbers: 2 = line to, 4 = quadratic, 6 = bezier; the first pair is the start
const P = (q, close = 1) => { x.beginPath(); x.moveTo(q[0][0], q[0][1]); for (const p of q.slice(1)) p.length === 2 ? x.lineTo(...p) : p.length === 4 ? x.quadraticCurveTo(...p) : x.bezierCurveTo(...p); if (close) x.closePath(); };
const D = (q, fill, lw = 7, shade) => { P(q); x.fillStyle = fill; x.fill(); if (shade) { x.save(); x.clip(); shade(); x.restore(); P(q); } if (lw) { x.strokeStyle = INK; x.lineWidth = lw; x.stroke(); } };
const L = (q, lw = 6, col = INK) => { P(q, 0); x.strokeStyle = col; x.lineWidth = lw; x.stroke(); }, E = (X, Y, a, b, fill, lw = 7, rot = 0) => { x.beginPath(); x.ellipse(X, Y, a, b, rot, 0, 7); if (fill) { x.fillStyle = fill; x.fill(); } if (lw) { x.strokeStyle = INK; x.lineWidth = lw; x.stroke(); } };

function room() {
  x.fillStyle = C.wall; x.fillRect(-300, -300, W + 600, H + 600);
  D([[195, 1700], [195, 640], [200, 505, 330, 500], [750, 500], [880, 505, 885, 640], [885, 1700]], C.chair, 8, () => { x.fillStyle = C.chair2; x.fillRect(790, 400, 200, 1400); });
  L([[262, 1500], [262, 690], [268, 575, 360, 570], [720, 570], [812, 575, 818, 690], [818, 1500]], 4, C.chair2);
}
function body() {
  D([[372, 985], [380, 1075, 330, 1110], [150, 1165, 95, 1235, 70, 1420], [40, 1700], [1040, 1700], [1010, 1420], [985, 1235, 930, 1165, 750, 1110], [700, 1075, 708, 985]], C.suit, 8, () => { x.fillStyle = C.suit2; P([[860, 1100], [960, 1300, 900, 1700], [1100, 1700], [1100, 1100]]); x.fill(); });
  D([[395, 1070], [540, 1520], [685, 1070]], "#fbf7ee", 7, () => { x.fillStyle = "#e3dccb"; P([[395, 1050], [540, 1165, 685, 1050], [690, 1120], [540, 1230, 400, 1120]]); x.fill(); });
  D([[432, 940], [432, 1075], [540, 1190], [648, 1075], [648, 940]], C.skin2, 7);
  D([[425, 1040], [372, 1078], [470, 1215], [540, 1165]], "#fbf7ee", 7); D([[655, 1040], [708, 1078], [610, 1215], [540, 1165]], "#fbf7ee", 7);  // open collar
  for (const Y of [1270, 1365, 1455]) E(540, Y, 8, 8, "#d8d0bd", 4);
  D([[372, 1078], [300, 1118], [262, 1245], [322, 1262], [300, 1320], [540, 1590], [468, 1330]], C.suit, 7); D([[708, 1078], [780, 1118], [818, 1245], [758, 1262], [780, 1320], [540, 1590], [612, 1330]], C.suit2, 7);
  L([[165, 1390], [190, 1500, 185, 1640]], 6); L([[915, 1390], [890, 1500, 895, 1640]], 6);
}
function desk() { x.fillStyle = C.desk; x.fillRect(-300, 1610, W + 600, 700); x.fillStyle = C.desk2; x.fillRect(-300, 1700, W + 600, 700); L([[-300, 1610], [W + 300, 1610]], 8); L([[-300, 1700], [W + 300, 1700]], 5); }
function flat(X, m) {  // a hand that lies on the desk
  x.save(); x.translate(X, 1585); x.scale(m, 1); D([[-120, 40], [-128, -22, -60, -40], [10, -58, 62, -34], [96, -18, 92, 34], [60, 52, 0, 48], [-70, 52, -120, 40]], C.skin, 7); for (const q of [-6, 26, 58]) L([[q, 40], [q + 6, 16, q + 2, -4]], 5); D([[-196, 46], [-196, -58], [-104, -46], [-104, 46]], "#fbf7ee", 7); D([[-214, 62], [-268, 56, -262, -8], [-256, -96, -200, -82], [-168, -72], [-168, 60]], m > 0 ? C.suit : C.suit2, 7); x.restore();
}
function counting(k, up) {  // the right hand counts: k fingers
  x.save(); x.translate(842, 1290 + 420 * (1 - up)); x.rotate(-0.06);
  D([[-92, 420], [-76, 170], [76, 170], [104, 420]], C.suit2, 7); D([[-70, 186], [-66, 118], [66, 118], [70, 186]], "#fbf7ee", 7);
  const f = (X, h, r) => { x.save(); x.translate(X, -34); x.rotate(r); D([[-23, 30], [-23, -h], [-23, -h - 27, 0, -h - 27], [23, -h - 27, 23, -h], [23, 30]], C.skin, 7); x.restore(); };
  const o = (i) => ease(((k - i) || 0) * 1); f(-48, 14 + 112 * o(0), -0.1); f(-2, 16 + 124 * o(1), 0); f(44, 12 + 104 * o(2), 0.1);
  D([[-78, 130], [-92, 20, -72, -34], [0, -58, 74, -34], [92, 30, 74, 130], [0, 146, -78, 130]], C.skin, 7, () => { x.fillStyle = C.skin2; P([[50, -60], [70, 40, 40, 150], [120, 150], [120, -60]]); x.fill(); }); D([[-88, 66], [-116, 34, -92, 8], [-40, -6, 6, 22], [22, 40, -2, 54], [-44, 58, -88, 66]], C.skin, 6);
  x.restore();
}
function head(t, m) {
  const f = s.face, T = t, blink = hash(Math.floor(T * 0.8) + s.n * 5) > 0.45 && (T * 0.8) % 1 < 0.1, up = f === "flip" ? ease((T - 0.25) / 0.5) : 0, tw = f === "smile" ? ease((T - 0.95) / 0.18) * (1 - ease((T - 1.35) / 0.12)) : 0, look = f === "ask" ? ease((T - 2.6) / 0.3) * -10 : f === "list" ? 13 * ease((T - 0.05) / 0.3) : 0;
  E(262, 700, 48, 82, C.skin, 7, -0.12); E(818, 700, 48, 82, C.skin2, 7, 0.12); L([[250, 660], [226, 700, 256, 742]], 5); L([[830, 660], [854, 700, 824, 742]], 5);
  const face = [[290, 520], [278, 700, 292, 850], [318, 1010, 440, 1068], [540, 1096, 640, 1068], [762, 1010, 788, 850], [802, 700, 790, 520], [760, 330, 540, 318], [320, 330, 290, 520]];
  D(face, C.skin, 8, () => {
    x.fillStyle = C.jaw; P([[270, 790], [330, 850, 372, 842], [430, 800, 540, 800], [650, 800, 708, 842], [750, 850, 810, 790], [830, 1120], [250, 1120]]); x.fill();
    x.globalAlpha = 0.5; x.fillStyle = C.skin2; P([[735, 480], [748, 800, 640, 1100], [840, 1100], [840, 480]]); x.fill(); x.globalAlpha = 1;
  });
  // hair: combed back, grey at the temples
  D([[276, 640], [246, 430, 330, 330], [410, 226, 540, 226], [670, 226, 750, 330], [834, 430, 804, 640], [776, 560, 772, 500], [742, 440, 690, 446], [620, 392, 540, 424], [460, 392, 390, 446], [338, 440, 308, 500], [304, 560, 276, 640]], C.hair, 8, () => { x.strokeStyle = C.shine; x.lineWidth = 9; for (const k of [-3, -2, -1, 1, 2, 3]) { x.beginPath(); x.moveTo(540 + k * 58, 440 + Math.abs(k) * 4); x.quadraticCurveTo(540 + k * 62, 330, 540 + k * 34, 256); x.stroke(); } x.fillStyle = "#77716f"; P([[262, 660], [250, 520, 292, 470], [312, 560, 290, 660]]); x.fill(); P([[818, 660], [830, 520, 788, 470], [768, 560, 790, 660]]); x.fill(); });
  L([[430, 492], [540, 470, 650, 492]], 5, "#b07a55"); L([[456, 526], [540, 508, 624, 526]], 5, "#b07a55");
  // eyes: tired lids, bags
  for (const k of [-1, 1]) {
    const X = 540 + k * 118, Y = 668; E(X, Y, 66, 50, "#fff", 0); E(X + look * 0.9 - k * 5, Y + 6 + (f === "list" ? 8 : 0), 23, 25, "#1c1412", 0); E(X + look * 0.9 - k * 5 - 8, Y - 3 + (f === "list" ? 8 : 0), 7, 7, "#fff", 0);
    x.save(); x.beginPath(); x.ellipse(X, Y, 66, 50, 0, 0, 7); x.clip(); x.fillStyle = C.skin2; x.fillRect(X - 80, Y - 70, 160, blink ? 140 : 58 - (k < 0 ? up * 22 : 0)); x.restore(); const ly = blink ? Y + 12 : Y - 12 - (k < 0 ? up * 22 : 0); if (!blink) E(X, Y, 66, 50, null, 6); const lw = blink ? 64 : 65 * Math.sqrt(1 - ((ly - Y) / 50) ** 2); L([[X - lw, blink ? Y + 6 : ly], [X, blink ? Y + 30 : ly, X + lw, blink ? Y + 6 : ly]], 8);
    L([[X - 54, Y + 72], [X, Y + 96, X + 54, Y + 70]], 5, "#8d5b3c"); L([[X - 34, Y + 98], [X, Y + 112, X + 34, Y + 96]], 4, "#a97350");
    x.save(); x.translate(X, 588 - (k < 0 ? up * 46 : 0) + m * 1.5); x.scale(k, 1); x.rotate(k < 0 ? 0.2 * up : 0); D([[-96, 34], [-104, -8, -72, -18], [10, -50, 106, -54], [128, -44, 116, -16], [40, 6, -30, 44], [-74, 58, -96, 34]], C.hair, 6); x.restore();  // thick, low, nearly one line
  }
  L([[523, 596], [530, 622, 521, 646]], 6, "#8d5b3c"); L([[557, 596], [550, 622, 559, 646]], 6, "#8d5b3c"); 
  // mouth under the moustache
  const o = m < 0.1 ? 0 : 78 * m, my = 902; if (o) { D([[470, my], [452, my + o * 0.6, 490, my + o * 0.95], [540, my + o * 1.12, 590, my + o * 0.95], [628, my + o * 0.6, 610, my], [540, my - 8, 470, my]], "#2a0508", 6, () => { E(540, my + o * 1.05, 58, o * 0.4, "#d8606c", 0); x.fillStyle = "#fff"; x.fillRect(440, my - 10, 200, Math.min(22, o * 0.32)); }); } else L([[486, my + 14], [540, my + 4 - tw * 0, 594, my + 14]], 6);
  L([[482, 1000], [540, 1014, 598, 1000]], 5, "#8a6249");
  D([[540, 838], [470, 812, 420, 850], [372, 880, 366, 948 - tw * 26], [400, 966 - tw * 30, 452, 930], [500, 908, 540, 914], [580, 908, 628, 930], [680, 966, 714, 948], [708, 880, 660, 850], [610, 812, 540, 838]], C.hair, 7, () => { x.strokeStyle = C.shine; x.lineWidth = 6; for (const k of [-1, 1]) for (const q of [0, 1]) { x.beginPath(); x.moveTo(540 + k * (56 + q * 52), 852 + q * 12); x.quadraticCurveTo(540 + k * (96 + q * 48), 862 + q * 14, 540 + k * (118 + q * 42), 902 + q * 12); x.stroke(); } });
  // nose
  D([[500, 700], [506, 760, 474, 786], [456, 832, 500, 838], [540, 858, 580, 838], [624, 832, 606, 786], [574, 760, 580, 700]], C.skin, 0); L([[506, 706], [508, 758, 476, 784], [456, 832, 500, 838], [540, 858, 580, 838], [624, 832, 604, 784]], 7); E(512, 800, 13, 8, "#fff6", 0);
}
function draw(i) {
  const t = i / F; let m = 0; for (let k = 0; k <= i; k++) { const v = tm.mouth[a + k] || 0; m += (v - m) * (v > m ? 0.75 : 0.5); } const p = i / n, f = s.face, z = f === "ask" ? 0.9 + 0.05 * ease(p) : f === "smile" ? 1 + 0.04 * ease(p) : f === "list" ? 0.9 + 0.03 * ease(p) : 0.92 + 0.2 * ease((t - 0.2) / 2.2);
  const cl = s.close, k = cl ? ease((t - cl[2]) / 0.22) : 1, mix = (u, v) => u + (v - u) * k, Z = cl ? mix(cl[0] + 0.12 * t, z) : z;  // "close": [zoom, y of the face, second at which the camera jumps back]
  x.setTransform(1, 0, 0, 1, 0, 0); x.translate(W / 2, cl ? mix(860, 356) : 356); x.scale(Z, Z); x.translate(-W / 2, cl ? -mix(cl[1], 222) : -222); room();
  const br = Math.sin(t * 2.2) * 3, nod = f === "list" ? WD.reduce((q, w) => q + 16 * Math.max(0, 1 - Math.abs(t + s.from - w.t - 0.12) / 0.2), 0) : m * 3; x.save(); x.translate(0, br); body(); x.restore(); x.save(); x.translate(540, 1060); x.rotate(f === "ask" ? -0.02 * ease(t / 1.5) : f === "flip" ? 0.03 * ease((t - 0.3) / 0.6) : 0); x.translate(-540, -1060 + br * 1.4 + nod); head(t, m); x.restore(); if (f === "list") counting(WD.reduce((q, w) => q + ease((t + s.from - w.t + 0.05) / 0.15), 0), s.from > SC.t + 0.1 ? 1 : ease((t + 0.1) / 0.25)); desk(); flat(320, 1); if (f !== "list") flat(760, -1);
}
(async () => {
  if (process.env.STILLS) { for (const t of process.env.STILLS.split(",")) { draw(Math.min(n - 1, Math.round(+t * F))); fs.writeFileSync(`${OUT}-${t}.jpg`, c.toBuffer("image/jpeg", 90)); } return; }
  const ff = spawn("ffmpeg", ["-v", "error", "-y", "-f", "image2pipe", "-c:v", "mjpeg", "-r", F, "-i", "-", "-c:v", "libx264", "-crf", "14", "-pix_fmt", "yuv420p", OUT], { stdio: ["pipe", "inherit", "inherit"] });
  for (let i = 0; i < n; i++) { draw(i); if (!ff.stdin.write(c.toBuffer("image/jpeg", 95))) await new Promise((r) => ff.stdin.once("drain", r)); }
  ff.stdin.end(); ff.on("close", (q) => console.log("OWN", s.n, n, "pictures", q));
})();
