// first picture of the joke p04 «ضربة جزاء» (senses/db/pitches.jsonl) and of the page of the plan: the family around the last percent of the phone. node draw/p04.js OUT.jpg
const { createCanvas, GlobalFonts, registerFont } = (() => { try { return require("@napi-rs/canvas"); } catch { return require("canvas"); } })(), fs = require("fs");
const { who, kit } = require("./house.js"), W = 1600, H = 900, TAU = Math.PI * 2, WALL = "#0f4a45";
const c = createCanvas(W, H), x = c.getContext("2d"); x.lineJoin = x.lineCap = "round"; const { P, E } = kit(x);
try { GlobalFonts && GlobalFonts.registerFromPath(process.env.FONT, "F"); } catch {}
x.fillStyle = WALL; x.fillRect(0, 0, W, H);
// floor and carpet
x.fillStyle = "#0b3834"; x.fillRect(0, 640, W, 260);
P("M170 700 L1430 700 L1580 890 L20 890 Z", "#a8322f", 7); P("M214 720 L1386 720 L1508 872 L92 872 Z", null, 5);
x.save(); x.beginPath(); x.moveTo(214, 720); x.lineTo(1386, 720); x.lineTo(1508, 872); x.lineTo(92, 872); x.closePath(); x.clip(); for (let i = 0; i < 13; i++) { const X = 150 + i * 108; x.fillStyle = i % 2 ? "#e9c46a" : "#f3ead6"; x.beginPath(); x.moveTo(X, 764); x.lineTo(X + 40, 796); x.lineTo(X, 830); x.lineTo(X - 40, 796); x.closePath(); x.fill(); x.fillStyle = "#7d211f"; x.beginPath(); x.ellipse(X, 797, 13, 12, 0, 0, TAU); x.fill(); } x.restore();
// a dead bulb, the wire, a small window with the street
x.strokeStyle = "#062a27"; x.lineWidth = 7; x.beginPath(); x.moveTo(800, 0); x.lineTo(800, 74); x.stroke(); P("M784 74 L816 74 L816 98 L784 98 Z", "#c9c3b2", 5); E(800, 122, 25, 29, "#5f6f69", 6);
x.save(); x.translate(-1190, -30); P("M1240 96 L1440 96 L1440 286 L1240 286 Z", "#071f2e", 9); for (const [a, b, h] of [[1254, 210, 70], [1304, 180, 100], [1362, 222, 58]]) { x.fillStyle = "#0d3243"; x.fillRect(a, b, 38, h); } P("M1340 96 L1340 286 M1240 190 L1440 190", null, 7); x.restore();
const put = (n, X, Y, z, o, flip) => { x.save(); x.translate(X, Y); x.scale(flip ? -z : z, z); x.fillStyle = "rgba(0,0,0,.25)"; x.beginPath(); x.ellipse(0, 18, 165, 20, 0, 0, TAU); x.fill(); who[n](x, o); x.restore(); };
put("neighbour", 150, 780, 0.72, { look: 0.9, wide: 1 });
put("mother", 1090, 800, 0.90, { look: -0.9, wide: 1, talk: 20 });
put("son", 1440, 800, 0.88, { look: -0.9, wide: 1, talk: 10, hands: (arm, col, sk) => { arm([-62, -370, -120, -300, -40, -420], col, sk, 38, 21); arm([64, -370, 122, -300, 34, -420], col, sk, 38, 21); } }, false);
put("father", 492, 805, 0.95, { look: 0.9, wide: 1, talk: 24, brow: 8, fist: 1, arm: [132, -384, 250, -330, 262, -300], arm2: [-118, -400, -212, -300, -128, -236] });
// the patient: a stool, a pillow, the phone in a plaid blanket
P("M676 742 L924 742 L948 846 L914 846 L900 780 L700 780 L686 846 L652 846 Z", "#6b4423", 7); P("M650 722 C650 690 950 690 950 722 C956 756 644 756 650 722 Z", "#f3ead6", 7);
x.save(); x.translate(800, 610); x.rotate(-0.06); P("M-70 -124 C-70 -140 70 -140 70 -124 L70 96 L-70 96 Z", "#16181d", 8); x.fillStyle = "#bff3ff"; x.fillRect(-57, -112, 114, 200); x.fillStyle = "#d7443e"; x.fillRect(-34, -88, 9, 34); x.lineWidth = 6; x.strokeStyle = "#15110f"; x.strokeRect(-34, -88, 68, 34); x.fillStyle = "#15110f"; x.fillRect(36, -79, 8, 16); x.font = "800 62px F, sans-serif"; x.textAlign = "center"; x.fillText("1%", 0, 22); x.restore();
P("M668 640 C700 610 742 652 800 640 C862 628 900 612 932 640 L952 726 C900 752 700 752 648 726 Z", "#3f6fb0", 7); x.save(); x.beginPath(); x.moveTo(668, 640); x.bezierCurveTo(700, 610, 742, 652, 800, 640); x.bezierCurveTo(862, 628, 900, 612, 932, 640); x.lineTo(952, 726); x.bezierCurveTo(900, 752, 700, 752, 648, 726); x.closePath(); x.clip(); x.strokeStyle = "#f3ead6"; x.lineWidth = 8; for (let i = 0; i < 8; i++) { x.beginPath(); x.moveTo(664 + i * 40, 600); x.lineTo(652 + i * 42, 770); x.stroke(); } x.strokeStyle = "#d7443e"; for (const y of [668, 706]) { x.beginPath(); x.moveTo(640, y); x.quadraticCurveTo(800, y + 14, 960, y); x.stroke(); } x.restore();
// night: only the phone gives light
const g = x.createRadialGradient(800, 580, 90, 800, 560, 820); g.addColorStop(0, "rgba(190,243,255,.20)"); g.addColorStop(0.16, "rgba(190,243,255,.08)"); g.addColorStop(0.45, "rgba(5,30,30,.10)"); g.addColorStop(1, "rgba(3,22,22,.50)"); x.fillStyle = g; x.fillRect(0, 0, W, H);
// the upper edge melts into the colour of the page
const t = x.createLinearGradient(0, 0, 0, 90); t.addColorStop(0, "#0a3a36"); t.addColorStop(1, "rgba(10,58,54,0)"); x.fillStyle = t; x.fillRect(0, 0, W, 90);
fs.writeFileSync(process.argv[2], c.toBuffer("image/jpeg", 88));
