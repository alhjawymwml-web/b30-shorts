// "Who has more?": one country against many. Every country is a ball with a face, as big as its real number, on a scale.
// Input job.json (see daily.py), output race.mp4 and result.json, like engine.js. A topic uses it with "engine": "duel".
// The numbers and their source stand in the topic. The side with the bigger sum wins, nothing is changed for the show.
const { Engine, Bodies, Body, Composite, Events } = require("matter-js");
const { createCanvas, GlobalFonts } = require("@napi-rs/canvas");
const { spawn } = require("child_process");
const fs = require("fs"), { skin, ball, INK } = require("./ball.js"), MAP = JSON.parse(fs.readFileSync("dots.json"));
if (!GlobalFonts.registerFromPath("bold.ttf", "Race")) { console.error("FONT MISSING"); process.exit(1); }
const JOB = JSON.parse(fs.readFileSync("job.json", "utf8")), TH = JOB.theme, W = 1080, H = 1920, FPS = 60, HZ = 240, GOLD = "#FFD53D";
const rng = (a) => () => { a |= 0; a = (a + 0x6d2b79f5) | 0; let t = Math.imul(a ^ (a >>> 15), 1 | a); t = (t + Math.imul(t ^ (t >>> 7), 61 | t)) ^ t; return ((t ^ (t >>> 14)) >>> 0) / 4294967296; };
const R = rng(JOB.seed), clamp = (v, a = 0, b = 1) => Math.max(a, Math.min(b, v)), mix = (a, b, k) => a + (b - a) * k, ease = (t) => { t = clamp(t); return t * t * (3 - 2 * t); };
const pop = (t) => { const z = clamp(t); return z * (1 + 0.35 * Math.sin(z * Math.PI)); };

// ---- the two sides: A stands on the scale from the start, B comes one by one
const sum = (l) => l.reduce((s, b) => s + b[2], 0), SA = sum(TH.a.balls), SB = sum(TH.b.balls), WIN = SA > SB ? 0 : 1, NB = TH.b.balls.length;
if (Math.abs(SA - SB) / Math.max(SA, SB) < 0.008) throw new Error("TOO CLOSE, the sources are not that exact");
const D = TH.dec ?? 1, num = (v) => v.toFixed(D).replace(/\B(?=(\d{3})+(?!\d))/g, ",") + (TH.unit || ""), CA = TH.a.color, CB = TH.b.color;
const TX = [254, 780], TW = 384, Y0 = 1130, AMP = 118, G = 3600, RMAX = 176, top1 = Math.max(...TH.a.balls.map((b) => b[2]), ...TH.b.balls.map((b) => b[2]));
const P = [...TH.a.balls.map((b) => ({ s: 0, b })), ...TH.b.balls.map((b) => ({ s: 1, b }))].map((p, i) => ({ ...p, i, name: p.b[0], flag: p.b[1], v: p.b[2], r: Math.max(40, RMAX * Math.sqrt(p.b[2] / top1)), hits: [] }));
const LA = P.filter((p) => !p.s), LB = P.filter((p) => p.s), last = LB[NB - 1];

// ---- the plan of the show (seconds)
const GAP = NB > 5 ? 1.55 : NB > 3 ? 1.95 : 2.2, ARC = 0.78;
LB.forEach((p, k) => { p.at = 0.72 + k * GAP + (k === NB - 1 && NB > 1 ? 0.55 : 0); });
const TV = last.at + 2.3, TEND = TV + 3.3;

// ---- physics: each tray has its own little world, and feels the moving of the scale
function box(side) {
  const e = Engine.create(); e.positionIterations = 10; e.velocityIterations = 8;
  const floor = Bodies.rectangle(0, 40, TW + 200, 80, { isStatic: true, friction: 0.8, restitution: 0.25 }), walls = [-1, 1].map((s) => Bodies.rectangle(s * (TW / 2 + 50), -900, 100, 2000, { isStatic: true, friction: 0.02, restitution: 0.3 }));
  Composite.add(e.world, [floor, ...walls]); return { e, walls, side, on: [] };
}
const BOX = [box(0), box(1)], EV = [], ROWS = [];
let b = -1, vb = 0, tgt = -1, done = 0, stop = 0;
const trayY = (s, v) => Y0 + (s ? 1 : -1) * AMP * v;
const put = (p, x, y, vy) => { const c = Bodies.circle(x, y, p.r, { restitution: 0.22, friction: 0.35, frictionAir: 0.002, density: 0.001 }); c.p = p; p.body = c; BOX[p.s].on.push(p); Composite.add(BOX[p.s].e.world, c); Body.setVelocity(c, { x: 0, y: vy }); };
LA.forEach((p, k) => put(p, (k - (LA.length - 1) / 2) * p.r * 2, -p.r, 0));
BOX.forEach((q) => Events.on(q.e, "collisionStart", (ev) => ev.pairs.forEach(({ bodyA, bodyB, collision }) => [bodyA, bodyB].forEach((c, k) => {
  const p = c.p, o = k ? bodyA : bodyB; if (!p) return;
  const v = Math.abs(c.velocity.y - (o.velocity ? o.velocity.y : 0)) * 60; if (v < 260) return;
  p.hits.push({ t: q.t, v });
  if (p.s === 1 && p.land === undefined && q.t > p.at - 0.4) { p.land = q.t; vb += 1.1 + 2.6 * Math.sqrt(p.v / SA); EV.push({ t: q.t, k: "land", p }); }
}))));
const HAND = -470; // the arc ends here above the tray, then real physics takes over
for (let n = 0; n <= TEND * HZ; n++) {
  const t = n / HZ, dt = 1 / HZ;
  LB.forEach((p) => { if (!p.body && t >= p.at - 0.2) { const x = clamp(NB === 1 ? 0 : (LB.indexOf(p) % 2 ? 1 : -1) * (TW / 2 - p.r) * 0.96, -(TW / 2 - p.r), TW / 2 - p.r); p.tx = x; put(p, x, HAND, 26); } });
  const got = LB.filter((p) => p.land !== undefined).reduce((s, p) => s + p.v, 0), q = got / SA;
  let k = 62, c = 5.2;
  if (t < TV) { tgt = got ? -((1 - Math.min(1, q)) ** 0.62) : -1; if (last.land !== undefined && t > last.land + 0.35) { const u = t - last.land - 0.35; tgt = 0.34 * Math.sin(u * 4.4) * Math.exp(-u * 0.35); k = 34; c = 4; } }
  else { tgt = WIN ? 1.25 : -1.25; k = 420; c = 7; }
  const v0 = vb; vb += (-k * (b - tgt) - c * vb) * dt; b += vb * dt;
  if (Math.abs(b) > 1) { const hard = Math.abs(vb) > 2.2; b = Math.sign(b); vb = -vb * 0.2; if (t > TV && !stop && hard) { stop = t; EV.push({ t, k: "boom" }); const lose = BOX[WIN ? 0 : 1]; Composite.remove(lose.e.world, lose.walls); lose.on.forEach((p, i) => { Body.setVelocity(p.body, { x: (R() - 0.5) * 9, y: -(62 + R() * 9) }); Body.setAngularVelocity(p.body, (R() - 0.5) * 0.5); p.gone = t; }); } }
  const acc = clamp(((vb - v0) / dt) * AMP, -9000, 9000);
  BOX.forEach((q, s) => { q.t = t; q.e.gravity.y = clamp((G + (s ? -acc : acc)) / 1000, 0.6, 9); Engine.update(q.e, 1000 / HZ); });
  const row = { b, x: [] }; P.forEach((p) => { if (p.body) row.x[p.i] = [p.body.position.x, p.body.position.y, p.body.angle]; }); ROWS.push(row);
}
if (!stop || LB.some((p) => p.land === undefined)) { console.error("NO_SHOW", stop, LB.map((p) => p.land)); process.exit(1); }

// ---- timeline: slow motion just before the last landing and right after the launch
let RS = 0; const TL = []; { let t = 0; while (t < TEND - 0.02) { TL.push(t); const s = t > last.land - 0.2 && t < last.land - 0.01 ? 0.3 : t > stop + 0.02 && t < stop + 0.16 ? 0.28 : 1; t += s / FPS; } }
while (TL.length % 60) TL.pop(); // whole beats of music, so the loop has no gap
const N = TL.length, T_ALL = TL[N - 1] + 1 / FPS, vt = (t) => { let a = 0, z = N - 1; while (a < z) { const m = (a + z) >> 1; if (TL[m] < t) a = m + 1; else z = m; } return a / FPS; };
const at = (t) => { const f = clamp(t * HZ, 0, ROWS.length - 1), a = Math.floor(f), z = Math.min(ROWS.length - 1, a + 1), k = f - a; return { b: mix(ROWS[a].b, ROWS[z].b, k), x: P.map((p) => { const u = ROWS[a].x[p.i], w = ROWS[z].x[p.i]; return u && w ? u.map((c, i) => mix(c, w[i], k)) : u || null; }) }; };

RS = vt(stop);
(async () => {
for (const p of P) p.img = await skin(p.flag, p.s ? CB : CA);
const crowdFlags = ["br", "jp", "mx", "ng", "eg", "ph", "tr", "kr", "ar", "in", "za", "ma", "vn", "ca", "es", "ke"].filter((f) => !P.some((p) => p.flag === f)).map((f) => [R(), f]).sort((a, b) => a[0] - b[0]).map((q) => q[1]), CROWD = [];
for (let i = 0; i < 11; i++) CROWD.push({ img: await skin(crowdFlags[i % crowdFlags.length]), x: 20 + i * 104 + R() * 26, y: 1815 + (i % 2) * 56, r: 74 + R() * 16, f: R() * 6, s: 0.8 + R() * 0.5 });
const C = createCanvas(W, H), x = C.getContext("2d");
const rbox = (g, X, Y, w, h, r, c, line) => { g.beginPath(); g.roundRect(X, Y, w, h, r); g.fillStyle = c; g.fill(); if (line) { g.lineWidth = line; g.strokeStyle = INK; g.stroke(); } };
const dot = (X, Y, r, c) => { x.fillStyle = c; x.beginPath(); x.arc(X, Y, Math.max(0, r), 0, 6.2832); x.fill(); };
const tx = (s, X, Y, z, c, o = {}) => { x.font = `${z}px Race`; const w = x.measureText(s).width, q = o.max && w > o.max ? o.max / w : 1; x.font = `${z * q}px Race`; x.textAlign = o.align || "center"; x.textBaseline = "middle"; if (o.line) { x.lineJoin = "round"; x.lineWidth = o.line; x.strokeStyle = o.lc || INK; x.strokeText(s, X, Y + (o.drop || 0)); if (o.drop) x.strokeText(s, X, Y); } x.fillStyle = c; x.fillText(s, X, Y); return Math.min(w, o.max || 1e9); };
const scaled = (X, Y, q, f, a = 0) => { if (q <= 0) return; x.save(); x.translate(X, Y); x.rotate(a); x.scale(q, q); f(); x.restore(); };
const crown = (X, Y, s, a = 0) => { x.save(); x.translate(X, Y); x.rotate(a); x.fillStyle = GOLD; x.strokeStyle = INK; x.lineWidth = Math.max(5, s * 0.09); x.lineJoin = "round"; x.beginPath(); [[-0.5, 0.35], [-0.62, -0.3], [-0.26, 0], [0, -0.48], [0.26, 0], [0.62, -0.3], [0.5, 0.35]].forEach((q, k) => x[k ? "lineTo" : "moveTo"](q[0] * s, q[1] * s)); x.closePath(); x.stroke(); x.fill(); x.fillStyle = "#FF4D6A"; x.beginPath(); x.arc(0, 0.12 * s, s * 0.09, 0, 7); x.fill(); x.restore(); };

// ---- still parts of the picture
const LOOK = [["#7B3FF2", "#3A1391", "#24085F"], ["#1C8DDB", "#0E4C9A", "#0A2A66"], ["#E2447F", "#8E1C63", "#4E0D48"], ["#12A594", "#0B5F6B", "#073A4B"], ["#F07F2E", "#B43A2A", "#651A2C"]][(TH.look ?? JOB.seed) % 5];
const BG = createCanvas(W, H), g = BG.getContext("2d"); { const q = g.createRadialGradient(540, 820, 60, 540, 900, 1250); q.addColorStop(0, LOOK[0]); q.addColorStop(0.55, LOOK[1]); q.addColorStop(1, LOOK[2]); g.fillStyle = q; g.fillRect(0, 0, W, H); }
const RAY = createCanvas(2600, 2600), rg = RAY.getContext("2d"); rg.translate(1300, 1300); rg.fillStyle = "rgba(255,255,255,0.055)"; for (let k = 0; k < 14; k++) { rg.rotate(6.2832 / 14); rg.beginPath(); rg.moveTo(0, 0); rg.lineTo(-150, -1300); rg.lineTo(150, -1300); rg.fill(); }
const MX = 10, MY = 455, DOTS = createCanvas(W, H), dg = DOTS.getContext("2d"); dg.fillStyle = "rgba(255,255,255,0.2)"; MAP.land.forEach(([X, Y]) => { dg.beginPath(); dg.arc(MX + X, MY + Y, 3.7, 0, 7); dg.fill(); });
const place = (p) => { const q = MAP.at[p.flag.startsWith("text:") ? p.b[3] : p.flag] || [540, 260]; return [MX + q[0], MY + q[1]]; };
const lit = (p) => (MAP.by[p.flag.startsWith("text:") ? p.b[3] : p.flag] || []).map((k) => MAP.land[k]);

// ---- where every ball is, and how it feels
const JUMP = (p) => p.at - 0.2 - ARC; // leaves the map
function where(p, t, S) {
  if (p.gone && t > p.gone && ROWS[Math.min(ROWS.length - 1, Math.floor(t * HZ))].x[p.i][1] < -1500) p.lost = 1;
  if (p === LB[0] && !WIN && t > stop + 1.4) { t -= T_ALL; if (t < JUMP(p)) return null; } else if (p.lost) return null;
  if (S.x[p.i] && p.body && (p.s === 0 || t >= p.at - 0.2)) { const [X, Y, a] = S.x[p.i]; if (p.gone && t > stop + 1.4) return null; return { X: TX[p.s] + X, Y: trayY(p.s, S.b) + Y, a, r: p.r }; }
  const u = (t - JUMP(p)) / ARC; if (u < 0) return null;
  const [mx, my] = place(p), ex = TX[1] + (p.tx || 0), ey = trayY(1, S.b) + HAND, v = 26 * 60 * ARC; // ends with the speed that physics starts with
  const hx = mix(mx, ex, ease(u)), h = (a, c, s0, s1) => { const q = u * u, w = q * u; return (2 * w - 3 * q + 1) * a + (w - 2 * q + u) * s0 + (-2 * w + 3 * q) * c + (w - q) * s1; };
  return { X: hx, Y: h(my, ey, -900, v), a: (1 - u) * 5 * (ex > mx ? -1 : 1), r: p.r * (0.16 + 0.84 * ease(u * 1.25)), air: 1 };
}
const squash = (p, t) => { const h = p.hits.filter((q) => q.t <= t).pop(); if (!h) return 0; const u = t - h.t; return clamp(h.v / 9000, 0, 0.26) * Math.exp(-u * 8) * Math.cos(u * 26); };
const landed = (t) => LB.filter((p) => p.land <= t), flying = (t) => LB.find((p) => t > JUMP(p) && t < p.land);
function mood(p, t) {
  const n = landed(t).length;
  if (t > stop) return p.s === WIN ? "happy" : "shock";
  if (t > last.land + 0.3) return t > TV - 0.5 || p.s === 0 ? "shock" : "worry";
  if (p.s === 0) { const f = n / NB; if (n && t < landed(t)[n - 1].land + 0.35) return n > NB / 2 ? "shock" : "calm"; return f < 0.3 ? (n && t < LB[0].land + 1.3 ? "happy" : "smug") : f < 0.6 ? "calm" : "worry"; }
  if (p.land === undefined || t < p.land + 0.1) return "shock";
  return t < p.land + 0.5 ? "angry" : n && landed(t)[n - 1] === p ? "worry" : "angry";
}
// ---- what they say: short, so everybody understands it
const SAY = [{ p: LA[0], a: -1, z: LB[0].land + 0.25, s: "BEAT ME!" }];
if (NB > 1) SAY.push({ p: LA[0], a: LB[0].land + 0.4, z: LB[0].land + 1.25, s: "HA HA!" });
LB.slice(0, -1).forEach((p, k) => { const m = LB[k + 1].name, final = k === NB - 2; SAY.push({ p, a: p.land + (k ? 0.45 : 0.75), z: JUMP(LB[k + 1]) + 0.35, s: final ? `${m}, HURRY!` : k ? `${m}!!` : `${m}, HELP!` }); });
if (NB > 2) SAY.push({ p: LA[0], a: LB[NB - 2].land + 0.5, z: last.land - 0.2, s: "UH-OH..." });
const hi = LB.reduce((a, q) => (ROWS[ROWS.length - 1].x[q.i][1] - q.r < ROWS[ROWS.length - 1].x[a.i][1] - a.r ? q : a));
SAY.push(WIN ? { p: hi, a: stop + 0.9, z: TEND + 1, s: "WE DID IT!" } : { p: LA[0], a: stop + 0.9, z: TEND + 1, s: "WHO'S NEXT?" });

function bubble(s, X, Y, r, q, end) {
  x.font = "46px Race"; const w = x.measureText(s).width + 56, h = 84, cx = clamp(X, w / 2 + 22, W - w / 2 - 22), cy = Math.max(end > 1.2 ? 690 : 505, Y - r - 82);
  scaled(cx, cy, q, () => { x.lineJoin = "round"; x.fillStyle = "#fff"; x.strokeStyle = INK; x.lineWidth = 12; const k = clamp(X - cx, -w / 2 + 40, w / 2 - 40); for (const stroke of [1, 0]) { x.beginPath(); x.roundRect(-w / 2, -h / 2, w, h, 34); x.moveTo(k - 20, h / 2 - 6); x.lineTo(k + 4, h / 2 + 34); x.lineTo(k + 24, h / 2 - 6); if (stroke) x.stroke(); else x.fill(); } tx(s, 0, 4, 46, INK); });
}
const DUST = []; EV.filter((e) => e.k === "land").forEach((e) => { for (let k = 0; k < 16; k++) DUST.push({ t: e.t, s: 1, x: (k % 2 ? 1 : -1) * (40 + R() * 150), vx: (k % 2 ? 1 : -1) * (150 + R() * 420), vy: -60 - R() * 260, r: 8 + R() * 20 }); });
const CONF = Array.from({ length: 190 }, (_, i) => ({ x: R() * W, y: -R() * 1500 - 40, v: 420 + R() * 520, w: R() * 6, s: 2 + R() * 5, c: [CA, CB, GOLD, "#fff", "#6CFF8E"][i % 5], q: 9 + R() * 13 }));

function frame(v) {
  const t = TL[v], S = at(t), rv = v / FPS, end = t < stop ? t - stop : rv - RS, ln = landed(t), got = ln.reduce((s, p) => s + (p === last && t < stop ? 0 : p.v * ease((t - (p === last ? stop : p.land)) / 0.42)), 0);
  const hit = EV.filter((e) => e.t <= t).pop(), since = hit ? t - hit.t : 9, force = hit ? (hit.k === "boom" ? 30 : 7 + 12 * Math.sqrt(hit.p.v / SA)) : 0, sh = force * Math.exp(-since * 9), ax = Math.sin(t * 71) * sh, ay = Math.cos(t * 83) * sh;
  const near = last.land !== undefined ? ease((t - last.land + 0.4) / 1.8) * (1 - ease(end / 0.25)) : 0, zoom = 1 + 0.1 * near;
  x.setTransform(1, 0, 0, 1, 0, 0); x.drawImage(BG, 0, 0); x.save(); x.translate(540, 860); x.rotate(rv * 0.05); x.drawImage(RAY, -1300, -1300); x.restore();
  x.save(); x.translate(517 + ax, 1000 + ay); x.scale(zoom, zoom); x.translate(-517, -1000);
  // the map: the country lights up, and its ball jumps out of it
  x.drawImage(DOTS, 0, 0);
  for (const p of P) { let on = p.s ? t - (JUMP(p) - 0.35) : 9; if (p === LB[0] && !WIN && t - T_ALL > JUMP(p) - 0.35) on = t - T_ALL - JUMP(p) + 0.35; else if (p.s && t > stop + 1.4 && !WIN) on = -1; if (on < 0) continue; const beat = p.s && on < 0.8 ? 1 + 0.9 * Math.abs(Math.sin(on * 14)) : 1; x.fillStyle = p.s ? CB : CA; const l = lit(p); (l.length ? l : [[place(p)[0] - MX, place(p)[1] - MY]]).forEach(([X, Y]) => { x.beginPath(); x.arc(MX + X, MY + Y, 5.4 * beat, 0, 7); x.fill(); }); if (p.s && on < 0.75) { x.strokeStyle = "#fff"; x.lineWidth = 6 * (1 - on / 0.75); x.beginPath(); x.arc(...place(p), 10 + on * 120, 0, 7); x.stroke(); } }
  // the scale
  const yl = trayY(0, S.b), yr = trayY(1, S.b), px = (TX[0] + TX[1]) / 2, py = Y0 + 104, dark = "#2A0F5E";
  x.lineCap = "round"; rbox(x, px - 32, py, 64, 400, 20, LOOK[0], 9); x.fillStyle = "rgba(255,255,255,0.16)"; x.fillRect(px - 21, py + 40, 12, 330);
  x.fillStyle = INK; x.beginPath(); x.roundRect(px - 216, 1566, 432, 56, 24); x.fill(); x.fillStyle = LOOK[0]; x.beginPath(); x.roundRect(px - 207, 1573, 414, 42, 18); x.fill();
  for (const [w, c] of [[50, INK], [32, "#FFB627"], [9, "#FFE18A"]]) { x.strokeStyle = c; x.lineWidth = w; x.beginPath(); x.moveTo(TX[0], yl + 104 - (w === 9 ? 7 : 0)); x.lineTo(TX[1], yr + 104 - (w === 9 ? 7 : 0)); x.stroke(); }
  [[TX[0], yl], [TX[1], yr]].forEach(([X, Y]) => { x.strokeStyle = INK; x.lineWidth = 46; x.beginPath(); x.moveTo(X, Y + 30); x.lineTo(X, Y + 100); x.stroke(); x.strokeStyle = "#FFB627"; x.lineWidth = 28; x.stroke(); });
  const face = t > stop + 0.08 ? 1 : 0, spin = clamp((t - stop) / 0.4); scaled(px, py, 1 + 0.25 * Math.exp(-Math.max(0, end) * 6) * face, () => { dot(0, 0, 58, INK); dot(0, 0, 49, GOLD); x.save(); x.scale(face ? Math.max(0.05, Math.abs(Math.cos(spin * Math.PI * 2))) : 1, 1); if (face) x.drawImage(P.find((p) => p.s === WIN).img, -41, -41, 82, 82); else { dot(0, 0, 41, "#fff"); tx("?", 0, 4, 64, INK); } x.restore(); });
  // the trays: back edge, balls, front edge
  const trays = [[TX[0], yl, CA], [TX[1], yr, CB]]; trays.forEach(([X, Y, c]) => rbox(x, X - TW / 2 - 18, Y - 26, TW + 36, 60, 28, dark, 9));
  const show = P.map((p) => ({ p, w: where(p, t, S) })).filter((q) => q.w && q.w.Y > -500 && q.w.Y < 2400);
  for (const { p, w } of show) {
    const fl = flying(t), tg = fl && fl !== p ? show.find((q) => q.p === fl) : null, eye = tg ? [clamp((tg.w.X - w.X) / 260, -1, 1), clamp((tg.w.Y - w.Y) / 320, -1, 1)] : p.s ? [-0.9, 0.15] : [0.9, 0.1], m = p.gone && t > p.gone ? "shock" : mood(p, t);
    if (w.air) { x.strokeStyle = "rgba(255,255,255,0.35)"; x.lineWidth = 9; for (const k of [-0.6, 0, 0.6]) { x.beginPath(); x.moveTo(w.X + k * w.r, w.Y - w.r * 1.15); x.lineTo(w.X + k * w.r, w.Y - w.r * (1.7 + 0.4 * Math.sin(t * 40 + k * 9))); x.stroke(); } }
    if (p.gone && t > p.gone) { x.strokeStyle = "rgba(255,255,255,0.5)"; x.lineWidth = 12; for (const k of [-0.6, 0, 0.6]) { x.beginPath(); x.moveTo(w.X + k * w.r, w.Y + w.r * 1.2); x.lineTo(w.X + k * w.r, w.Y + w.r * 2.6); x.stroke(); } }
    const lau = t > stop && p.s === WIN ? Math.abs(Math.sin((t - stop) * 9)) : 0;
    ball(x, p.img, w.X, w.Y - lau * 16, w.r, { mood: m, t: rv, look: eye, a: w.a, q: squash(p, t), seed: p.i * 1.3, up: p.s ? 0.17 : 0, talk: SAY.some((s) => s.p === p && t > s.a && t < Math.min(s.z, s.a + 0.5)) ? 0.35 + 0.35 * Math.sin(rv * 42) : 0 });
    if (p === LA[0] && !(p.gone && t > p.gone)) crown(w.X + w.r * 0.06, w.Y - w.r * (1.17 - squash(p, t)) - lau * 26 - 6, w.r * 0.62, 0.1 + 0.05 * Math.sin(rv * 5));
  }
  if (WIN && t > stop) { const p = LA[0], s = p.r * 0.62, u = t - stop, y0 = trayY(0, 1) - 2 * p.r - 20, y1 = yl - s * 0.42, T1 = Math.sqrt((2 * Math.max(1, y1 - y0)) / G), h = u < T1 ? y0 + (G * u * u) / 2 : y1 - 90 * Math.abs(Math.sin((u - T1) * 9)) * Math.exp(-(u - T1) * 5); crown(TX[0] + 10, Math.min(h, y1), s, 0.1 + Math.min(u, T1 + 0.35) * 0.35); }
  trays.forEach(([X, Y, c]) => { rbox(x, X - TW / 2 - 18, Y - 4, TW + 36, 46, 23, c, 9); x.fillStyle = "rgba(255,255,255,0.4)"; x.beginPath(); x.roundRect(X - TW / 2, Y + 4, TW, 9, 5); x.fill(); });
  for (const { p, w } of show) {
    if (p.s && !w.air && !(p.gone && t > p.gone)) { const q = clamp((t - p.land) / 0.16); if (t > p.land) scaled(w.X, w.Y + w.r * 0.74, pop(q), () => { const s = p === last && t < stop ? `${p.name}  ?` : p.name; tx(s, 0, 0, 34, "#fff", { line: 11, max: p.r * 2.25 }); }); }
  }
  DUST.forEach((d) => { const u = t - d.t; if (u < 0 || u > 0.55) return; x.globalAlpha = 0.75 * (1 - u / 0.55); dot(TX[1] + d.x + d.vx * u, yr - 14 + d.vy * u + 300 * u * u, d.r * (0.5 + u * 1.6), "#fff"); x.globalAlpha = 1; });
  // +83.5M flies up
  LB.forEach((p) => { const u = t - (p === last ? stop + 0.05 : p.land); if (u < 0 || u > 1.15 || (p === last && !WIN)) return; const Y = trayY(1, S.b) - 430 - 90 * ease(u / 0.5); x.globalAlpha = 1 - ease((u - 0.8) / 0.35); scaled(TX[1], Y, pop(u / 0.16), () => tx("+" + num(p.v), 0, 0, 84, "#7CFFB2", { line: 22 })); x.globalAlpha = 1; });
  x.restore();
  // the numbers under the trays
  [[TX[0], CA, TH.a.name, num(SA), 0], [TX[1], CB, TH.b.name, ln.length ? (last.land <= t && t < stop ? (NB > 1 ? num(sum(TH.b.balls.slice(0, -1))) + " + ?" : "?") : num(got)) : "0", 1]].forEach(([X, c, nm, val, s]) => {
    const bump = s && ln.length ? 1 + 0.16 * Math.exp(-Math.max(0, t - (t > stop ? stop : ln[ln.length - 1].land)) * 7) : 1, win = t > stop && s === WIN; scaled(X, 1452, bump, () => { rbox(x, -218, -78, 436, 156, 34, INK); rbox(x, -209, -69, 418, 138, 28, win ? GOLD : c); tx(nm, 0, -36, 36, win ? INK : "#fff", { max: 384 }); tx(val, 0, 24, 74, win ? INK : "#fff", { max: 390 }); }); });
  // confetti behind the words
  if (end > 0) CONF.forEach((c) => { const Y = c.y + c.v * end * 1.35; if (Y < -30 || Y > H + 30) return; x.save(); x.translate(c.x + Math.sin(end * 3 + c.w) * 26, Y); x.rotate(c.w + end * c.s); x.fillStyle = c.c; x.fillRect(-c.q, -c.q * 0.45, c.q * 2, c.q * 0.9); x.restore(); });
  // the people in front, seen from behind
  CROWD.forEach((c) => { const j = end > 0 ? 70 * Math.abs(Math.sin(end * 7 * c.s + c.f)) * Math.exp(-end * 0.35) : 9 * Math.abs(Math.sin(rv * Math.PI * 2 + (c.f > 3 ? 0.4 : 0))) + (hit ? 34 * Math.exp(-since * 5) * Math.abs(Math.sin(since * 12)) : 0); x.fillStyle = INK; x.beginPath(); x.arc(c.x, c.y - j, c.r + 6, 0, 7); x.fill(); x.drawImage(c.img, c.x - c.r, c.y - j - c.r, 2 * c.r, 2 * c.r); x.fillStyle = "rgba(22,6,60,0.5)"; x.beginPath(); x.arc(c.x, c.y - j, c.r + 1, 0, 7); x.fill(); });
  // words
  if (end < 0.05) {
    const inn = 1 + 0.035 * Math.exp(-rv * 5) * Math.sin(rv * 22); scaled(540, 160, inn, () => tx(TH.ask, 0, 0, 78, "#fff", { line: 22, drop: 7, max: 960 }));
    x.font = "88px Race"; const wa = x.measureText(TH.a.name).width, wv = 120, wb = x.measureText(TH.b.name).width, q = Math.min(1, 980 / (wa + wv + wb)), x0 = -(wa + wv + wb) / 2;
    scaled(540, 268, q * inn, () => { tx(TH.a.name, x0 + wa / 2, 0, 88, CA, { line: 24, lc: "#fff" }); tx(TH.a.name, x0 + wa / 2, 0, 88, CA); tx("VS", x0 + wa + wv / 2, 3, 50, GOLD, { line: 16 }); tx(TH.b.name, x0 + wa + wv + wb / 2, 0, 88, CB, { line: 24, lc: "#fff" }); });
    const need = SA - ln.reduce((s, p) => s + (p === last ? 0 : p.v), 0), n0 = ln.length ? ln[ln.length - 1].land : 0, sus = last.land <= t;
    if (ln.length) { const s = need <= 0 ? "ALREADY MORE!" : sus && NB > 1 ? `DOES ${last.name} HAVE ${num(need)}?` : `STILL NEED ${num(need)}`; x.font = "50px Race"; const w = Math.min(960, x.measureText(s).width + 74); scaled(540, 382, pop((t - n0) / 0.2) * (sus ? 1.06 + 0.05 * Math.sin(rv * 13) : 1), () => { rbox(x, -w / 2, -48, w, 96, 48, sus ? "#FF2E55" : "#fff", 10); tx(s, 0, 4, 50, sus ? "#fff" : INK, { max: w - 60 }); }); }
  } else {
    const wn = WIN ? TH.b.name : TH.a.name, diff = Math.abs(SA - SB);
    scaled(540, 190, pop((end - 0.12) / 0.22) * (1 + 0.018 * Math.sin(end * 7)), () => tx(`${wn} ${TH.b.plural && WIN ? "WIN" : "WINS"}!`, 0, 0, 122, GOLD, { line: 30, drop: 9, max: 980 }), -0.02);
    scaled(540, 316, pop((end - 0.35) / 0.2), () => tx(WIN ? `${last.name} HAS ${num(last.v)}!` : `${last.name} HAS ONLY ${num(last.v)}`, 0, 0, 58, "#fff", { line: 18, max: 980 }));
    scaled(540, 402, pop((end - 0.75) / 0.2), () => { const s = `${num(diff)} MORE`; x.font = "54px Race"; const w = x.measureText(s).width + 80; rbox(x, -w / 2, -48, w, 96, 48, "#7CFFB2", 10); tx(s, 0, 4, 54, INK); });
    scaled(540, 556, pop((end - 1.25) / 0.22) * (1 + 0.03 * Math.sin(end * 8)), () => { rbox(x, -460, -76, 920, 152, 44, GOLD, 12); tx(TH.end || (WIN ? "WHO SHOULD PLAY NEXT?" : `WHO CAN BEAT ${TH.a.name}?`), 0, -22, 60, INK, { max: 880 }); tx("WRITE A COUNTRY IN THE COMMENTS", 0, 38, 36, "#5B21B6", { max: 860 }); });
  }
  SAY.forEach((s) => { if (t < s.a || t > s.z) return; const w = where(s.p, t, S); if (!w) return; const qx = 517 + (w.X - 517) * zoom + ax, qy = 1000 + (w.Y - 1000) * zoom + ay; bubble(s.s, qx + (s.p.s ? 0 : 40), qy - (s.p === LA[0] ? s.p.r * 0.42 : 0), w.r, pop((t - s.a) / 0.15) * clamp((s.z - t) / 0.08), end); });
  if (TH.source) tx(`Source: ${TH.source}`, 540, 1694, 28, "rgba(255,255,255,0.75)");
  if (end > 0 && end < 0.14) { x.fillStyle = `rgba(255,255,255,${0.75 * (1 - end / 0.14)})`; x.fillRect(0, 0, W, H); }
}

// ---- sound: all of it is made here, so there is no copyright problem
const SR = 44100, au = new Float32Array(Math.ceil((N / FPS) * SR)), hz = (m) => 440 * 2 ** ((m - 69) / 12), nr = rng(7), mr = rng(JOB.seed + 5);
const add = (t, d, f) => { const a = Math.floor(t * SR), l = Math.floor(d * SR); for (let i = Math.max(0, -a); i < l && a + i < au.length; i++) au[a + i] += f(i / SR, i / l); };
const note = (t, f, d, g, sq = 0) => add(t, d, (u) => { const w = Math.sin(6.2832 * f * u); return g * Math.min(1, u * 700) * Math.exp((-5 * u) / d) * (w + 0.3 * Math.sin(12.5664 * f * u) + sq * Math.sign(w)); });
const noise = (t, d, g, up) => { let y = 0; add(t, d, (u, q) => { y += (nr() * 2 - 1 - y) * (up ? 0.05 + 0.5 * q : 0.7); return g * y * (up ? q : Math.exp(-6 * q)); }); };
const slide = (t, d, f0, f1, g) => { let ph = 0; add(t, d, (u, q) => { ph += (6.2832 * (f0 * (f1 / f0) ** q) * (1 + 0.012 * Math.sin(u * 40))) / SR; return g * Math.min(1, u * 60) * Math.min(1, (1 - q) * 9) * (Math.sin(ph) + 0.2 * Math.sin(2 * ph)); }); };
const thump = (t, g) => { add(t, 0.55, (u) => g * Math.exp(-8 * u) * Math.sin(6.2832 * (42 * u + 6 * (1 - Math.exp(-18 * u))))); noise(t, 0.16, 0.5 * g); };
const VOW = [[730, 1090], [270, 2290], [570, 840], [660, 1720], [300, 870], [530, 1840]];
const voice = (t, d, f0, f1, vw, g) => { const [a, c] = VOW[vw]; let ph = 0; add(t, d, (u, q) => { const f = mix(f0, f1, q) * (1 + 0.015 * Math.sin(u * 34)); ph += (6.2832 * f) / SR; let s = 0; for (let h = 1; h * f < 3400; h++) { const F = h * f; s += Math.sin(ph * h) * (Math.exp(-(((F - a) / 130) ** 2)) + 0.6 * Math.exp(-(((F - c) / 190) ** 2)) + 0.05 / h); } return g * Math.min(1, u * 45) * Math.min(1, (1 - q) * 7) * s; }); }; // a ball talks in funny sounds, no words
const babble = (t, s, f, g) => { const k = clamp(Math.round(s.replace(/[^A-Z]/g, "").length / 2.4), 2, 6); for (let i = 0; i < k; i++) voice(t + i * 0.105, 0.1, f * (0.92 + mr() * 0.3), f * (0.85 + mr() * 0.4), Math.floor(mr() * 6), g); };
const crowd = (t, d, up, g, vw) => { for (let k = 0; k < 9; k++) { const f = 150 + mr() * 190; voice(t + mr() * 0.09, d * (0.8 + mr() * 0.2), f, f * up, vw, g / 5); } };
const BT = 0.5, KEY = Math.floor(mr() * 5) - 2, CH = [[45, 41, 48, 43], [45, 48, 43, 41], [48, 43, 45, 41]][Math.floor(mr() * 3)], PENTA = [0, 3, 5, 7, 10, 12], ARP = Array.from({ length: 8 }, () => PENTA[Math.floor(mr() * 6)]), s0 = vt(last.land), s1 = vt(stop);
for (let k = 0; k * BT < N / FPS; k++) { const t = k * BT, sus = t > s0 && t < s1, root = CH[Math.floor(k / 4) % 4] + KEY; if (!sus) { add(t, 0.2, (u) => 0.27 * Math.exp(-22 * u) * Math.sin(6.2832 * (48 * u + 5 * (1 - Math.exp(-30 * u))))); if (k % 2) noise(t, 0.12, 0.12); note(t, hz(root), 0.4, 0.12); note(t + BT / 2, hz(root + 12), 0.2, 0.06); for (let j = 0; j < 2; j++) note(t + (j * BT) / 2, hz(57 + KEY + ARP[(k * 2 + j) % 8]), 0.18, 0.04, 0.35); } noise(t + BT / 2, 0.05, sus ? 0.03 : 0.07); }
LB.forEach((p, k) => { const j = vt(Math.max(0, JUMP(p))), l = vt(p.land); if (JUMP(p) > 0) { note(j - 0.06, hz(76 + 2 * k), 0.12, 0.2); note(j, hz(83 + 2 * k), 0.2, 0.2); } slide(j + 0.08, l - j - 0.08, 1500 - k * 60, 420, 0.085); thump(l, 0.55 + 0.4 * Math.sqrt(p.v / SA)); [0, 1, 2, 3, 4, 5].forEach((i) => p !== last && note(l + 0.05 + i * 0.055, hz(72 + KEY + k * 2 + i), 0.05, 0.075)); if (p !== last) { note(l + 0.5, hz(52 + KEY), 0.24, 0.13, 0.25); note(l + 0.66, hz(48 + KEY), 0.4, 0.13, 0.25); } });
SAY.forEach((s) => { if (s.a > -0.5) babble(vt(s.a), s.s, s.p.s ? 250 + 26 * LB.indexOf(s.p) : 128, 0.17); else babble(0.02, s.s, 128, 0.17); });
{ let t = s0 + 0.35, e = s1 - 0.16; for (let u = t, d = 0.075; u < e; u += d) { const q = (u - t) / (e - t); noise(u, 0.06, 0.1 + 0.26 * q); add(u, 0.05, (w) => (0.08 + 0.14 * q) * Math.sin(6.2832 * 170 * w) * Math.exp(-40 * w)); d = mix(0.075, 0.042, q); } crowd(t, e - t, 1.45, 0.4, 2); [0, 1, 2].forEach((i) => add(t + (i * (e - t)) / 3, 0.22, (w) => 0.34 * Math.exp(-16 * w) * Math.sin(6.2832 * (50 * w + 3 * (1 - Math.exp(-30 * w)))))); }
thump(s1, 1.25); noise(s1, 0.7, 0.7); slide(s1 + 0.02, 0.85, 380, 2300, 0.13); crowd(s1 + 0.1, 1.5, 1.12, 0.6, 0); crowd(s1 + 0.55, 1.3, 1.05, 0.4, 3); [72, 76, 79, 84, 88, 91].forEach((m, i) => note(s1 + 0.12 + i * 0.09, hz(m + KEY), 0.9, 0.2)); [79, 84, 88].forEach((m, i) => note(RS + 1.25 + i * 0.1, hz(m + KEY), 0.5, 0.15));
const pcm = Buffer.alloc(au.length * 2); for (let i = 0; i < au.length; i++) pcm.writeInt16LE(Math.round(Math.tanh(au[i]) * 32000), i * 2); fs.writeFileSync("audio.raw", pcm);

console.log("lands", LB.map((p) => p.land.toFixed(2)).join(" "), "| verdict", TV.toFixed(2), "launch", stop.toFixed(2), "| length", (N / FPS).toFixed(1), "| A", num(SA), "B", num(SB));
if (process.env.STILLS) { for (const s of process.env.STILLS.split(",")) { frame(Math.min(N - 1, Math.round(+s * FPS))); fs.writeFileSync(`still-${s}.png`, C.toBuffer("image/png")); } return; }
const ff = spawn("ffmpeg", `-v error -y -f rawvideo -pix_fmt rgba -s ${W}x${H} -r ${FPS} -i - -f s16le -ar 44100 -ac 1 -i audio.raw -af acompressor=threshold=0.12:ratio=4:attack=5:release=120:makeup=2,loudnorm=I=-14:TP=-1.5:LRA=9 -ar 44100 -c:v libx264 -preset veryfast -crf 18 -pix_fmt yuv420p -c:a aac -b:a 192k -movflags +faststart -shortest race.mp4`.split(" "), { stdio: ["pipe", "inherit", "inherit"] });
const fin = new Promise((ok, no) => ff.on("close", (c) => (c ? no(new Error("ffmpeg " + c)) : ok())));
for (let v = 0; v < N; v++) { frame(v); const d = x.getImageData(0, 0, W, H).data; if (!ff.stdin.write(Buffer.from(d.buffer, d.byteOffset, d.byteLength))) await new Promise((r) => ff.stdin.once("drain", r)); }
ff.stdin.end(); await fin;
fs.writeFileSync("result.json", JSON.stringify({ date: JOB.date, theme: TH.id, engine: "duel", track: JOB.seed, race: JOB.seed, order: WIN ? [TH.b.name, TH.a.name] : [TH.a.name, TH.b.name], sums: [+SA.toFixed(3), +SB.toFixed(3)], flags: P.map((p) => p.flag), icons: P.length, racers: P.length, seconds: +(N / FPS).toFixed(2), verdictAt: +s1.toFixed(2), questionAt: +(RS + 1.25).toFixed(2) }));
console.log("VIDEO_OK", (N / FPS).toFixed(1), "seconds, winner", WIN ? TH.b.name : TH.a.name);
})().catch((e) => { console.error(e); process.exit(1); });
