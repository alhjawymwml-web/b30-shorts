// Captions, the end question and the sound on the pictures of farhan.py: node hero/cap.js t.json PICTURES audio.wav out.mp4 bold.ttf "line 1" "line 2"   (STILLS=12,40: only these pictures)
const { createCanvas, GlobalFonts, loadImage } = require("@napi-rs/canvas"), { spawn } = require("child_process"), fs = require("fs");
const [TM, DIR, WAV, OUT, FONT, Q1, Q2] = process.argv.slice(2), tm = JSON.parse(fs.readFileSync(TM)), W = 1080, H = 1920, FPS = 24, N = Math.floor(tm.total * FPS);
GlobalFonts.registerFromPath(FONT, "S"); const cv = createCanvas(W, H), x = cv.getContext("2d"); x.lineJoin = "round"; x.imageSmoothingQuality = "high";
const CAPS = fs.existsSync(`${DIR}/caps.json`) ? JSON.parse(fs.readFileSync(`${DIR}/caps.json`)) : [];
const T = (s, X, Y, z, c) => { x.font = `${z}px S`; const w0 = x.measureText(s).width; if (w0 > 960) { z *= 960 / w0; x.font = `${z}px S`; } x.textAlign = "center"; x.textBaseline = "middle"; x.direction = "rtl"; x.lineWidth = z * .28; x.strokeStyle = "#0b0812"; x.strokeText(s, X, Y); x.fillStyle = c; x.fillText(s, X, Y); };
const pop = (s, k, X, Y, z, c) => { if (k <= 0) return; k = Math.min(1, k) - 1; const p = 1 + 2.7 * k ** 3 + 1.7 * k * k; if (p <= 0) return; x.save(); x.translate(X, Y); x.scale(p, p); T(s, 0, 0, z, c); x.restore(); };
const BOARD = fs.existsSync(`${DIR}/board.json`) && JSON.parse(fs.readFileSync(`${DIR}/board.json`));  // {"title", "money": 1, "y", "at": {scene: [a value for every word]}}: a drawn sign whose number changes with the words
const STEPS = BOARD ? tm.scenes.flatMap((s) => (BOARD.at[s.name] || []).map((v, i) => ({ v, t: ((tm.words.filter((w) => w.t >= s.t - .01 && w.t < s.t + s.len)[i] || s).t) }))) : [];
function board(t) {
  const i = Math.max(0, STEPS.findLastIndex((q) => q.t <= t)), a = STEPS[Math.max(0, i - 1)], b = STEPS[i], k = Math.min(1, (t - b.t) / .25), v = Math.round(a.v + (b.v - a.v) * k), end = STEPS.at(-1), h = (b.v - STEPS[0].v) / (end.v - STEPS[0].v || 1), col = !h ? "#3ecf5b" : h < .95 ? "#ffa51f" : "#ff4a3a", hit = i ? Math.max(0, 1 - (t - b.t) / .22) : 0, Y = BOARD.y || 226, on = !(h >= .95 && t - b.t > .4 && t - b.t < 2.2 && Math.floor(t * 7) % 2);
  x.save(); x.translate(540 + Math.sin(t * 90) * 7 * hit, Y); x.scale(1 + .06 * hit, 1 + .06 * hit); x.lineJoin = "round"; x.textAlign = "center"; x.textBaseline = "middle"; x.direction = "rtl"; x.fillStyle = "#6d4a35"; x.strokeStyle = "#17110f"; x.lineWidth = 8; x.beginPath(); x.roundRect(-290, -112, 580, 224, 26); x.fill(); x.stroke(); x.fillStyle = "#20211f"; x.lineWidth = 6; x.beginPath(); x.roundRect(-266, -90, 532, 180, 14); x.fill(); x.stroke();
  x.fillStyle = "#f3ead6"; x.font = "44px S"; x.fillText(BOARD.title, 0, -48); if (on) { x.fillStyle = col; x.font = "104px S"; x.direction = "ltr"; x.fillText((BOARD.money ? v.toLocaleString("en-US") : String(v)) , BOARD.money && i ? -26 : 0, 34); if (BOARD.money && i) { x.beginPath(); x.moveTo(232, -4); x.lineTo(258, 34); x.lineTo(206, 34); x.closePath(); x.fill(); x.fillRect(222, 32, 20, 32); } } x.restore();
}
async function frame(v) {
  const t = v / FPS, w = tm.words, i = w.findLastIndex((q) => q.t <= t + .03), s = tm.scenes[Math.max(0, tm.scenes.findLastIndex((q) => q.t <= t + 1e-6))], last = tm.scenes.at(-1), ask = CAPS.find((q) => q.ask), e = t - Math.max(last.t + last.end, ask ? ask.t : 0); x.drawImage(await loadImage(`${DIR}/${String(v).padStart(5, "0")}.jpg`), 0, 0, W, H);
  if (process.env.NOTE) { x.font = "34px S"; const nw = x.measureText(process.env.NOTE).width + 44; x.fillStyle = "#0b0812c8"; x.beginPath(); x.roundRect(540 - nw / 2, 46, nw, 58, 18); x.fill(); x.textAlign = "center"; x.textBaseline = "middle"; x.direction = "rtl"; x.fillStyle = "#fff"; x.fillText(process.env.NOTE, 540, 76); }  // above the board, never on its words
  if (BOARD) board(t); if (e > .15) { pop(Q1, (e - .15) / .2, 540, 1420, 92, "#ffe04a"); pop(Q2, (e - .4) / .2, 540, 1545, 60, "#fff"); return; }
  if (i < 0) return; const L = w.filter((q) => q.g === w[i].g); if (t > L.at(-1).e + .35) return;
  const loud = s.name === "boom" || s.name === "again", on = s.who === "f" ? (loud ? "#ff5340" : "#ffe04a") : "#6fd6ff"; let z = loud ? 124 : 90, m; const sp = 36, tot = () => { x.font = `${z}px S`; m = L.map((q) => x.measureText(q.w).width); return m.reduce((a, b) => a + b) + sp * (L.length - 1); }; let q0 = tot(); while (q0 > 900) { z -= 3; q0 = tot(); }
  const CY = (CAPS.findLast((q) => q.t <= L[0].t + .05) || { y: 1490 }).y; let X = 540 + q0 / 2 + (loud ? Math.sin(v * 2.4) * 9 : 0); L.forEach((q, k) => { const a = q === w[i], p = a ? 1 + .12 * Math.max(0, 1 - (t - q.t) / .12) : 1; x.save(); x.translate(X - m[k] / 2, CY); x.scale(p, p); T(q.w, 0, 0, z, a || loud ? on : "#fff"); x.restore(); X -= m[k] + sp; });
}
(async () => {
  if (process.env.STILLS) { for (const v of process.env.STILLS.split(",")) { await frame(+v); fs.writeFileSync(`st-${v.padStart(5, "0")}.jpg`, cv.toBuffer("image/jpeg", 88)); } return; }
  const ff = spawn("ffmpeg", ["-v", "error", "-y", "-f", "rawvideo", "-pix_fmt", "rgba", "-s", `${W}x${H}`, "-r", FPS, "-i", "-", "-i", WAV, "-c:v", "libx264", "-preset", "medium", "-crf", "18", "-pix_fmt", "yuv420p", "-c:a", "aac", "-b:a", "192k", "-shortest", "-movflags", "+faststart", OUT], { stdio: ["pipe", "inherit", "inherit"] });
  for (let v = 0; v < N; v++) { await frame(v); if (!ff.stdin.write(Buffer.from(cv.data()))) await new Promise((r) => ff.stdin.once("drain", r)); }
  ff.stdin.end(); await new Promise((r) => ff.on("close", r)); console.log("FILM_OK", tm.total.toFixed(1), "s", N, "pictures");
})();
