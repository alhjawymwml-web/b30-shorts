// Captions, the floor badge, the end question and the sound on the pictures: node floor/cap.js EP.json t.json PICTURES audio.wav out.mp4 bold.ttf   (STILLS=12,40: only these pictures)
const { createCanvas, GlobalFonts, loadImage } = require("@napi-rs/canvas"), { spawn } = require("child_process"), fs = require("fs");
const [EP, TM, DIR, WAV, OUT, FONT] = process.argv.slice(2), ep = JSON.parse(fs.readFileSync(EP)), tm = JSON.parse(fs.readFileSync(TM)), W = 1080, H = 1920, FPS = ep.fps || 24, N = Math.floor(tm.total * FPS), COL = { n: "#ffe04a", ...ep.colors };
GlobalFonts.registerFromPath(FONT, "S"); const cv = createCanvas(W, H), x = cv.getContext("2d"); x.lineJoin = "round"; x.imageSmoothingQuality = "high";
const T = (s, X, Y, z, c) => { x.font = `${z}px S`; x.textAlign = "center"; x.textBaseline = "middle"; x.direction = "rtl"; x.lineWidth = z * .28; x.strokeStyle = "#0b0812"; x.strokeText(s, X, Y); x.fillStyle = c; x.fillText(s, X, Y); };
// Words that do not fit in one big line are shown in two steps, not in small letters.
const STICK = new Set("من على عن بس كل كم هاي عدد وين يا".split(" "));  // these words stay with the next one
tm.words.forEach((q, i, W) => { const n = W[i + 1]; if (n && n.g !== q.g && STICK.has(q.w) && i && W[i - 1].g === q.g && n.t - q.e < 0.25) q.g = n.g; });
const wide = (L) => { x.font = "90px S"; return L.reduce((a, q) => a + x.measureText(q.w).width + 24, -24); };
for (let i = 0; i < tm.words.length; ) {
  const L = tm.words.filter((q) => q.g === tm.words[i].g); if (L.length < 2 || wide(L) <= 940) { i += L.length; continue; }
  const cost = (k) => Math.max(wide(L.slice(0, k)), wide(L.slice(k))) + (STICK.has(L[k - 1].w) ? 400 : 0), k = L.map((_, j) => j).slice(1).reduce((a, b) => (cost(b) < cost(a) ? b : a)); L.slice(k).forEach((q) => (q.g += 0.001 * (i + k)));
}
const back = (k) => { k = Math.min(1, Math.max(0, k)) - 1; return Math.max(0, 1 + 2.7 * k ** 3 + 1.7 * k * k); };
const pop = (s, k, X, Y, z, c) => { if (k <= 0) return; const p = back(k); x.save(); x.translate(X, Y); x.scale(p, p); T(s, 0, 0, z, c); x.restore(); };
const SEG = { 0: "abcdef", 1: "bc", 2: "abged", 3: "abgcd", 4: "fgbc", 5: "afgcd", 6: "afgedc", 7: "abc", 8: "abcdefg", 9: "abcdfg" };
function led(n, X, Y, h) {  // the number of the floor like on the display of a lift
  const w = h * .52, g = h * .1, D = String(n), all = D.length * (w + g * 1.6) - g * 1.6; [...D].forEach((d, k) => { const X0 = X - all / 2 + k * (w + g * 1.6), bar = (a, b, c, e) => { x.beginPath(); x.moveTo(a, b); x.lineTo(c, e); x.stroke(); }, P = { a: [0, 0, 1, 0], b: [1, 0, 1, 1], c: [1, 1, 1, 2], d: [0, 2, 1, 2], e: [0, 1, 0, 2], f: [0, 0, 0, 1], g: [0, 1, 1, 1] }; x.lineCap = "round"; x.lineWidth = g; for (const s in P) { const [a, b, c, e] = P[s], q = .16; x.strokeStyle = SEG[d].includes(s) ? "#ff3b22" : "#3a1210"; const m = (v, o) => v + (o === v ? 0 : (o - v) * q); bar(X0 + m(a, c) * w, Y - h / 2 + m(b, e) * h / 2, X0 + m(c, a) * w, Y - h / 2 + m(e, b) * h / 2); } });
}
function badge(k) {  // "floor 8", at the start
  if (k <= 0) return; const p = back(k); x.save(); x.translate(540, 262); x.scale(p, p); x.fillStyle = "#14151b"; x.beginPath(); x.roundRect(-235, -72, 470, 144, 34); x.fill(); x.lineWidth = 7; x.strokeStyle = "#d8a53a"; x.stroke(); led(tm.floor, -140, 0, 86); x.font = "82px S"; x.textAlign = "center"; x.textBaseline = "middle"; x.direction = "rtl"; x.fillStyle = "#fff"; x.fillText("الطابق", 68, 2); x.restore();
}
async function frame(v) {
  const t = v / FPS, w = tm.words, i = w.findLastIndex((q) => q.t <= t + .03), s = tm.scenes[Math.max(0, tm.scenes.findLastIndex((q) => q.t <= t + 1e-6))], e = t - s.t - s.end, ask = (ep.ask || {})[s.name]; x.drawImage(await loadImage(`${DIR}/${String(v).padStart(5, "0")}.jpg`), 0, 0, W, H);
  if (t < tm.scenes[0].len) badge((t - .1) / .25);
  if (ask && e > .1) { pop(ask[0], (e - .1) / .2, 540, 1430, 100, "#ffe04a"); pop(ask[1], (e - .35) / .2, 540, 1560, 62, "#fff"); return; }
  if (i < 0) return; const L = w.filter((q) => q.g === w[i].g); if (t > L.at(-1).e + .35) return;
  let z = 90, m; const sp = 24, tot = () => { x.font = `${z}px S`; m = L.map((q) => x.measureText(q.w).width); return m.reduce((a, b) => a + b) + sp * (L.length - 1); }; let q0 = tot(); while (q0 > 940) { z -= 3; q0 = tot(); }
  let X = 540 + q0 / 2; L.forEach((q, k) => { const a = q === w[i], p = a ? 1 + .12 * Math.max(0, 1 - (t - q.t) / .12) : 1; x.save(); x.translate(X - m[k] / 2, 1490); x.scale(p, p); T(q.w, 0, 0, z, a ? COL[s.who] || COL.n : "#fff"); x.restore(); X -= m[k] + sp; });
}
(async () => {
  if (process.env.STILLS) { for (const v of process.env.STILLS.split(",")) { await frame(+v); fs.writeFileSync(`${OUT}-${v.padStart(5, "0")}.jpg`, cv.toBuffer("image/jpeg", 88)); } return; }
  const ff = spawn("ffmpeg", ["-v", "error", "-y", "-f", "rawvideo", "-pix_fmt", "rgba", "-s", `${W}x${H}`, "-r", FPS, "-i", "-", "-i", WAV, "-c:v", "libx264", "-preset", "medium", "-crf", "18", "-pix_fmt", "yuv420p", "-c:a", "aac", "-b:a", "192k", "-shortest", "-movflags", "+faststart", OUT], { stdio: ["pipe", "inherit", "inherit"] });
  for (let v = 0; v < N; v++) { await frame(v); if (!ff.stdin.write(Buffer.from(cv.data()))) await new Promise((r) => ff.stdin.once("drain", r)); }
  ff.stdin.end(); await new Promise((r) => ff.on("close", r)); console.log("FILM_OK", tm.total.toFixed(1), "s", N, "pictures");
})();
