// The guest of f04, drawn by our own code in the look of the 2D films (a drawn caricature; no model ever gets his picture): node draw/guest.js draw/f04.json SHOT t.json OUT.mp4      STILLS=0.5,1.2 = only these seconds, as OUT-0.5.jpg
// In the shot: "face": ask | smile | list | flip. The joke is that nothing in this face ever changes: only the mouth, one eyebrow and the fingers move.
const { createCanvas } = require("@napi-rs/canvas"), fs = require("fs"), { spawn } = require("child_process"), [EP, N, TM, OUT] = process.argv.slice(2);
const e = JSON.parse(fs.readFileSync(EP)), s = e.shots.find((q) => q.n === +N), tm = JSON.parse(fs.readFileSync(TM)), F = 24, W = 1080, H = 1920, INK = "#17110f", a = Math.round(s.from * F), n = Math.round(s.to * F) - a, C = { wall: "#e3cda2", wall2: "#d3b985", gold: "#b98d3e", desk: "#8a5434", desk2: "#6f4128", chair: "#2b2320", chair2: "#4a3d37", suit: "#23252e", suit2: "#181a21", skin: "#e8b48b", skin2: "#d3976c", jaw: "#664d41", jaw2: "#533d33", hair: "#15110f", shine: "#3b3431", ...(e.guest || {}) };
const c = createCanvas(W, H), x = c.getContext("2d"); x.lineJoin = x.lineCap = "round";
const ease = (t) => { t = Math.max(0, Math.min(1, t)); return t * t * (3 - 2 * t); }, hash = (k) => { const v = Math.sin(k * 127.1 + 11.7) * 43758.5; return v - Math.floor(v); }, SC = tm.scenes.findLast((q) => q.t <= s.from + 0.05), WD = tm.words.filter((w) => w.t >= SC.t - 0.02 && w.t < SC.t + SC.len - 0.02);
// a shape from numbers: 2 = line to, 4 = quadratic, 6 = bezier; the first pair is the start
const P = (q, close = 1) => { x.beginPath(); x.moveTo(q[0][0], q[0][1]); for (const p of q.slice(1)) p.length === 2 ? x.lineTo(...p) : p.length === 4 ? x.quadraticCurveTo(...p) : x.bezierCurveTo(...p); if (close) x.closePath(); };
const D = (q, fill, lw = 7, shade) => { P(q); x.fillStyle = fill; x.fill(); if (shade) { x.save(); x.clip(); shade(); x.restore(); P(q); } if (lw) { x.strokeStyle = INK; x.lineWidth = lw; x.stroke(); } };
const L = (q, lw = 6, col = INK) => { P(q, 0); x.strokeStyle = col; x.lineWidth = lw; x.stroke(); }, E = (X, Y, a, b, fill, lw = 7, rot = 0) => { x.beginPath(); x.ellipse(X, Y, a, b, rot, 0, 7); if (fill) { x.fillStyle = fill; x.fill(); } if (lw) { x.strokeStyle = INK; x.lineWidth = lw; x.stroke(); } };

function room() {  // the golden curtains of the hall where he gave the famous answer
  x.fillStyle = C.wall; x.fillRect(-600, -600, W + 1200, H + 1200); for (let i = -4; i < 12; i++) { x.fillStyle = C.wall2; x.fillRect(i * 118 + 14, -600, 46, H + 1200); x.fillStyle = "#f0dfbd"; x.fillRect(i * 118 + 84, -600, 12, H + 1200); }
  x.fillStyle = C.gold; for (const X of [-70, 1100]) { x.fillRect(X, -600, 58, H + 1200); x.fillStyle = "#e6c46f"; x.fillRect(X + 20, -600, 12, H + 1200); x.fillStyle = C.gold; }
  D([[170, 1700], [170, 900], [178, 770, 300, 764], [780, 764], [902, 770, 910, 900], [910, 1700]], C.chair, 8, () => { x.fillStyle = C.chair2; x.fillRect(190, 790, 26, 900); });
}
function body() {
  D([[330, 985], [345, 1085, 290, 1120], [110, 1172, 40, 1245, 10, 1430], [-20, 1700], [1100, 1700], [1070, 1430], [1040, 1245, 970, 1172, 790, 1120], [735, 1085, 750, 985]], C.suit, 8, () => { x.fillStyle = C.suit2; P([[900, 1100], [1010, 1300, 950, 1700], [1200, 1700], [1200, 1100]]); x.fill(); });
  D([[372, 1062], [540, 1560], [708, 1062]], "#fdfaf4", 7, () => { x.fillStyle = "#e2ddd6"; P([[372, 1050], [540, 1190, 708, 1050], [712, 1130], [540, 1262, 368, 1130]]); x.fill(); });
  D([[398, 930], [398, 1075], [540, 1218], [682, 1075], [682, 930]], C.skin2, 7);
  D([[392, 1032], [332, 1078], [452, 1262], [540, 1196]], "#fdfaf4", 7); D([[688, 1032], [748, 1078], [628, 1262], [540, 1196]], "#fdfaf4", 7);  // open collar, no tie: so he sat in the clip everybody knows
  for (const Y of [1310, 1405, 1495]) E(540, Y, 8, 8, "#d8d0bd", 4);
  D([[332, 1078], [246, 1124], [204, 1262], [272, 1282], [246, 1342], [540, 1630], [452, 1370]], C.suit, 7); D([[748, 1078], [834, 1124], [876, 1262], [808, 1282], [834, 1342], [540, 1630], [628, 1370]], C.suit2, 7);
  L([[252, 1126], [272, 1190, 256, 1250]], 4, "#4b4f5e"); L([[116, 1420], [146, 1520, 140, 1660]], 6); L([[964, 1420], [934, 1520, 940, 1660]], 6);
  D([[800, 1452], [836, 1408], [858, 1440], [896, 1398], [922, 1452]], "#fdfaf4", 6); L([[786, 1454], [936, 1454]], 7); E(812, 1212, 15, 15, "#e6b93e", 5);  // white pocket square, a small pin
}
function desk() { x.fillStyle = C.desk; x.fillRect(-600, 1610, W + 1200, 900); x.fillStyle = C.desk2; x.fillRect(-600, 1700, W + 1200, 900); L([[-600, 1610], [W + 600, 1610]], 8); L([[-600, 1700], [W + 600, 1700]], 5); }
function flat(X, m) {  // a hand that lies on the desk
  x.save(); x.translate(X, 1585); x.scale(m, 1); D([[-120, 40], [-128, -22, -60, -40], [10, -58, 62, -34], [96, -18, 92, 34], [60, 52, 0, 48], [-70, 52, -120, 40]], C.skin, 7); for (const q of [-6, 26, 58]) L([[q, 40], [q + 6, 16, q + 2, -4]], 5); D([[-196, 46], [-196, -58], [-104, -46], [-104, 46]], "#fdfaf4", 7); D([[-214, 62], [-268, 56, -262, -8], [-256, -96, -200, -82], [-168, -72], [-168, 60]], m > 0 ? C.suit : C.suit2, 7); x.restore();
}
function counting(k, up) {  // the right hand counts: k fingers
  x.save(); x.translate(842, 1290 + 420 * (1 - up)); x.rotate(-0.06);
  D([[-92, 420], [-76, 170], [76, 170], [104, 420]], C.suit2, 7); D([[-70, 186], [-66, 118], [66, 118], [70, 186]], "#fdfaf4", 7);
  const f = (X, h, r) => { x.save(); x.translate(X, -34); x.rotate(r); D([[-23, 30], [-23, -h], [-23, -h - 27, 0, -h - 27], [23, -h - 27, 23, -h], [23, 30]], C.skin, 7); x.restore(); };
  const o = (i) => ease(((k - i) || 0) * 1); f(-48, 14 + 112 * o(0), -0.1); f(-2, 16 + 124 * o(1), 0); f(44, 12 + 104 * o(2), 0.1);
  D([[-78, 130], [-92, 20, -72, -34], [0, -58, 74, -34], [92, 30, 74, 130], [0, 146, -78, 130]], C.skin, 7, () => { x.fillStyle = C.skin2; P([[50, -60], [70, 40, 40, 150], [120, 150], [120, -60]]); x.fill(); }); D([[-88, 66], [-116, 34, -92, 8], [-40, -6, 6, 22], [22, 40, -2, 54], [-44, 58, -88, 66]], C.skin, 6);
  x.restore();
}
function head(t, m) {  // his marks: hair brushed up, very thick brows, thick black moustache, short trimmed beard, broad face
  x.save(); x.translate(540, 0); x.scale(1.07, 1); x.translate(-540, 0);
  const f = s.face, T = t, blink = hash(Math.floor(T * 0.8) + s.n * 5) > 0.45 && (T * 0.8) % 1 < 0.1, up = f === "flip" ? ease((T - 0.25) / 0.5) : 0, tw = f === "smile" ? ease((T - 0.95) / 0.18) * (1 - ease((T - 1.35) / 0.12)) : 0, look = f === "ask" ? ease((T - 2.6) / 0.3) * -10 : f === "list" ? 9 * ease((T - 0.05) / 0.3) : 0, fr = f === "ask" ? 1 : f === "flip" ? 0.2 : 0.65;
  E(268, 712, 42, 76, C.skin, 7, -0.10); E(812, 712, 42, 76, C.skin2, 7, 0.10); L([[256, 676], [234, 712, 262, 750]], 5); L([[824, 676], [846, 712, 818, 750]], 5);
  // a broad square face, full cheeks
  const face = [[292, 470], [282, 700, 290, 850], [304, 985, 404, 1064], [470, 1108, 540, 1108], [610, 1108, 676, 1064], [776, 985, 790, 850], [798, 700, 788, 470], [740, 330, 540, 322], [340, 330, 292, 470]];
  D(face, C.skin, 8, () => {
    x.globalAlpha = 0.55; x.fillStyle = C.skin2; P([[742, 440], [752, 800, 650, 1110], [860, 1110], [860, 440]]); x.fill(); x.globalAlpha = 1;
    // short full beard with a clean upper edge, from the sideburns to the chin; skin stays free under the lip
    x.fillStyle = C.jaw; P([[262, 600], [318, 604], [314, 760, 332, 846], [352, 912, 402, 938], [470, 880, 540, 880], [610, 880, 678, 938], [728, 912, 748, 846], [766, 760, 762, 604], [830, 600], [840, 1140], [240, 1140]]); x.fill();
    x.fillStyle = C.jaw2; P([[752, 846], [742, 980, 620, 1120], [860, 1120], [860, 640], [766, 640]]); x.fill();
    x.fillStyle = C.skin; P([[462, 930], [540, 912, 618, 930], [612, 990, 540, 1000], [468, 990, 462, 930]]); x.fill(); x.fillStyle = C.jaw; P([[516, 990], [540, 962, 564, 990], [540, 1010, 516, 990]]); x.fill();
  });
  // hair: thick, black, brushed up and back over a high square forehead; short at the sides
  D([[288, 648], [268, 520, 284, 430], [292, 300, 420, 250], [540, 208, 664, 246], [788, 290, 796, 430], [812, 520, 792, 648], [762, 640], [770, 560, 752, 508], [744, 462, 716, 444], [660, 428, 610, 424], [570, 418, 540, 430], [510, 418, 470, 424], [420, 428, 364, 444], [336, 462, 328, 508], [310, 560, 318, 640]], C.hair, 8, () => {
    x.fillStyle = "#4a3b34"; P([[250, 540], [322, 540], [326, 660], [250, 680]]); x.fill(); P([[830, 540], [758, 540], [754, 660], [830, 680]]); x.fill();
    x.strokeStyle = C.shine; x.lineWidth = 9; for (const [a0, b0, c0] of [[356, 340, 306], [420, 410, 262], [490, 494, 240], [562, 588, 236], [634, 674, 254], [704, 744, 304]]) { x.beginPath(); x.moveTo(a0, 428); x.quadraticCurveTo(a0 - 8, 340, b0, c0 + 18); x.stroke(); }
  });
  L([[430, 486], [540, 470, 650, 486]], 4, "#c98f66"); for (const k of [-1, 1]) L([[540 + k * 20, 572 - 8 * fr], [540 + k * 27, 602, 540 + k * 17, 628]], 5, "#a86f49");
  for (const k of [-1, 1]) {  // almond eyes with heavy lashes, under very thick black brows that sit low
    const X = 540 + k * 116, Y = 674, h2 = 34 - 7 * fr + (k < 0 ? 12 * up : 0), eye = [[X - 60, Y + 4], [X - 22, Y - h2 * 1.45, X + 20, Y - h2 * 1.3], [X + 48, Y - h2 * 0.8, X + 62, Y + 6], [X + 20, Y + h2 * 1.05, X - 14, Y + h2 * 0.95], [X - 46, Y + h2 * 0.6, X - 60, Y + 4]];
    if (blink) L([[X - 58, Y + 6], [X, Y + 26, X + 60, Y + 6]], 9); else { P(eye); x.fillStyle = "#fff"; x.fill(); x.save(); x.clip(); E(X + look - k * 4, Y - 2, 27, 28, "#4a2a18", 0); E(X + look - k * 4, Y - 2, 14, 15, "#120a07", 0); E(X + look - k * 4 - 9, Y - 12, 7, 7, "#fff", 0); x.fillStyle = "rgba(90,50,30,.22)"; x.fillRect(X - 70, Y - 60, 140, 40); x.restore(); L([[X - 62, Y + 6], [X - 22, Y - h2 * 1.5, X + 20, Y - h2 * 1.34], [X + 50, Y - h2 * 0.82, X + 66, Y + 8]], 10); L([[X - 46, Y + h2 * 0.62], [X, Y + h2 * 1.24, X + 48, Y + h2 * 0.55]], 4, "#8d5b3c"); }
    L([[X - 40, Y + 62], [X + 4, Y + 80, X + 46, Y + 58]], 4, "#c08660");
    x.save(); x.translate(X, 598 - (k < 0 ? up * 48 : 0) + m * 1.5 - 4 * (1 - fr)); x.scale(k, 1); x.rotate(0.10 * fr - (k < 0 ? 0.16 * up : 0)); D([[-92, 28], [-98, -4, -78, -16], [-20, -46, 44, -46], [96, -40, 116, 8], [108, 14, 98, 10], [60, -6, 20, -4], [-40, 6, -80, 36], [-92, 40, -92, 28]], C.hair, 5); x.restore();
  }
  // straight nose
  D([[512, 690], [512, 770, 482, 800], [470, 838, 508, 842], [540, 860, 572, 842], [610, 838, 598, 800], [568, 770, 568, 690]], C.skin, 0); L([[514, 704], [514, 768, 484, 798]], 6, "#a86f49"); L([[484, 798], [468, 836, 506, 842], [540, 860, 574, 842], [612, 836, 596, 798]], 7); E(520, 796, 11, 8, "#fff7", 0);
  // mouth, and the thick black moustache that covers the upper lip
  const o = m < 0.1 ? 0 : 74 * m, my = 922; if (o) { D([[474, my], [462, my + o * 0.6, 494, my + o * 0.95], [540, my + o * 1.1, 586, my + o * 0.95], [618, my + o * 0.6, 606, my], [540, my - 8, 474, my]], "#2a0508", 6, () => { x.fillStyle = "#fff"; x.fillRect(440, my - 10, 200, Math.min(26, 8 + o * 0.3)); E(540, my + o * 1.05, 52, o * 0.36, "#d8606c", 0); }); L([[498, my + o * 1.02 + 8], [540, my + o * 1.12 + 12, 582, my + o * 1.02 + 8]], 5, "#b9785a"); } else { L([[480, my + 20], [540, my + 12 - tw * 22, 600, my + 20 - tw * 10]], 7, "#8b4338"); L([[504, my + 42], [540, my + 50, 576, my + 42]], 5, "#b9785a"); }
  D([[540, 862], [486, 838, 436, 862], [394, 888, 384, 940 - tw * 14], [404, 954 - tw * 18, 430, 944 - tw * 12], [478, 920, 540, 928], [602, 920, 650, 944 - tw * 12], [676, 954 - tw * 18, 696, 940 - tw * 14], [686, 888, 644, 862], [594, 838, 540, 862]], C.hair, 6, () => { x.strokeStyle = C.shine; x.lineWidth = 5; for (const k of [-1, 1]) for (const q of [0, 1, 2]) { x.beginPath(); x.moveTo(540 + k * (34 + q * 38), 866 + q * 5); x.quadraticCurveTo(540 + k * (52 + q * 42), 884 + q * 8, 540 + k * (58 + q * 42), 912 + q * 8); x.stroke(); } });
  x.restore();
}
function chin(t, m) {  // the picture everybody has seen: thumb and finger hold the chin while he asks
  const a = ease((t - 0.0) / 0.01), dn = ease((t - 2.55) / 0.3); if (dn >= 1) return; x.save(); x.translate(0, 560 * dn + 26 * m); x.rotate(0);
  D([[640, 1800], [606, 1500, 566, 1330], [742, 1290], [850, 1480, 900, 1800]], C.suit2, 8, null); D([[566, 1338], [560, 1282], [724, 1242], [744, 1296]], "#fdfaf4", 7); D([[568, 1284], [562, 1246], [706, 1208], [722, 1246]], "#1d1b1a", 6); E(640, 1246, 38, 34, "#e9e4d8", 7, -0.25); L([[640, 1246], [640, 1226]], 4); L([[640, 1246], [656, 1252]], 4);
  // the open hand: thumb on his right cheek, long first finger on the left one, the other three folded under the chin
  D([[586, 1256], [530, 1206, 486, 1160], [430, 1106, 398, 1030], [372, 962, 402, 944], [432, 932, 448, 972], [470, 1040, 512, 1068], [560, 1096, 610, 1066], [646, 1020, 664, 930], [672, 858, 704, 862], [738, 870, 730, 940], [722, 1090, 722, 1206], [650, 1262, 586, 1256]], C.skin, 8, () => { x.fillStyle = C.skin2; x.globalAlpha = 0.6; P([[704, 860], [690, 1040, 640, 1120], [690, 1260], [780, 1200], [760, 860]]); x.fill(); x.globalAlpha = 1; });
  L([[412, 962], [424, 952, 436, 964]], 4, "#b9785a"); L([[404, 968], [400, 946, 422, 944]], 3, "#b9785a"); L([[676, 960], [694, 952, 712, 960]], 4, "#b9785a"); L([[668, 1010], [690, 1002, 712, 1010]], 4, "#b9785a");
  for (const [X, Y, w, h] of [[520, 1118, 118, 46], [548, 1164, 112, 44], [580, 1206, 100, 40]]) { x.beginPath(); x.roundRect(X - 12, Y - h / 2, w, h, h / 2); x.fillStyle = C.skin; x.fill(); x.lineWidth = 6; x.strokeStyle = INK; x.stroke(); L([[X + 8, Y - h * 0.18], [X + 2, Y + 2, X + 10, Y + h * 0.2]], 3, "#b9785a"); } x.restore();
}
function draw(i) {
  const t = i / F; let m = 0; for (let k = 0; k <= i; k++) { const v = tm.mouth[a + k] || 0; m += (v - m) * (v > m ? 0.75 : 0.5); } const p = i / n, f = s.face, z = f === "ask" ? 0.9 + 0.05 * ease(p) : f === "smile" ? 1 + 0.04 * ease(p) : f === "list" ? 0.9 + 0.03 * ease(p) : 0.92 + 0.2 * ease((t - 0.2) / 2.2);
  const cl = s.close, k = cl ? ease((t - cl[2]) / 0.22) : 1, mix = (u, v) => u + (v - u) * k, Z = cl ? mix(cl[0] + 0.12 * t, z) : z;  // "close": [zoom, y of the face, second at which the camera jumps back]
  x.setTransform(1, 0, 0, 1, 0, 0); x.translate(W / 2, cl ? mix(860, 356) : 356); x.scale(Z, Z); x.translate(-W / 2, cl ? -mix(cl[1], 222) : -222); room();
  const br = Math.sin(t * 2.2) * 3, nod = f === "list" ? WD.reduce((q, w) => q + 16 * Math.max(0, 1 - Math.abs(t + s.from - w.t - 0.12) / 0.2), 0) : m * 3; x.save(); x.translate(0, br); body(); x.restore(); x.save(); x.translate(540, 1060); x.rotate(f === "ask" ? -0.02 * ease(t / 1.5) : f === "flip" ? 0.03 * ease((t - 0.3) / 0.6) : 0); x.translate(-540, -1060 + br * 1.4 + nod); head(t, m); x.restore(); if (f === "ask") chin(t, m); if (f === "list") counting(s.count ? s.count - 1 + ease((t - 0.10) / 0.15) : WD.reduce((q, w) => q + ease((t + s.from - w.t + 0.05) / 0.15), 0), s.count > 1 || s.from > SC.t + 0.1 ? 1 : ease((t + 0.1) / 0.25)); desk(); flat(300, 1); if (f !== "list" && f !== "ask") flat(780, -1);
}
(async () => {
  if (process.env.STILLS) { for (const t of process.env.STILLS.split(",")) { draw(Math.min(n - 1, Math.round(+t * F))); fs.writeFileSync(`${OUT}-${t}.jpg`, c.toBuffer("image/jpeg", 90)); } return; }
  const ff = spawn("ffmpeg", ["-v", "error", "-y", "-f", "image2pipe", "-c:v", "mjpeg", "-r", F, "-i", "-", "-c:v", "libx264", "-crf", "14", "-pix_fmt", "yuv420p", OUT], { stdio: ["pipe", "inherit", "inherit"] });
  for (let i = 0; i < n; i++) { draw(i); if (!ff.stdin.write(c.toBuffer("image/jpeg", 95))) await new Promise((r) => ff.stdin.once("drain", r)); }
  ff.stdin.end(); ff.on("close", (q) => console.log("OWN", s.n, n, "pictures", q));
})();
