// One picture that shows the look of the three channels: node brand/sheet.js bold.ttf OUT.png
const { createCanvas, loadImage, GlobalFonts } = require("@napi-rs/canvas"), fs = require("fs"); GlobalFonts.registerFromPath(process.argv[2], "S");
(async () => {
  const c = createCanvas(1080, 1920), g = c.getContext("2d"); g.fillStyle = "#f4f4f1"; g.fillRect(0, 0, 1080, 1920);
  const L = [["next-floor", "الطابق الجاي", ["#ff2f45", "#1b1018", "#232a38", "#ffffff"]], ["who", "Who Wins?", ["#5a1fd1", "#f2304a", "#ffd93b", "#ffffff"]], ["farhan", "أبو فرحان", ["#ffc414", "#e3201b", "#f59a00", "#120b10"]]];
  for (let i = 0; i < 3; i++) { const [f, n, col] = L[i], Y = i * 640; const b = await loadImage(`${__dirname}/${f}-banner.png`), a = await loadImage(`${__dirname}/${f}-avatar.png`); g.drawImage(b, 507, 508, 1546, 423, 0, Y, 1080, 295.5);
    g.save(); g.beginPath(); g.arc(880, Y + 385, 162, 0, 7); g.fillStyle = "#f4f4f1"; g.fill(); g.beginPath(); g.arc(880, Y + 385, 150, 0, 7); g.clip(); g.drawImage(a, 730, Y + 235, 300, 300); g.restore();
    g.fillStyle = "#17171a"; g.font = "64px S"; g.textAlign = "right"; g.direction = i === 1 ? "ltr" : "rtl"; g.textBaseline = "middle"; g.fillText(n, 690, Y + 380); col.forEach((k, j) => { g.beginPath(); g.arc(655 - j * 96, Y + 485, 36, 0, 7); g.fillStyle = k; g.fill(); g.lineWidth = 2; g.strokeStyle = "#00000022"; g.stroke(); }); }
  fs.writeFileSync(process.argv[3], c.toBuffer("image/png"));
})();
