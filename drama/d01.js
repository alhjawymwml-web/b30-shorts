// "They said Mexico has no real food": what happens on the stage. The words and times are in d01.json, the drawing is in play.js.
const { x, S, INK, GOLD, TAU, clamp, mix, ease, out, inn, back, wob, hash, cam, screen, prop, ball, hand, feel, pizza, toast, rope, text, pow, lines, flash, puff, vein, spark, shadow, E, poly, show, onStage } = require("./play.js");
const LAND = { mx: [-102, 23.5], it: [12.4, 42.6], in: [78.6, 21.5], ch: [8.2, 46.8], us: [-98.5, 39.2], uk: [-1.8, 52.6], et: [39.6, 9] }, at = (id) => onStage(...LAND[id]);
const jump = (t, f = 9, h = 1) => Math.abs(Math.sin(t * f)) * h, LOOT = ["tomato", "chili", "choc", "corn", "beans"];
// what Mexico has taken back so far
function loot(X, Y, n, size = 150, seed = 0) { for (let i = 0; i < n * 5; i++) { const k = i % 5, g = Math.floor(i / 5); prop(LOOT[(i * 2 + g) % n], X + (k - 2) * size * 0.62 + (hash(i + seed) - 0.5) * 40, Y - g * size * 0.34 + (hash(i * 3 + seed) - 0.5) * 36, size * (0.85 + 0.3 * hash(i * 7)), (hash(i * 5 + seed) - 0.5) * 1.1); } }
// Mexico says his line; at "c" the picture goes to the other one
function cool(u, n, o = {}) {
  const [X, Y] = at("mx"), z = 1.12 + 0.12 * ease(u / 0.8), sp = u * 15; cam(X + (o.dx || 0), Y - 60, z, { a: o.a || 0, dim: 0.22 }); loot(X + 40, Y + 420, n, 170, 3);
  const hx = X + 285, hy = Y - 120 + Math.sin(sp) * 14; for (const [l, c] of [[20, INK], [12, "#C98A48"], [4, "#EBC189"]]) { x.lineWidth = l; x.strokeStyle = c; x.beginPath(); x.moveTo(hx, hy); x.quadraticCurveTo(X + 210, Y - 390, X + 60 + Math.cos(sp) * 250, Y - 560 + Math.sin(sp) * 60); x.stroke(); x.beginPath(); x.ellipse(X + 40, Y - 560, 255, 62, 0, 0, TAU); x.stroke(); }
  ball("mx", X - 30, Y + 60, 300, { mood: o.mood || "flat", look: o.look || [0.75, -0.25], talk: S.talk("mx"), a: 0.04, shades: false }); hand("mx", hx, hy, 46); hand("mx", X - 330, Y + 190, 46);
}
// the rope comes over the sea, catches at 0.18 s and pulls
const FLY = 0.18; const pullOf = (v, d = 0.32) => inn((v - FLY - 0.05) / d);
function lasso(v, bx, by, w, h, far = -1, o = {}) { const f = out(v / FLY), p = pullOf(v, o.d), X = mix(bx + far * 900, bx, f) + far * p * 1300, Y = mix(by - 260, by, f) + (o.up || -120) * p; rope(bx + far * 1300, by + (o.from ?? -220), X, Y, { w: mix(60, w, f), h: mix(40, h, f), sag: 150 * (1 - f) + 10 }); return [X, Y, p]; }

const italy = (u, o = {}) => { const [X, Y] = at("it"); ball("it", X - 20 + (o.x || 0), Y - 130 + (o.y || 0), 290, { mood: "happy", ...o }); return [X, Y]; };
const shots = {
  hook(u, s) {
    const [X, Y] = at("mx"), p = s.word("no"), k = u > p ? Math.exp(-(u - p) * 5) : 0, b = Math.exp(-u * 9); cam(X, Y, 1.0 + 0.03 * u + 0.09 * k, { dy: 0, sh: 16 * k + 12 * b, a: -0.03 * k }); if (u > p && u < p + 0.5) lines(640, 620, 0.55);
    const ix = X + 120, iy = Y - 370 + 26 * wob(u, 30, 6), lean = -0.16 - 0.12 * k; ball("it", ix, iy, 290, { mood: "rage", look: [-0.7, 0.9], a: lean, q: 0.10 * wob(u, 26, 7) + 0.05 * k, talk: s.talk("it"), ground: false }); vein(ix - 180, iy - 140, 58, 0.2); vein(ix + 205, iy - 110, 44, 0.6);
    hand("it", ix + 235, iy + 235, 47); pizza(ix + 246, iy + 158, 122, { a: 0.15 + 0.2 * k, flat: 0.92 }); hand("it", ix - 290, iy + 175 + 18 * Math.sin(u * 40) * (0.3 + k), 47);
    const mx = X - 165, my = Y + 195, bite = 0.5 + 0.5 * Math.sin(u * 7); ball("mx", mx, my, 215, { mood: "flat", look: [0.4, 0.6], hat: [0.0, 0.40, 0.07], q: 0.03 * Math.sin(u * 22), shades: false }); hand("mx", mx + 232 - 26 * bite, my + 118 - 20 * bite, 38); prop("taco", mx + 172 - 26 * bite, my + 62 - 20 * bite, 195, -0.35 - 0.1 * bite);
  },
  really(u, s) {
    const [X, Y] = at("mx"), k = back(u / 0.2, 2.4), mx = X - 165, my = Y + 195; cam(mx + 45, my - 70, 1.62 + 0.22 * ease(u / 0.5), { dim: 0.42, dy: 45 }); lines(540, 860, 0.16, "255,217,59");
    ball("mx", mx, my, 215, { mood: feel(u, [[0, "flat"]]), look: [0.55, -0.55], hat: [0, 0.40 * (1 - k), 0.07 * (1 - k)], talk: s.talk("mx"), shades: false }); hand("mx", mx + 224, my + 176, 38); prop("taco", mx + 178, my + 130, 175, -0.2);
  },
  pizza(u, s) {
    const [X, Y] = at("it"), j = jump(u, 9, 46); cam(X, Y + 20, 1.0 + 0.06 * u); italy(u, { mood: "happy", y: -j, lift: j / 120, talk: s.talk("it"), a: 0.06 * Math.sin(u * 9) }); const px = X + 20, py = Y + 300 - j * 0.6, r = 235 * back(u / 0.22, 1.6); shadow(px, py + 60, 270, 150, 0.8); pizza(px, py, Math.max(1, r), { a: u * 2.6, flat: 0.9 }); hand("it", px - 238, py + 40, 48); hand("it", px + 238, py + 40, 48);
    for (let i = 0; i < 6; i++) { const v = (u * 1.4 + i * 0.37) % 1; spark(px + Math.cos(i * 1.9) * 330, py - 90 + Math.sin(i * 2.6) * 210, 44, v); }
  },
  tomato(u, s) {
    const c = s.word("tomato", -0.06); if (u < c) return cool(u, 0); const v = (S.u = u - c), [X, Y] = at("it"), px = X + 20, py = Y + 300, p = pullOf(v), hitb = Math.exp(-Math.max(0, v - FLY) * 9) * (v > FLY); cam(X - 30 * p, Y + 20, 1.05 + 0.05 * hitb, { sh: 12 * hitb });
    italy(v, { mood: feel(v, [[0, "happy"], [FLY + 0.04, "shock"]]), look: [v > FLY ? -0.5 * p : 0, v > FLY ? 0.9 : 0], q: -0.05 * p }); shadow(px, py + 60, 270, 150, 0.8); pizza(px, py, 235, { a: 1.2, flat: 0.9, red: v > FLY ? 0 : 1 }); hand("it", px - 238, py + 40, 48); hand("it", px + 238, py + 40, 48);
    const q = lasso(v, px, py, 200, 175, -1); if (v > FLY) { x.save(); x.translate(q[0], q[1]); x.rotate(-0.5 * p); E(x, 0, 0, 185, 165, "#D62B1F", 12); for (let i = 0; i < 7; i++) prop("tomato", Math.cos(i * 1.05) * (i ? 105 : 0), Math.sin(i * 1.05) * (i ? 92 : 0), 92, i); x.restore(); for (let i = 0; i < 9; i++) { const w = v - FLY - 0.05; E(x, px - 60 - i * 30 * w * 9 - 90 * hash(i), py - 170 * Math.sin(w * 6 + i) - 60 * hash(i * 3), 13 + 12 * hash(i), 12 + 10 * hash(i), "#D62B1F", 5); } }
    pow("YOINK!", X + 210, Y - 420, 118, v - FLY, { a: 0.12 });
  },
  nopizza(u, s) {
    const [X, Y] = at("it"), k = Math.exp(-u * 3.2); cam(X, Y + 10 - 20 * u, 1.16 + 0.1 * ease(u / 1.2), { sh: 20 * k + 3 }); lines(540, 780, 0.42 * k + 0.1); const w = Math.sin(u * 30) * 0.10 * k; ball("it", X - 10, Y - 90, 300, { mood: feel(u, [[0, "shock"], [0.42, "cry"]]), look: [0, u > 0.42 ? 0.5 : 0], a: w, talk: s.talk("it"), hat: [0.08 * wob(u, 20, 4), -0.10 * k, 0.1 * wob(u, 18, 3)] }); hand("it", X - 285, Y - 260 + 12 * Math.sin(u * 30), 50); hand("it", X + 270, Y - 260 - 12 * Math.sin(u * 30), 50);
    shadow(X + 10, Y + 370, 250, 120, 0.8); pizza(X + 10, Y + 315, 200, { a: 1.2, flat: 0.72, red: 0 });
  },
  curry(u, s) {
    const [X, Y] = at("in"), h = u < s.word("i") ? jump(u, 26, 34) : 6 * jump(u, 9), f = clamp((u - s.word("spicy") + 0.05) / 0.18), g = back(f, 2.2); cam(X, Y + 20, 1.0 + 0.06 * u + 0.03 * f); if (f > 0) for (let i = 0; i < 5; i++) prop("fire", X - 260 + i * 130, Y + 150 - 30 * Math.sin(u * 17 + i * 2), 250 * g * (0.85 + 0.25 * Math.abs(Math.sin(u * 13 + i))), 0.12 * Math.sin(u * 15 + i));
    ball("in", X, Y - 150 - h, 290, { mood: "happy", talk: s.talk("in"), a: 0.05 * Math.sin(u * 13), lift: h / 120 }); shadow(X, Y + 385, 330, 110, 0.9); prop("curry", X, Y + 285, 540); if (f > 0) { prop("fire", X - 150, Y + 250, 120 * g, 0.1 * Math.sin(u * 20)); prop("fire", X + 140, Y + 255, 130 * g, 0.1 * Math.cos(u * 19)); } hand("in", X - 265, Y + 295, 48); hand("in", X + 265, Y + 295, 48);
  },
  chili(u, s) {
    const c = s.word("chili", -0.06); if (u < c) return cool(u, 1, { a: 0.02, mood: "smug" }); const v = (S.u = u - c), [X, Y] = at("in"), p = pullOf(v), k = Math.exp(-Math.max(0, v - FLY) * 9) * (v > FLY); cam(X, Y + 20, 1.06 + 0.05 * k, { sh: 12 * k }); if (v < FLY) for (let i = 0; i < 5; i++) prop("fire", X - 260 + i * 130, Y + 150, 250, 0.1 * Math.sin(u * 15 + i));
    ball("in", X, Y - 150, 290, { mood: feel(v, [[0, "happy"], [FLY + 0.04, "shock"]]), look: [-0.4 * p, v > FLY ? 0.9 : 0] }); shadow(X, Y + 385, 330, 110, 0.9); prop(v > FLY + 0.06 ? "pale" : "curry", X, Y + 285, 540); hand("in", X - 265, Y + 295, 48); hand("in", X + 265, Y + 295, 48); const q = lasso(v, X, Y + 205, 175, 70, -1, { up: -260 });
    if (v > FLY) { puff(X, Y + 160, v - FLY, { r: 330, size: 58, c: "#D9D2CC", d: 0.6 }); for (let i = 0; i < 7; i++) prop("chili", q[0] + (i - 3) * 48, q[1] + 26 * Math.sin(i * 2.2) - 30, 150, i * 0.7 - 1.5 - p); } pow("YOINK!", X + 190, Y - 470, 118, v - FLY, { a: 0.12 });
  },
  water(u, s) {
    const [X, Y] = at("in"), p = s.word("water"), k = clamp((u - p) / 0.25); cam(X, Y + 20, 1.12 + 0.13 * ease(u / 2), { dim: 0.12 }); ball("in", X, Y - 150 + 34 * ease(k), 290, { mood: feel(u, [[0, "tiny"], [s.word("tastes"), "flat"], [p, "sad"]]), look: [0, 0.55], q: 0.11 * ease(k) + 0.05 * wob(u - p, 20, 5), talk: s.talk("in") }); shadow(X, Y + 385, 330, 110, 0.9); prop("pale", X, Y + 290, 540); hand("in", X - 265, Y + 300, 48); hand("in", X + 265, Y + 300, 48);
    for (let i = 0; i < 8; i++) { const v = (u - p + 0.05) * 1.6 - (i % 3) * 0.07, d = (i - 3.5) / 3.5; if (v > 0 && v < 1) prop("drop", X + d * (120 + 330 * v), Y + 190 - (330 - 120 * Math.abs(d)) * Math.sin(v * Math.PI) + 170 * v, 92, d * (0.2 + 1.2 * v)); }
  },
  swiss(u, s) {
    const [X, Y] = at("ch"), up = 330 * (1 - back(u / 0.28, 1.5)); cam(X, Y, 1.0 + 0.05 * u); prop("choc", X + 235, Y - 75 + up, 330, 0.55); ball("ch", X - 10, Y + 30 + up, 265, { mood: "worry", look: [Math.sin(u * 8) * 0.9, 0.05], talk: s.talk("ch"), a: 0.03 * Math.sin(u * 40), ground: false });
    alps(X, Y); const fx = X - 300, fy = Y + 150 + 24 * Math.sin(u * 17), w = Math.sin(u * 17) * 0.25; x.save(); x.translate(fx, fy); x.rotate(-0.2 + w); x.lineWidth = 26; x.strokeStyle = INK; x.beginPath(); x.moveTo(0, 60); x.lineTo(0, -330); x.stroke(); x.lineWidth = 12; x.strokeStyle = "#B98A55"; x.stroke(); poly(x, [[4, -325], [90, -365 + 30 * Math.sin(u * 14), 200, -305], [196, -170], [100, -230 + 30 * Math.sin(u * 14 + 1), 4, -180]], "#fff", 13); x.restore(); hand("ch", fx, fy, 46);
  },
  choc(u, s) {
    const c = s.word("chocolate", -0.02); if (u < c) return cool(u, 2, { a: -0.02 }); const v = (S.u = u - c), [X, Y] = at("ch"), p = pullOf(v), k = Math.exp(-Math.max(0, v - FLY) * 9) * (v > FLY), t = clamp((v - FLY - 0.04) / 0.5); cam(X, Y, 1.04 + 0.05 * k, { sh: 12 * k }); if (v < FLY) prop("choc", X + 235, Y - 75, 330, 0.55);
    ball("ch", X - 10, Y + 30, 265, { mood: feel(v, [[0, "worry"], [FLY, "shock"]]), look: [0.8 - 1.7 * p, -0.2], a: v > FLY ? -out(t) * TAU : 0, ground: false }); const q = lasso(v, X + 235, Y - 75, 120, 110, -1, { from: -420, up: -330 }); if (v > FLY) prop("choc", q[0], q[1], 330, 0.55 - 3 * p); alps(X, Y);
    x.save(); x.translate(X - 300, Y + 180); x.rotate(-0.2 - 0.9 * ease(t)); x.lineWidth = 26; x.strokeStyle = INK; x.beginPath(); x.moveTo(0, 60); x.lineTo(0, -330); x.stroke(); x.lineWidth = 12; x.strokeStyle = "#B98A55"; x.stroke(); poly(x, [[4, -325], [80, -320, 150, -250], [110, -130], [60, -190, 4, -180]], "#fff", 13); x.restore(); hand("ch", X - 300, Y + 180, 46); pow("YOINK!", X + 170, Y - 460, 118, v - FLY, { a: 0.12 });
  },
  movie(u, s) {
    const [X, Y] = at("us"), h = u < 0.7 ? jump(u, 22, 26) : 0; cam(X, Y + 30, 1.02 + 0.05 * u, { dim: 0.45 + 0.05 * Math.sin(u * 31) }); beam(X, Y, u); seat(X, Y + 20); ball("us", X - 10, Y - 20 - h, 285, { mood: "happy", talk: s.talk("us"), a: 0.05 * Math.sin(u * 7) }); bucket(X, Y, "popcorn", u); const v = (u * 1.9) % 1; if (v < 0.8) for (let i = 0; i < 3; i++) kernel(mix(X + 185, X - 10 + i * 26, v / 0.8), mix(Y + 130, Y + 60, v / 0.8) - 210 * Math.sin((v / 0.8) * Math.PI) - i * 22, 30, i + v * 4); hand("us", X - 245, Y + 150, 47);
  },
  corn(u, s) {
    const c = s.word("corn", -0.06); if (u < c) return cool(u, 3, { a: 0.02, mood: "smug" }); const v = (S.u = u - c), [X, Y] = at("us"), k = Math.exp(-Math.max(0, v - 0.1) * 8) * (v > 0.1); cam(X, Y + 30, 1.05 + 0.05 * k, { dim: 0.4, sh: 10 * k }); beam(X, Y, u); seat(X, Y + 20); ball("us", X - 10, Y - 20, 285, { mood: "shock", a: 0.05, look: [0.5, 0.8], shades: [0, 0.05 * out(v * 3), 0.06 * out(v * 3)] }); bucket(X, Y, v > 0.12 ? "empty" : "popcorn", u, 0.08 * k);
    for (let i = 0; i < 46; i++) { const w = (v - 0.06 - i * 0.007) / 0.42; if (w > 0 && w < 1) kernel(X + 190 + (hash(i) - 0.5) * 200 - 1100 * w * w, Y + 60 - 520 * Math.sin(w * 2.2) * (0.6 + 0.6 * hash(i * 3)) + 900 * w * w, 36 + 22 * hash(i * 7), i + w * 9); } hand("us", X - 245, Y + 150, 47); pow("POP!", X + 150, Y - 430, 140, v - 0.08, { a: 0.1 });
  },
  nono(u, s) {
    const [X, Y] = at("us"), k = Math.exp(-u * 3); cam(X, Y + 20, 1.2 + 0.08 * u, { dim: 0.3, sh: 16 * k + 3 }); lines(540, 860, 0.35 * k + 0.08); seat(X, Y + 20); ball("us", X - 10, Y - 10, 285, { mood: feel(u, [[0, "shock"], [0.75, "cry"]]), talk: s.talk("us"), a: Math.sin(u * 26) * 0.15 * (1 - 0.5 * clamp(u)), look: [-0.2, u < 0.7 ? -0.6 : 0.3], shades: u < 0.4 ? [0.02, 0.1 + 2.2 * inn(u / 0.4), 0.1 + 0.5 * u] : false });
    bucket(X, Y + 20, "empty", u, 0.3 * Math.sin(u * 18) * k); const w = u / 1.2; kernel(X - 60 - 520 * w * w, Y - 340 - 260 * w, 60, u * 6); hand("us", X - 170 - 230 * w, Y - 190 - 170 * w, 48); hand("us", X + 270, Y - 90 + 20 * Math.sin(u * 25), 47);
  },
  beans(u, s) {
    const [X, Y] = at("uk"), j = s.word("it's"), k = clamp((u - j) / 0.2); cam(X, Y + 60, 1.0 + 0.05 * u); ball("uk", X - 10, Y - 60, 285, { mood: feel(u, [[0, "smug"]]), look: [-0.4 + 0.5 * k, 0.3 * k], talk: s.talk("uk"), a: mix(0.06, -0.08, ease(k)) }); const py = Y + 330 - 26 * back(k, 2) * (u > j); shadow(X + 20, py + 90, 300, 110, 0.9); toast(X + 20, py, 190); hand("uk", X - 225, py + 60, 47); hand("uk", X + 262, py + 60, 47);
  },
  mybeans(u, s) {
    const c = s.word("beans", -0.06); if (u < c) return cool(u, 4, { a: -0.02 }); const v = (S.u = u - c), [X, Y] = at("uk"), p = pullOf(v), k = Math.exp(-Math.max(0, v - FLY) * 9) * (v > FLY), py = Y + 304; cam(X, Y + 60, 1.06 + 0.05 * k, { sh: 12 * k }); ball("uk", X - 10, Y - 60, 285, { mood: feel(v, [[0, "smug"], [FLY + 0.03, "shock"]]), look: [-0.5 * p, v > FLY ? 0.9 : 0.3], monocle: v > FLY ? -0.12 * Math.sin(clamp((v - FLY) / 0.3) * Math.PI) : 0 });
    shadow(X + 20, py + 90, 300, 110, 0.9); toast(X + 20, py, 190, { beans: v > FLY ? 0 : 1 }); hand("uk", X - 225, py + 60, 47); hand("uk", X + 262, py + 60, 47); const q = lasso(v, X + 20, py, 135, 100, -1); if (v > FLY) { E(x, q[0], q[1], 118, 96, "#D9541E", 10); for (let i = 0; i < 16; i++) { const a = i * 2.4, d = Math.sqrt((i + 0.5) / 16) * 92; E(x, q[0] + Math.cos(a) * d, q[1] + Math.sin(a) * d * 0.8, 23, 15, i % 3 ? "#F0813A" : "#F7A057", 4); } for (let i = 0; i < 8; i++) E(x, X - 40 - 420 * p * hash(i) - 60 * hash(i * 3), py - 190 * Math.sin(clamp((v - FLY) * 2.4) * Math.PI) * (0.4 + hash(i * 5)) + 60 * p, 22, 14, "#F0813A", 4); } pow("YOINK!", X + 190, Y - 400, 118, v - FLY, { a: 0.12 });
  },
  toast(u, s) {
    const [X, Y] = at("uk"), e = s.end, f = u > e - 0.05 ? inn((u - e + 0.05) / 0.3) * 1.5 : 0; cam(X, Y + 60, 1.1 + 0.12 * ease(u / 1.8), { dim: 0.34 }); ball("uk", X - 10, Y - 50, 285, { mood: feel(u, [[0, "tiny"], [0.34, "sad"]]), look: [0.1, 0.8], talk: s.talk("uk"), q: 0.05, a: -0.05, monocle: f > 1.3 ? false : f, tears: u > e + 0.1 }); const py = Y + 318; shadow(X + 20, py + 90, 300, 110, 0.9); toast(X + 20, py, 190, { beans: 0 }); hand("uk", X - 225, py + 60, 47); hand("uk", X + 262, py + 60, 47); if (f > 1.3) { E(x, X + 150, Y + 290, 50, 20, "rgba(255,255,255,0.35)", 9); }
  },
  please(u, s) {
    const [X, Y] = at("mx"); cam(X, Y - 20 - 20 * u, 0.92 + 0.05 * u, { dim: 0.1, dy: 175 }); lines(540, 460, 0.2, "255,217,59"); heap(X, Y - 60); ball("mx", X, Y - 420, 185, { mood: "flat", look: [0, 0.75], ground: false, a: 0.02 * Math.sin(u * 3), shades: false }); const G = [["uk", -385, 180, 138], ["ch", 380, 175, 138], ["in", -205, 330, 158], ["us", 205, 335, 158], ["it", 0, 440, 182]];
    G.forEach(([id, dx, dy, r], i) => { const h = jump(u + i * 0.23, 8.5, 34); ball(id, X + dx, Y + dy + 60 - h, r, { mood: i % 2 ? "cry" : "worry", tears: 1, look: [-dx / 700, -0.95], talk: s.talk(id), lift: h / 100, shades: false, monocle: false }); hand(id, X + dx - r * 0.42, Y + dy + 60 - h + r * 0.72, r * 0.17); hand(id, X + dx + r * 0.42, Y + dy + 60 - h + r * 0.72, r * 0.17); });
  },
  say(u, s) {
    const [X, Y] = at("mx"), k = back((u - 0.02) / 0.2, 1.4); cam(X, Y + 30, 1.12 + 0.12 * ease(u / 0.7), { dim: 0.5, a: -0.05 }); lines(540, 900, 0.3, "255,217,59"); loot(X + 20, Y + 470, 5, 180, 9); ball("mx", X, Y + 40, 330, { mood: "flat", look: [0, 0.35], talk: s.talk("mx"), shades: [0, -1.5 * (1 - k), 0] }); if (u > 0.2) spark(X + 175, Y - 40, 90, (u - 0.2) / 0.45);
  },
  best(u, s) {
    const [X, Y] = at("it"), b = s.word("the"); cam(X, Y + 20, 1.05 + 0.18 * ease(u / 1.6), { dim: 0.36 }); ball("it", X, Y + 10, 265, { mood: feel(u, [[0, "sad"]]), look: [u < b ? -0.5 : 0, u < b ? 0.9 : -0.2], talk: s.talk("it"), q: 0.06, tears: u > b, hat: [-0.05, 0.05, -0.16] }); pizza(X + 20, Y + 390, 150, { a: 1.2, flat: 0.72, red: 0 }); hand("it", X - 120, Y + 262, 44); hand("it", X + 120, Y + 262, 44);
  },
  fiesta(u, s) {
    const [X, Y] = at("mx"), e = s.word("let's"), k = clamp((u - e + 0.05) / 0.25), J = (i) => jump(u * k + i * 0.21, 8.8, 70 * k); cam(X, Y, 0.93 + 0.05 * ease(u / 2) + 0.05 * Math.exp(-Math.max(0, u - e) * 6) * (u > e), { sh: u > e ? 8 * Math.exp(-(u - e) * 4) : 0 }); if (u > e) lines(540, 820, 0.2, "255,217,59"); flags(u);
    if (k > 0) { for (let i = 0; i < 30; i++) { const t = u - e - 0.02 * i; if (t > 0) prop(["taco", "tomato", "avocado", "corn", "chili", "burrito"][i % 6], X - 540 + ((i * 197) % 1080), Y - 1050 + 1500 * t * (0.55 + 0.5 * hash(i)), 115 + 45 * hash(i * 3), t * (i % 2 ? 4 : -4) + i); } confetti(u - e, X, Y); }
    ball("mx", X, Y - 215 - J(0) * 0.6, 240, { mood: feel(u, [[0, "smug"], [Math.max(0.01, e - 0.04), "happy"]]), talk: s.talk("mx"), shades: false, a: 0.08 * Math.sin(u * 9) * k, lift: J(0) / 100 }); for (const d of [-1, 1]) { const hx = X + d * 300, hy = Y - 250 - J(0) - 40 * k; if (k > 0) prop("taco", hx + d * 6, hy - 62, 170, d * 0.2 + 0.15 * Math.sin(u * 9)); hand("mx", hx, hy, 40); }
    const got = { uk: (a, b) => toast(a, b, 62), ch: (a, b) => prop("choc", a, b, 165, 0.3), in: (a, b) => prop("curry", a, b, 205), us: (a, b) => prop("popcorn", a, b, 185, 0.1), it: (a, b) => pizza(a, b, 98, { a: u * 3, flat: 0.92 }) };
    [["uk", -375, 150, 135], ["ch", 375, 150, 135], ["in", -215, 330, 155], ["us", 215, 330, 155], ["it", 0, 430, 172]].forEach(([id, dx, dy, r], i) => { const h = J(i + 1), q = back(clamp((u - e - 0.05 * i) / 0.22), 2); ball(id, X + dx, Y + dy - h, r, { mood: k > 0.4 ? "happy" : "worry", look: [0, -0.8], a: 0.12 * Math.sin(u * 10 + i) * k, lift: h / 100 }); if (q > 0) { x.save(); const fx = X + dx + (dx < 0 ? -1 : dx > 0 ? 1 : 1.35) * r * 0.62, fy = Y + dy - h + r * 0.55; x.translate(fx, fy); x.scale(q, q); got[id](0, 0); x.restore(); hand(id, fx - 20, fy + 62, r * 0.18); } });
  },
  next(u, s) {
    const [X, Y] = at("us"), c = s.word("who", -0.1), k = ease((u - 0.05) / 0.7), w = s.word("coffee"); cam(X + 20, Y + 10, 1.06 + 0.1 * ease(u / 2.2), { dim: 0.5 + 0.2 * k }); const ex = X + 165, ey = Y - 350; x.save(); x.globalAlpha = k; const g = x.createRadialGradient(ex, ey, 60, ex, ey, 520); g.addColorStop(0, "rgba(255,196,60,0.40)"); g.addColorStop(1, "rgba(255,196,60,0)"); x.fillStyle = g; x.fillRect(ex - 520, ey - 520, 1040, 1040); x.restore();
    ball("et", ex, ey + 60 * (1 - k), 265, { mood: feel(u, [[0, "flat"], [c, "sly"]]), look: [-0.7, 0.8], talk: s.talk("et"), al: k, ground: false, a: -0.05 }); const n = u > w ? 5 * Math.sin(u * 60) : 0; ball("us", X - 170, Y + 300, 235, { mood: feel(u, [[0, "happy"], [Math.max(0.3, c + 0.1), "tiny"]]), look: [u > c + 0.1 ? 0.7 : 0, -0.2], shades: false, a: 0.03 }); cup(X + 110 + n, Y + 330, 250, u); hand("us", X + 40 + n, Y + 390, 42);
  },
  uhoh(u, s) {
    const [X, Y] = at("us"), e = s.end - 0.12, v = u - e, p = pullOf(v, 0.34), k = v > FLY ? Math.exp(-(v - FLY) * 7) : 0; cam(X - 70, Y + 230, 1.36 + 0.05 * u, { dim: 0.45, sh: 13 * k }); ball("us", X - 170, Y + 300, 235, { mood: feel(u, [[0, "tiny"], [Math.max(0.05, e + 0.02), "shock"]]), look: [0.6, v > 0 ? 0.1 - 1.2 * p : 0.1], talk: s.talk("us"), shades: false, q: v > FLY ? 0.08 * wob(v - FLY, 24, 5) : 0 });
    const cx = X + 110, cy = Y + 330; if (v > 0) { const f = out(v / FLY), lx = mix(cx + 420, cx, f) + 700 * p, ly = mix(cy - 900, cy, f) - 1200 * p; cup(lx * (v > FLY) + cx * (v <= FLY), v > FLY ? ly : cy, 250, u, 1.2 * p); rope(cx + 800, cy - 1500, lx, ly, { w: mix(60, 135, f), h: mix(40, 105, f), sag: 60 * (1 - f) }); } else cup(cx, cy, 250, u); hand("us", X + 40, Y + 390 + 26 * p, 42); pow("YOINK!", X + 60, Y - 40, 100, v - FLY, { a: 0.1, d: 0.42 });
    if (v > 0.62) screen(() => { const q = back((v - 0.62) / 0.18, 2.4); x.translate(540, 330); x.rotate(-0.04); x.scale(q, q); text("WHO'S NEXT?", 0, 0, 122, { color: GOLD, line: 38 }); });
  },
};
function alps(X, Y) { const m = (dx, w, h, c) => { const b = Y + 1150, l = X + dx - w, r = X + dx + w, t = b - h; poly(x, [[l, b], [X + dx - w * 0.14, t + h * 0.08], [X + dx, t], [X + dx + w * 0.16, t + h * 0.1], [r, b]], c, 13); poly(x, [[X + dx - w * 0.36, t + h * 0.35], [X + dx - w * 0.14, t + h * 0.08], [X + dx, t], [X + dx + w * 0.16, t + h * 0.1], [X + dx + w * 0.4, t + h * 0.4], [X + dx + w * 0.2, t + h * 0.31], [X + dx + w * 0.04, t + h * 0.42], [X + dx - w * 0.14, t + h * 0.29]], "#fff", 9); }; m(345, 420, 1080, "#6f7f9f"); m(-360, 430, 1020, "#66769a"); m(0, 560, 1000, "#8494b5"); }
const kernel = (X, Y, r, a) => { x.save(); x.translate(X, Y); x.rotate(a); E(x, -r * 0.45, 0, r * 0.6, r * 0.55, "#FFF1B8", r * 0.16); E(x, r * 0.42, r * 0.1, r * 0.55, r * 0.52, "#FFE07A", r * 0.16); E(x, 0, -r * 0.45, r * 0.58, r * 0.54, "#FFF7D6", r * 0.16); E(x, 0, 0, r * 0.42, r * 0.4, "#FFF1B8", 0); x.restore(); };
const seat = (X, Y) => { x.lineWidth = 15; x.strokeStyle = INK; x.fillStyle = "#8E1B2C"; x.beginPath(); x.roundRect(X - 375, Y - 360, 750, 900, 120); x.fill(); x.stroke(); x.fillStyle = "#A92338"; x.beginPath(); x.roundRect(X - 315, Y - 300, 630, 700, 90); x.fill(); x.fillStyle = "#701322"; for (const e of [-1, 1]) { x.beginPath(); x.roundRect(X + e * 400 - 75, Y + 120, 150, 420, 60); x.fill(); x.stroke(); } };
const beam = (X, Y, u) => { x.save(); x.globalAlpha = 0.16 + 0.05 * Math.sin(u * 27); x.fillStyle = "#BFE3FF"; x.beginPath(); x.moveTo(X - 900, Y - 1100); x.lineTo(X + 700, Y - 200); x.lineTo(X + 500, Y + 900); x.closePath(); x.fill(); x.restore(); };
const bucket = (X, Y, n, u, a = 0) => { prop(n, X + 190, Y + 265, 430, 0.08 + a + 0.02 * Math.sin(u * 9)); hand("us", X + 60, Y + 330, 47); };
const cup = (X, Y, z, u, a = 0) => { prop("coffee", X, Y, z, a); if (a < 0.05) for (let i = 0; i < 3; i++) { x.save(); x.globalAlpha = 0.5; x.lineWidth = 11; x.lineCap = "round"; x.strokeStyle = "#fff"; x.beginPath(); for (let k = 0; k <= 12; k++) { const q = k / 12, a1 = X - 60 + i * 42 + Math.sin(q * 7 + u * 6 + i) * 11; x[k ? "lineTo" : "moveTo"](a1, Y - 130 - q * 105); } x.stroke(); x.restore(); } };
function heap(X, Y) { for (let r = 6; r >= 0; r--) { const n = 3 + r; for (let i = 0; i < n; i++) { const k = (i * 3 + r * 2) % 5; prop(LOOT[k], X + (i - (n - 1) / 2) * 112 + (hash(i + r * 9) - 0.5) * 30, Y - 330 + (6 - (6 - r)) * 78 + (hash(i * 5 + r) - 0.5) * 24, 168, (hash(i * 11 + r) - 0.5) * 1.4); } } }
function flags(u) { screen(() => { x.lineWidth = 7; x.strokeStyle = INK; for (const [y0, sg, o] of [[250, 90, 0], [395, 110, 3]]) { x.beginPath(); x.moveTo(-20, y0); x.quadraticCurveTo(540, y0 + sg * 2, 1100, y0); x.stroke(); for (let i = 0; i < 8; i++) { const q = (i + 0.5) / 8, X = -20 + 1120 * q, Y = y0 + 4 * sg * q * (1 - q), c = ["#E8372B", "#1FA35B", "#FFC93C", "#E94B9C", "#2F9BE8"][(i + o) % 5]; x.save(); x.translate(X, Y); x.rotate(0.10 * Math.sin(u * 6 + i)); poly(x, [[-56, 0], [56, 0], [56, 92], [37, 116], [19, 92], [0, 116], [-19, 92], [-37, 116], [-56, 92]], c, 7); x.fillStyle = "rgba(255,255,255,0.75)"; for (const [a, b, r] of [[0, 46, 17], [-32, 24, 8], [32, 24, 8], [-32, 70, 8], [32, 70, 8]]) { x.beginPath(); x.arc(a, b, r, 0, TAU); x.fill(); } x.restore(); } } }); }
function confetti(t, X, Y) { if (t < 0) return; for (let i = 0; i < 90; i++) { const a = -Math.PI / 2 + (hash(i) - 0.5) * 2.4, v = 900 + 900 * hash(i * 3), q = t * 0.9, cx = X + Math.cos(a) * v * q * (1 - q * 0.35), cy = Y + 300 + Math.sin(a) * v * q * 1.4 + 1100 * q * q; x.save(); x.translate(cx, cy); x.rotate(t * 7 + i); x.fillStyle = ["#E8372B", "#1FA35B", "#FFC93C", "#E94B9C", "#2F9BE8", "#fff"][i % 6]; x.fillRect(-13, -7, 26, 14); x.restore(); } }

show({
  view: [-45, 33, 40], mark: [["mx", "#1FA35B"], ["it", "#35B36B"], ["in", "#FF9A3D"], ["ch", "#FF3B3B"], ["us", "#3C6BFF"], ["gb", "#FF4B5C"], ["et", "#FFD23B"]],
  cast: { mx: { flag: "mx", hat: "sombrero", hand: "#0E8A4A", face: "shades" }, it: { flag: "it", hat: "chef", hand: "#E9ECF5" }, in: { flag: "in", hand: "#FF9A3D" }, ch: { flag: "ch", hat: "alpine", hand: "#E8372B" }, us: { flag: "us", hand: "#3551A4", face: "shades" }, uk: { flag: "gb", hat: "tophat", hand: "#24407F", face: "monocle" }, et: { flag: "et", hand: "#1E9E4A" } },
  props: { taco: ["1f32e"], tomato: ["1f345"], chili: ["1f336-fe0f"], choc: ["1f36b"], corn: ["1f33d"], beans: ["1fad8"], popcorn: ["1f37f"], empty: ["1f37f", { "#F9C23C": null, "#FCD53F": null, "#FFF478": null }], curry: ["1f35b"], pale: ["1f35b", { "#FF6723": "#DDEBF0", "#FCD53F": "#F3F1E6", "#00D26A": "#C9D8CF" }], fire: ["1f525"], drop: ["1f4a7"], coffee: ["2615"], burrito: ["1f32f"], avocado: ["1f951"] },
  shots,
}).catch((e) => { console.error(e); process.exit(1); });
