// Makes one knockout marble race. Input: job.json (see daily.py). Output: race.mp4 and result.json in the current folder.
// The race is a real physics simulation. The code picks the most exciting race and never looks at who wins.
const { Engine, Bodies, Body, Composite, Events } = require("matter-js");
const { createCanvas, GlobalFonts, loadImage } = require("@napi-rs/canvas");
const { spawn } = require("child_process");
const fs = require("fs");
if (!GlobalFonts.registerFromPath("bold.ttf", "Race")) { console.error("FONT MISSING"); process.exit(1); }

const JOB = JSON.parse(fs.readFileSync("job.json", "utf8")), TH = JOB.theme;
const W = 1080, H = 1920, K = 2.7, VH = H / K, WW = 400, FPS = 60, GATE = 96, INK = "#0D1030", GOLD = "#FFD53D";
// The owner's fixed rule: no flag with the name of God or a religious text, anywhere. Such a country is a plain ball: "text:IRAQ".
const NO_FLAG = ["iq", "sa", "ir", "af", "bn", "sv", "do"];
for (const t of TH.teams) if (NO_FLAG.includes(t[3])) throw new Error("FORBIDDEN FLAG " + t[3]);
const T = TH.teams, B = T.length, ID = [...Array(B).keys()], RAD = B > 6 ? 16 : 20, COL = T.map((t) => t[4]);
const KEEP = TH.keep || []; // how many stay after each knockout line
const rng = (a) => () => { a |= 0; a = (a + 0x6d2b79f5) | 0; let t = Math.imul(a ^ (a >>> 15), 1 | a); t = (t + Math.imul(t ^ (t >>> 7), 61 | t)) ^ t; return ((t ^ (t >>> 14)) >>> 0) / 4294967296; };
const shuffle = (a, R) => { for (let i = a.length - 1; i > 0; i--) { const j = Math.floor(R() * (i + 1)); [a[i], a[j]] = [a[j], a[i]]; } return a; };

// ---- track: a new one every time, with a closed gate at every knockout line
const NEON = [["#35E0FF", "#FF5FD2", "#FFD53D"], ["#6CFF8E", "#35B8FF", "#FF8A3D"], ["#B78CFF", "#3DF5D0", "#FF6B8B"], ["#FF9F43", "#5CE1FF", "#C6FF4A"]];
const SKY = [[["#1B1F5E", "#3A1C71"], ["#0F3057", "#0B6E6E"], ["#5B1647", "#A3243B"]], [["#0B2B5B", "#1D5C96"], ["#3D1766", "#8A2387"], ["#6A1B1B", "#B5541C"]], [["#10214F", "#4A2A8C"], ["#143D3A", "#1F7A56"], ["#4B134F", "#C2325A"]]];
function track(seed) {
  const R = rng(seed), OBS = [], CUT = [], names = [], nc = NEON[Math.floor(R() * 4)], sky = SKY[Math.floor(R() * 3)];
  const pick = (a, b) => a + R() * (b - a);
  const bar = (x, y, w, h, a, o = {}) => OBS.push({ x, y, w, h, a, c: nc[0], sp: 0, ...o });
  const peg = (x, y, r, o = {}) => OBS.push({ x, y, r, c: nc[0], ...o });
  bar(200, 250, 400, 12, 0, { c: "#FF3B5C", gate: 0 });
  let y = 350;
  const blocks = {
    pegs() { const n = Math.round(pick(3, 5)), r = pick(8, 10); for (let q = 0; q < n; q++) for (let i = 0; i < (q % 2 ? 5 : 6); i++) peg((q % 2 ? 70 : 32) + i * 67, y + q * 66, r); y += n * 66 + 20; },
    spinners() { const s = pick(0.04, 0.065); bar(105, y + 70, 130, 14, 0, { sp: s, c: nc[1] }); bar(295, y + 70, 130, 14, 0, { sp: -s, c: nc[1] }); bar(200, y + 200, 130, 14, 0, { sp: R() < 0.5 ? s : -s, c: nc[1] }); y += 290; },
    bumpers() { const n = 3; for (let q = 0; q < n; q++) (q % 2 ? [70, 200, 330] : [135, 265]).forEach((X) => peg(X, y + 25 + q * 95, 22, { bounce: 1.1, c: nc[2] })); y += n * 95 + 25; },
    funnel() { const a = pick(0.5, 0.65); bar(75, y + 50, 190, 14, a); bar(325, y + 50, 190, 14, -a); bar(200, y + 190, 120, 14, 0, { sp: R() < 0.5 ? 0.07 : -0.07, c: nc[1] }); y += 275; },
    sliders() { const n = 3; for (let q = 0; q < n; q++) bar(200, y + 30 + q * 85, 150, 14, q % 2 ? -0.14 : 0.14, { mv: pick(85, 110) * (q % 2 ? -1 : 1), om: pick(0.028, 0.042), c: nc[1] }); y += n * 85 + 40; },
    dots() { const n = Math.round(pick(3, 5)); for (let q = 0; q < n; q++) for (let i = 0; i < (q % 2 ? 4 : 5); i++) peg((q % 2 ? 80 : 40) + i * 80, y + q * 72, 13); y += n * 72 + 15; },
    zigzag() { const s = R() < 0.5 ? 1 : -1; for (let i = 0; i < 2; i++) { const d = i % 2 ? -s : s; bar(d > 0 ? 140 : 260, y + 30 + i * 105, 280, 14, 0.27 * d); } y += 255; },
  };
  let bag = [], last = "";
  const stages = KEEP.length + 1, len = stages > 1 ? 560 : 2250;
  for (let k = 0; k < stages; k++) {
    const y0 = y; let first = true;
    while (y < y0 + len) {
      if (!bag.length) bag = shuffle(Object.keys(blocks), R);
      let b = bag.pop(); if (b === last) { if (!bag.length) continue; const c = bag.pop(); bag.push(b); b = c; }
      if (first && k === 0 && ["funnel", "zigzag", "sliders"].includes(b)) { bag.unshift(b); if (bag.every((q) => ["funnel", "zigzag", "sliders"].includes(q))) bag = []; continue; }
      blocks[b](); names.push(b); last = b; first = false;
    }
    if (k < stages - 1) { const line = y + 45, g = line + 78; CUT.push({ line, g, keep: KEEP[k] }); bar(200, g, 400, 12, 0, { c: "#FF3B5C", gate: k + 1 }); y = g + 95; }
  }
  return { seed, OBS, CUT, END: Math.round(y + 80), names, sky, nc };
}
const at = (o, n) => (o.mv ? o.x + o.mv * Math.sin(o.om * n) : o.x);

// ---- physics
function sim(TR, seed, full) {
  const { OBS, CUT, END } = TR, R = rng(seed), e = Engine.create(), pos = [], hits = [], order = [], out = Array(B).fill(0), open = [GATE], cuts = [], arrive = [];
  e.gravity.y = 0.7;
  const st = OBS.map((o, k) => {
    const b = o.r ? Bodies.circle(o.x, o.y, o.r, { isStatic: true, restitution: o.bounce || 0.75, friction: 0 })
      : Bodies.rectangle(o.x, o.y, o.w, o.h, { isStatic: true, angle: o.a, friction: 0.01, restitution: o.gate === undefined ? 0.35 : 0.1 });
    b.k = k; return b;
  });
  const wall = [-20, WW + 20].map((X) => Bodies.rectangle(X, END / 2, 40, END + 1200, { isStatic: true, friction: 0 }));
  wall.push(Bodies.rectangle(200, END + 170, 440, 40, { isStatic: true }));
  const slot = shuffle([...ID], R), gap = B === 2 ? 160 : 33, x0 = 200 - (gap * (B - 1)) / 2;
  const balls = ID.map((i) => { const b = Bodies.circle(x0 + slot[i] * gap, 243 - RAD, RAD, { restitution: 0.5, friction: 0.004, frictionAir: 0.006, density: 0.002 }); b.team = i; b.slow = 0; return b; });
  Composite.add(e.world, [...st, ...wall, ...balls]);
  let n = 0, win = -1, kicks = 0, cur = 0, safe = [], closest = [];
  Events.on(e, "collisionStart", (ev) => ev.pairs.forEach((q) => {
    const ball = q.bodyA.team !== undefined ? q.bodyA : q.bodyB, other = ball === q.bodyA ? q.bodyB : q.bodyA;
    if (ball.team !== undefined && other.k !== undefined && ball.speed > 2) hits.push({ n, k: other.k, v: ball.speed, x: ball.position.x, y: ball.position.y });
  }));
  for (n = 0; n < 60 * 60; n++) {
    OBS.forEach((o, k) => {
      if (o.gate !== undefined && open[o.gate] === n) Composite.remove(e.world, st[k]);
      if (o.sp) Body.setAngle(st[k], o.a + o.sp * n);
      if (o.mv) { const X = at(o, n); Body.setVelocity(st[k], { x: X - st[k].position.x, y: 0 }); Body.setPosition(st[k], { x: X, y: o.y }); }
    });
    if (n === GATE) balls.forEach((b) => Body.setVelocity(b, { x: (R() - 0.5) * 5, y: 1 }));
    Engine.update(e, 1000 / 60);
    const row = new Float32Array(B * 2), C0 = CUT[cur];
    balls.forEach((b, i) => {
      const p = b.position;
      if (!out[i]) {
        if (b.speed > 15) Body.setVelocity(b, { x: (b.velocity.x * 15) / b.speed, y: (b.velocity.y * 15) / b.speed });
        if (p.x < 8 || p.x > WW - 8) Body.setPosition(b, { x: Math.max(20, Math.min(WW - 20, p.x)), y: p.y });
        if (n > GATE && p.y < END && !safe.includes(i)) { b.slow = b.speed < 0.5 ? b.slow + 1 : 0; if (b.slow > 30) { Body.setVelocity(b, { x: (R() - 0.5) * 7, y: -3 }); b.slow = 0; kicks++; } }
        if (C0 && p.y > C0.line && !safe.includes(i) && safe.length < C0.keep) { safe.push(i); arrive.push({ n, i, c: cur }); }
        if (p.y > END && !order.includes(i)) { order.push(i); if (win < 0) win = n; }
      }
      row[i * 2] = p.x; row[i * 2 + 1] = p.y;
    });
    if (C0 && safe.length === C0.keep) {
      const lost = ID.filter((i) => !out[i] && !safe.includes(i)).sort((a, b) => row[b * 2 + 1] - row[a * 2 + 1]);
      closest.push(C0.line - row[lost[0] * 2 + 1]);
      lost.forEach((i) => { out[i] = n; Composite.remove(e.world, balls[i]); });
      cuts.push({ n, lost }); open[cur + 1] = n + 58; cur++; safe = [];
    }
    pos.push(row);
    if (win < 0 && n > GATE + 60 * 25) return null; // too long
    if (win > 0 && !full && n > win) break;
    if (win > 0 && n > win + 420) break;
  }
  if (win < 0) return null;
  const left = ID.filter((i) => !out[i] && !order.includes(i)).sort((a, b) => pos[pos.length - 1][b * 2 + 1] - pos[pos.length - 1][a * 2 + 1]);
  const rank = [...order, ...left, ...[...cuts].reverse().flatMap((c) => c.lost)];
  return { seed, pos, hits, order: rank, win, kicks, out, cuts, open, arrive, closest };
}
function rate(TR, r) {
  const sec = (r.win - GATE) / 60; let changes = 0, lead = -1, close = 0, count = 0;
  for (let n = GATE + 40; n <= r.win; n += 8) {
    const o = ID.filter((i) => !r.out[i] || r.out[i] > n).sort((a, b) => r.pos[n][b * 2 + 1] - r.pos[n][a * 2 + 1]);
    if (o[0] !== lead) { if (lead >= 0) changes++; lead = o[0]; }
    count++; if (r.pos[n][o[0] * 2 + 1] - r.pos[n][o[1] * 2 + 1] < 90) close++;
  }
  const alive = ID.filter((i) => !r.out[i]), ys = alive.map((i) => r.pos[r.win][i * 2 + 1]).sort((a, b) => b - a), end = ys[0] - ys[1];
  const tight = r.closest.reduce((a, c) => a + 7 * Math.max(0, 1 - c / 160), 0); // the first one out was nearly safe
  return { score: 0.8 * Math.min(changes, 14) + (8 * close) / count + tight + 14 * Math.max(0, 1 - end / 140) - 1.5 * Math.max(0, Math.abs(sec - 19) - 2.5) - 1.5 * r.kicks, sec, changes, gap: end };
}
let best = null, tried = 0;
const T0 = Date.now(), ban = new Set(JOB.usedTracks || []);
for (let t = 0; t < 60 && Date.now() - T0 < 240000; t++) {
  const ts = JOB.seed + t * 7919; if (ban.has(ts)) continue;
  const TR = track(ts); let bad = 0;
  for (let s = 0; s < 30; s++) {
    const r = sim(TR, ts + s + 1); if (!r) { if (++bad > 6 && bad > s * 0.8) break; continue; }
    tried++;
    const m = rate(TR, r); if (m.sec < 14 || m.sec > 23) continue;
    if (!best || m.score > best.score) best = { TR, s: ts + s + 1, ...m };
  }
}
if (!best) { console.error("NO_RACE"); process.exit(1); }
const { OBS, CUT, END, names, sky, nc } = best.TR, { pos, hits, order, win, out, cuts, open, arrive, closest } = sim(best.TR, best.s, true);
console.log("races tried", tried, "| score", best.score.toFixed(1), "| race seconds", best.sec.toFixed(1), "| lead changes", best.changes, "| final gap", Math.round(best.gap), "| knockout gaps", closest.map(Math.round).join(","), "| track", names.join("+"));

// ---- timeline: which moment of the race each video frame shows
const TL = [], HOOK = 114, END_LEN = 225;
const h0 = cuts.length ? cuts[0].n - 84 : win - HOOK - 34;
for (let i = 0; i < HOOK; i++) TL.push({ n: h0 + i, p: "hook", i });
const RACE0 = TL.length, slow = [...cuts.map((c) => [c.n - 14, c.n + 5]), [win - 26, win + 4]];
for (let n = 0; n < win + 4; n += slow.some((q) => n >= q[0] && n < q[1]) ? 0.42 : 1) TL.push({ n, p: "race" });
for (let i = 0; i < 135; i++) TL.push({ n: win + 4 + i, p: "win", i });
const END0 = TL.length;
for (let i = 0; i < END_LEN; i++) TL.push({ n: win + 139 + i, p: "end", i });
const N = TL.length;
const vt = (n) => { let a = RACE0, b = N - 1; while (a < b) { const m = (a + b) >> 1; if (TL[m].n < n) a = m + 1; else b = m; } return a / FPS; };

(async () => {
// ---- balls
let icons = 0;
const IMG = [];
for (const [i, t] of T.entries()) {
  const S = 512, c = createCanvas(S, S), g = c.getContext("2d");
  g.beginPath(); g.arc(S / 2, S / 2, S / 2, 0, 7); g.clip();
  if (t[3].startsWith("text:")) { g.fillStyle = COL[i]; g.fillRect(0, 0, S, S); g.fillStyle = "#fff"; g.textAlign = "center"; g.textBaseline = "middle"; const w = t[3].slice(5); g.font = "176px Race"; g.font = `${Math.floor(Math.min(176, (176 * S * 0.8) / g.measureText(w).width))}px Race`; g.fillText(w, S / 2, S / 2 + 12); }
  else { const im = await loadImage(`node_modules/flag-icons/flags/1x1/${t[3]}.svg`); if (!im.width) throw new Error("FLAG " + t[3]); g.drawImage(im, 0, 0, S, S); }
  const sh = g.createRadialGradient(S * 0.36, S * 0.28, S * 0.05, S / 2, S / 2, S / 2);
  sh.addColorStop(0, "rgba(255,255,255,0.45)"); sh.addColorStop(0.35, "rgba(255,255,255,0.05)"); sh.addColorStop(0.75, "rgba(0,0,0,0)"); sh.addColorStop(1, "rgba(0,0,20,0.42)");
  g.fillStyle = sh; g.fillRect(0, 0, S, S); IMG.push(c); icons++;
}
// ---- drawing
const C = createCanvas(W, H), x = C.getContext("2d");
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
const cr = rng(99), conf = Array.from({ length: 170 }, (_, i) => ({ a: cr() * 6.28, v: 3 + cr() * 8, c: [...nc, GOLD, "#fff"][i % 5], r: cr() * 6, x: cr() * 400, y: cr() * 700, s: 1 + cr() * 1.6 }));

const ball = (i, X, Y, r, tilt = 0) => { dot(X, Y, r * 1.1, "#fff"); ic(i, X, Y, r * 2, tilt); };
const crown = (X, Y, s) => { x.fillStyle = GOLD; x.strokeStyle = INK; x.lineWidth = s * 0.09; x.lineJoin = "round"; x.beginPath(); [[-0.5, 0.35], [-0.6, -0.3], [-0.25, 0], [0, -0.45], [0.25, 0], [0.6, -0.3], [0.5, 0.35]].forEach((q, k) => x[k ? "lineTo" : "moveTo"](X + q[0] * s, Y + q[1] * s)); x.closePath(); x.stroke(); x.fill(); };
const alive = (i, n) => !out[i] || n < out[i];
const stage = (n) => cuts.filter((c, k) => n >= open[k + 1]).length;
const cams = new Float32Array(pos.length);
{ let c = 0; for (let n = 0; n < pos.length; n++) {
  const k = stage(n), m = Math.max(...ID.filter((i) => alive(i, n)).map((i) => pos[n][i * 2 + 1]));
  const to = CUT[k] && m > CUT[k].line - 60 ? CUT[k].g - VH * 0.74 : Math.min(m - VH * 0.56, END + 130 - VH);
  c += (Math.max(0, to) - c) * 0.09; cams[n] = c; } }
const lerp = (arr, n, k) => { const a = Math.max(0, Math.min(arr.length - 1, Math.floor(n))), b = Math.min(arr.length - 1, a + 1), f = Math.max(0, Math.min(1, n - a)); return k === undefined ? arr[a] + (arr[b] - arr[a]) * f : arr[a][k] + (arr[b][k] - arr[a][k]) * f; };
const glowbar = (o, g) => { x.globalAlpha = 0.22 + 0.3 * g; box(-o.w / 2 - 6, -o.h / 2 - 6, o.w + 12, o.h + 12, o.h / 2 + 6, o.c); x.globalAlpha = 1; box(-o.w / 2, -o.h / 2, o.w, o.h, o.h / 2, o.c); box(-o.w / 2 + 5, -o.h / 2 + 2, o.w - 10, o.h * 0.28, 2, "rgba(255,255,255,0.6)"); };
const stars = Array.from({ length: 60 }, () => [cr() * 400, cr() * 900, 0.6 + cr() * 1.6, 0.15 + cr() * 0.5]);

function world(n) {
  const cam = lerp(cams, n), glow = {}, boom = cuts.find((c) => n >= c.n && n < c.n + 34), sk = boom ? (1 - (n - boom.n) / 34) * 7 : 0;
  for (let h = hits.length - 1; h >= 0; h--) { if (hits[h].n > n) continue; if (n - hits[h].n > 14) break; if (glow[hits[h].k] === undefined) glow[hits[h].k] = 1 - (n - hits[h].n) * 0.07; }
  const k0 = Math.min(2, stage(n)), bg = x.createLinearGradient(0, 0, 0, H);
  bg.addColorStop(0, sky[k0][0]); bg.addColorStop(1, sky[k0][1]); x.setTransform(1, 0, 0, 1, 0, 0); x.fillStyle = bg; x.fillRect(0, 0, W, H);
  x.setTransform(K, 0, 0, K, 0, 0);
  stars.forEach((s) => dot(s[0], (((s[1] - cam * 0.35) % 900) + 900) % 900, s[2], `rgba(255,255,255,${s[3]})`));
  x.setTransform(K, 0, 0, K, sk * K * Math.sin(n * 2.1), (-cam + sk * Math.cos(n * 2.7)) * K);
  CUT.forEach((c, k) => {
    if (c.g < cam - 60 || c.line > cam + VH + 60) return;
    const done = cuts[k] && n >= cuts[k].n;
    x.fillStyle = done ? "rgba(80,255,150,0.28)" : `rgba(80,255,150,${0.13 + 0.05 * Math.sin(n * 0.2)})`; x.fillRect(0, c.line, 400, c.g - c.line);
    for (let q = 0; q < 14; q++) { x.fillStyle = q % 2 ? "#6CFF8E" : "#fff"; x.fillRect(q * 30 - 10, c.line - 2, 20, 4); }
  });
  for (let a = 0; a < 20; a++) for (let b = 0; b < 2; b++) { x.fillStyle = (a + b) % 2 ? "#fff" : INK; x.fillRect(a * 20, END - 6 + b * 20, 20, 20); }
  OBS.forEach((o, k) => {
    if ((o.gate !== undefined && n >= (open[o.gate] || 1e9)) || o.y < cam - 160 || o.y > cam + VH + 160) return;
    const g = glow[k] || 0;
    x.save(); x.translate(at(o, n), o.y);
    if (o.r) { const r = o.r * (1 + g * (o.bounce ? 0.25 : 0.35)); x.globalAlpha = 0.2 + 0.4 * g; dot(0, 0, r + 6, o.c); x.globalAlpha = 1; dot(0, 0, r, o.c); if (!o.bounce) dot(-r * 0.25, -r * 0.3, r * 0.35, "rgba(255,255,255,0.75)"); else { dot(0, 0, r * 0.55, "#fff"); dot(0, 0, r * 0.4, o.c); } }
    else { x.rotate(o.a + (o.sp || 0) * n); glowbar(o, g); if (o.sp) dot(0, 0, 4.5, "#fff"); }
    x.restore();
  });
  const live = ID.filter((i) => alive(i, n));
  live.forEach((i) => { for (let t = 12; t > 0; t--) { x.globalAlpha = (12 - t) / 30; dot(lerp(pos, Math.max(0, n - t), i * 2), lerp(pos, Math.max(0, n - t), i * 2 + 1), RAD * (1 - t / 14), COL[i]); } });
  x.globalAlpha = 1;
  live.forEach((i) => { const X = lerp(pos, n, i * 2), PX = pos[Math.max(0, Math.floor(n) - 6)][i * 2]; ball(i, X, lerp(pos, n, i * 2 + 1), RAD - 1, Math.max(-0.4, Math.min(0.4, (X - PX) * 0.03))); });
  if (n > GATE + 40 && n < win) { const l = live.reduce((a, b) => (lerp(pos, n, b * 2 + 1) > lerp(pos, n, a * 2 + 1) ? b : a)); if (stage(n) === CUT.length) crown(lerp(pos, n, l * 2), lerp(pos, n, l * 2 + 1) - RAD - 11, 19); }
  // the ones that are out: the ball fades away in a puff of its own colour, the flag itself is not broken
  cuts.forEach((c) => { const t = n - c.n; if (t < 0 || t > 50) return; c.lost.forEach((i) => {
    const X = pos[c.n][i * 2], Y = Math.max(cam + 150, pos[c.n][i * 2 + 1]);
    x.globalAlpha = Math.max(0, 1 - t / 16); ball(i, X, Y, RAD * (1 + t * 0.03)); x.globalAlpha = Math.max(0, 0.9 - t / 40);
    x.strokeStyle = COL[i]; x.lineWidth = 5; x.beginPath(); x.arc(X, Y, 12 + t * 2.6, 0, 7); x.stroke();
    for (let q = 0; q < 14; q++) { const a = q * 0.449 + i, v = (1 - 0.92 ** t) * (45 + ((q * 37) % 50)); dot(X + Math.cos(a) * v, Y + Math.sin(a) * v + t * t * 0.02, Math.max(0, 5.5 - t * 0.11), q % 3 ? COL[i] : "#fff"); }
    x.globalAlpha = 1; }); });
}
const flash = (a) => { if (a > 0) { x.fillStyle = `rgba(255,255,255,${a})`; x.fillRect(0, 0, 400, VH); } };
const big = { line: 12, lc: INK }, q = JOB.question;
function board(n) { // small row of all racers: grey = out, green ring = safe
  if (B < 6) return;
  const k = stage(n), safe = arrive.filter((a) => a.c === k && a.n <= n).map((a) => a.i), s = 372 / B;
  box(8, 50, 384, 42, 21, "rgba(8,10,34,0.78)");
  ID.forEach((i) => { const X = 14 + s * (i + 0.5); if (alive(i, n)) { if (safe.includes(i)) dot(X, 71, 14.5, "#4DFF88"); ball(i, X, 71, 11.5); } else { x.globalAlpha = 0.28; ball(i, X, 71, 10); x.globalAlpha = 1; tx("×", X, 71, 26, "#FF3B5C"); } });
}
function frame(v) {
  const f = TL[v], n = f.n; world(n);
  if (f.p === "win") { const t = n - win, g = (1 - 0.97 ** t) / 0.03; x.setTransform(K, 0, 0, K, 0, 0); conf.forEach((c) => { x.save(); x.translate(200 + Math.cos(c.a) * c.v * g, 330 + Math.sin(c.a) * c.v * g + 0.025 * t * t); x.rotate(c.r + t * 0.15); x.fillStyle = c.c; x.fillRect(-5, -3, 10, 6); x.restore(); }); }
  x.setTransform(K, 0, 0, K, 0, 0);
  const c = cuts.find((q) => n >= q.n && n < q.n + 58);
  if (f.p === "hook") {
    if (c) flash(0.55 - (n - c.n) / 12);
    const s = 1 + 0.04 * Math.sin(f.i * 0.25);
    scaled(200, 150, s, () => { tx("WHO", 0, -34, 80, "#fff", { line: 18 }); tx("WINS?", 0, 44, 88, GOLD, { line: 18, max: 350 }); });
    tx("منو يفوز؟", 200, 262, 40, "#fff", { line: 11, ar: true, lc: INK });
    flash((f.i - HOOK + 8) / 8);
  } else if (f.p === "race" && n < GATE) {
    flash(1 - n / 10);
    tx(TH.top, 200, 78, 46, "#fff", { max: 366, ...big }); tx(TH.sub, 200, 124, 27, GOLD, { max: 340, line: 8, lc: INK }); tx(TH.ar, 200, 160, 26, "#fff", { ar: true, max: 340, line: 8, lc: INK });
    if (B > 6) ID.forEach((i) => tx(T[i][0], pos[0][i * 2], 199, 12.5, "#fff", { max: 31, line: 4, lc: INK }));
    const w = GATE / 3, u = (n % w) / w; tx(String(Math.max(1, 3 - Math.floor(n / w))), 200, 440, 150 * (1.25 - 0.25 * Math.min(1, u * 4)), "#fff", { line: 16, lc: INK });
  } else if (f.p === "race") {
    board(n);
    if (n < GATE + 30) scaled(200, 400, pop((n - GATE) / 8), () => tx("GO!", 0, 0, 120, "#4DFF88", { line: 18, lc: INK }));
    const k = stage(n);
    if (c) {
      flash(0.6 - (n - c.n) / 10);
      const left = B - cuts.filter((q) => n >= q.n).reduce((a, q) => a + q.lost.length, 0);
      scaled(200, 168, pop((n - c.n) / 9), () => { tx(`${c.lost.length} OUT!`, 0, -14, 62, "#FF4D6A", { line: 15, lc: INK }); tx(`${left} LEFT  ·  باقي ${left}`, 0, 34, 25, "#fff", { line: 8, lc: INK }); });
    } else if (CUT[k]) {
      const s = arrive.filter((a) => a.c === k && a.n <= n).length, hot = CUT[k].keep - s === 1;
      if (n > GATE + 30) scaled(200, 122, hot ? 1 + 0.07 * Math.sin(v * 0.5) : 1, () => tx(hot ? "1 PLACE LEFT!" : s ? `SAFE ${s}/${CUT[k].keep}` : `ONLY ${CUT[k].keep} SURVIVE!`, 0, 0, hot ? 34 : 27, hot ? "#FF4D6A" : s ? "#4DFF88" : "#fff", { ...big, line: 9 }));
    } else if (n > win - 80) scaled(200, 135, pop((n - win + 80) / 9) * (1 + 0.04 * Math.sin(v * 0.4)), () => tx("FINISH!", 0, 0, 60, GOLD, { line: 15 }));
    else if (KEEP.length) tx("FINAL!  ·  النهائي", 200, 122, 30, GOLD, { ...big, line: 9 });
  } else {
    const b = order[0], t = f.p === "win" ? f.i : 135 + f.i, dim = Math.min(0.72, t / 25);
    if (f.p === "win" && f.i < 6) flash(0.6 - f.i / 10);
    x.fillStyle = `rgba(10,12,40,${dim})`; x.fillRect(0, 0, 400, VH);
    x.save(); x.translate(200, 262); x.rotate(t * 0.008); x.globalAlpha = 0.16 * Math.min(1, t / 20);
    for (let k = 0; k < 14; k++) { x.rotate(6.2832 / 14); x.fillStyle = k % 2 ? GOLD : COL[b]; x.beginPath(); x.moveTo(0, 0); x.lineTo(-62, -560); x.lineTo(62, -560); x.fill(); } x.restore();
    conf.slice(0, 90).forEach((c) => { x.save(); x.translate(c.x, (c.y + t * c.s * 1.4) % VH); x.rotate(c.r + t * 0.06); x.globalAlpha = Math.min(0.9, t / 40); x.fillStyle = c.c; x.fillRect(-4, -2.5, 8, 5); x.restore(); });
    scaled(200, 262, pop(t / 14) * (1 + 0.02 * Math.sin(t * 0.12)), () => { dot(0, 0, 104, GOLD); ball(b, 0, 0, 90); crown(0, -122, 78); });
    scaled(200, 412, pop((t - 5) / 12), () => { tx(`${T[b][1]} WINS!`, 0, 0, 56, "#fff", { max: 366, line: 15 }); });
    scaled(200, 460, pop((t - 9) / 12), () => tx(`الفائز: ${T[b][2]}`, 0, 0, 30, GOLD, { ar: true, line: 9, max: 340 }));
    if (f.p === "end") scaled(200, 545, pop(f.i / 12) * (1 + 0.025 * Math.sin(f.i * 0.16)), () => { box(-182, -42, 364, 84, 24, GOLD); tx(q[0], 0, -14, 25, INK, { max: 336 }); tx(q[1], 0, 19, 23, INK, { ar: true, max: 326 }); });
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
const boom = (t) => { const a = Math.floor(t * SR); for (let i = 0; i < 30000 && a + i < au.length; i++) { const u = i / SR; au[a + i] += 0.75 * Math.exp(-6 * u) * Math.sin(6.2832 * (38 * u + 9 * (1 - Math.exp(-14 * u)))); } noise(t, 0.5, 0.7); };
let lastHit = -1;
const ping = (t, h) => { if (t - lastHit < 0.035) return; lastHit = t; note(t, hz(64 + [0, 2, 4, 7, 9][Math.floor(Math.abs(h.x) / 50) % 5] + 12 * Math.min(1, Math.floor((h.y / END) * 2))), 0.22, Math.min(0.2, 0.026 * h.v)); };
hits.filter((h) => h.n >= h0 && h.n < h0 + HOOK).forEach((h) => ping((h.n - h0) / FPS, h));
if (cuts.length) boom((cuts[0].n - h0) / FPS);
lastHit = -1; hits.filter((h) => h.n >= GATE && h.n < win + 100).forEach((h) => ping(vt(h.n), h));
arrive.forEach((a) => { const k = arrive.filter((b) => b.c === a.c && b.n < a.n).length; note(vt(a.n), hz(72 + 2 * k), 0.25, 0.22); });
cuts.forEach((c) => { noise(vt(c.n) - 0.7, 0.7, 0.3, true); boom(vt(c.n)); });
noise(tw - 1.1, 1.1, 0.35, true); boom(tw);
[72, 76, 79, 84, 88, 91].forEach((m, i) => note(tw + i * 0.09, hz(m), 0.9, 0.24));
[79, 84, 88].forEach((m, i) => note(te + 0.05 + i * 0.1, hz(m), 0.5, 0.18));
const pcm = Buffer.alloc(au.length * 2);
for (let i = 0; i < au.length; i++) pcm.writeInt16LE(Math.round(Math.tanh(au[i]) * 32000), i * 2);
fs.writeFileSync("audio.raw", pcm);

  if (process.env.STILLS) { for (const s of process.env.STILLS.split(",")) { const v = Math.min(N - 1, Math.round(s * N)); frame(v); fs.writeFileSync(`still-${s}.png`, C.toBuffer("image/png")); } return; }
  const args = `-v error -y -f rawvideo -pix_fmt rgba -s ${W}x${H} -r ${FPS} -i - -f s16le -ar 44100 -ac 1 -i audio.raw -af acompressor=threshold=0.12:ratio=4:attack=5:release=120:makeup=2,loudnorm=I=-14:TP=-1.5:LRA=9 -ar 44100 -c:v libx264 -preset veryfast -crf 19 -pix_fmt yuv420p -c:a aac -b:a 192k -movflags +faststart -shortest race.mp4`.split(" ");
  const ff = spawn("ffmpeg", args, { stdio: ["pipe", "inherit", "inherit"] });
  const done = new Promise((ok, no) => ff.on("close", (c) => (c ? no(new Error("ffmpeg " + c)) : ok())));
  for (let v = 0; v < N; v++) {
    frame(v);
    const d = x.getImageData(0, 0, W, H).data;
    if (!ff.stdin.write(Buffer.from(d.buffer, d.byteOffset, d.byteLength))) await new Promise((r) => ff.stdin.once("drain", r));
  }
  ff.stdin.end(); await done;
  fs.writeFileSync("result.json", JSON.stringify({
    date: JOB.date, theme: TH.id, track: best.TR.seed, race: best.s, blocks: names, order: order.map((i) => T[i][1]), knockouts: cuts.map((c) => c.lost.length),
    icons, flags: T.map((t) => t[3]), racers: B, seconds: +(N / FPS).toFixed(2), hookSeconds: HOOK / FPS, raceSeconds: +best.sec.toFixed(1), leadChanges: best.changes, finalGap: Math.round(best.gap), questionAt: +(END0 / FPS).toFixed(2),
  }));
  console.log("VIDEO_OK", (N / FPS).toFixed(1), "seconds, winner", T[order[0]][1]);
})().catch((e) => { console.error(e); process.exit(1); });
