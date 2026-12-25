// b30 mystery stories: a simple 2D night cartoon, drawn with canvas. Own characters and own story.
// node draw.js ep1.json timing.json audio.wav out.mp4    (STILLS=1 makes one picture for each scene)
const { createCanvas, GlobalFonts } = require(require("path").resolve("node_modules/@napi-rs/canvas"));
const fs = require("fs"), { spawn } = require("child_process");
GlobalFonts.registerFromPath("bold.ttf", "S");
const [, , EP, TM, WAV, OUT] = process.argv, ep = JSON.parse(fs.readFileSync(EP)), tm = JSON.parse(fs.readFileSync(TM));
const W = 1080, H = 1920, FPS = 30, N = Math.round(tm.total * FPS), cv = createCanvas(W, H), x = cv.getContext("2d");
const INK = "#0a0b1c", LW = 11, P2 = Math.PI * 2;
const cl = (v, a = 0, b = 1) => Math.max(a, Math.min(b, v)), ez = (t) => ((t = cl(t)), t * t * (3 - 2 * t)), mix = (a, b, t) => a + (b - a) * t;
const hash = (n) => { const s = Math.sin(n * 127.1) * 43758.5; return s - Math.floor(s); };
let T = 0; // seconds in the scene
const boil = (k) => (hash(Math.floor(T * 7) * 13 + k) - 0.5) * 3; // lines move a little, like drawings by hand
const shape = (f, fill, lw = LW, st = INK) => { x.beginPath(); f(); if (fill) { x.fillStyle = fill; x.fill(); } if (lw) { x.lineWidth = lw; x.strokeStyle = st; x.lineJoin = x.lineCap = "round"; x.stroke(); } };
const box = (X, Y, w, h, c, r = 0, lw = LW) => shape(() => x.roundRect(X, Y, w, h, r), c, lw);
const oval = (X, Y, a, b, c, lw = LW, rot = 0) => shape(() => x.ellipse(X, Y, a, b, rot, 0, P2), c, lw);
const line = (p, w, c) => { for (const [ww, cc] of [[w + LW * 1.6, INK], [w, c]]) { x.beginPath(); x.moveTo(...p[0]); p.length === 3 ? x.quadraticCurveTo(...p[1], ...p[2]) : x.lineTo(...p[1]); x.lineWidth = ww; x.strokeStyle = cc; x.lineCap = "round"; x.stroke(); } };
const at = (X, Y, s, f, sx = s) => { x.save(); x.translate(X, Y); x.scale(sx, s); f(); x.restore(); };
const glow = (X, Y, r, c, a = 1) => { const g = x.createRadialGradient(X, Y, 0, X, Y, r); g.addColorStop(0, c); g.addColorStop(1, c.slice(0, 7) + "00"); x.save(); x.globalAlpha *= a; x.globalCompositeOperation = "lighter"; x.fillStyle = g; x.fillRect(X - r, Y - r, r * 2, r * 2); x.restore(); };
const grad = (a, b) => { const g = x.createLinearGradient(0, 0, 0, H); g.addColorStop(0, a); g.addColorStop(1, b); x.fillStyle = g; x.fillRect(-200, -200, W + 400, H + 400); };
const dark = (a, X = W / 2, Y = H / 2, r = 1150, i = 180) => { const g = x.createRadialGradient(X, Y, i, X, Y, r); g.addColorStop(0, "rgba(4,5,20,0)"); g.addColorStop(1, `rgba(4,5,20,${a})`); x.fillStyle = g; x.fillRect(-300, -300, W + 600, H + 600); };
const txt = (s, X, Y, z, c, lw = 0, al = "center") => { x.font = `${z}px S`; x.textAlign = al; x.textBaseline = "middle"; if (lw) { x.lineWidth = lw; x.strokeStyle = INK; x.lineJoin = "round"; x.strokeText(s, X, Y); } x.fillStyle = c; x.fillText(s, X, Y); };
const SKIN = "#e8ad82", SKIN2 = "#c98a63", HAIR = "#1d1a35", SHIRT = "#e0453a", PANTS = "#2c3566";

// The man. The real one (outside) reads "30" on the shirt and has the scar on HIS right brow. The narrator is his mirror image: draw with me().
function head(o = {}) {
  const [lx, ly] = o.look || [0, 0], mood = o.mood || "calm", bl = o.blink ?? (T % 3.1 < 0.12 ? 1 : 0);
  oval(-168, 18, 30, 40, SKIN2); oval(168, 18, 30, 40, SKIN2);
  shape(() => { x.moveTo(-165, -40); x.bezierCurveTo(-180, 120, -120, 190, 0, 192); x.bezierCurveTo(120, 190, 180, 120, 165, -40); x.bezierCurveTo(160, -170, -160, -170, -165, -40); }, SKIN);
  x.save(); x.beginPath(); x.moveTo(60, 190); x.bezierCurveTo(150, 160, 175, 60, 160, -80); x.bezierCurveTo(130, 60, 120, 120, 20, 190); x.fillStyle = "rgba(120,60,70,0.28)"; x.fill(); x.restore();
  shape(() => { x.moveTo(-176, 0); x.bezierCurveTo(-200, -150, -120, -215, -20, -205); x.bezierCurveTo(20, -250, 90, -215, 80, -200); x.bezierCurveTo(170, -190, 195, -90, 174, 0); x.bezierCurveTo(165, -50, 150, -80, 130, -96); x.bezierCurveTo(60, -70, 20, -120, -10, -110); x.bezierCurveTo(-60, -70, -120, -90, -140, -84); x.bezierCurveTo(-160, -60, -170, -40, -176, 0); }, HAIR);
  const eh = mood === "scared" ? 62 : mood === "smile" ? 40 : 52;
  for (const s of [-1, 1]) {
    if (bl) { shape(() => { x.moveTo(s * 72 - 40, 16); x.quadraticCurveTo(s * 72, 32, s * 72 + 40, 16); }, null, 10); continue; }
    oval(s * 72, 14, 46, eh, "#fffdf2", 9); const r = mood === "scared" ? 13 : 20;
    oval(s * 72 + lx * 24, 14 + ly * 26, r, r * 1.1, INK, 0); oval(s * 72 + lx * 24 - r * 0.35, 8 + ly * 26 - r * 0.2, r * 0.32, r * 0.32, "#fff", 0);
  }
  const by = mood === "scared" ? -82 : -66, tilt = mood === "scared" ? 14 : mood === "smile" ? -10 : 0;
  for (const s of [-1, 1]) { shape(() => { x.moveTo(s * 34, by - tilt); x.quadraticCurveTo(s * 72, by - 20, s * 116, by + tilt); }, null, 20, HAIR); }
  shape(() => { x.moveTo(-88, by - 34); x.lineTo(-62, by + 26); }, null, 13, "#ffd9c4"); shape(() => { x.moveTo(-88, by - 34); x.lineTo(-62, by + 26); }, null, 5, "#c2453f"); // the scar
  shape(() => { x.moveTo(-6, 46); x.quadraticCurveTo(22, 76, -8, 82); }, null, 9, SKIN2);
  const m = o.mouth || 0;
  if (mood === "smile") shape(() => { x.moveTo(-70, 112); x.quadraticCurveTo(0, 172, 70, 112); x.quadraticCurveTo(0, 138, -70, 112); }, "#fff", 8);
  else if (m > 0.05) oval(0, 128, 26 + m * 8, 6 + m * 26, "#5b1430", 8);
  else shape(() => { x.moveTo(-32, 130 + boil(3)); x.quadraticCurveTo(0, mood === "scared" ? 112 : 132, 32, 130); }, null, 9);
  if (mood === "scared") shape(() => { x.moveTo(148, -60); x.quadraticCurveTo(172, -14, 148, -10); x.quadraticCurveTo(126, -14, 148, -60); }, "#9fe3ff", 5);
}
function body(o = {}) {
  const w = o.walk || 0;
  if (!o.half) for (const s of [-1, 1]) { const k = s * Math.sin(w) * 46; line([[s * 44, 400], [s * 46 + k, 520]], 58, PANTS); oval(s * 46 + k + 14, 560, 54, 26, "#fff"); }
  shape(() => { x.moveTo(-92, 176); x.quadraticCurveTo(0, 150, 92, 176); x.lineTo(118, 420); x.quadraticCurveTo(0, 446, -118, 420); x.closePath(); }, SHIRT);
  txt("30", 0, 306, 112, "#fff6dc", 12);
  const hand = (h) => oval(h[0], h[1], 34, 32, SKIN);
  const L = o.left || [-168 - Math.sin(w) * 30, 372], R = o.right || [168 - Math.sin(w) * 30, 372];
  line([[-96, 214], [-160, 290], L], 46, SHIRT); hand(L); line([[96, 214], [160, 290], R], 46, SHIRT); hand(R);
  if (o.phone) at(R[0], R[1] - 30, 1, () => { x.rotate(-0.25); box(-30, -64, 60, 112, "#20264d", 12, 9); box(-20, -52, 40, 84, "#bff4ff", 5, 0); });
}
const man = (X, Y, s, o = {}, mir = false) => at(X, Y, s, () => { body(o); x.save(); x.translate(boil(1), (o.bob || 0) + boil(2)); x.rotate((o.tilt || 0) + boil(5) * 0.003); head(o); x.restore(); }, mir ? -s : s);
const me = (X, Y, s, o) => man(X, Y, s, { ...o, look: o.look ? [-o.look[0], o.look[1]] : undefined }, true); // the narrator: mirrored
const backHead = (X, Y, s) => at(X, Y, s, () => { shape(() => { x.moveTo(-60, 150); x.lineTo(-70, 260); x.quadraticCurveTo(-300, 280, -330, 520); x.lineTo(330, 520); x.quadraticCurveTo(300, 280, 70, 260); x.lineTo(60, 150); }, SHIRT); box(-58, 140, 116, 130, SKIN2, 20); oval(-170, 18, 30, 40, SKIN2); oval(170, 18, 30, 40, SKIN2); shape(() => { x.moveTo(-174, 20); x.bezierCurveTo(-210, -230, 210, -230, 174, 20); x.bezierCurveTo(165, 150, 90, 190, 0, 188); x.bezierCurveTo(-90, 190, -165, 150, -174, 20); }, HAIR); });

const wall = (a, b, c) => { grad(a, b); x.strokeStyle = c; x.lineWidth = 5; for (let k = 0; k < 9; k++) { x.beginPath(); x.moveTo(k * 135, -100); x.lineTo(k * 135, 1330); x.stroke(); } };
const floor = (y, c, c2) => { x.fillStyle = c; x.fillRect(-200, y, W + 400, H); box(-200, y - 44, W + 400, 44, c2, 0, 8); };
function door(X, Y, w, h, o = {}) {
  box(X - 34, Y - 34, w + 68, h + 34, "#3a2a55", 10); box(X, Y, w, h, "#7a4632", 6);
  for (const [a, b, c, d] of [[0.13, 0.27, 0.74, 0.27], [0.13, 0.6, 0.74, 0.32]]) box(X + w * a, Y + h * b, w * c, h * d, "#68392b", 10, 8);
  oval(X + w / 2, Y + h * 0.16, 26, 26, "#d8b24a", 9); oval(X + w / 2, Y + h * 0.16, 11, 11, o.lit ? "#fff3b0" : "#141226", 5); if (o.lit) glow(X + w / 2, Y + h * 0.16, 130, "#ffe58a", 0.7);
  const k = o.right ? 0.88 : 0.12; oval(X + w * k, Y + h * 0.53, 32, 32, "#e7bf4f"); 
}
const mirror = (X, Y, w, h, inside) => { box(X - 34, Y - 34, w + 68, h + 68, "#b98a35", 60, 13); x.save(); x.beginPath(); x.roundRect(X, Y, w, h, 40); x.clip(); x.fillStyle = "#17305a"; x.fillRect(X, Y, w, h); inside(); x.restore(); shape(() => x.roundRect(X, Y, w, h, 40), null, 10); };
const shine = (X, Y, w, h, a = 0.16) => { x.save(); x.beginPath(); x.roundRect(X, Y, w, h, 40); x.clip(); x.globalAlpha = a; x.fillStyle = "#cfefff"; for (const [p, q] of [[0.1, 0.16], [0.34, 0.06]]) { x.beginPath(); x.moveTo(X + w * p, Y + h); x.lineTo(X + w * (p + q), Y + h); x.lineTo(X + w * (p + q + 0.4), Y); x.lineTo(X + w * (p + 0.4), Y); x.fill(); } x.restore(); };
const hall = () => { wall("#5a4a38", "#2c2030", "rgba(255,220,150,0.07)"); floor(1330, "#3a2836", "#1f1830"); box(440, -30, 200, 60, "#ffe9a8", 20); glow(540, 30, 900, "#ffc860", 0.5); };
const night = () => { wall("#1b2560", "#101538", "rgba(120,150,255,0.10)"); floor(1330, "#141a40", "#0d1130"); };
const talk = (o = 0) => Math.abs(Math.sin(T * 11 + o)) * (hash(Math.floor(T * 8)) > 0.25 ? 1 : 0.1);

const SC = {
  phone(p) {
    grad("#0c1136", "#1a1350"); x.save(); x.translate(540, 800); x.rotate(-0.08 + (T < 0.7 ? Math.sin(T * 90) * 0.02 : 0)); const z = 1 + p * 0.1; x.scale(z, z); x.translate(-540, -800);
    glow(540, 800, 980, "#3fb6ff", 0.55); box(250, 260, 580, 1080, "#11142e", 74, 15); box(284, 300, 512, 1000, "#15305e", 48, 0);
    txt("3:20", 540, 430, 120, "#eaf6ff"); box(312, 560, 456, 400, "#e9f7ff", 44, 9);
    oval(400, 660, 58, 58, "#e0453a", 8); at(400, 664, 0.27, () => head({ mood: "calm", blink: 0 }), -0.27); txt("أني", 700, 636, 66, "#10142e", 0, "right"); txt("رسالة صوتية", 700, 704, 36, "#54688e", 0, "right");
    oval(382, 842, 46, 46, "#1fae64", 7); shape(() => { x.moveTo(368, 818); x.lineTo(368, 866); x.lineTo(406, 842); x.closePath(); }, "#fff", 0);
    for (let k = 0; k < 17; k++) { const h = 14 + 62 * Math.abs(Math.sin(k * 1.7) * Math.cos(k * 0.6 + T * 5)); x.fillStyle = k / 17 < p ? "#1fae64" : "#9db4d6"; x.beginPath(); x.roundRect(450 + k * 17.5, 842 - h / 2, 9, h, 5); x.fill(); }
    x.restore(); dark(0.75, 540, 800, 1200, 420);
  },
  listen(p) {
    night(); glow(540, 1450, 1200, "#2aa8ff", 0.75); const s = 2.15 + p * 0.22;
    me(540, 760, s, { half: 1, mood: p > 0.35 ? "scared" : "calm", look: [0.2, 0.55], right: [120, 330], phone: 1, tilt: 0.03 });
    x.save(); x.globalCompositeOperation = "multiply"; const g = x.createLinearGradient(0, 200, 0, 1300); g.addColorStop(0, "#3a3f8c"); g.addColorStop(1, "#c4e6ff"); x.fillStyle = g; x.fillRect(0, 0, W, H); x.restore(); dark(0.7, 540, 820, 1150, 420);
  },
  room(p) {
    night(); x.save(); const z = 1.02 + p * 0.07; x.translate(540, 900); x.scale(z, z); x.translate(-540, -900);
    box(90, 330, 330, 430, "#2b3b8f", 12, 14); oval(265, 480, 74, 74, "#fff4c4", 0); glow(265, 480, 330, "#ffe9a0", 0.6); box(248, 330, 14, 430, INK, 0, 0); box(90, 538, 330, 14, INK, 0, 0);
    oval(560, 440, 98, 98, "#f7f0dc", 14); const a = -Math.PI / 2; for (const [an, l, w] of [[a + (3.33 / 12) * P2, 48, 14], [a + (20 / 60) * P2, 74, 9]]) shape(() => { x.moveTo(560, 440); x.lineTo(560 + Math.cos(an) * l, 440 + Math.sin(an) * l); }, null, w); for (let k = 0; k < 12; k++) oval(560 + Math.cos((k / 12) * P2) * 82, 440 + Math.sin((k / 12) * P2) * 82, 4, 4, INK, 0);
    mirror(765, 360, 210, 480, () => {}); shine(765, 360, 210, 480, 0.2);
    box(60, 1130, 960, 260, "#4a3b9c", 40); box(60, 1220, 960, 230, "#6b58cf", 30); box(90, 1050, 260, 130, "#e6e3ff", 50);
    me(600, 960, 0.92, { mood: "scared", look: [Math.sin(T * 1.6) * 0.8, -0.2], half: 1, phone: 1, right: [150, 330] }); box(330, 1290, 640, 180, "#6b58cf", 40);
    x.restore(); x.save(); x.globalAlpha = 0.13; x.fillStyle = "#bcd3ff"; x.beginPath(); x.moveTo(110, 760); x.lineTo(410, 760); x.lineTo(820, 1800); x.lineTo(240, 1800); x.fill(); x.restore(); dark(0.82, 560, 900, 1200, 300);
  },
  door(p) {
    night(); const k = tm.knocks || [0.1, 0.42, 0.74], t = T - Math.max(0, tm.scenes[3].say + 0.1), hit = k.reduce((m, q) => Math.max(m, t > q ? Math.exp(-(t - q) * 9) : 0), 0), z = 1 + p * 0.1;
    x.save(); x.translate(540 + hit * 14 * Math.sin(T * 80), 820); x.scale(z, z); x.translate(-540, -820); door(270, 330, 540, 1000, { lit: 1 }); glow(540, 1335, 420, "#ffd27a", 0.7); x.fillStyle = "#ffdc8a"; x.fillRect(272, 1324, 536, 10);
    if (hit > 0.03) for (let q = 0; q < 10; q++) { const a = (q / 10) * P2, r = 150 + (1 - hit) * 90; shape(() => { x.moveTo(540 + Math.cos(a) * r, 760 + Math.sin(a) * r); x.lineTo(540 + Math.cos(a) * (r + 70), 760 + Math.sin(a) * (r + 70)); }, null, 14 * hit, "#ffe08a"); }
    x.restore(); dark(0.86, 540, 800, 1050, 260); k.forEach((q, i) => { if (t > q) at(820 - i * 280, 190, 1 + 0.5 * Math.exp(-(t - q) * 12), () => { x.rotate((i - 1) * -0.1); txt("دگ", 0, 0, 140, "#ffe04a", 28); }); });
  },
  walk(p) {
    night(); x.save(); x.translate(-p * 110, 0); door(850, 420, 430, 910, { lit: 1 }); glow(1040, 1330, 520, "#ffd27a", 0.6); box(90, 480, 210, 260, "#26327a", 8); oval(195, 600, 46, 60, "#4a5ab8", 6); x.restore();
    const X = mix(180, 640, ez(p)), w = T * 5.2; x.save(); x.globalAlpha = 0.4; x.beginPath(); x.ellipse(X - 170, 1420, 340, 34, 0, 0, P2); x.fillStyle = "#050618"; x.fill(); x.restore();
    me(X, 870 + Math.abs(Math.sin(w)) * -16, 0.95, { mood: "scared", look: [0.9, 0], walk: w, tilt: 0.05, left: [-150, 250 + Math.sin(w) * 14], right: [150, 250 - Math.sin(w) * 14] }); dark(0.8, X + 160, 950, 1100, 300);
  },
  hole(f, z = 1) { hall(); f(); x.save(); x.beginPath(); x.rect(-10, -10, W + 20, H + 20); x.arc(540, 820, 520 * z, 0, P2, true); x.fillStyle = "#04040f"; x.fill("evenodd"); x.restore(); const g = x.createRadialGradient(540, 820, 300 * z, 540, 820, 525 * z); g.addColorStop(0, "rgba(4,4,15,0)"); g.addColorStop(1, "rgba(4,4,15,0.95)"); x.fillStyle = g; x.fillRect(0, 0, W, H); shape(() => x.arc(540, 820, 524 * z, 0, P2), null, 20, "#8a6a2c"); },
  peep(p) { const o = ez(T / 0.35); SC.hole(() => man(540, 760 - p * 20, 1.25 + p * 0.25, { mood: "scared", look: [Math.sin(T * 2) * 0.7, 0], half: 1 }), 0.15 + o * 0.85); },
  split(p) {
    const t = tm.scenes[6], scar = T > (t.scar ?? t.say + (t.end - t.say) * 0.42);
    for (const s of [0, 1]) { x.save(); x.beginPath(); x.rect(s * 540, 0, 540, H); x.clip(); s ? hall() : night(); const z = scar ? 1.5 + ez((T - 2) / 1.5) * 0.12 : 1.32; (s ? man : me)(270 + s * 540, 800, z, { half: 1, mood: "scared", look: [s ? -0.5 : 0.5, 0], blink: 0 }); if (!s) { x.globalCompositeOperation = "multiply"; x.fillStyle = "#8f9bea"; x.fillRect(0, 0, 540, H); } x.restore();
      if (scar) { const u = ez((T - (t.scar ?? 2)) / 0.4), X = s ? 810 - 75 * 1.55 : 270 + 75 * 1.55; shape(() => x.arc(X, 800 - 82 * 1.55, 96 + (1 - u) * 160 + Math.sin(T * 8) * 5, 0, P2), null, 15, "#ffe04a"); } }
    box(531, -20, 18, H + 40, "#fff6dc", 0, 0); txt("أني", 270, 330, 82, "#8fd0ff", 20); txt("هو", 810, 330, 82, "#ffcf6a", 20); dark(0.5, 540, 820, 1250, 500);
  },
  whisper(p) { SC.hole(() => man(540, 740, 1.38 + p * 0.1, { mood: "scared", look: [Math.sin(T * 3) * 0.9, 0.1], mouth: talk() * 0.7, half: 1, phone: 1, right: [140, 180] })); },
  ear(p) {
    night(); x.save(); x.translate(p * -14, 0); box(700, -40, 460, 1500, "#7a4632", 0, 14); box(790, 120, 460, 420, "#68392b", 14, 9); box(790, 660, 460, 700, "#68392b", 14, 9); x.restore();
    me(500, 780, 1.62, { mood: "scared", look: [0.85, 0], half: 1, tilt: 0.16, right: [-120, 170], blink: 0 });
    for (let k = 0; k < 3; k++) { const u = (T * 0.8 + k / 3) % 1; x.save(); x.globalAlpha = 1 - u; shape(() => x.arc(980, 800, 90 + u * 200, Math.PI * 0.8, Math.PI * 1.2), null, 15, "#ffe08a"); x.restore(); } dark(0.8, 560, 800, 1100, 330);
  },
  outside(p) {
    hall(); const z = 1 + p * 0.12; x.save(); x.translate(540, 860); x.scale(z, z); x.translate(-540, -860); door(90, 300, 520, 1030, { right: 1 }); x.fillStyle = "rgba(10,8,30,0.35)"; x.beginPath(); x.ellipse(720, 1420, 300, 34, 0, 0, P2); x.fill();
    man(720, 800, 1.12, { mood: "scared", look: [-0.9, 0], mouth: talk(1), phone: 1, right: [150, 190], tilt: 0.04 * Math.sin(T * 9) }); x.restore(); dark(0.72, 640, 800, 1150, 380);
  },
  run(p) {
    night(); const z = 0.75 + ez(p) * 0.35; x.save(); x.translate(540, 760); x.scale(z, z); x.translate(-540, -760); mirror(300, 260, 480, 900, () => {}); shine(300, 260, 480, 900, 0.2); x.restore();
    backHead(540 + Math.sin(T * 11) * 26, mix(1500, 1240, ez(p)) + Math.abs(Math.sin(T * 11)) * -34, mix(1.7, 1.25, ez(p)));
    for (let k = 0; k < 12; k++) { const a = hash(k) * P2, r = 620 + ((T * 900 + k * 90) % 500); shape(() => { x.moveTo(540 + Math.cos(a) * r, 800 + Math.sin(a) * r); x.lineTo(540 + Math.cos(a) * (r + 130), 800 + Math.sin(a) * (r + 130)); }, null, 7, "rgba(160,190,255,0.45)"); } dark(0.75, 540, 760, 1100, 330);
  },
  mirror(p) {
    night(); const z = 1.08 + p * 0.2; x.save(); x.translate(540, 760); x.scale(z, z); x.translate(-540, -760);
    mirror(210, 220, 660, 1000, () => { x.save(); x.translate(1080, 60); x.scale(-1, 1); wall("#26388c", "#161d50", "rgba(140,170,255,0.12)"); box(330, 420, 210, 280, "#3547a8", 10); oval(450, 510, 46, 46, "#fff4c4", 0); box(520, 860, 600, 300, "#5a4ab8", 30); x.restore(); }); shine(210, 220, 660, 1000, 0.18); x.restore();
    backHead(540, 1390 + p * 24, 1.16); const f = T < 0.5 ? (hash(Math.floor(T * 20)) > 0.5 ? 0.9 : 0) : 0; x.fillStyle = `rgba(4,5,20,${f})`; x.fillRect(0, 0, W, H); dark(0.78, 540, 720, 1100, 330);
  },
  end(p) {
    const t = tm.scenes[12], sm = T > t.end - 0.5; grad("#1a1250", "#070820"); glow(540, 760, 900, "#4a6bff", 0.4); mirror(230, 230, 620, 1010, () => { x.fillStyle = "#1d3f7d"; x.fillRect(0, 0, W, H); });
    const z = 1.25 + ez(p) * 0.3; me(540, 780, z, { half: 1, mood: sm ? "smile" : "calm", look: [0, 0], blink: sm ? 0 : undefined }); shine(230, 230, 620, 1010, 0.08);
    dark(0.75, 540, 800, 1150, 380);
    if (T > t.end + 0.5) { const u = ez((T - t.end - 0.5) / 0.35); shape(() => x.ellipse(540, 780 + 306 * z, 165 + (1 - u) * 200, 105 + (1 - u) * 140, 0, 0, P2), null, 15, "#ffe04a"); at(540, 215, u, () => { txt("شفت الرقم المعكوس؟", 0, 0, 82, "#ffe04a", 22); txt("ارجع عيدها من البداية", 0, 100, 60, "#fff", 18); }); }
  },
};
// captions: three or four words at a time, with the word that is said now in yellow
function caption(v) {
  const t = v / FPS, w = tm.words, i = w.findLastIndex((q) => q.t <= t + 0.03); if (i < 0) return;
  const g = w[i].g, L = w.filter((q) => q.g === g); if (t > L[L.length - 1].e + 0.45) return;
  let z = 80; const W0 = () => { x.font = `${z}px S`; return L.map((q) => x.measureText(q.w).width); }; let m = W0(); const sp = 24, tot = () => m.reduce((a, b) => a + b) + sp * (L.length - 1); while (tot() > 960) { z -= 3; m = W0(); }
  let X = 540 + tot() / 2; const Y = 1540; L.forEach((q, k) => { const on = q === w[i], pop = on ? 1 + 0.1 * Math.max(0, 1 - (t - q.t) / 0.12) : 1; at(X - m[k] / 2, Y, pop, () => txt(q.w, 0, 0, z, on ? "#ffe04a" : "#fff", 24)); X -= m[k] + sp; });
}
function frame(v) {
  const t = v / FPS, k = Math.max(0, tm.scenes.findLastIndex((s) => s.t <= t)), s = tm.scenes[k]; T = t - s.t; const p = cl(T / (s.len || 1));
  x.setTransform(1, 0, 0, 1, 0, 0); x.globalAlpha = 1; x.globalCompositeOperation = "source-over"; x.fillStyle = "#04040f"; x.fillRect(0, 0, W, H);
  x.save(); const j = s.shock && T < 0.3 ? (0.3 - T) * 60 : 0; x.translate(j * Math.sin(T * 90), j * Math.cos(T * 70)); SC[ep.lines[k].scene](p); x.restore();
  if (s.shock && T < 0.1) { x.fillStyle = `rgba(255,255,255,${0.7 - T * 7})`; x.fillRect(0, 0, W, H); }
  caption(v);
}
if (process.env.STILLS) { tm.scenes.forEach((s, k) => { frame(Math.round((s.t + s.len * (k === 12 ? 0.95 : 0.7)) * FPS)); fs.writeFileSync(`st-${String(k).padStart(2, "0")}.jpg`, cv.toBuffer("image/jpeg", 88)); }); console.log("stills"); }
else (async () => {
  const ff = spawn("ffmpeg", ["-v", "error", "-y", "-f", "rawvideo", "-pix_fmt", "rgba", "-s", `${W}x${H}`, "-r", FPS, "-i", "-", "-i", WAV, "-c:v", "libx264", "-preset", "medium", "-crf", "18", "-pix_fmt", "yuv420p", "-c:a", "aac", "-b:a", "192k", "-shortest", "-movflags", "+faststart", OUT], { stdio: ["pipe", "inherit", "inherit"] });
  for (let v = 0; v < N; v++) { frame(v); if (!ff.stdin.write(Buffer.from(cv.data()))) await new Promise((r) => ff.stdin.once("drain", r)); }
  ff.stdin.end(); await new Promise((r) => ff.on("close", r)); console.log("STORY_OK", OUT, tm.total.toFixed(1), "s");
})();
