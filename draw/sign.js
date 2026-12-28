// A brass name plate on a finished drawing: node draw/sign.js "المدير" PICTURE X Y WIDTH [PICTURE X Y WIDTH …]   (X, Y = its middle, WIDTH, all in a 1080 x 1920 picture). It is painted into the small and the -hd picture.
const { createCanvas, GlobalFonts, loadImage } = require("@napi-rs/canvas"), fs = require("fs"); GlobalFonts.registerFromPath(process.env.FONT, "S");
const [word, ...a] = process.argv.slice(2);
(async () => { for (let i = 0; i < a.length; i += 4) for (const f of [a[i], a[i].replace(/\.png$/, "-hd.jpg")]) {
  const im = await loadImage(fs.readFileSync(f)), c = createCanvas(im.width, im.height), x = c.getContext("2d"), z = im.width / 1080, [X, Y, w] = a.slice(i + 1, i + 4).map(Number), h = w * 0.34; x.drawImage(im, 0, 0); x.scale(z, z); x.translate(X, Y); x.lineJoin = "round";
  x.fillStyle = "rgba(40,18,8,0.35)"; x.beginPath(); x.roundRect(-w / 2 + 8, -h / 2 + 12, w, h, 12); x.fill(); const g = x.createLinearGradient(0, -h / 2, 0, h / 2); g.addColorStop(0, "#FBE08A"); g.addColorStop(0.55, "#E9BC4A"); g.addColorStop(1, "#C8922C"); x.fillStyle = g; x.strokeStyle = "#1b1210"; x.lineWidth = w * 0.02; x.beginPath(); x.roundRect(-w / 2, -h / 2, w, h, 12); x.fill(); x.stroke();
  x.lineWidth = w * 0.008; x.strokeStyle = "rgba(90,55,10,0.7)"; x.beginPath(); x.roundRect(-w / 2 + w * 0.035, -h / 2 + w * 0.035, w * 0.93, h - w * 0.07, 8); x.stroke(); for (const q of [-1, 1]) { x.beginPath(); x.arc(q * w * 0.43, 0, w * 0.014, 0, 7); x.fillStyle = "#6b4410"; x.fill(); }
  x.fillStyle = "#1b1210"; x.font = `${h * 0.62}px S`; x.textAlign = "center"; x.textBaseline = "middle"; x.direction = "rtl"; x.fillText(word, 0, h * 0.04); fs.writeFileSync(f, f.endsWith("png") ? c.toBuffer("image/png") : c.toBuffer("image/jpeg", 95)); console.log("SIGN", f);
} })();
