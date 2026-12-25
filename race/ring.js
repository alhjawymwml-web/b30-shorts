// "The hole": all balls bounce inside a turning ring with one hole. Who falls through is out. The last one wins.
// Same input (job.json) and output (race.mp4, result.json) as engine.js. A topic uses it with "engine": "ring".
// It is a real physics simulation. The code picks an exciting game and never looks at who wins.
const { createCanvas, GlobalFonts, loadImage } = require("@napi-rs/canvas");
const { spawn } = require("child_process");
const fs = require("fs");
if (!GlobalFonts.registerFromPath("bold.ttf", "Race")) { console.error("FONT MISSING"); process.exit(1); }
const JOB = JSON.parse(fs.readFileSync("job.json", "utf8")), TH = JOB.theme;
const W = 1080, H = 1920, K = 2.7, VH = H / K, FPS = 60, GATE = 96, INK = "#0D1030", GOLD = "#FFD53D";
// The owner's fixed rule: no flag with the name of God or a religious text, anywhere. Such a country is a plain ball: "text:IRAQ".
const NO_FLAG = ["iq", "sa", "ir", "af", "bn", "sv", "do"];
// One exception, asked for by the owner on 2026-12-25: the flag of Iraq in this game only ("flagOk": ["iq"] in the topic).
const OK_FLAG = (TH.flagOk || []).filter((f) => f === "iq");
for (const t of TH.teams) if (NO_FLAG.includes(t[3]) && !OK_FLAG.includes(t[3])) throw new Error("FORBIDDEN FLAG " + t[3]);
const T = TH.teams, B = T.length, ID = [...Array(B).keys()], COL = T.map((t) => t[4]);
const CX = 200, CY = 352, R0 = 172, RAD = 17, EDGE = 5, CORE = 15, TAU = Math.PI * 2;
const rng = (a) => () => { a |= 0; a = (a + 0x6d2b79f5) | 0; let t = Math.imul(a ^ (a >>> 15), 1 | a); t = (t + Math.imul(t ^ (t >>> 7), 61 | t)) ^ t; return ((t ^ (t >>> 14)) >>> 0) / 4294967296; };
const shuffle = (a, R) => { for (let i = a.length - 1; i > 0; i--) { const j = Math.floor(R() * (i + 1)); [a[i], a[j]] = [a[j], a[i]]; } return a; };
const wrap = (a) => a - TAU * Math.round(a / TAU);

// ---- physics
function sim(seed) {
  const R = rng(seed), slot = shuffle([...ID], R), P = [], out = Array(B).fill(0), pos = [], hits = [], gap = [], cuts = [], near = [];
  for (const i of ID) { const a = (slot[i] / B) * TAU - Math.PI / 2; P.push({ x: CX + Math.cos(a) * 112, y: CY + Math.sin(a) * 112, vx: 0, vy: 0 }); }
  let g = R() * TAU, w = (R() < 0.5 ? -1 : 1) * (0.012 + R() * 0.006), half = 0.24, left = B, win = -1;
  const SUB = 4;
  for (let n = 0; n < 60 * 45; n++) {
    if (n === GATE) for (const p of P) { const a = R() * TAU; p.vx = Math.cos(a) * 6; p.vy = Math.sin(a) * 6; }
    if (n >= GATE) {
      const min = 5.2 + (B - left) * 0.16; // faster with every ball that is out
      for (let s = 0; s < SUB; s++) {
        g += w / SUB;
        for (const i of ID) {
          const p = P[i]; p.vy += 0.085 / SUB; p.x += p.vx / SUB; p.y += p.vy / SUB;
          if (out[i]) continue;
          const dx = p.x - CX, dy = p.y - CY, d = Math.hypot(dx, dy) || 1e-6, a = wrap(Math.atan2(dy, dx) - g);
          if (d < CORE + RAD) { const nx = dx / d, ny = dy / d, v = p.vx * nx + p.vy * ny; p.x = CX + nx * (CORE + RAD); p.y = CY + ny * (CORE + RAD); if (v < 0) { p.vx -= 2.05 * v * nx; p.vy -= 2.05 * v * ny; hits.push({ n, k: "core", v: -v, x: p.x, y: p.y }); } }
          if (d > R0 - RAD) {
            if (Math.abs(a) >= half) { // the wall
              const nx = dx / d, ny = dy / d, v = p.vx * nx + p.vy * ny; p.x = CX + nx * (R0 - RAD); p.y = CY + ny * (R0 - RAD);
              if (v > 0) { p.vx -= 2 * v * nx; p.vy -= 2 * v * ny; const u = Math.hypot(p.vx, p.vy), q = Math.max(min, Math.min(min * 1.35, u)) / u; p.vx *= q; p.vy *= q; hits.push({ n, k: "wall", v: Math.max(1, v), x: p.x, y: p.y, a: Math.atan2(ny, nx) - g }); }
            } else { // in the hole: the two edges are round posts
              for (const e of [-half, half]) {
                const ex = CX + Math.cos(g + e) * (R0 + EDGE), ey = CY + Math.sin(g + e) * (R0 + EDGE), qx = p.x - ex, qy = p.y - ey, q = Math.hypot(qx, qy) || 1e-6;
                if (q < RAD + EDGE) { const nx = qx / q, ny = qy / q, v = p.vx * nx + p.vy * ny; p.x = ex + nx * (RAD + EDGE); p.y = ey + ny * (RAD + EDGE); if (v < 0) { p.vx -= 2 * v * nx; p.vy -= 2 * v * ny; hits.push({ n, k: "post", v: -v, x: p.x, y: p.y }); near.push({ n, i }); } }
              }
              if (Math.hypot(p.x - CX, p.y - CY) > R0 + 6 && left > 1) { out[i] = n; left--; cuts.push({ n, lost: [i] }); half = Math.min(0.36, half + 0.008); if (left === 1) win = n; else if (left % 3 === 0) w = -w; }
            }
          }
        }
        for (const i of ID) for (let j = i + 1; j < B; j++) {
          if (out[i] || out[j]) continue;
          const p = P[i], q = P[j], dx = q.x - p.x, dy = q.y - p.y, d = Math.hypot(dx, dy) || 1e-6;
          if (d < 2 * RAD) { const nx = dx / d, ny = dy / d, o = RAD - d / 2, v = (p.vx - q.vx) * nx + (p.vy - q.vy) * ny; p.x -= nx * o; p.y -= ny * o; q.x += nx * o; q.y += ny * o; if (v > 0) { p.vx -= v * nx; p.vy -= v * ny; q.vx += v * nx; q.vy += v * ny; hits.push({ n, k: "ball", v, x: (p.x + q.x) / 2, y: (p.y + q.y) / 2 }); } }
        }
      }
    }
    const row = new Float32Array(B * 2); P.forEach((p, i) => { row[i * 2] = p.x; row[i * 2 + 1] = p.y; }); pos.push(row); gap.push([g, half]);
    if (win < 0 && n > GATE + 60 * 25) return null;
    if (win > 0 && n > win + 420) break;
    if (win > 0) half = Math.max(0, half - 0.02); // the hole closes behind the last one out
  }
  return win < 0 ? null : { seed, pos, hits, gap, cuts, near, out, win, order: [ID.find((i) => !out[i]), ...[...cuts].reverse().map((c) => c.lost[0])] };
}
function rate(r) {
  const at = r.cuts.map((c) => c.n), sec = (r.win - GATE) / 60, duel = (r.win - at[at.length - 2]) / 60, first = (at[0] - GATE) / 60;
  const gaps = at.slice(1).map((n, k) => (n - at[k]) / 60), dead = Math.max(...gaps.slice(0, -1)), real = r.near.filter((q) => !r.out[q.i] || r.out[q.i] > q.n + 20); // touched the edge and came back
  const seen = real.filter((q, k) => !k || q.n - real[k - 1].n > 20), late = seen.filter((q) => q.n > at[at.length - 2]).length;
  return { score: Math.min(seen.length, 12) + 4 * Math.min(late, 3) - 2 * Math.abs(duel - 4.5) - 2 * Math.max(0, first - 2) - 2 * Math.max(0, dead - 3.5) - Math.max(0, Math.abs(sec - 19) - 2), sec, duel, nearMisses: seen.length, late };
}
const ban = new Set(JOB.usedTracks || []); let best = null, tried = 0;
for (let t = 0; t < 1500; t++) { const s = JOB.seed + t * 7919; if (ban.has(s)) continue; const r = sim(s); if (!r) continue; tried++; const m = rate(r); if (m.sec >= 14 && m.sec <= 23 && m.duel <= 9 && (!best || m.score > best.score)) best = { s, ...m }; }
if (!best) { console.error("NO_GAME"); process.exit(1); }
const { pos, hits, gap, cuts, out, win, order } = sim(best.s);
console.log("games tried", tried, "| score", best.score.toFixed(1), "| seconds", best.sec.toFixed(1), "| last duel", best.duel.toFixed(1), "s | near misses", best.nearMisses, "of them in the duel", best.late);

// ---- timeline
const TL = [], HOOK = 114, END_LEN = 225;
let h0 = GATE, top = -1; for (let n = GATE; n < cuts[Math.floor(B / 2)].n; n += 4) { const c = cuts.filter((q) => q.n > n + 12 && q.n < n + HOOK - 10).length; if (c > top) { top = c; h0 = n; } }
{ const c = cuts.find((q) => q.n > h0 + 12); if (c) h0 = Math.max(GATE + 2, c.n - 26); }
for (let i = 0; i < HOOK; i++) TL.push({ n: h0 + i, p: "hook", i });
const RACE0 = TL.length, slow = [...cuts.slice(-3, -1).map((c) => [c.n - 10, c.n + 4]), [win - 30, win + 6]];
for (let n = 0; n < win + 6; n += slow.some((q) => n >= q[0] && n < q[1]) ? 0.4 : 1) TL.push({ n, p: "race" });
for (let i = 0; i < 135; i++) TL.push({ n: win + 6 + i, p: "win", i });
const END0 = TL.length; for (let i = 0; i < END_LEN; i++) TL.push({ n: win + 141 + i, p: "end", i });
const N = TL.length, vt = (n) => { let a = RACE0, b = N - 1; while (a < b) { const m = (a + b) >> 1; if (TL[m].n < n) a = m + 1; else b = m; } return a / FPS; };

(async () => {
let icons = 0; const IMG = [];
for (const [i, t] of T.entries()) {
  const S = 512, c = createCanvas(S, S), g = c.getContext("2d"); g.beginPath(); g.arc(S / 2, S / 2, S / 2, 0, 7); g.clip();
  if (t[3].startsWith("text:")) { g.fillStyle = COL[i]; g.fillRect(0, 0, S, S); g.fillStyle = "#fff"; g.textAlign = "center"; g.textBaseline = "middle"; const w = t[3].slice(5); g.font = "176px Race"; g.font = `${Math.floor(Math.min(176, (176 * S * 0.8) / g.measureText(w).width))}px Race`; g.fillText(w, S / 2, S / 2 + 12); }
  else { const im = await loadImage(`node_modules/flag-icons/flags/1x1/${t[3]}.svg`); if (!im.width) throw new Error("FLAG " + t[3]); g.drawImage(im, 0, 0, S, S); }
  const sh = g.createRadialGradient(S * 0.36, S * 0.28, S * 0.05, S / 2, S / 2, S / 2); sh.addColorStop(0, "rgba(255,255,255,0.45)"); sh.addColorStop(0.35, "rgba(255,255,255,0.05)"); sh.addColorStop(0.75, "rgba(0,0,0,0)"); sh.addColorStop(1, "rgba(0,0,20,0.42)");
  g.fillStyle = sh; g.fillRect(0, 0, S, S); IMG.push(c); icons++;
}
const C = createCanvas(W, H), x = C.getContext("2d");
const dot = (X, Y, r, c) => { x.fillStyle = c; x.beginPath(); x.arc(X, Y, Math.max(0, r), 0, 6.2832); x.fill(); };
const box = (X, Y, w, h, r, c) => { x.fillStyle = c; x.beginPath(); x.roundRect(X, Y, w, h, r); x.fill(); };
const tx = (s, X, Y, z, c, o = {}) => { x.font = `${z}px Race`; x.direction = o.ar ? "rtl" : "ltr"; const w = x.measureText(s).width; if (o.max && w > o.max) x.font = `${(z * o.max) / w}px Race`; x.textAlign = "center"; x.textBaseline = "middle"; if (o.line) { x.lineJoin = "round"; x.lineWidth = o.line; x.strokeStyle = INK; x.strokeText(s, X, Y); } x.fillStyle = c; x.fillText(s, X, Y); };
const pop = (t) => { const z = Math.max(0, Math.min(1, t)); return z * (1 + 0.3 * Math.sin(z * Math.PI)); };
const scaled = (X, Y, q, f) => { x.save(); x.translate(X, Y); x.scale(q, q); f(); x.restore(); };
const ball = (i, X, Y, r, tilt = 0) => { dot(X, Y, r * 1.1, "#fff"); x.save(); x.translate(X, Y); x.rotate(tilt); x.drawImage(IMG[i], -r, -r, 2 * r, 2 * r); x.restore(); };
const crown = (X, Y, s) => { x.fillStyle = GOLD; x.strokeStyle = INK; x.lineWidth = s * 0.09; x.lineJoin = "round"; x.beginPath(); [[-0.5, 0.35], [-0.6, -0.3], [-0.25, 0], [0, -0.45], [0.25, 0], [0.6, -0.3], [0.5, 0.35]].forEach((q, k) => x[k ? "lineTo" : "moveTo"](X + q[0] * s, Y + q[1] * s)); x.closePath(); x.stroke(); x.fill(); };
const flash = (a) => { if (a > 0) { x.fillStyle = `rgba(255,255,255,${a})`; x.fillRect(0, 0, 400, VH); } };
const LOOK = [["#1A1446", "#5B1E8C", "#35E0FF", "#FF5FD2"], ["#07263F", "#0C6B74", "#6CFF8E", "#FFD53D"], ["#3A0F3C", "#A3243B", "#FF9F43", "#5CE1FF"], ["#101B4D", "#3451C6", "#FFD53D", "#FF6B8B"]][Math.floor(rng(best.s)() * 4)];
const cr = rng(99), conf = Array.from({ length: 170 }, (_, i) => ({ a: cr() * 6.28, v: 3 + cr() * 8, c: [LOOK[2], LOOK[3], GOLD, "#fff", "#6CFF8E"][i % 5], r: cr() * 6, x: cr() * 400, y: cr() * 700, s: 1 + cr() * 1.6 }));
const stars = Array.from({ length: 70 }, () => [cr() * 400, cr() * VH, 0.6 + cr() * 1.6, 0.15 + cr() * 0.5]);
const alive = (i, n) => !out[i] || n < out[i], lerp = (n, k, A = pos) => { const a = Math.max(0, Math.min(A.length - 1, Math.floor(n))), b = Math.min(A.length - 1, a + 1), f = Math.max(0, Math.min(1, n - a)); return A[a][k] + (A[b][k] - A[a][k]) * f; };
const leftAt = (n) => B - cuts.filter((c) => n >= c.n).length;

function world(n) {
  const left = leftAt(n), last = cuts.filter((c) => n >= c.n).pop(), dt = last ? n - last.n : 99, duel = left <= 2 && n < win + 6;
  x.setTransform(1, 0, 0, 1, 0, 0); const bg = x.createRadialGradient(540, CY * K, 100, 540, CY * K, 1250); bg.addColorStop(0, duel ? "#8C1D3F" : LOOK[1]); bg.addColorStop(1, duel ? "#1C0618" : LOOK[0]); x.fillStyle = bg; x.fillRect(0, 0, W, H);
  const sk = dt < 22 ? (1 - dt / 22) * 6 : 0; x.setTransform(K, 0, 0, K, sk * K * Math.sin(n * 2.1), sk * K * Math.cos(n * 2.7));
  stars.forEach((s) => dot(s[0], (s[1] + n * 0.25) % VH, s[2], `rgba(255,255,255,${s[3]})`));
  dot(CX, CY, R0, "rgba(4,6,30,0.5)");
  if (n >= GATE) { x.globalAlpha = 0.16; tx(String(left), CX, CY + 6, 210 * (dt < 12 ? 1.25 - dt / 48 : 1), "#fff"); x.globalAlpha = 1; }
  // the ring, its hole and a glow where a ball just hit it
  const G = lerp(n, 0, gap), hf = n < GATE ? 0 : lerp(n, 1, gap), a0 = G + hf, a1 = G + TAU - hf, ring = duel ? "#FF4D6A" : LOOK[2];
  x.lineCap = "round"; for (const [w, c, a] of [[22, ring, 0.18], [13, ring, 0.35], [8, ring, 1], [2.5, "#fff", 0.8]]) { x.globalAlpha = a; x.strokeStyle = c; x.lineWidth = w; x.beginPath(); x.arc(CX, CY, R0 + 4, a0, a1); x.stroke(); }
  for (const h of hits) { const t = n - h.n; if (h.k !== "wall" || t < 0 || t > 12) continue; x.globalAlpha = 1 - t / 12; x.strokeStyle = "#fff"; x.lineWidth = 9; const m = Math.atan2(h.y - CY, h.x - CX) + G - lerp(h.n, 0, gap), l = 0.13 + t * 0.012; x.beginPath(); x.arc(CX, CY, R0 + 4, m - l, m + l); x.stroke(); }
  x.globalAlpha = 1;
  if (hf > 0) for (const e of [a0, a1]) { const X = CX + Math.cos(e) * (R0 + 4), Y = CY + Math.sin(e) * (R0 + 4); dot(X, Y, 11, "rgba(255,213,61,0.35)"); dot(X, Y, 7, GOLD); }
  const ch = hits.filter((h) => h.k === "core" && n >= h.n && n - h.n < 10).pop(), cg = ch ? 1 - (n - ch.n) / 10 : 0; dot(CX, CY, CORE + 5 + cg * 5, "rgba(255,255,255,0.2)"); dot(CX, CY, CORE + cg * 2, LOOK[3]); dot(CX, CY, CORE * 0.5, "#fff");
  const lv = ID.filter((i) => alive(i, n));
  if (n >= GATE) lv.forEach((i) => { for (let t = 14; t > 0; t--) { x.globalAlpha = (14 - t) / 30; dot(lerp(Math.max(0, n - t), i * 2), lerp(Math.max(0, n - t), i * 2 + 1), RAD * (1 - t / 17), COL[i]); } }); x.globalAlpha = 1;
  lv.forEach((i) => ball(i, lerp(n, i * 2), lerp(n, i * 2 + 1), RAD - 1, Math.max(-0.4, Math.min(0.4, (lerp(n, i * 2) - lerp(Math.max(0, n - 6), i * 2)) * 0.02))));
  cuts.forEach((c) => { const t = n - c.n, i = c.lost[0]; if (t < 0 || t > 70) return; const X = pos[c.n][i * 2], Y = pos[c.n][i * 2 + 1]; x.globalAlpha = Math.max(0, 1 - t / 45); ball(i, lerp(n, i * 2), lerp(n, i * 2 + 1), RAD * (1 + t * 0.012)); x.globalAlpha = Math.max(0, 0.9 - t / 40); x.strokeStyle = COL[i]; x.lineWidth = 5; x.beginPath(); x.arc(X, Y, 12 + t * 2.4, 0, 7); x.stroke(); for (let q = 0; q < 14; q++) { const a = q * 0.449 + i, v = (1 - 0.92 ** t) * (45 + ((q * 37) % 50)); dot(X + Math.cos(a) * v, Y + Math.sin(a) * v + t * t * 0.02, 5.5 - t * 0.11, q % 3 ? COL[i] : "#fff"); } x.globalAlpha = 1; });
}
function board(n) { const s = 372 / B; box(8, 50, 384, 42, 21, "rgba(8,10,34,0.78)"); ID.forEach((i) => { const X = 14 + s * (i + 0.5); if (alive(i, n)) ball(i, X, 71, 11.5); else { x.globalAlpha = 0.28; ball(i, X, 71, 10); x.globalAlpha = 1; tx("×", X, 71, 26, "#FF3B5C"); } }); }
const q = JOB.question;
function frame(v) {
  const f = TL[v], n = f.n; world(n); x.setTransform(K, 0, 0, K, 0, 0);
  const c = cuts.filter((k) => n >= k.n && n < k.n + 50).pop(), left = leftAt(n);
  if (f.p === "hook") {
    const s = (1 + 0.04 * Math.sin(f.i * 0.25)) * (1 + 0.25 * Math.exp(-f.i / 5)); scaled(200, 84, s, () => tx("WHO WINS?", 0, 0, 62, GOLD, { line: 16, max: 318 })); tx("منو آخر واحد يبقى؟", 200, 143, 33, "#fff", { line: 10, ar: true, max: 360 }); flash((f.i - HOOK + 8) / 8);
  } else if (f.p === "race" && n < GATE) {
    flash(1 - n / 10); tx(TH.top, 200, 70, 46, "#fff", { max: 366, line: 12 }); tx(TH.sub, 200, 113, 27, GOLD, { max: 340, line: 8 }); tx(TH.ar, 200, 148, 26, "#fff", { ar: true, max: 340, line: 8 });
    ID.forEach((i) => tx(T[i][0], pos[0][i * 2], pos[0][i * 2 + 1] + RAD + 9, 13, "#fff", { line: 4 }));
    const w = GATE / 3, u = (n % w) / w; tx(String(Math.max(1, 3 - Math.floor(n / w))), CX, CY, 130 * (1.25 - 0.25 * Math.min(1, u * 4)), "#fff", { line: 16 });
  } else if (f.p === "race") {
    board(n);
    if (n < GATE + 30) scaled(CX, CY, pop((n - GATE) / 8), () => tx("GO!", 0, 0, 120, "#4DFF88", { line: 18 }));
    if (c && n < win) { const i = c.lost[0]; scaled(200, 128, pop((n - c.n) / 7), () => { tx(`${T[i][1]} OUT!`, 0, 0, 44, "#FF4D6A", { line: 13, max: 360 }); }); }
    else if (left === 2) scaled(200, 128, 1 + 0.05 * Math.sin(v * 0.3), () => tx("FINAL 2!  ·  النهائي", 0, 0, 34, GOLD, { line: 10, max: 360 }));
    else tx(`${left} LEFT  ·  باقي ${left}`, 200, 128, 30, "#fff", { line: 9 });
  } else {
    const b = order[0], t = f.p === "win" ? f.i : 135 + f.i; if (f.p === "win") flash(0.6 - f.i / 10);
    x.fillStyle = `rgba(10,12,40,${Math.min(0.78, t / 25)})`; x.fillRect(0, 0, 400, VH);
    x.save(); x.translate(200, 262); x.rotate(t * 0.008); x.globalAlpha = 0.16 * Math.min(1, t / 20); for (let k = 0; k < 14; k++) { x.rotate(6.2832 / 14); x.fillStyle = k % 2 ? GOLD : COL[b]; x.beginPath(); x.moveTo(0, 0); x.lineTo(-62, -560); x.lineTo(62, -560); x.fill(); } x.restore();
    conf.forEach((c) => { x.save(); x.translate(c.x, (c.y + t * c.s * 1.4) % VH); x.rotate(c.r + t * 0.06); x.globalAlpha = Math.min(0.9, t / 40); x.fillStyle = c.c; x.fillRect(-4, -2.5, 8, 5); x.restore(); });
    scaled(200, 262, pop(t / 14) * (1 + 0.02 * Math.sin(t * 0.12)), () => { dot(0, 0, 104, GOLD); ball(b, 0, 0, 90); crown(0, -122, 78); });
    scaled(200, 412, pop((t - 5) / 12), () => tx(`${T[b][1]} WINS!`, 0, 0, 56, "#fff", { max: 366, line: 15 }));
    scaled(200, 460, pop((t - 9) / 12), () => tx(`الفائز: ${T[b][2]}`, 0, 0, 30, GOLD, { ar: true, line: 9, max: 340 }));
    if (f.p === "end") scaled(200, 545, pop(f.i / 12) * (1 + 0.025 * Math.sin(f.i * 0.16)), () => { box(-182, -42, 364, 84, 24, GOLD); tx(q[0], 0, -14, 25, INK, { max: 336 }); tx(q[1], 0, 19, 23, INK, { ar: true, max: 326 }); });
  }
}
// ---- sound: made here, no copyright problem. Every wall hit plays the next note of a tune, higher with every ball that is out.
const SR = 44100, au = new Float32Array(Math.ceil((N / FPS) * SR)), hz = (m) => 440 * 2 ** ((m - 69) / 12), nr = rng(7), mr = rng(JOB.seed);
const note = (t, f, d, g, sq = 0) => { const a = Math.floor(t * SR), l = Math.floor(d * SR); for (let i = 0; i < l && a + i < au.length; i++) { const u = i / SR, w = Math.sin(6.2832 * f * u); au[a + i] += g * Math.min(1, i / 60) * Math.exp((-5 * u) / d) * (w + 0.3 * Math.sin(12.5664 * f * u) + sq * Math.sign(w)); } };
const noise = (t, d, g, up) => { const a = Math.max(0, Math.floor(t * SR)), l = Math.floor(d * SR); let y = 0; for (let i = 0; i < l && a + i < au.length; i++) { y += (nr() * 2 - 1 - y) * (up ? 0.05 + (0.5 * i) / l : 0.7); au[a + i] += g * y * (up ? i / l : Math.exp((-6 * i) / l)); } };
const boom = (t, g = 1) => { const a = Math.floor(t * SR); for (let i = 0; i < 30000 && a + i < au.length; i++) { const u = i / SR; au[a + i] += g * 0.7 * Math.exp(-6 * u) * Math.sin(6.2832 * (38 * u + 9 * (1 - Math.exp(-14 * u)))); } noise(t, 0.4, 0.5 * g); };
const BT = 60 / (118 + Math.floor(mr() * 14)), KEY = Math.floor(mr() * 5) - 2, CH = [[45, 41, 48, 43], [45, 48, 43, 41], [48, 43, 45, 41]][Math.floor(mr() * 3)], TUNE = [0, 7, 3, 10, 5, 12, 7, 15], t1 = RACE0 / FPS, tg = t1 + GATE / FPS, tw = vt(win), te = END0 / FPS;
for (let b = 0; b * BT < N / FPS; b++) { const t = b * BT, a = Math.floor(t * SR), quiet = t > t1 && t < tg, root = CH[Math.floor(b / 4) % 4] + KEY; if (!quiet) { for (let i = 0; i < 9000 && a + i < au.length; i++) { const u = i / SR; au[a + i] += 0.28 * Math.exp(-22 * u) * Math.sin(6.2832 * (48 * u + 5 * (1 - Math.exp(-30 * u)))); } if (b % 2) noise(t, 0.12, 0.13); } noise(t + BT / 2, 0.05, 0.08); note(t, hz(root), 0.4, 0.13); note(t + BT / 2, hz(root + 12), 0.2, 0.07); }
let lh = -1, step = 0; const ping = (t, h) => { if (t - lh < 0.05) return; lh = t; if (h.k === "ball") return note(t, hz(57 + KEY), 0.08, 0.06, 0.3); note(t, hz(57 + KEY + TUNE[step++ % 8] + 12 * (leftAt(h.n) < 5)), 0.26, h.k === "post" ? 0.26 : 0.17); };
boom(0, 0.8); hits.filter((h) => h.n >= h0 && h.n < h0 + HOOK).forEach((h) => ping((h.n - h0) / FPS, h)); cuts.filter((c) => c.n >= h0 && c.n < h0 + HOOK).forEach((c) => boom((c.n - h0) / FPS, 0.7));
noise(t1 - 0.9, 0.9, 0.4, true); [0, 1, 2].forEach((i) => note(t1 + (i * GATE) / 3 / FPS, 660, 0.25, 0.3)); note(tg, 1320, 0.5, 0.35);
lh = -1; hits.filter((h) => h.n >= GATE && h.n < win).forEach((h) => ping(vt(h.n), h)); cuts.forEach((c, k) => { boom(vt(c.n), 0.6 + 0.4 * (k / B)); note(vt(c.n), hz(60 + KEY + k), 0.4, 0.14); });
noise(tw - 1.1, 1.1, 0.35, true); [72, 76, 79, 84, 88, 91].forEach((m, i) => note(tw + i * 0.09, hz(m), 0.9, 0.24)); [79, 84, 88].forEach((m, i) => note(te + 0.05 + i * 0.1, hz(m), 0.5, 0.18));
const pcm = Buffer.alloc(au.length * 2); for (let i = 0; i < au.length; i++) pcm.writeInt16LE(Math.round(Math.tanh(au[i]) * 32000), i * 2); fs.writeFileSync("audio.raw", pcm);

if (process.env.STILLS) { for (const s of process.env.STILLS.split(",")) { frame(Math.min(N - 1, Math.round(s * N))); fs.writeFileSync(`still-${s}.png`, C.toBuffer("image/png")); } return; }
const ff = spawn("ffmpeg", `-v error -y -f rawvideo -pix_fmt rgba -s ${W}x${H} -r ${FPS} -i - -f s16le -ar 44100 -ac 1 -i audio.raw -af acompressor=threshold=0.12:ratio=4:attack=5:release=120:makeup=2,loudnorm=I=-14:TP=-1.5:LRA=9 -ar 44100 -c:v libx264 -preset veryfast -crf 19 -pix_fmt yuv420p -c:a aac -b:a 192k -movflags +faststart -shortest race.mp4`.split(" "), { stdio: ["pipe", "inherit", "inherit"] });
const done = new Promise((ok, no) => ff.on("close", (c) => (c ? no(new Error("ffmpeg " + c)) : ok())));
for (let v = 0; v < N; v++) { frame(v); const d = x.getImageData(0, 0, W, H).data; if (!ff.stdin.write(Buffer.from(d.buffer, d.byteOffset, d.byteLength))) await new Promise((r) => ff.stdin.once("drain", r)); }
ff.stdin.end(); await done;
fs.writeFileSync("result.json", JSON.stringify({ date: JOB.date, theme: TH.id, engine: "ring", track: best.s, race: best.s, order: order.map((i) => T[i][1]), knockouts: cuts.map(() => 1), icons, flags: T.map((t) => t[3]), racers: B, seconds: +(N / FPS).toFixed(2), hookSeconds: HOOK / FPS, raceSeconds: +best.sec.toFixed(1), duelSeconds: +best.duel.toFixed(1), nearMisses: best.nearMisses, questionAt: +(END0 / FPS).toFixed(2) }));
console.log("VIDEO_OK", (N / FPS).toFixed(1), "seconds, winner", T[order[0]][1]);
})().catch((e) => { console.error(e); process.exit(1); });
