const { createCanvas, GlobalFonts } = require("@napi-rs/canvas"), fs = require("fs"); GlobalFonts.registerFromPath(process.argv[2], "H");
const c = createCanvas(1200, 1000), x = c.getContext("2d"); x.fillStyle = "#e9e0c4"; x.fillRect(0, 0, 1200, 1000); x.strokeStyle = "rgba(70,110,170,0.35)"; x.lineWidth = 4; for (let y = 210; y < 960; y += 130) { x.beginPath(); x.moveTo(0, y); x.lineTo(1200, y); x.stroke(); }
x.strokeStyle = "rgba(190,60,60,0.5)"; x.beginPath(); x.moveTo(1090, 0); x.lineTo(1090, 1000); x.stroke();
x.fillStyle = "#14161f"; x.textAlign = "center"; x.direction = "rtl"; x.textBaseline = "alphabetic";
[["لا تدگ الباب!", 330, 205, -0.03], ["اللي جوّه يحسب", 590, 165, 0.01], ["نفسه إنت", 850, 190, -0.02]].forEach(([s, y, z, a]) => { x.save(); x.translate(560, y); x.rotate(a); x.font = `${z}px H`; x.fillText(s, 0, 0); x.restore(); });
fs.writeFileSync(process.argv[3], c.toBuffer("image/png"));
