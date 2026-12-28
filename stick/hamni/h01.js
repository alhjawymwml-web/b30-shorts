// h01 "ten years of experience" in cut paper: node stick/hamni/h01.js t.json PICTURES   (STILLS=0.5,3: only these seconds). Captions and sound: hero/cap.js
// Like real cut-paper films the figures move twelve times a second, the mouth and the camera twenty-four.
const { createCanvas, GlobalFonts } = require("@napi-rs/canvas"), fs = require("fs"); GlobalFonts.registerFromPath(process.env.FONT, "S");
const { person, HAMNI, BOSS, tea, paper, clamp, room } = require("./paper.js"), [TM, DIR] = process.argv.slice(2), tm = JSON.parse(fs.readFileSync(TM)), W = 1080, H = 1920, FPS = 24, C = createCanvas(W, H), x = C.getContext("2d"), R = room(x);
const ease = (t) => { t = clamp(t); return t * t * (3 - 2 * t); }, back = (t) => { t = clamp(t) - 1; return 1 + 2.7 * t ** 3 + 1.7 * t * t; }, mix = (a, b, k) => a + (b - a) * k, hash = (n) => { const s = Math.sin(n * 127.1 + 11.7) * 43758.5; return s - Math.floor(s); };
const S = Object.fromEntries(tm.scenes.map((s) => [s.name, s])), at = (T) => tm.mouth[Math.min(tm.mouth.length - 1, Math.floor(T * FPS))] || 0;
const idle = (T, k = 0) => ({ breath: Math.sin(T * 3.1 + k), blink: hash(Math.floor(T * 2.3) + k * 9) > 0.8 && (T * 2.3) % 1 < 0.3 ? 1 : 0 });
const cam = (cx, cy, z, sh = 0, T = 0) => x.setTransform(z, 0, 0, z, W / 2 - cx * z + Math.sin(T * 70) * sh, H / 2 - cy * z + Math.cos(T * 83) * sh);
const office = (X, Y) => { R.wall("#a9d3ea", "#7fb0cc"); R.frame(X, Y, "المدير المثالي", { ...BOSS, face: "happy" }); }, home = (p) => { R.wall("#ffcf4d", null); R.sun(540, 860, 520, "#ffbd2b"); if (p) R.plant(100, 1500); };
let M = 0; // the open mouth of this picture
const boss = (T, o = {}) => person(x, { ...BOSS, X: 560, Y: 1900, z: 1.64, front: 1, ...idle(T, 1), ...o, talk: o.talk ? M : null, nod: -M * 8 * (o.talk ? 1 : 0) });
const hamni = (T, o = {}) => person(x, { ...HAMNI, X: 540, Y: 2150, z: 1.86, front: 1, hold: [null, tea], hands: [[-58, -40, 1], [128, -176 + 4 * Math.sin(T * 2.4), 1]], ...idle(T, 2), ...o, talk: o.talk ? M : null, nod: -M * 5 * (o.talk ? 1 : 0) });
function draw(real) {
  const { ask, sum, yes, pay } = S, T = Math.floor(real * 12) / 12; M = at(real); x.setTransform(1, 0, 0, 1, 0, 0);
  if (real < sum.t) { const u = T - ask.t, r = real - ask.t; cam(540, 930, 1.0 + 0.05 * ease(r / ask.len)); office(190, 330); R.plant(985, 1290); const ten = ease((u - ask.end * 0.52) / 0.25); boss(T, { talk: 1, face: "happy", f: { lid: 0.12 }, hands: [[-128, -178 - 18 * Math.sin(u * 5), -1], [mix(112, 150, ten), mix(-70, -236, ten), 1]], hold: [paper, null], tilt: 0.05 * Math.sin(u * 3) }); R.desk(1390); R.plate(560, 1390, "المدير"); return; }
  if (real < yes.t) { const u = T - sum.t; cam(540, 950, 1.0 + 0.04 * ease((real - sum.t) / sum.len)); home(1); const on = u > sum.end * 0.5; hamni(T, { talk: 1, face: "calm", f: { look: [on ? 0.5 : -0.5, on ? 0.1 : -0.7] }, tilt: -0.05 + 0.03 * Math.sin(u * 2) }); return; }
  if (real < pay.t) { const u = T - yes.t, r = real - yes.t, hit = back(u / 0.18);
    if (r < yes.end + 0.18) { cam(540, 900, 1.08, 9 * Math.exp(-r * 7), real); office(190, 330); boss(T, { talk: 1, face: "laugh", f: { lid: 0.02, brow: [-0.2, 0.2, -26] }, hands: [[mix(-104, -150, hit), mix(-20, -240, hit), -1], [mix(104, 150, hit), mix(-20, -240, hit), 1]], up: 14 * Math.max(0, Math.sin(clamp(u / 0.35) * 3.14)) }); R.desk(1390); R.plate(560, 1390, "المدير"); return; }
    // he drinks his tea first
    const v = (u - yes.end - 0.18) / (yes.len - yes.end - 0.18), k = ease(v / 0.32) * (1 - ease((v - 0.75) / 0.25)), cup = Object.assign((q, c) => { c.rotate(-0.62 * k); tea(q, c); }, { front: 1 }); cam(540, 860, 1.12); home(0); hamni(T, { face: "bored", over: 1, hands: [[-58, -40, 1], [mix(128, 34, k), mix(-176, -236, k), 1]], hold: [null, cup], blink: v > 0.35 && v < 0.75 ? 1 : 0 }); return; }
  const u = T - pay.t, r = real - pay.t;
  if (r < pay.end + 0.12) { const near = ease((r - pay.end * 0.5) / 0.5); cam(540, 930 - 90 * near, 1.0 + 0.16 * near); home(near < 0.5); hamni(T, { talk: 1, face: near > 0.4 ? "sly" : "calm", tilt: 0.05 * near }); return; }
  // he walks off, the manager stays with his paper
  const v = u - pay.end - 0.12, g = clamp(v / 1.25); cam(540, 900, 1.0); office(830, 460); person(x, { ...BOSS, X: 360, Y: 1760, z: 1.36, front: 1, ...idle(T, 1), face: "shock", hands: [[-120, -40, 1], [104, -140 + 60 * ease(v / 0.6), 1]], hold: [null, paper], tilt: -0.06 }); R.desk(1390); R.plate(360, 1390, "المدير"); if (v < 1.6) person(x, { ...HAMNI, X: mix(800, 1520, g), Y: 1880, z: 1.25, walk: T * 10.5, front: 1, face: "sly", hold: [null, tea], hands: [[-96 + 34 * Math.sin(T * 10.5), -44, 1], [120, -176 + 8 * Math.sin(T * 21), 1]], lean: 0.05 });
}
const go = (T, name) => { draw(T); x.setTransform(1, 0, 0, 1, 0, 0); fs.writeFileSync(`${DIR}/${name}.jpg`, C.toBuffer("image/jpeg", 93)); };
fs.mkdirSync(DIR, { recursive: true }); if (process.env.STILLS) process.env.STILLS.split(",").forEach((q) => go(+q, "s" + q)); else for (let i = 0; i < Math.floor(tm.total * FPS); i++) go(i / FPS, String(i).padStart(5, "0"));
