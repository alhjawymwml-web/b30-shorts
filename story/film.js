// Puts the captions, the peephole ring, the end question and the sound on the pictures of film.py:
// node film.js ep2.json t.json PICTURES audio.wav out.mp4 bold.ttf    (STILLS=12,40 writes only these pictures as st-N.jpg)
const { createCanvas, GlobalFonts, loadImage } = require("@napi-rs/canvas"), { spawn } = require("child_process"), fs = require("fs");
const [EP, TM, DIR, WAV, OUT, FONT] = process.argv.slice(2), ep = JSON.parse(fs.readFileSync(EP)), tm = JSON.parse(fs.readFileSync(TM)), W = 1080, H = 1920, FPS = 24, N = Math.floor(tm.total * FPS);
GlobalFonts.registerFromPath(FONT, "S"); const cv = createCanvas(W, H), x = cv.getContext("2d"); x.lineJoin = "round"; x.imageSmoothingQuality = "high";
const cl = (v) => Math.max(0, Math.min(1, v));
const txt = (s, X, Y, z, c, a = 1) => { x.globalAlpha = a; x.font = `${z}px S`; x.textAlign = "center"; x.textBaseline = "middle"; x.direction = "rtl"; x.lineWidth = z * 0.28; x.strokeStyle = "#05050c"; x.strokeText(s, X, Y); x.fillStyle = c; x.fillText(s, X, Y); x.globalAlpha = 1; };
function caption(t) {
  const w = tm.words, i = w.findLastIndex((q) => q.t <= t + 0.03); if (i < 0) return;
  const L = w.filter((q) => q.g === w[i].g); if (t > L[L.length - 1].e + 0.45) return;
  let z = 82, m; const sp = 24, tot = () => { x.font = `${z}px S`; m = L.map((q) => x.measureText(q.w).width); return m.reduce((a, b) => a + b) + sp * (L.length - 1); }; let T = tot(); while (T > 900) { z -= 3; T = tot(); }
  let X = 540 + T / 2; L.forEach((q, k) => { const on = q === w[i], p = on ? 1 + 0.1 * Math.max(0, 1 - (t - q.t) / 0.12) : 1; x.save(); x.translate(X - m[k] / 2, 1500); x.scale(p, p); txt(q.w, 0, 0, z, on ? "#ffe04a" : "#fff"); x.restore(); X -= m[k] + sp; });
}
async function frame(v) {
  const t = v / FPS, k = Math.max(0, tm.scenes.findLastIndex((s) => s.t <= t + 1e-6)), s = tm.scenes[k], T = t - s.t, n = ep.lines[k].scene, im = await loadImage(`${DIR}/${String(v).padStart(5, "0")}.jpg`); x.drawImage(im, 0, 0, W, H);
  if (n === "peep" || n === "seven") {
    const o = n === "peep" ? 0.12 + 0.88 * cl(T / 0.35) : 1, r = 520 * o; x.save(); x.beginPath(); x.rect(0, 0, W, H); x.moveTo(540 + r, 830); x.arc(540, 830, r, 0, 2 * Math.PI, true); x.fillStyle = "#030306"; x.fill("evenodd"); x.restore();
    const g = x.createRadialGradient(540, 830, r * 0.55, 540, 830, r + 2); g.addColorStop(0, "rgba(3,3,6,0)"); g.addColorStop(1, "rgba(3,3,6,0.94)"); x.fillStyle = g; x.beginPath(); x.arc(540, 830, r + 2, 0, 2 * Math.PI); x.fill(); x.lineWidth = 16; x.strokeStyle = "#6f5423"; x.beginPath(); x.arc(540, 830, r + 6, 0, 2 * Math.PI); x.stroke();
  }
  caption(t);
  const f = (n === "stay" || n === "paper") && T < 0.12 ? 0.75 * (1 - T / 0.12) : 0; if (f) { x.fillStyle = `rgba(255,255,255,${f})`; x.fillRect(0, 0, W, H); } // a flash when he remembers
  if (n === "paper") { const q = cl((T - s.end - 1.8) / 0.25); if (q) { txt("منو اللي يدگ الباب؟", 540, 330, 82, "#ffe04a", q); txt("اكتبها بالتعليقات", 540, 440, 56, "#fff", q); } }
}
(async () => {
  if (process.env.STILLS) { for (const v of process.env.STILLS.split(",")) { await frame(+v); fs.writeFileSync(`st-${v.padStart(5, "0")}.jpg`, cv.toBuffer("image/jpeg", 88)); } return; }
  const ff = spawn("ffmpeg", ["-v", "error", "-y", "-f", "rawvideo", "-pix_fmt", "rgba", "-s", `${W}x${H}`, "-r", FPS, "-i", "-", "-i", WAV, "-c:v", "libx264", "-preset", "medium", "-crf", "18", "-pix_fmt", "yuv420p", "-c:a", "aac", "-b:a", "192k", "-shortest", "-movflags", "+faststart", OUT], { stdio: ["pipe", "inherit", "inherit"] });
  for (let v = 0; v < N; v++) { await frame(v); if (!ff.stdin.write(Buffer.from(cv.data()))) await new Promise((r) => ff.stdin.once("drain", r)); }
  ff.stdin.end(); await new Promise((r) => ff.on("close", r)); console.log("FILM_OK", tm.total.toFixed(1), "s", N, "pictures");
})();
