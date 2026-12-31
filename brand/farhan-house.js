// Pictures of أبو فرحان in the look of the house: node brand/farhan-house.js OUTDIR
const { who, W, H } = require("../draw/house.js"), { createCanvas, GlobalFonts } = require("@napi-rs/canvas"), fs = require("fs");
if (process.env.FONT) GlobalFonts.registerFromPath(process.env.FONT, "S"); const TAU = Math.PI * 2, out = process.argv[2];
const make = (w, h, name, f) => { const c = createCanvas(w, h), x = c.getContext("2d"); x.lineJoin = x.lineCap = "round"; f(x, w, h); fs.writeFileSync(`${out}/${name}`, c.toBuffer("image/png")); };
const rays = (x, w, h, a, b, cx, cy) => { x.fillStyle = a; x.fillRect(0, 0, w, h); x.fillStyle = b; for (let i = 0; i < 18; i++) { const q = i / 18 * TAU; x.beginPath(); x.moveTo(cx, cy); x.lineTo(cx + 3000 * Math.cos(q), cy + 3000 * Math.sin(q)); x.lineTo(cx + 3000 * Math.cos(q + .175), cy + 3000 * Math.sin(q + .175)); x.fill(); } };
const put = (x, n, X, Y, z, o) => { x.save(); x.translate(X, Y); x.scale(z, z); who[n](x, o); x.restore(); };
const text = (x, s, X, Y, px, fill, lw) => { x.font = `${px}px S`; x.textAlign = "center"; x.direction = "rtl"; x.lineWidth = lw; x.strokeStyle = "#1b1613"; x.strokeText(s, X, Y); x.fillStyle = fill; x.fillText(s, X, Y); };
make(1080, 1080, "farhan-avatar-house.png", (x, w, h) => { rays(x, w, h, "#ffc928", "#ffdb63", 540, 540); put(x, "father", 540, 1560, 1.95, { wide: 1, talk: 24, brow: 10, look: 0, arm: [118, -330, 170, -240, 160, -120] }); });
const cover = (z) => (x, w, h) => { rays(x, w, h, "#1f7a5c", "#2b9a73", w / 2, h / 2); const m = w / 2, b = h / 2 + 195 * z;
  for (const [n, X, s, o] of [["neighbour", 690, .51, {}], ["son", -690, .58, { one: 0 }], ["mother", 505, .56, {}], ["father", -500, .53, { talk: 18, look: .5, wide: 1 }]]) put(x, n, m + X * z, b, s * z, o);
  text(x, "أبو فرحان", m, h / 2 + 10 * z, 140 * z, "#ffd21f", 24 * z); text(x, "بيت عراقي.. وما تخلص سوالفه", m, h / 2 + 110 * z, 52 * z, "#fff", 13 * z); };
make(2560, 1440, "farhan-banner-house.png", cover(1)); make(1640, 924, "farhan-facebook-cover.png", cover(.8));
