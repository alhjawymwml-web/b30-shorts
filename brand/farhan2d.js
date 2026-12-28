// The face of the channel «أبو فرحان» in 2D: node brand/farhan2d.js BOLD.ttf OUTDIR -> farhan-avatar-2d.png (800), farhan-banner-2d.png (2560 x 1440, everything important inside the middle 1546 x 423)
const { createCanvas, loadImage, GlobalFonts } = require("@napi-rs/canvas"), fs = require("fs"), [FONT, OUT] = process.argv.slice(2); GlobalFonts.registerFromPath(FONT, "S"); const B = "brand/farhan/", INK = "#1b1210";
const dots = (x, W, H, cx, cy, R) => { x.fillStyle = "#ffc91f"; x.fillRect(0, 0, W, H); x.fillStyle = "#f5a90a"; for (let j = 0; j * 26 < H + 26; j++) for (let i = 0; i * 30 < W + 30; i++) { const X = i * 30 + (j % 2) * 15, Y = j * 26, r = 11 * Math.min(1, Math.max(0, (Math.hypot(X - cx, Y - cy) - R * 0.35) / R)); if (r > 1) { x.beginPath(); x.arc(X, Y, r, 0, 7); x.fill(); } } };
const rim = (im, w, col) => { const c = createCanvas(im.width + 2 * w, im.height + 2 * w), x = c.getContext("2d"); for (let i = 0; i < 40; i++) x.drawImage(im, w + Math.cos(i * 0.157) * w, w + Math.sin(i * 0.157) * w); x.globalCompositeOperation = "source-in"; x.fillStyle = col; x.fillRect(0, 0, c.width, c.height); x.globalCompositeOperation = "source-over"; x.drawImage(im, w, w); return c; };
const puff = (x, X, Y, s, k) => { x.save(); x.translate(X, Y); x.scale(s * k, s); x.lineWidth = 9 / s; x.strokeStyle = INK; const P = [[0, 0, 26], [44, -26, 38], [98, -38, 48], [150, -12, 40], [108, 14, 40], [54, 14, 30]]; x.beginPath(); for (const [a, b, r] of P) { x.moveTo(a + r, b); x.arc(a, b, r, 0, 7); } x.stroke(); x.fillStyle = "#fff"; for (const [a, b, r] of P) { x.beginPath(); x.arc(a, b, r, 0, 7); x.fill(); } x.restore(); };  // steam out of an ear
(async () => {
  const [an, ca, to] = await Promise.all(["angry", "calm", "tomato"].map((n) => loadImage(B + n + ".webp")));
  let c = createCanvas(800, 800), x = c.getContext("2d"); dots(x, 800, 800, 400, 400, 420); let r = rim(an, 14, "#fff"), k = 0.8; puff(x, 640, 372, 0.8, 1); puff(x, 160, 372, 0.8, -1); x.drawImage(r, 400 - r.width * k * 0.51, 86, r.width * k, r.height * k); fs.writeFileSync(OUT + "/farhan-avatar-2d.png", c.toBuffer("image/png"));
  c = createCanvas(2560, 1440); x = c.getContext("2d"); dots(x, 2560, 1440, 1280, 720, 1000);
  const put = (im, X, h, Y, ax = 0.5) => { const r = rim(im, 12, "#fff"), q = h / im.height; x.drawImage(r, X - r.width * q * ax, Y, r.width * q, r.height * q); };
  put(ca, 690, 700, 522); put(to, 1868, 636, 500); x.fillStyle = "#8a5434"; x.fillRect(0, 1104, 2560, 340); x.fillStyle = INK; x.fillRect(0, 1098, 2560, 9);
  const T = (s, X, Y, z, col) => { x.font = `${z}px S`; x.textAlign = "center"; x.textBaseline = "middle"; x.direction = "rtl"; x.lineJoin = "round"; x.lineWidth = z * 0.2; x.strokeStyle = INK; x.strokeText(s, X, Y); x.fillStyle = col; x.fillText(s, X, Y); };
  T("أبو فرحان", 1250, 650, 150, "#fff"); T("أني مو عصبي!", 1250, 828, 96, "#ff4a36");
  fs.writeFileSync(OUT + "/farhan-banner-2d.png", c.toBuffer("image/png"));
})();
