// The banner of the channel «أبو فرحان»: node brand/farhan-face.js OUTDIR && node brand/farhan2d.js BOLD.ttf OUTDIR -> farhan-banner-2d.png (2560 x 1440, everything important inside the middle 1546 x 423)
const { createCanvas, loadImage, GlobalFonts } = require("@napi-rs/canvas"), fs = require("fs"), [FONT, OUT] = process.argv.slice(2); GlobalFonts.registerFromPath(FONT, "S"); const INK = "#1b1210";
const rim = (im, w, col) => { const c = createCanvas(im.width + 2 * w, im.height + 2 * w), x = c.getContext("2d"); for (let i = 0; i < 40; i++) x.drawImage(im, w + Math.cos(i * 0.157) * w, w + Math.sin(i * 0.157) * w); x.globalCompositeOperation = "source-in"; x.fillStyle = col; x.fillRect(0, 0, c.width, c.height); x.globalCompositeOperation = "source-over"; x.drawImage(im, w, w); return c; };
(async () => {
  const [bo, ca] = await Promise.all(["boom", "calm"].map((n) => loadImage(OUT + "/face-" + n + "-cut.png"))), W = 2560, c = createCanvas(W, 1440), x = c.getContext("2d");
  x.fillStyle = "#ffc928"; x.fillRect(0, 0, W, 1440); x.fillStyle = "#ffb80f"; for (let i = 0; i < 20; i++) { const q = ((i + 0.25) / 20) * Math.PI * 2; x.beginPath(); x.moveTo(1280, 720); x.lineTo(1280 + Math.cos(q) * 2000, 720 + Math.sin(q) * 2000); x.lineTo(1280 + Math.cos(q + 0.157) * 2000, 720 + Math.sin(q + 0.157) * 2000); x.fill(); }
  const put = (im, X, Y, h) => { const r = rim(im, 20, "#fff"), k = h / im.height; x.drawImage(r, X - (r.width * k) / 2, Y - 20 * k, r.width * k, r.height * k); };
  put(ca, 716, 478, 480); put(bo, 1822, 486, 470); x.fillStyle = "#8a5434"; x.fillRect(0, 936, W, 504); x.fillStyle = INK; x.fillRect(0, 930, W, 9); x.fillStyle = "#74452b"; x.fillRect(0, 990, W, 9);
  const T = (s, X, Y, z, col) => { x.font = `${z}px S`; x.textAlign = "center"; x.textBaseline = "middle"; x.direction = "rtl"; x.lineJoin = "round"; x.lineWidth = z * 0.2; x.strokeStyle = INK; x.strokeText(s, X, Y); x.fillStyle = col; x.fillText(s, X, Y); };
  T("أبو فرحان", 1262, 640, 152, "#fff"); T("أني مو عصبي!", 1262, 812, 96, "#ff4a36"); fs.writeFileSync(OUT + "/farhan-banner-2d.png", c.toBuffer("image/png"));
})();
