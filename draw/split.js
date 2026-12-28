// Two drawings side by side with a sign between them: the quarrel of a film can be read in the first second without sound. node draw/split.js draw/f08.json SHOT t.json OUT.mp4      STILLS=0,1.2 = only these seconds, as OUT-0.jpg
// In the shot: "own": "draw/split.js", "sign": "=", "y": height of the sign, "two": [{"pic", "x": middle, "y": which row of the picture lies on the height of the sign, "z": zoom, "word": the word that makes this side jump, "mouth": [x, y, skin x, skin y], "bubble": [x, y]}, ..]   (x, y in pixels of the picture)
const { createCanvas, loadImage, GlobalFonts } = require("@napi-rs/canvas"), fs = require("fs"), { spawn } = require("child_process"), [EP, N, TM, OUT] = process.argv.slice(2);
const e = JSON.parse(fs.readFileSync(EP)), s = e.shots.find((q) => q.n === +N), tm = JSON.parse(fs.readFileSync(TM)), F = 24, W = 1080, H = 1920, INK = "#17110f", a = Math.round(s.from * F), n = Math.round(s.to * F) - a, Y = s.y || 1240;
const c = createCanvas(W, H), x = c.getContext("2d"), bump = (t, k = .3) => (t < 0 || t > k ? 0 : Math.sin((t / k) * Math.PI) * (1 - t / k)), at = (w) => (tm.words.find((q) => q.t >= s.from - .02 && q.w.includes(w)) || { t: 99 }).t - s.from; x.lineJoin = "round"; x.imageSmoothingQuality = "high";
GlobalFonts.registerFromPath(process.env.FONT || "bold.ttf", "S");
(async () => {
  const S = []; for (const q of s.two) { const im = await loadImage(q.pic), hd = q.pic.replace(".png", "-hd.jpg"), t = createCanvas(im.width, im.height).getContext("2d"); t.drawImage(im, 0, 0); const d = q.mouth && t.getImageData(q.mouth[2], q.mouth[3], 1, 1).data; S.push({ ...q, im, hd: fs.existsSync(hd) ? await loadImage(hd) : im, skin: d && `rgb(${d[0]},${d[1]},${d[2]})`, on: at(q.word) }); }
  let m = 0;
  const frame = (i) => {
    const T = i / F, v = tm.mouth[a + i] || 0; m += (v - m) * (v > m ? .75 : .5); const hit = T < .1 ? 0 : bump(T - .1, .35); x.setTransform(1, 0, 0, 1, 0, 0); x.fillStyle = INK; x.fillRect(0, 0, W, H);
    S.forEach((q, j) => {
      const b = bump(T - q.on, .45), k = 1.875 * (q.z || 1) * (1 + .02 * T + .16 * b), dim = S.some((o) => o !== q && T >= o.on && T < o.on + .7) ? .30 : 0; x.save(); x.beginPath(); x.rect(j ? W / 2 : 0, 0, W / 2, H); x.clip();
      x.translate((j ? .75 : .25) * W + (j ? 1 : -1) * (1 - Math.min(1, T / .16)) * 46 + Math.sin(T * 90) * 9 * (b + hit * .6), Y + Math.cos(T * 77) * 6 * (b + hit * .6)); x.scale(k, k); x.translate(-q.x, -q.y); if (q.bubble) x.translate(0, Math.sin(T * 2.6) * 1.6); x.drawImage(q.hd, 0, 0, q.im.width, q.im.height);
      if (q.mouth) { const [X, V] = q.mouth, h = 3 + 13 * m, w = 11 - 2 * m; x.fillStyle = q.skin; x.beginPath(); x.ellipse(X, V, 19, 17, 0, 0, 7); x.fill(); x.beginPath(); x.ellipse(X, V, w, h, 0, 0, 7); x.fillStyle = "#2a0508"; x.fill(); x.lineWidth = 2.6; x.strokeStyle = INK; x.stroke(); }
      if (q.bubble) { const g = (T * .75 + .45) % 1, r = 5 + 20 * Math.sin(g * Math.PI * .5); if (b < .02) { x.beginPath(); x.ellipse(q.bubble[0] + r * .7, q.bubble[1] + r * .8, r, r, 0, 0, 7); x.fillStyle = "#bfe9ffb0"; x.fill(); x.lineWidth = 2.4; x.strokeStyle = INK; x.stroke(); x.beginPath(); x.ellipse(q.bubble[0] + r * .4, q.bubble[1] + r * .45, r * .2, r * .28, .6, 0, 7); x.fillStyle = "#fff"; x.fill(); } }
      if (dim) { x.setTransform(1, 0, 0, 1, 0, 0); x.fillStyle = `rgba(23,17,15,${dim})`; x.fillRect(0, 0, W, H); } x.restore();
    });
    x.fillStyle = INK; x.fillRect(W / 2 - 7, 0, 14, H); const p = 1 + .5 * hit + .06 * Math.sin(T * 5); x.save(); x.translate(W / 2, Y); x.scale(p, p); x.rotate(Math.sin(T * 60) * .05 * hit); x.beginPath(); x.ellipse(0, 0, 74, 74, 0, 0, 7); x.fillStyle = "#ffd83d"; x.fill(); x.lineWidth = 12; x.strokeStyle = INK; x.stroke(); x.fillStyle = INK;
    if (s.sign === "=") { x.fillRect(-36, -25, 72, 17); x.fillRect(-36, 9, 72, 17); } else { x.font = "92px S"; x.textAlign = "center"; x.textBaseline = "middle"; x.fillText(s.sign, 0, 4); } x.restore();
    return c.toBuffer("image/jpeg", 95);
  };
  if (process.env.STILLS) { for (const q of process.env.STILLS.split(",")) { for (let i = 0; i < q * F; i++) m += ((tm.mouth[a + i] || 0) - m) * .6; fs.writeFileSync(`${OUT}-${q}.jpg`, frame(Math.round(q * F))); } return; }
  const ff = spawn("ffmpeg", ["-v", "error", "-y", "-f", "image2pipe", "-c:v", "mjpeg", "-r", F, "-i", "-", "-c:v", "libx264", "-crf", "14", "-pix_fmt", "yuv420p", OUT], { stdio: ["pipe", "inherit", "inherit"] });
  for (let i = 0; i < n; i++) if (!ff.stdin.write(frame(i))) await new Promise((r) => ff.stdin.once("drain", r));
  ff.stdin.end(); ff.on("close", (q) => console.log("SPLIT", s.n, n, "pictures", q));
})();
