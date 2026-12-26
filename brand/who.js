// The look of Who Wins?: the angry ball with the crown, and the balls of the dramas for the banner. node brand/who.js bold.ttf OUTDIR   (NODE_PATH as for drama/play.js)
const fs = require("fs"), path = require("path"), Module = require("module"), { createCanvas, loadImage, GlobalFonts } = require("@napi-rs/canvas");
const f = path.join(__dirname, "../drama/play.js"), m = new Module(f, module); m.filename = f; m.paths = Module._nodeModulePaths(path.dirname(f)).concat(process.env.NODE_PATH.split(":"));
m._compile(fs.readFileSync(f, "utf8") + "\nmodule.exports.skin = skin; module.exports.C = C;", f); const { x, S, C, W, H, INK, GOLD, TAU, ball, hand, goat, poly, E, skin } = m.exports;
const OUT = process.argv[3]; GlobalFonts.registerFromPath(process.argv[2], "Race"); S.T = 1; S.u = 1;
const cut = async (draw) => { x.setTransform(1, 0, 0, 1, 0, 0); x.clearRect(0, 0, W, H); draw(); return loadImage(C.toBuffer("image/png")); };
const rays = (g, w, h, cx, cy, a, b) => { g.fillStyle = a; g.fillRect(0, 0, w, h); g.fillStyle = b; for (let k = 0; k < 18; k++) { const q = (k / 18) * TAU, d = TAU / 36, R = w + h; g.beginPath(); g.moveTo(cx, cy); g.lineTo(cx + Math.cos(q) * R, cy + Math.sin(q) * R); g.lineTo(cx + Math.cos(q + d) * R, cy + Math.sin(q + d) * R); g.fill(); } };
const crown = (X, Y, r, a) => { x.save(); x.translate(X, Y); x.rotate(a); x.scale(r, r); poly(x, [[-0.66, 0], [-0.80, -0.72], [-0.40, -0.36], [0, -0.92], [0.40, -0.36], [0.80, -0.72], [0.66, 0], [0, 0.17, -0.66, 0]], "#FFC928", 0.06); poly(x, [[-0.66, 0], [-0.69, -0.16], [0, 0.02, 0.69, -0.16], [0.66, 0], [0, 0.17, -0.66, 0]], "#F29A12", 0.05);
  for (const [a, b] of [[-0.80, -0.74], [0, -0.95], [0.80, -0.74]]) E(x, a, b, 0.095, 0.095, "#FF4C5E", 0.05); E(x, 0, -0.03, 0.09, 0.07, "#4FD6FF", 0.04); x.restore(); };
const word = (g, s, X, Y, z, c) => { g.font = `${z}px Race`; g.textAlign = "left"; g.textBaseline = "alphabetic"; g.lineJoin = "round"; g.lineWidth = z * 0.24; g.strokeStyle = INK; g.strokeText(s, X, Y); g.fillStyle = c; g.fillText(s, X, Y); return g.measureText(s).width; };
(async () => {
  await skin("ww", { text: " ", color: "#F2304A" }); for (const [i, c, o] of [["us", "us", {}], ["mx", "mx", { hat: "sombrero" }], ["et", "et", {}], ["in", "in", { }], ["it", "it", { hat: "chef" }], ["cn", "cn", {}]]) await skin(i, { flag: c, ...o });
  const hero = await cut(() => { ball("ww", 540, 1000, 400, { mood: "rage", ground: false, look: [0, 0] }); crown(540, 662, 330, 0.0); });
  let c = createCanvas(1080, 1080), g = c.getContext("2d"); rays(g, 1080, 1080, 540, 560, "#5a1fd1", "#6a2fe6"); g.drawImage(hero, 540 - 540 * 0.8, 640 - 1000 * 0.8, 1080 * 0.8, 1920 * 0.8); fs.writeFileSync(`${OUT}/who-avatar.png`, c.toBuffer("image/png"));
  const one = {}; for (const [i, mood, look] of [["us", "worry", [-0.5, 0]], ["mx", "angry", [0, 0]], ["et", "smug", [0.3, 0]], ["in", "smug", [0, 0]], ["it", "shock", [0, 0]], ["cn", "flat", [-0.4, 0]]]) one[i] = await cut(() => ball(i, 540, 960, 250, { mood, look, ground: false }));
  const gt = await cut(() => goat(540, 960, 200, { flip: false, wild: 0.8, mouth: 0.6, ground: false }));
  c = createCanvas(2560, 1440); g = c.getContext("2d"); rays(g, 2560, 1440, 1280, 720, "#4a17b4", "#5822cc"); const put = (im, X, Y, k) => g.drawImage(im, X - 540 * k, Y - 960 * k, 1080 * k, 1920 * k);
  // phones show only the middle: x 507-2053, y 508-931
  put(one.in, 250, 560, 0.62); put(one.it, 330, 1060, 0.72); put(gt, 2270, 1150, 0.9); put(one.cn, 2290, 480, 0.72);
  put(one.et, 890, 800, 0.44); put(one.mx, 660, 765, 0.62); put(one.us, 1660, 800, 0.44); put(hero, 1890, 770, 0.40);
  g.font = "128px Race"; const w = g.measureText("WHO ").width + g.measureText("WINS?").width, X = 1275 - w / 2; word(g, "WHO ", X, 640, 128, "#fff"); g.font = "128px Race"; word(g, "WINS?", X + g.measureText("WHO ").width, 640, 128, GOLD);
  g.font = "46px Race"; const t = "TAKE IT BACK!"; word(g, t, 1275 - g.measureText(t).width / 2, 730, 46, "#fff");
  fs.writeFileSync(`${OUT}/who-banner.png`, c.toBuffer("image/png")); console.log("WHO_OK");
})();
