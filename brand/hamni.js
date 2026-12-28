// The face of the channel «حمني»: node brand/hamni.js BOLD.ttf OUTDIR -> hamni-avatar.png (800), hamni-banner.png (2560 x 1440, everything important inside the middle 1546 x 423)
const { createCanvas, loadImage, GlobalFonts } = require("@napi-rs/canvas"), fs = require("fs"), [FONT, OUT] = process.argv.slice(2); GlobalFonts.registerFromPath(FONT, "S"); const B = "stick/hamni/bank/";
const rays = (x, X, Y, R, a, b, n = 18) => { x.fillStyle = a; x.fillRect(0, 0, 4000, 4000); x.fillStyle = b; for (let i = 0; i < n; i++) { const q = (i / n) * Math.PI * 2, d = Math.PI / n; x.beginPath(); x.moveTo(X, Y); x.lineTo(X + Math.cos(q) * R, Y + Math.sin(q) * R); x.lineTo(X + Math.cos(q + d) * R, Y + Math.sin(q + d) * R); x.fill(); } };
const rim = (im, w, col) => { const c = createCanvas(im.width + 2 * w, im.height + 2 * w), x = c.getContext("2d"); for (let i = 0; i < 40; i++) x.drawImage(im, w + Math.cos(i * 0.157) * w, w + Math.sin(i * 0.157) * w); x.globalCompositeOperation = "source-in"; x.fillStyle = col; x.fillRect(0, 0, c.width, c.height); x.globalCompositeOperation = "source-over"; x.drawImage(im, w, w); return c; };  // a sticker edge
(async () => {
  const g = async (n) => loadImage(B + n + ".webp"), tea = await g("tea"), sh = await Promise.all(["boss-shock", "clerk-shock", "cand-shock", "sister-shock"].map(g)); console.log(tea.width, tea.height, sh.map((s) => [s.width, s.height]).join(" | "));
  let c = createCanvas(800, 800), x = c.getContext("2d"); rays(x, 400, 430, 900, "#12808a", "#1b949c"); const t = rim(tea, 12, "#fff"), k = +process.env.K || 0.64; x.drawImage(t, 400 - t.width * k / 2 + (+process.env.DX || 0), +process.env.DY || -46, t.width * k, t.height * k); fs.writeFileSync(OUT + "/hamni-avatar.png", c.toBuffer("image/png"));
  c = createCanvas(2560, 1440); x = c.getContext("2d"); rays(x, 1280, 760, 2200, "#12808a", "#1b949c", 26);
  const put = (im, X, h, Y) => { const r = rim(im, 9, "#fff"), q = h / im.height; x.drawImage(r, X - r.width * q / 2, Y, r.width * q, r.height * q); };
  put(sh[1], 622, 860, 480); put(sh[3], 1862, 860, 480); put(sh[0], 350, 980, 560); put(sh[2], 2215, 980, 560); put(tea, 1560, 1000, 455);
  x.fillStyle = "#0d5f67"; x.fillRect(0, 1240, 2560, 200);
  const T = (s, X, Y, z, col) => { x.font = `${z}px S`; x.textAlign = "center"; x.textBaseline = "middle"; x.direction = "rtl"; x.lineJoin = "round"; x.lineWidth = z * 0.2; x.strokeStyle = "#0b2f33"; x.strokeText(s, X, Y); x.fillStyle = col; x.fillText(s, X, Y); };
  T("حمني", 1082, 636, 190, "#ffd23f"); T("جملة وحدة، ويكمّل چايه", 1082, 882, 52, "#fff");
  if (process.env.SAFE) { x.strokeStyle = "#f00"; x.lineWidth = 4; x.strokeRect(507, 508, 1546, 423); }
  fs.writeFileSync(OUT + "/hamni-banner.png", c.toBuffer("image/png"));
})();
