// Makes one marble race video. Input: job.json (see daily.py). Output: race.mp4 and result.json in the current folder.
// The race is a real physics simulation. The code picks the most exciting race and never looks at who wins.
const { Engine, Bodies, Body, Composite, Events } = require("matter-js");
const { createCanvas, GlobalFonts } = require("@napi-rs/canvas");
const { spawn, execFileSync } = require("child_process");
const fs = require("fs");
if (!GlobalFonts.registerFromPath("bold.ttf", "Race")) { console.error("FONT MISSING"); process.exit(1); }

const JOB = JSON.parse(fs.readFileSync("job.json", "utf8"));
const W = 1080, H = 1920, K = 2.7, VH = H / K, WW = 400, FPS = 60, GATE = 100, INK = "#1C2340";
// League teams never change. Every day the six racers of the topic race for these six teams, in this order.
const LEAGUE = [["RED", "#E8384F"], ["BLUE", "#1583E9"], ["GREEN", "#12A150"], ["YELLOW", "#F5B400"], ["PURPLE", "#7A4DF0"], ["PINK", "#FF5FA8"]];
const TH = JOB.theme, B = TH.teams.length, ID = [...Array(B).keys()], RAD = B === 2 ? 20 : 17;
const COL = TH.teams.map((t, i) => t[3] || LEAGUE[i][1]);
const rng = (a) => () => { a |= 0; a = (a + 0x6d2b79f5) | 0; let t = Math.imul(a ^ (a >>> 15), 1 | a); t = (t + Math.imul(t ^ (t >>> 7), 61 | t)) ^ t; return ((t ^ (t >>> 14)) >>> 0) / 4294967296; };
const shuffle = (a, R) => { for (let i = a.length - 1; i > 0; i--) { const j = Math.floor(R() * (i + 1)); [a[i], a[j]] = [a[j], a[i]]; } return a; };

// ---- track: blocks in a different order and with different numbers every time
const PAL = [
  { bg: ["#FFE9C7", "#CDEBFF", "#D9F5D5", "#FFD9E4", "#E5DCFF"], peg: ["#8FA3C8", "#6F86B5", "#A9B8D8"], bar: "#26314F", spin: "#4B5C8C" },
  { bg: ["#D8F3EE", "#FFF3C9", "#FFDCD0", "#DDE7FF", "#E9F7D0"], peg: ["#5FA8A0", "#3E8A84", "#86C4BC"], bar: "#1F4A4D", spin: "#357A78" },
  { bg: ["#FFE0EC", "#E3E0FF", "#D3F1FF", "#FFF0D6", "#DFF8E3"], peg: ["#C288B5", "#A3689A", "#D9AECF"], bar: "#4A2350", spin: "#83488A" },
  { bg: ["#FFF0D9", "#FFE1C4", "#FFF7CF", "#E2F2FF", "#FBDDE0"], peg: ["#D29A62", "#B77B42", "#E4B98E"], bar: "#5A3218", spin: "#94592F" },
];
function track(seed) {
  const R = rng(seed), P = PAL[Math.floor(R() * PAL.length)], OBS = [], names = [];
  const pick = (a, b) => a + R() * (b - a);
  const bar = (x, y, w, h, a, o = {}) => OBS.push({ x, y, w, h, a, c: P.bar, sp: 0, ...o });
  const peg = (x, y, r, o = {}) => OBS.push({ x, y, r, c: P.peg[OBS.length % 3], ...o });
  bar(200, 250, 400, 12, 0, { c: "#E8384F", gate: true });
  let y = 345;
  const blocks = {
    pegs() { const n = Math.round(pick(4, 7)), r = pick(8, 10); for (let q = 0; q < n; q++) for (let i = 0; i < (q % 2 ? 5 : 6); i++) peg((q % 2 ? 70 : 32) + i * 67, y + q * 66, r); y += n * 66 + 20; },
    ramps() { const n = Math.round(pick(2, 4)), a = pick(0.18, 0.25), s = R() < 0.5 ? 1 : -1; for (let i = 0; i < n; i++) { const d = i % 2 ? -s : s; bar(d > 0 ? 148 : 252, y + 30 + i * 100, 296, 14, a * d); } y += n * 100 + 50; },
    spinners() { const n = Math.round(pick(1, 2)), s = pick(0.035, 0.06); for (let q = 0; q < n; q++) { bar(105, y + 70, 130, 14, 0, { sp: s, c: P.spin }); bar(295, y + 70, 130, 14, 0, { sp: -s, c: P.spin }); bar(200, y + 200, 130, 14, 0, { sp: q % 2 ? -s : s, c: P.spin }); y += 265; } y += 30; },
    bumpers() { const n = Math.round(pick(3, 4)); for (let q = 0; q < n; q++) (q % 2 ? [70, 200, 330] : [135, 265]).forEach((X) => peg(X, y + 25 + q * 95, 22, { bounce: 1.05, c: "#FF7A3D" })); y += n * 95 + 25; },
    funnel() { const a = pick(0.5, 0.65); bar(75, y + 50, 190, 14, a); bar(325, y + 50, 190, 14, -a); bar(200, y + 190, 120, 14, 0, { sp: R() < 0.5 ? 0.06 : -0.06, c: P.spin }); y += 275; },
    sliders() { const n = Math.round(pick(2, 3)); for (let q = 0; q < n; q++) bar(200, y + 30 + q * 90, 170, 14, q % 2 ? -0.12 : 0.12, { mv: pick(80, 105) * (q % 2 ? -1 : 1), w: pick(0.022, 0.034), w0: 170, c: P.spin }); y += n * 90 + 40; },
    steps() { const s = R() < 0.5 ? 1 : -1; for (let i = 0; i < 4; i++) { bar(200 - s * (140 - i * 75), y + 20 + i * 58, 84, 13, 0.16 * s); bar(200 + s * 165, y + 40 + i * 110, 66, 13, -0.4 * s); } y += 440; },
    dots() { const n = Math.round(pick(4, 6)); for (let q = 0; q < n; q++) for (let i = 0; i < (q % 2 ? 4 : 5); i++) peg((q % 2 ? 80 : 40) + i * 80, y + q * 72, 13); y += n * 72 + 15; },
  };
  // sliders use w for the speed, so the width is in w0
  let bag = [], last = "";
  while (y < 2650) {
    if (!bag.length) bag = shuffle(Object.keys(blocks), R);
    const b = bag.pop(); if (b === last) continue;
    if (!names.length && b !== "pegs" && b !== "dots" && b !== "bumpers") { bag.unshift(b); continue; }
    blocks[b](); names.push(b); last = b;
  }
  // the last block before the finish line keeps the order open
  if (!["pegs", "dots", "bumpers", "spinners"].includes(last)) { const b = ["pegs", "dots", "bumpers", "spinners"][Math.floor(R() * 4)]; blocks[b](); names.push(b); }
  OBS.forEach((o) => { if (o.mv) { o.om = o.w; o.w = o.w0; } });
  return { seed, OBS, P, END: Math.round(y + 90), names };
}
const at = (o, n) => (o.mv ? o.x + o.mv * Math.sin(o.om * n) : o.x);

// ---- physics
function sim(T, seed, full) {
  const { OBS, END } = T, R = rng(seed), e = Engine.create(), pos = [], hits = [], order = [];
  e.gravity.y = 0.62;
  const st = OBS.map((o, k) => {
    const b = o.r ? Bodies.circle(o.x, o.y, o.r, { isStatic: true, restitution: o.bounce || 0.75, friction: 0 })
      : Bodies.rectangle(o.x, o.y, o.w, o.h, { isStatic: true, angle: o.a, friction: 0.01, restitution: 0.3 });
    b.k = k; return b;
  });
  const wall = [-20, WW + 20].map((X) => Bodies.rectangle(X, END / 2, 40, END + 1200, { isStatic: true, friction: 0 }));
  wall.push(Bodies.rectangle(200, END + 150, 440, 40, { isStatic: true }));
  const slot = shuffle([...ID], R), gap = B === 2 ? 160 : 60, x0 = 200 - (gap * (B - 1)) / 2;
  const balls = ID.map((i) => { const b = Bodies.circle(x0 + slot[i] * gap + R() * 6 - 3, 243 - RAD, RAD, { restitution: 0.55, friction: 0.004, frictionAir: 0.006, density: 0.002 }); b.team = i; b.slow = 0; return b; });
  Composite.add(e.world, [...st, ...wall, ...balls]);
  let n = 0, win = -1, kicks = 0;
  Events.on(e, "collisionStart", (ev) => ev.pairs.forEach((q) => {
    const ball = q.bodyA.team !== undefined ? q.bodyA : q.bodyB, other = ball === q.bodyA ? q.bodyB : q.bodyA;
    if (ball.team !== undefined && other.k !== undefined && ball.speed > 2) hits.push({ n, k: other.k, v: ball.speed, x: ball.position.x, y: ball.position.y });
  }));
  for (n = 0; n < 60 * 90; n++) {
    if (n === GATE) Composite.remove(e.world, st[0]);
    OBS.forEach((o, k) => {
      if (o.sp) Body.setAngle(st[k], o.a + o.sp * n);
      if (o.mv) { const X = at(o, n); Body.setVelocity(st[k], { x: X - st[k].position.x, y: 0 }); Body.setPosition(st[k], { x: X, y: o.y }); }
    });
    Engine.update(e, 1000 / 60);
    const row = new Float32Array(B * 2);
    balls.forEach((b, i) => {
      const p = b.position;
      if (b.speed > 15) Body.setVelocity(b, { x: (b.velocity.x * 15) / b.speed, y: (b.velocity.y * 15) / b.speed });
      if (p.x < 8 || p.x > WW - 8) Body.setPosition(b, { x: Math.max(20, Math.min(WW - 20, p.x)), y: p.y });
      if (n > GATE && p.y < END) { b.slow = b.speed < 0.45 ? b.slow + 1 : 0; if (b.slow > 45) { Body.setVelocity(b, { x: (R() - 0.5) * 7, y: -3 }); b.slow = 0; kicks++; } }
      if (p.y > END && !order.includes(i)) { order.push(i); if (win < 0) win = n; }
      row[i * 2] = p.x; row[i * 2 + 1] = p.y;
    });
    pos.push(row);
    if (win < 0 && n > GATE + 60 * 26) return null; // too long
    if (win > 0 && !full && n > win) break;
    if (win > 0 && order.length === B && n > win + 440) break;
  }
  if (win < 0 || (full && order.length !== B)) return null;
  return { seed, pos, hits, order, win, kicks };
}
function rate(T, r) {
  const sec = (r.win - GATE) / 60, late = GATE + (r.win - GATE) * 0.75;
  let changes = 0, lead = -1, close = 0, count = 0, lateLead = -1, gap = 0, spread = 0;
  for (let n = GATE + 60; n <= r.win; n += 10) {
    const o = [...ID].sort((a, b) => r.pos[n][b * 2 + 1] - r.pos[n][a * 2 + 1]);
    gap = r.pos[n][o[0] * 2 + 1] - r.pos[n][o[1] * 2 + 1];
    if (o[0] !== lead) { if (lead >= 0) changes++; lead = o[0]; }
    if (n <= late) lateLead = o[0];
    count++; if (gap < 160) close++;
    spread += Math.min(1, (r.pos[n][o[0] * 2 + 1] - r.pos[n][o[Math.min(2, B - 1)] * 2 + 1]) / 500);
  }
  const p = r.pos[r.win], ys = ID.map((i) => p[i * 2 + 1]).sort((a, b) => b - a), end = ys[0] - ys[1];
  const hk = r.pos[Math.max(0, r.win - 90)], top = Math.max(...ID.map((i) => hk[i * 2 + 1]));
  const near = ID.filter((i) => top - hk[i * 2 + 1] < 300).length - 1; // a crowd near the finish makes a good hook
  const score = 1.5 * Math.min(changes, 9) + (14 * close) / count - (6 * spread) / count + (lateLead !== r.order[0] ? 5 : 0) + 12 * Math.max(0, 1 - end / 260) - 1.2 * Math.max(0, Math.abs(sec - 19) - 2) - 2 * r.kicks + 2.5 * near;
  return { score, sec, changes, gap: end };
}
let best = null, tried = 0;
const T0 = Date.now(), ban = new Set(JOB.usedTracks || []);
for (let t = 0; t < 45 && Date.now() - T0 < 240000; t++) {
  const ts = JOB.seed + t * 7919; if (ban.has(ts)) continue;
  const T = track(ts);
  let bad = 0;
  for (let s = 0; s < 45; s++) {
    const r = sim(T, ts + s + 1); if (!r) { if (++bad > 12 && bad > s * 0.8) break; continue; }
    tried++;
    const m = rate(T, r); if (m.sec < 14.5 || m.sec > 23.5) continue;
    if (!best || m.score > best.score) best = { T, s: ts + s + 1, ...m };
  }
}
if (!best) { console.error("NO_RACE"); process.exit(1); }
const RACE = sim(best.T, best.s, true);
if (!RACE) { console.error("NO_FULL_ORDER"); process.exit(1); }
const { OBS, P: PC, END, names } = best.T, { pos, hits, order, win } = RACE;
console.log("races tried", tried, "| score", best.score.toFixed(1), "| race seconds", best.sec.toFixed(1), "| lead changes", best.changes, "| final gap", Math.round(best.gap), "| track", names.join("+"));

// ---- league points
const PTS = [10, 8, 6, 4, 2, 1], gained = Array(6).fill(0), before = JOB.points || Array(6).fill(0);
if (!TH.special) order.forEach((b, i) => { gained[b] = PTS[i]; });
const after = before.map((v, i) => v + gained[i]);

// ---- timeline: which moment of the race each video frame shows
const TL = [];
const HOOK = 114, END_LEN = 285;
for (let i = 0; i < HOOK; i++) TL.push({ n: win - HOOK - 34 + i, p: "hook", i });
const RACE0 = TL.length;
for (let n = 0; n < win - 26; n++) TL.push({ n, p: "race" });
for (let n = win - 26; n < win + 4; n += 0.42) TL.push({ n, p: "race", slow: true });
const WIN0 = TL.length;
for (let i = 0; i < 125; i++) TL.push({ n: win + 4 + i, p: "win", i });
const END0 = TL.length;
for (let i = 0; i < END_LEN; i++) TL.push({ n: win + 129 + i, p: "end", i });
const N = TL.length;
const vt = (n) => { let a = RACE0, b = N - 1; while (a < b) { const m = (a + b) >> 1; if (TL[m].n < n) a = m + 1; else b = m; } return a / FPS; };

// ---- icons
let icons = 0;
const IMG = TH.teams.map((t, i) => {
  const c = createCanvas(256, 256), g = c.getContext("2d");
  if (t[2].startsWith("text:")) {
    g.fillStyle = COL[i]; g.textAlign = "center"; g.textBaseline = "middle"; g.font = "94px Race"; g.fillText(t[2].slice(5), 128, 134); icons++; return c;
  }
  const f = `icon${i}.png`, u = `https://raw.githubusercontent.com/microsoft/fluentui-emoji/main/assets/${encodeURIComponent(t[2])}/3D/${t[2].toLowerCase().replace(/ /g, "_")}_3d.png`;
  execFileSync("curl", ["-sSfL", "--retry", "5", "--retry-all-errors", u, "-o", f]);
  const raw = execFileSync("ffmpeg", ["-v", "error", "-i", f, "-vf", "scale=256:256", "-f", "rawvideo", "-pix_fmt", "rgba", "-"], { maxBuffer: 1e7 });
  const d = g.createImageData(256, 256); d.data.set(raw); g.putImageData(d, 0, 0); icons++; return c;
});

// ---- drawing
const C = createCanvas(W, H), x = C.getContext("2d"), SH = "rgba(28,35,64,0.18)";
const rr = (X, Y, w, h, r) => { x.beginPath(); x.moveTo(X + r, Y); x.arcTo(X + w, Y, X + w, Y + h, r); x.arcTo(X + w, Y + h, X, Y + h, r); x.arcTo(X, Y + h, X, Y, r); x.arcTo(X, Y, X + w, Y, r); x.closePath(); };
const box = (X, Y, w, h, r, c) => { x.fillStyle = c; rr(X, Y, w, h, r); x.fill(); };
const dot = (X, Y, r, c) => { x.fillStyle = c; x.beginPath(); x.arc(X, Y, r, 0, 6.2832); x.fill(); };
const ic = (i, X, Y, s, r = 0) => { x.save(); x.translate(X, Y); x.rotate(r); x.drawImage(IMG[i], -s / 2, -s / 2, s, s); x.restore(); };
// text that shrinks to fit the width; o.line draws an outline
const tx = (s, X, Y, z, c, o = {}) => {
  x.font = `${z}px Race`; x.direction = o.ar ? "rtl" : "ltr";
  const w = x.measureText(s).width; if (o.max && w > o.max) x.font = `${(z * o.max) / w}px Race`;
  x.textAlign = o.align || "center"; x.textBaseline = "middle";
  if (o.line) { x.lineJoin = "round"; x.lineWidth = o.line; x.strokeStyle = o.lc || INK; x.strokeText(s, X, Y); }
  x.fillStyle = c; x.fillText(s, X, Y);
};
const pop = (t) => { const z = Math.max(0, Math.min(1, t)); return z * (1 + 0.3 * Math.sin(z * Math.PI)); };
const scaled = (X, Y, q, f) => { x.save(); x.translate(X, Y); x.scale(q, q); f(); x.restore(); };
const cr = rng(99), conf = Array.from({ length: 170 }, (_, i) => ({ a: cr() * 6.28, v: 3 + cr() * 8, c: LEAGUE[i % 6][1], r: cr() * 6, x: cr() * 400, y: cr() * 700, s: 1 + cr() * 1.6 }));

const cams = new Float32Array(pos.length);
{ let c = 0; for (let n = 0; n < pos.length; n++) { const m = Math.max(...ID.map((i) => pos[n][i * 2 + 1])); c += (Math.max(0, Math.min(END + 130 - VH, m - VH * 0.56)) - c) * 0.09; cams[n] = c; } }
const lerp = (arr, n, k) => { const a = Math.max(0, Math.min(arr.length - 1, Math.floor(n))), b = Math.min(arr.length - 1, a + 1), f = n - a; return k === undefined ? arr[a] + (arr[b] - arr[a]) * f : arr[a][k] + (arr[b][k] - arr[a][k]) * f; };
const leads = []; // moments with a new leader, for the banner
{ let cur = -1, since = 0, shown = -1, lastN = GATE + 60; for (let n = GATE + 60; n < win - 60; n++) { const o = [...ID].sort((a, b) => pos[n][b * 2 + 1] - pos[n][a * 2 + 1])[0]; if (o !== cur) { cur = o; since = n; } if (cur !== shown && n - since === 14) { if (shown >= 0 && n - lastN > 100) { leads.push({ n, b: cur }); lastN = n; } shown = cur; } } }

function world(n) {
  const cam = lerp(cams, n), at0 = Math.floor(n), glow = {};
  for (let h = hits.length - 1; h >= 0; h--) { if (hits[h].n > n) continue; if (n - hits[h].n > 14) break; if (glow[hits[h].k] === undefined) glow[hits[h].k] = 1 - (n - hits[h].n) * 0.07; }
  x.setTransform(K, 0, 0, K, 0, -cam * K);
  for (let i = Math.floor(cam / 640); i * 640 < cam + VH; i++) {
    x.fillStyle = PC.bg[((i % 5) + 5) % 5]; x.fillRect(0, i * 640, WW, 641);
    for (let j = 0; j < 7; j++) dot((j * 137 + i * 60) % 400, i * 640 + j * 95 + 30, 22 + j * 5, "rgba(255,255,255,0.35)");
  }
  for (let a = 0; a < 20; a++) for (let b = 0; b < 2; b++) { x.fillStyle = (a + b) % 2 ? "#fff" : INK; x.fillRect(a * 20, END - 6 + b * 20, 20, 20); }
  OBS.forEach((o, k) => {
    if ((o.gate && n >= GATE) || o.y < cam - 160 || o.y > cam + VH + 160) return;
    const g = glow[k] || 0;
    x.save(); x.translate(at(o, n), o.y);
    if (o.r) {
      const r = o.r * (1 + g * (o.bounce ? 0.25 : 0.45));
      dot(2, 5, r, SH); dot(0, 0, r, o.c); if (o.bounce) dot(0, 0, r * 0.62, "#FFD9A8"); if (g > 0.3) dot(0, 0, r * 0.7, "#fff");
    } else {
      x.rotate(o.a + (o.sp || 0) * n);
      box(-o.w / 2 + 2, -o.h / 2 + 6, o.w, o.h, o.h / 2, SH); box(-o.w / 2, -o.h / 2, o.w, o.h, o.h / 2, o.c);
      if (o.sp) dot(0, 0, 4.5, "#fff");
    }
    x.restore();
  });
  ID.forEach((i) => { for (let t = 14; t > 0; t--) { x.globalAlpha = (14 - t) / 40; dot(lerp(pos, Math.max(0, n - t), i * 2), lerp(pos, Math.max(0, n - t), i * 2 + 1), RAD * (1 - t / 15), COL[i]); } });
  x.globalAlpha = 1;
  ID.forEach((i) => {
    const X = lerp(pos, n, i * 2), Y = lerp(pos, n, i * 2 + 1), PX = pos[Math.max(0, at0 - 6)][i * 2];
    dot(X + 2, Y + 5, RAD + 1.5, SH); dot(X, Y, RAD + 2, COL[i]); dot(X, Y, RAD - 1.5, "#fff");
    ic(i, X, Y, B === 2 ? 38 : 28, Math.max(-0.5, Math.min(0.5, (X - PX) * 0.03)));
  });
  return cam;
}
const flash = (a) => { if (a > 0) { x.fillStyle = `rgba(255,255,255,${a})`; x.fillRect(0, 0, 400, VH); } };
const q = JOB.question;
function frame(v) {
  const f = TL[v], n = f.n, cam = world(n);
  if (f.p === "win" || f.p === "end") {
    const t = n - win, g = (1 - 0.97 ** t) / 0.03;
    if (t < 190) conf.forEach((c) => { x.save(); x.translate(200 + Math.cos(c.a) * c.v * g, END - 160 + Math.sin(c.a) * c.v * g + 0.025 * t * t); x.rotate(c.r + t * 0.15); x.globalAlpha = Math.max(0, 1 - t / 190); x.fillStyle = c.c; x.fillRect(-5, -3, 10, 6); x.restore(); });
  }
  x.setTransform(K, 0, 0, K, 0, 0);
  if (f.p === "hook") {
    x.fillStyle = "rgba(20,24,48,0.22)"; x.fillRect(0, 0, 400, VH);
    const s = 1 + 0.05 * Math.sin(f.i * 0.25);
    scaled(200, 178, (f.i < 1 ? 1 : 0.85 + 0.15 * pop(f.i / 10)) * s, () => {
      tx("WHO", 0, -44, 86, "#fff", { line: 18 }); tx("WINS?", 0, 40, 86, "#FFD53D", { line: 18, max: 350 }); tx("منو يفوز؟", 0, 112, 40, "#fff", { line: 11, ar: true });
    });
    flash((f.i - HOOK + 8) / 8);
  } else if (f.p === "race" && n < GATE) {
    flash(1 - n / 10);
    tx(TH.special ? "2026 vs 2027" : `PICK YOUR ${TH.noun}!`, 200, 84, 40, INK, { max: 360 }); tx(TH.ar, 200, 130, 30, "#E8384F", { ar: true, max: 340 });
    ID.forEach((i) => { const X = pos[0][i * 2]; tx(TH.teams[i][0], X, 182 + (B > 2 && [...ID].sort((a, b) => pos[0][a * 2] - pos[0][b * 2]).indexOf(i) % 2 ? 14 : 0), B === 2 ? 26 : 13, COL[i], { max: B === 2 ? 120 : 96, line: 4, lc: "#fff" }); });
    const c = GATE / 3, u = (n % c) / c;
    tx(String(Math.max(1, 3 - Math.floor(n / c))), 200, 440, 150 * (1.25 - 0.25 * Math.min(1, u * 4)), INK, { line: 14, lc: "#fff" });
  } else if (f.p === "race") {
    if (n < GATE + 30) scaled(200, 400, pop((n - GATE) / 8), () => tx("GO!", 0, 0, 110, "#12A150", { line: 16, lc: "#fff" }));
    const ys = ID.map((i) => lerp(pos, n, i * 2 + 1)), o = [...ID].sort((a, b) => ys[b] - ys[a]).slice(0, Math.min(3, B)), cw = 376 / o.length;
    box(12, 52, 376, 44, 22, "rgba(28,35,64,0.9)");
    o.forEach((b, i) => { const X = 12 + i * cw; dot(X + 24, 74, 16, COL[b]); dot(X + 24, 74, 13.5, "#fff"); ic(b, X + 24, 74, 22); tx(TH.teams[b][0], X + 44, 75, 15, "#fff", { align: "left", max: cw - 54 }); });
    box(12, 102, 376, 6, 3, "rgba(28,35,64,0.2)"); box(12, 102, Math.max(8, 376 * Math.min(1, (Math.max(...ys) - 220) / (END - 220))), 6, 3, COL[o[0]]);
    const L = leads.find((l) => n >= l.n && n < l.n + 62);
    if (L) scaled(200, 146, pop((n - L.n) / 9), () => { box(-125, -20, 250, 40, 20, COL[L.b]); tx(`${TH.teams[L.b][0]} LEADS!`, 0, 1, 20, "#fff", { max: 226 }); });
    if (n > win - 75) scaled(200, 160, pop((n - win + 75) / 9) * (1 + 0.04 * Math.sin(v * 0.4)), () => tx("FINISH!", 0, 0, 58, "#FFD53D", { line: 14 }));
  } else if (f.p === "win") {
    if (f.i < 6) flash(0.6 - f.i / 10);
    const b = order[0];
    scaled(200, 215, pop(f.i / 12), () => {
      box(-176, -132, 352, 264, 34, "#fff"); box(-168, -124, 336, 248, 28, COL[b]);
      dot(0, -58, 56, "#fff"); ic(b, 0, -58, 88); tx(TH.teams[b][0] + (TH.special ? " WINS!" : ""), 0, 34, 52, "#fff", { max: 310 });
      tx(`الفائز: ${TH.teams[b][1]}`, 0, 86, 27, "#fff", { ar: true, max: 300 });
    });
  } else {
    x.fillStyle = `rgba(28,32,70,${Math.min(0.93, f.i / 12)})`; x.fillRect(0, 0, 400, VH);
    conf.slice(0, 60).forEach((c) => { x.save(); x.translate(c.x, (c.y + f.i * c.s) % VH); x.rotate(c.r + f.i * 0.06); x.globalAlpha = 0.55; x.fillStyle = c.c; x.fillRect(-4, -2.5, 8, 5); x.restore(); });
    if (TH.special) {
      tx("HAPPY NEW YEAR!", 200, 130, 42, "#FFD53D", { max: 350 }); tx("كل عام وإنتو بخير", 200, 180, 30, "#fff", { ar: true });
      dot(200, 285, 72, COL[order[0]]); dot(200, 285, 64, "#fff"); ic(order[0], 200, 285, 122);
    } else {
      tx(JOB.round === JOB.rounds ? "FINAL TABLE!" : "LEAGUE TABLE", 200, 92, 36, "#fff"); tx(`SEASON ${JOB.season}  ·  RACE ${JOB.round}/${JOB.rounds}`, 200, 124, 16, "#B9C2F0");
      const u = Math.max(0, Math.min(1, (f.i - 25) / 45)), e = u * u * (3 - 2 * u);
      const rank = (p) => { const o = [...ID].sort((a, b) => p[b] - p[a] || a - b); return ID.map((i) => o.indexOf(i)); }, r0 = rank(before), r1 = rank(after);
      ID.forEach((i) => {
        const Y = 164 + (r0[i] + (r1[i] - r0[i]) * e) * 44;
        box(28, Y - 19, 344, 38, 12, LEAGUE[i][1]); dot(52, Y, 15, "#fff"); ic(i, 52, Y, 23);
        tx(LEAGUE[i][0], 78, Y + 1, 20, "#fff", { align: "left" }); tx(`+${gained[i]}`, 278, Y + 1, 16, "rgba(255,255,255,0.85)", { align: "right" });
        tx(String(Math.round(before[i] + gained[i] * e)), 356, Y + 1, 22, "#fff", { align: "right" });
      });
    }
    const s = pop((f.i - 10) / 12) * (1 + 0.03 * Math.sin(f.i * 0.16));
    scaled(200, 478, s, () => {
      box(-180, -48, 360, 96, 26, "#FFD53D"); tx(q[0], 0, -16, 27, INK, { max: 332 }); tx(q[1], 0, 22, 25, INK, { ar: true, max: 320 });
    });
    scaled(200, 556, pop((f.i - 40) / 12), () => tx("COMMENT NOW!  ·  اكتب بالتعليقات", 0, 0, 20, "#fff", { max: 330 }));
  }
}

// ---- sound: made here, so there is no copyright problem. Key, speed and melody change with the seed.
const SR = 44100, au = new Float32Array(Math.ceil((N / FPS) * SR)), hz = (m) => 440 * 2 ** ((m - 69) / 12), nr = rng(7), mr = rng(JOB.seed);
const note = (t, f, d, g, sq = 0) => { const a = Math.floor(t * SR), l = Math.floor(d * SR); for (let i = 0; i < l && a + i < au.length; i++) { const u = i / SR, w = Math.sin(6.2832 * f * u); au[a + i] += g * Math.min(1, i / 60) * Math.exp((-5 * u) / d) * (w + 0.3 * Math.sin(12.5664 * f * u) + sq * Math.sign(w)); } };
const noise = (t, d, g, up) => { const a = Math.floor(t * SR), l = Math.floor(d * SR); let y = 0; for (let i = 0; i < l && a + i < au.length; i++) { y += ((nr() * 2 - 1) - y) * (up ? 0.05 + (0.5 * i) / l : 0.7); au[a + i] += g * y * (up ? i / l : Math.exp((-6 * i) / l)); } };
const BT = 60 / (122 + Math.floor(mr() * 14)), KEY = Math.floor(mr() * 7) - 3, CH = [[45, 41, 48, 43], [45, 48, 43, 41], [48, 43, 45, 41], [45, 45, 41, 43]][Math.floor(mr() * 4)];
const PENTA = [0, 3, 5, 7, 10, 12], ARP = Array.from({ length: 8 }, () => PENTA[Math.floor(mr() * 6)]), t1 = RACE0 / FPS, tg = t1 + GATE / FPS, tw = vt(win), te = END0 / FPS;
for (let b = 0; b * BT < N / FPS; b++) {
  const t = b * BT, a = Math.floor(t * SR), quiet = t > t1 && t < tg, root = CH[Math.floor(b / 4) % 4] + KEY;
  if (!quiet) for (let i = 0; i < 9000 && a + i < au.length; i++) { const u = i / SR; au[a + i] += 0.32 * Math.exp(-22 * u) * Math.sin(6.2832 * (48 * u + 5 * (1 - Math.exp(-30 * u)))); }
  if (!quiet && b % 2) noise(t, 0.12, 0.16);
  noise(t + BT / 2, 0.05, 0.09);
  note(t, hz(root), 0.4, 0.15); note(t + BT / 2, hz(root + 12), 0.2, 0.08);
  if (!quiet) for (let k = 0; k < 2; k++) note(t + (k * BT) / 2, hz(57 + KEY + ARP[(b * 2 + k) % 8]), 0.16, 0.035, 0.4);
}
noise(t1 - 0.9, 0.9, 0.5, true);
[0, 1, 2].forEach((i) => note(t1 + (i * GATE) / 3 / FPS, 660, 0.25, 0.3)); note(tg, 1320, 0.5, 0.35);
let lastHit = -1;
const ping = (t, h) => { if (t - lastHit < 0.04) return; lastHit = t; note(t, hz(64 + [0, 2, 4, 7, 9][Math.floor(Math.abs(h.x) / 50) % 5] + 12 * Math.min(1, Math.floor((h.y / END) * 2))), 0.28, Math.min(0.24, 0.03 * h.v)); };
hits.filter((h) => h.n >= TL[0].n && h.n < win - 34).forEach((h) => ping((h.n - TL[0].n) / FPS, h));
lastHit = -1; hits.filter((h) => h.n >= GATE && h.n < win + 125).forEach((h) => ping(vt(h.n), h));
leads.forEach((l) => { note(vt(l.n), 880, 0.15, 0.14); note(vt(l.n) + 0.08, 1175, 0.2, 0.14); });
noise(tw - 1.1, 1.1, 0.35, true);
[72, 76, 79, 84, 88, 91].forEach((m, i) => note(tw + i * 0.09, hz(m), 0.9, 0.24));
[79, 84, 88].forEach((m, i) => note(te + 0.15 + i * 0.1, hz(m), 0.5, 0.18));
const pcm = Buffer.alloc(au.length * 2);
for (let i = 0; i < au.length; i++) pcm.writeInt16LE(Math.round(Math.tanh(au[i]) * 32000), i * 2);
fs.writeFileSync("audio.raw", pcm);

(async () => {
  if (process.env.STILLS) { for (const s of process.env.STILLS.split(",")) { const v = Math.min(N - 1, Math.round(s * N)); frame(v); fs.writeFileSync(`still-${s}.png`, C.toBuffer("image/png")); } return; }
  const args = `-v error -y -f rawvideo -pix_fmt rgba -s ${W}x${H} -r ${FPS} -i - -f s16le -ar 44100 -ac 1 -i audio.raw -af loudnorm=I=-14:TP=-1.5:LRA=9 -ar 44100 -c:v libx264 -preset veryfast -crf 19 -pix_fmt yuv420p -c:a aac -b:a 192k -movflags +faststart -shortest race.mp4`.split(" ");
  const ff = spawn("ffmpeg", args, { stdio: ["pipe", "inherit", "inherit"] });
  const done = new Promise((ok, no) => ff.on("close", (c) => (c ? no(new Error("ffmpeg " + c)) : ok())));
  for (let v = 0; v < N; v++) {
    frame(v);
    const d = x.getImageData(0, 0, W, H).data;
    if (!ff.stdin.write(Buffer.from(d.buffer, d.byteOffset, d.byteLength))) await new Promise((r) => ff.stdin.once("drain", r));
  }
  ff.stdin.end(); await done;
  fs.writeFileSync("result.json", JSON.stringify({
    date: JOB.date, theme: TH.id, special: !!TH.special, season: JOB.season, round: JOB.round, track: best.T.seed, race: best.s, blocks: names,
    order: order.map((i) => TH.teams[i][0]), before, gained, after, icons, racers: B, seconds: +(N / FPS).toFixed(2), hookSeconds: HOOK / FPS, raceSeconds: +best.sec.toFixed(1), leadChanges: best.changes, finalGap: Math.round(best.gap),
    questionAt: +(END0 / FPS).toFixed(2),
  }));
  console.log("VIDEO_OK", (N / FPS).toFixed(1), "seconds, winner", TH.teams[order[0]][0]);
})().catch((e) => { console.error(e); process.exit(1); });
