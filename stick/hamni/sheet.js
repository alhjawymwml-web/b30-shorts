// The character sheet of حمني: node stick/hamni/sheet.js OUT.png
const { createCanvas, GlobalFonts } = require("@napi-rs/canvas"), fs = require("fs"); GlobalFonts.registerFromPath(process.env.FONT, "S");
const { P, person, HAMNI, tea, INK } = require("./kit.js"), W = 1080, H = 1500, C = createCanvas(W * 1.5, H * 1.5), x = C.getContext("2d"); x.scale(1.5, 1.5); const { text, E } = P(x);
x.fillStyle = "#ffd766"; x.fillRect(0, 0, W, H); x.fillStyle = "#ffcb3d"; x.beginPath(); x.ellipse(330, 560, 400, 400, 0, 0, 7); x.fill();
person(x, { ...HAMNI, X: 330, Y: 960, z: 0.92, face: "calm", front: 1, hands: [[-58, -40, 1], [156, -196, 1]], hold: [null, tea], tilt: 0.04 });
text("حمني", 790, 300, 176, "#fff", { line: 28 }); text("هادي، ولسانه حار", 800, 520, 52); text("يگولها ويمشي", 800, 596, 52, "#b3261e");
const F = [["calm", "عادي"], ["shock", "مصدوم"], ["laugh", "يضحك"], ["angry", "معصب"], ["sad", "مقهور"], ["sly", "عنده سالفة"]];
F.forEach(([f, n], i) => { const X = 180 + 360 * (i % 3), Y = 1000 + 0; const c = i % 3, r = Math.floor(i / 3), cx = 190 + 350 * c, cy = r ? 1330 : 1100; x.save(); x.beginPath(); x.ellipse(cx, cy, 104, 104, 0, 0, 7); x.fillStyle = "#fff6dc"; x.fill(); x.clip(); person(x, { ...HAMNI, X: cx, Y: cy + 384, z: 0.56, face: f, shadow: 0 }); x.restore(); E(cx, cy, 104, 104, null, 8); });
fs.writeFileSync(process.argv[2], C.toBuffer("image/png"));
