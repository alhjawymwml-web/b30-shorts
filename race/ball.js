// Country balls with a face: used by duel.js. Flags come from flag-icons (free licence), the faces are drawn here.
const { createCanvas, loadImage } = require("@napi-rs/canvas");
const INK = "#160A3A";
// The owner's fixed rule: no flag with the name of God or a religious text, anywhere. Such a country is a plain ball: "text:IRAQ".
const NO_FLAG = ["iq", "sa", "ir", "af", "bn", "sv", "do"];

async function skin(flag, color, S = 640) {
  if (NO_FLAG.includes(flag)) throw new Error("FORBIDDEN FLAG " + flag);
  const c = createCanvas(S, S), g = c.getContext("2d");
  g.beginPath(); g.arc(S / 2, S / 2, S / 2, 0, 7); g.clip();
  if (flag.startsWith("text:")) {
    g.fillStyle = color; g.fillRect(0, 0, S, S);
    const w = flag.slice(5); g.fillStyle = "#fff"; g.textAlign = "center"; g.textBaseline = "middle"; g.font = "150px Race";
    g.font = `${Math.floor(Math.min(120, (150 * S * 0.52) / g.measureText(w).width))}px Race`; g.fillText(w, S / 2, S * 0.175);
  } else { const im = await loadImage(`node_modules/flag-icons/flags/1x1/${flag}.svg`); if (!im.width) throw new Error("FLAG " + flag); g.drawImage(im, 0, 0, S, S); }
  const sh = g.createRadialGradient(S * 0.36, S * 0.26, S * 0.05, S / 2, S / 2, S * 0.52);
  sh.addColorStop(0, "rgba(255,255,255,0.38)"); sh.addColorStop(0.3, "rgba(255,255,255,0.06)"); sh.addColorStop(0.72, "rgba(20,0,60,0)"); sh.addColorStop(1, "rgba(20,0,60,0.42)");
  g.fillStyle = sh; g.fillRect(0, 0, S, S);
  return c;
}

/* mood: smug, calm, worry, shock, angry, happy, cry. look: [-1..1, -1..1]. t: seconds, for blinking and shaking.
   q: squash (0 = round, 0.2 = flat), a: angle, talk: 0..1 opens the mouth, up: moves the face up (room for a name) */
function ball(x, img, X, Y, r, o = {}) {
  const mood = o.mood || "calm", t = o.t || 0, q = o.q || 0, look = o.look || [0, 0], seed = o.seed || 0;
  x.save(); x.translate(X, Y + r * q); x.scale(1 + q * 0.8, 1 - q);
  x.save(); x.rotate(o.a || 0);
  x.fillStyle = INK; x.beginPath(); x.arc(0, 0, r + Math.max(3, r * 0.05), 0, 6.2832); x.fill();
  x.drawImage(img, -r, -r, 2 * r, 2 * r); x.restore();
  x.rotate((o.a || 0) * 0.25);
  if (mood === "shock" || mood === "worry") x.translate(Math.sin(t * 55 + seed) * r * (mood === "shock" ? 0.012 : 0.005), 0);
  const z = r * (r < 60 ? 1.22 : 1), up = (o.up || 0) * z, ex = 0.31 * z, ey = -0.1 * z - up, lw = Math.max(2.2, z * 0.045);
  const wide = { smug: 1, calm: 1, worry: 1.1, shock: 1.32, angry: 1, happy: 1, cry: 1.05 }[mood], rx = 0.205 * z * (0.5 + wide / 2), ry = 0.27 * z * wide;
  const bl = (t + seed * 1.7) % 3.1, blink = bl < 0.13 && mood !== "shock" ? Math.sin((bl / 0.13) * Math.PI) : 0;
  for (const s of [-1, 1]) {
    x.save(); x.translate(s * ex, ey);
    if (mood === "happy") { x.strokeStyle = INK; x.lineWidth = lw * 2.6; x.lineCap = "round"; x.beginPath(); x.arc(0, 0.1 * z, 0.17 * z, Math.PI * 1.12, Math.PI * 1.88); x.stroke(); x.strokeStyle = "#fff"; x.lineWidth = lw * 0.9; x.stroke(); x.restore(); continue; }
    x.beginPath(); x.ellipse(0, 0, rx, ry, 0, 0, 6.2832); x.fillStyle = "#fff"; x.fill();
    x.save(); x.clip();
    const p = (mood === "shock" ? 0.05 : mood === "worry" ? 0.075 : 0.1) * z; x.fillStyle = INK; x.beginPath(); x.arc(look[0] * rx * 0.5, look[1] * ry * 0.45, p, 0, 6.2832); x.fill();
    // the upper lid: how much it covers and its slope give the feeling
    const lid = { smug: [0.46, 0.05], calm: [0.16, 0], worry: [0.12, -0.35], shock: [0, 0], angry: [0.36, 0.42], cry: [0.3, -0.5] }[mood], cover = Math.max(lid[0], blink);
    if (cover > 0.01) { const y0 = -ry + 2 * ry * cover, d = lid[1] * rx * s; x.fillStyle = o.lid || "#3B2A6B"; x.beginPath(); x.moveTo(-rx * 1.3, -ry * 1.4); x.lineTo(rx * 1.3, -ry * 1.4); x.lineTo(rx * 1.3, y0 - d); x.lineTo(-rx * 1.3, y0 + d); x.fill(); x.strokeStyle = INK; x.lineWidth = lw; x.beginPath(); x.moveTo(-rx * 1.3, y0 + d); x.lineTo(rx * 1.3, y0 - d); x.stroke(); }
    x.restore();
    x.strokeStyle = INK; x.lineWidth = lw; x.beginPath(); x.ellipse(0, 0, rx, ry, 0, 0, 6.2832); x.stroke(); x.restore();
  }
  // mouth
  const my = 0.4 * z - up, open = Math.max(o.talk || 0, mood === "shock" ? 0.8 : 0); x.fillStyle = INK; x.strokeStyle = INK; x.lineWidth = lw * 1.25; x.lineCap = "round";
  if (mood === "happy") { x.beginPath(); x.arc(0, my - 0.12 * z, 0.27 * z, 0.05 * Math.PI, 0.95 * Math.PI); x.closePath(); x.fill(); x.fillStyle = "#FF5C7A"; x.beginPath(); x.ellipse(0, my + 0.07 * z, 0.14 * z, 0.07 * z, 0, 0, 6.2832); x.fill(); }
  else if (open > 0.05) { x.beginPath(); x.ellipse(0, my + 0.02 * z, 0.13 * z * (mood === "shock" ? 0.95 : 1.2), 0.2 * z * open, 0, 0, 6.2832); x.fill(); if (open > 0.4) { x.fillStyle = "#FF5C7A"; x.beginPath(); x.ellipse(0, my + 0.02 * z + 0.11 * z * open, 0.08 * z, 0.07 * z * open, 0, 0, 6.2832); x.fill(); } }
  else if (mood === "smug") { x.beginPath(); x.moveTo(-0.14 * z, my + 0.02 * z); x.quadraticCurveTo(0.05 * z, my + 0.1 * z, 0.2 * z, my - 0.07 * z); x.stroke(); }
  else if (mood === "cry" || mood === "worry") { x.beginPath(); x.arc(0, my + 0.17 * z, 0.17 * z, 1.2 * Math.PI, 1.8 * Math.PI); x.stroke(); }
  else { x.beginPath(); x.moveTo(-0.12 * z, my); x.lineTo(0.12 * z, my); x.stroke(); }
  // drops
  const drop = (dx, dy, s) => { x.fillStyle = "#7FE3FF"; x.strokeStyle = INK; x.lineWidth = lw * 0.6; x.beginPath(); x.moveTo(dx, dy - s * 1.5); x.quadraticCurveTo(dx + s * 1.15, dy + s * 0.2, dx, dy + s); x.quadraticCurveTo(dx - s * 1.15, dy + s * 0.2, dx, dy - s * 1.5); x.fill(); x.stroke(); };
  if (mood === "worry") { const u = (t * 0.9 + seed) % 1; drop(0.7 * z, (-0.55 + u * 0.5) * z, 0.085 * z * (1 - u * 0.3)); }
  if (mood === "cry") for (const s of [-1, 1]) for (const k of [0, 0.5]) { const u = (t * 1.5 + k + (s > 0 ? 0.2 : 0)) % 1; drop(s * (0.36 + 0.3 * u) * z, (0.15 + 0.9 * u * u) * z, 0.075 * z * (1 - 0.4 * u)); }
  x.restore();
}
module.exports = { skin, ball, NO_FLAG, INK };
