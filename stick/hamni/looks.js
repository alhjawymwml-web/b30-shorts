// Six looks of حمني for the owner to choose from: node stick/hamni/looks.js OUT.png [only number]
const { createCanvas, GlobalFonts } = require("@napi-rs/canvas"), fs = require("fs"); GlobalFonts.registerFromPath(process.env.FONT, "S");
const { P, person, HAIR, HAMNI, tea, INK } = require("./kit.js");
HAIR.tuft = ({ line }) => { line([[-6, -124], [-30, -168, -62, -176]], 13); line([[0, -126], [2, -180, -10, -206]], 13); line([[8, -124], [36, -160, 66, -164]], 13); };
HAIR.quiff = ({ fill, line }) => { fill([[-122, -26], [-138, -96, -96, -128], [-90, -190, 0, -196], [96, -232, 128, -164], [140, -110, 120, -24], [106, -84, 60, -96], [-40, -72, -88, -92], [-108, -70, -122, -26]], INK, 6); line([[-60, -150], [10, -178, 84, -168]], 8, "#4a4356"); };
HAIR.mess = ({ fill }) => fill([[-122, -20], [-164, -60], [-128, -84], [-168, -136], [-104, -134], [-110, -196], [-52, -164], [-30, -224], [10, -172], [56, -222], [66, -160], [122, -178], [112, -122], [166, -110], [126, -72], [152, -40], [120, -20], [104, -84, 40, -92], [-20, -72, -58, -98], [-98, -84, -122, -20]], INK, 6);
const cap = ({ fill, line, E }) => { fill([[-110, -124], [-122, -54], [0, -96, 122, -54], [110, -124]], "#26304d", 8); fill([[-188, -138], [0, -206], [188, -138], [0, -76]], "#33406a", 10); line([[0, -140], [90, -128, 150, -118], [164, -90, 160, -46]], 8, "#ffc531"); fill([[148, -50], [174, -50], [180, -2], [142, -2]], "#ffc531", 6); E(0, -140, 9, 6, "#ffc531"); };
const sidara = ({ fill, line }) => { fill([[-134, -34], [-176, -132], [-70, -150, 20, -236], [92, -236, 168, -122], [130, -34], [60, -92, 0, -92], [-70, -90, -134, -34]], "#1d1a24", 9); fill([[-134, -34], [-176, -132], [-40, -128, 26, -112], [100, -124, 168, -122], [130, -34], [60, -92, 0, -92], [-70, -90, -134, -34]], "#34303f", 7); };
const dish = ({ fill, line, E }) => { fill([[-36, -246], [36, -246], [64, -200], [80, 0], [106, 240], [-106, 240], [-80, 0], [-64, -200]], "#fffdf4", 11); line([[0, -238], [0, -60]], 6, "#b9b3a4"); for (const y of [-200, -150, -100]) E(0, y, 5, 5, INK); line([[-40, 60], [-52, 226]], 6, "#d8d1c0"); line([[44, 80], [54, 226]], 6, "#d8d1c0"); for (const s of [-1, 1]) fill([[s * 34, -250], [s * 72, -238, s * 74, -190], [s * 78, 46], [s * 24, 46], [s * 22, -110], [s * 34, -250]], "#7a4a2b", 9); };
const vest = ({ line }) => { line([[-34, -246], [0, -176, 34, -246]], 9); line([[-62, -226], [-30, -190, -58, -150]], 9); line([[62, -226], [30, -190, 58, -150]], 9); };
const pajama = ({ fill, line, path }, hip, x) => { const q = [[-54, hip - 10], [54, hip - 10], [96, -40], [30, -40], [0, hip + 86], [-30, -40], [-96, -40]]; fill(q, "#7db6ea", 0); x.save(); path(q); x.closePath(); x.clip(); for (let i = -5; i <= 5; i++) line([[i * 17, hip - 14], [i * 26, -36]], 6, "#fff"); x.restore(); fill(q, null, 10); };
const LOOKS = [
  { n: "العاطل الكشخة", s: "الحالي: تراكسوت ونعال", bg: "#ffd766", o: { ...HAMNI } },
  { n: "الخريج بلا شغل", s: "قبعة تخرج ويا نعال", bg: "#a8e0c0", o: { ...HAMNI, hair: "none", hat: cap, top: "#f0542d" } },
  { n: "أبو الفانيلة", s: "فانيلة وبجامة مقلمة", bg: "#ffb7a1", o: { hair: "mess", top: "#ffffff", sleeve: 0, shoe: "slipper", dress: vest, pants: pajama } },
  { n: "دشداشة وسترة", s: "ابن المنطقة بالشتا", bg: "#bcd7f7", o: { hair: "quiff", top: "#7a4a2b", shoe: "slipper", dress: dish } },
  { n: "الأفندي المفلس", s: "سدارة وقاط ونعال", bg: "#d9c4f0", o: { hair: "none", hat: sidara, top: "#3f5a4a", wear: "suit", shoe: "slipper" } },
  { n: "ستيك صافي", s: "أبسط شي، ثلث شعرات", bg: "#f3e6c8", o: { hair: "tuft", thin: 1, sleeve: 0, shoe: "slipper" } }];
module.exports = { LOOKS };
if (require.main === module) {
  const W = 1080, H = 1920, C = createCanvas(W * 1.5, H * 1.5), x = C.getContext("2d"); x.scale(1.5, 1.5); const { text, E } = P(x);
  x.fillStyle = "#17131c"; x.fillRect(0, 0, W, H); text("يا حمني تختار؟", W / 2, 58, 64, "#fff");
  LOOKS.forEach((L, i) => {
    const X = i % 2 ? 0 : 540, Y = 116 + 600 * Math.floor(i / 2); x.save(); x.beginPath(); x.roundRect(X + 10, Y + 8, 520, 584, 34); x.fillStyle = L.bg; x.fill(); x.clip();
    person(x, { ...L.o, X: X + 190, Y: Y + 470, z: 0.47, face: "calm", front: 1, hands: [[-62, -40, 1], [156, -196, 1]], hold: [null, tea], tilt: 0.04 });
    const cx = X + 408, cy = Y + 330; x.save(); x.beginPath(); x.ellipse(cx, cy, 96, 96, 0, 0, 7); x.fillStyle = "#fff6dc"; x.fill(); x.clip(); person(x, { ...L.o, X: cx, Y: cy + 338, z: 0.47, face: "sly", shadow: 0 }); x.restore(); E(cx, cy, 96, 96, null, 7);
    text(L.n, X + 270, Y + 510, 44); text(L.s, X + 270, Y + 556, 30, "#4a4356"); E(X + 462, Y + 78, 50, 50, "#17131c"); text(String(i + 1), X + 462, Y + 82, 62, "#fff"); x.restore();
  });
  fs.writeFileSync(process.argv[2], C.toBuffer("image/png"));
}
