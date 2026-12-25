// The camera of the 3D race: every ball that is still in the race stays in the picture, below the texts and between the sides.
// Track units: x 0..400, y down the slope. The camera looks at (0, cy) from the distance d, tilted by TILT.
const TILT = 0.52, TAN = Math.tan((40 / 2) * (Math.PI / 180)), ASPECT = 9 / 16;
const TOP = 0.54, TOP2 = 0.3, // TOP2: lower, while a big text is on the screen
  LOW = -0.78, SIDE = 0.97, NEAR = 900; // screen: 1 = upper edge, -1 = lower edge
const S = Math.sin(TILT), C = Math.cos(TILT);
const depth = (y, cy, d, z = 16) => d + (cy - y) * S - z * C;
const sy = (y, cy, d, z = 16) => ((cy - y) * C + z * S) / (depth(y, cy, d, z) * TAN);
const sx = (x, y, cy, d) => (x - 200) / (depth(y, cy, d) * TAN * ASPECT);
const smooth = (a, r) => { // two box filters
  for (let k = 0; k < 2; k++) { const s = [0]; a.forEach((v, i) => s.push(s[i] + v)); a = a.map((_, i) => { const p = Math.max(0, i - r), q = Math.min(a.length, i + r + 1); return (s[q] - s[p]) / (q - p); }); }
  return a;
};
const highest = (a, r) => a.map((_, i) => Math.max(...a.slice(Math.max(0, i - r), i + r + 1)));
module.exports = ({ pos, out, END, cuts, GATE }) => {
  const top = pos.map((_, n) => (n < GATE || cuts.some((c) => n > c.n - 45 && n < c.n + 75) ? TOP2 : TOP));
  const B = pos[0].length / 2, live = pos.map((p, n) => [...Array(B).keys()].filter((i) => !out[i] || n < out[i]).map((i) => [p[i * 2], Math.min(p[i * 2 + 1], END + 200)]));
  const last = live.map((l) => Math.min(...l.map((q) => q[1]))), lead = live.map((l) => Math.max(...l.map((q) => q[1])));
  const good = (n, a, b, cy, d) => sy(a, cy, d, 40) <= top[n] + 0.001 && sy(b, cy, d, 0) >= LOW && 212 / (depth(b, cy, d) * TAN * ASPECT) <= SIDE;
  // cy that puts the last ball at the upper limit
  const place = (n, a, d) => { let p = a - 500, q = a + 2500; for (let k = 0; k < 40; k++) { const m = (p + q) / 2; if (sy(a, m, d, 40) < top[n]) p = m; else q = m; } return p; };
  const need = (f) => last.map((_, n) => { let d = NEAR; while (d < 4000 && !f(n, d)) d += 10; return d; });
  let d = smooth(highest(need((n, e) => good(n, last[n], lead[n], place(n, last[n], e), e)), 30), 15);
  const cy = smooth(last.map((a, n) => place(n, a, d[n])), 14);
  d = smooth(highest(need((n, e) => (sy(lead[n], cy[n], Math.max(e, d[n]), 0) >= LOW && 212 / (depth(lead[n], cy[n], Math.max(e, d[n])) * TAN * ASPECT) <= SIDE && sy(last[n], cy[n], Math.max(e, d[n]), 40) <= TOP)).map((e, n) => Math.max(e, d[n])), 16), 8);
  let lost = 0; const far = Math.max(...d);
  live.forEach((l, n) => l.forEach((q) => { if (sy(q[1], cy[n], d[n]) > 0.62 || sy(q[1], cy[n], d[n]) < -0.95 || Math.abs(sx(q[0], q[1], cy[n], d[n])) > 0.99) lost++; }));
  return { cy: cy.map((v) => +v.toFixed(2)), d: d.map((v) => +v.toFixed(1)), tilt: TILT, lost, far: Math.round(far), mean: Math.round(d.reduce((a, b) => a + b) / d.length) };
};
if (require.main === module) for (const f of process.argv.slice(2)) { const r = module.exports(JSON.parse(require("fs").readFileSync(f))); console.log(f, "balls out of the picture:", r.lost, "| farthest", r.far, "| mean", r.mean); }
