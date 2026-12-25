// "الطابق الجاي": the lift that opens and closes every episode. Used by the demo below; later by all episodes.
// node lift.js FRAMES_DIR OUT.mp4 AUDIO.wav   (FRAMES_DIR has a001.jpg.. for the start and b001.jpg.. for the end of an episode)
const { createCanvas, GlobalFonts, loadImage } = require(require("path").resolve("node_modules/@napi-rs/canvas"));
const fs = require("fs"), { spawn } = require("child_process"); GlobalFonts.registerFromPath("bold.ttf", "S");
const W = 1080, H = 1920, FPS = 30, P2 = Math.PI * 2, cv = createCanvas(W, H), x = cv.getContext("2d");
const cl = (v) => Math.max(0, Math.min(1, v)), ez = (t) => ((t = cl(t)), t * t * (3 - 2 * t));
const lg = (a, b, c, d, ...s) => { const g = x.createLinearGradient(a, b, c, d); s.forEach((q, i) => g.addColorStop(i / (s.length - 1), q)); return g; };
const box = (X, Y, w, h, c, r = 0) => { x.beginPath(); x.roundRect(X, Y, w, h, r); x.fillStyle = c; x.fill(); };
const txt = (s, X, Y, z, c, lw = 0) => { x.font = `${z}px S`; x.textAlign = "center"; x.textBaseline = "middle"; if (lw) { x.lineWidth = lw; x.lineJoin = "round"; x.strokeStyle = "#07080d"; x.strokeText(s, X, Y); } x.fillStyle = c; x.fillText(s, X, Y); };
const arrow = (X, Y, k, c) => { x.beginPath(); [[0, -190], [185, 25], [78, 25], [78, 175], [-78, 175], [-78, 25], [-185, 25]].forEach((p, i) => x[i ? "lineTo" : "moveTo"](X + p[0] * k, Y + p[1] * k)); x.closePath(); x.fillStyle = x.strokeStyle = c; x.lineWidth = 34 * k; x.lineJoin = "round"; x.fill(); x.stroke(); };
const DX = 130, DY = 400, DW = 820, DH = 1330; // the opening
// open: 0 closed, 1 open. from, to, roll: the number on the display. lit: the button. zoom: 0 the whole lift, 1 only what is behind the doors
function lift(behind, { open = 0, from = 0, to = 1, roll = 1, lit = 0, zoom = 0, shake = 0, t = 0 }) {
  x.setTransform(1, 0, 0, 1, 0, 0); x.fillStyle = "#08090d"; x.fillRect(0, 0, W, H); const k = 1 + zoom * 0.62, cx = 540, cy = DY + DH / 2;
  if (zoom >= 1) return x.drawImage(behind, 0, 0, W, H);
  x.save(); x.translate(cx + shake * Math.sin(t * 95) * 5, 960 + (cy - 960) * (1 - zoom) + shake * Math.cos(t * 70) * 4); x.scale(k, k); x.translate(-cx, -cy);
  box(-300, -400, 1700, 3000, lg(0, 0, 0, H, "#262b38", "#171a24", "#0d0f16")); for (let q = -300; q < 1400; q += 9) { x.fillStyle = "#ffffff06"; x.fillRect(q, -400, 3, 3000); }
  x.save(); x.beginPath(); x.rect(DX, DY, DW, DH); x.clip(); const s = Math.max(DW / W, DH / H) * (1 + 0.02 * zoom), full = 1 / k, z = s + (full - s) * ez(zoom); // the picture grows until it is exactly the full screen
  x.drawImage(behind, cx - (W * z) / 2, cy - (H * z) / 2, W * z, H * z); x.fillStyle = `rgba(0,0,0,${0.45 * (1 - ez(open))})`; x.fillRect(DX, DY, DW, DH);
  const o = ez(open) * (DW / 2 + 6); for (const d of [-1, 1]) { const X = d < 0 ? DX - o : DX + DW / 2 + o; x.fillStyle = lg(X, 0, X + DW / 2, 0, ...(d < 0 ? ["#6b7384", "#a9b2c3", "#7d8596", "#c6cedb"] : ["#c6cedb", "#7d8596", "#a9b2c3", "#6b7384"])); x.fillRect(X, DY, DW / 2, DH); for (let q = 0; q < DW / 2; q += 5) { x.fillStyle = q % 10 ? "#ffffff0a" : "#0000000d"; x.fillRect(X + q, DY, 2, DH); } x.fillStyle = "#1a1d27"; x.fillRect(d < 0 ? X + DW / 2 - 5 : X, DY, 5, DH); }
  if (open > 0 && open < 1) { x.globalCompositeOperation = "lighter"; const g = x.createLinearGradient(cx - o - 60, 0, cx + o + 60, 0); g.addColorStop(0, "#ffb0b800"); g.addColorStop(0.5, "#ffd9dd"); g.addColorStop(1, "#ffb0b800"); x.globalAlpha = 0.5 * (1 - open); x.fillStyle = g; x.fillRect(DX, DY, DW, DH); }
  x.restore(); x.lineWidth = 26; x.strokeStyle = lg(0, DY, 0, DY + DH, "#c9d0dc", "#5a6171", "#aab2c1"); x.strokeRect(DX - 13, DY - 13, DW + 26, DH + 26);
  box(290, 130, 500, 190, "#3a4050", 34); box(304, 144, 472, 162, "#0b0508", 24); x.save(); x.beginPath(); x.roundRect(304, 144, 472, 162, 24); x.clip(); x.shadowColor = "#ff2745"; x.shadowBlur = 32; arrow(420, 226 - ((t * 60) % 1) * 0, 0.29, "#ff3b55");
  const u = ez(roll); txt(String(from), 640, 230 - u * 170, 128, "#ff5a70"); txt(String(to), 640, 400 - u * 170, 128, "#ff5a70"); x.restore();
  x.save(); x.beginPath(); x.arc(1026, 1060, 40, 0, P2); x.fillStyle = "#12141b"; x.fill(); x.lineWidth = 8; x.strokeStyle = lit ? "#ff2745" : "#6d7587"; if (lit) { x.shadowColor = "#ff2745"; x.shadowBlur = 40; } x.stroke(); arrow(1026, 1060, 0.1, lit ? "#ffd9de" : "#6d7587"); x.restore();
  x.restore();
}
module.exports = { lift, cv, txt, x };
if (require.main === module) (async () => {
  const [, , D, OUT, WAV] = process.argv, L = async (p) => Promise.all(fs.readdirSync(D).filter((f) => f[0] === p).sort().map((f) => loadImage(`${D}/${f}`))), A = await L("a"), B = await L("b");
  const T0 = 0.75, CUT = T0 + A.length / FPS, T1 = CUT + B.length / FPS, END = T1 + 2.6, N = Math.round(END * FPS);
  if (process.env.INFO) return console.log(JSON.stringify({ T0, CUT, T1, END }));
  const ff = spawn("ffmpeg", ["-v", "error", "-y", "-f", "rawvideo", "-pix_fmt", "rgba", "-s", `${W}x${H}`, "-r", FPS, "-i", "-", "-i", WAV, "-c:v", "libx264", "-crf", "18", "-pix_fmt", "yuv420p", "-c:a", "aac", "-b:a", "192k", "-shortest", "-movflags", "+faststart", OUT], { stdio: ["pipe", "inherit", "inherit"] });
  for (let v = 0; v < N; v++) {
    const t = v / FPS;
    if (t < CUT) lift(A[Math.max(0, Math.min(A.length - 1, Math.round((t - T0) * FPS)))], { t, from: 0, to: 1, roll: (t - 0.1) / 0.4, lit: t > 0.05, shake: t < 0.6 ? 1 - t / 0.6 : 0, open: (t - 0.6) / 0.5, zoom: ez((t - 0.7) / 0.6) });
    else { const b = B[Math.min(B.length - 1, Math.round((t - CUT) * FPS))], q = t - T1 + 0.5; lift(b, { t, from: 1, to: 2, roll: (q - 1.1) / 0.45, lit: q > 1, shake: q > 1.1 ? 0.5 : 0, open: 1 - (q - 0.45) / 0.45, zoom: 1 - ez(q / 0.5) });
      if (q > 1.35) { x.setTransform(1, 0, 0, 1, 0, 0); const u = ez((q - 1.35) / 0.25); x.save(); x.translate(540, 960); x.scale(0.8 + 0.2 * u, 0.8 + 0.2 * u); x.globalAlpha = u; txt("الطابق الجاي", 0, -110, 104, "#ff4a62", 30); txt("غرفة تسمع بيها دمك", 0, 30, 72, "#fff", 26); x.restore(); } }
    if (!ff.stdin.write(Buffer.from(cv.data()))) await new Promise((r) => ff.stdin.once("drain", r));
  }
  ff.stdin.end(); await new Promise((r) => ff.on("close", r)); console.log("LIFT_OK", END.toFixed(1), "s");
})();
