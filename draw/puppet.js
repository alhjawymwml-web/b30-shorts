// A drawn picture speaks without any model: the mouth is drawn new for every frame from the sound (t.json), eyes blink, the camera moves. For days when the free minutes of the moving model are used up.
// node draw/puppet.js draw/f03.json 9 t.json OUT.mp4     In the shot: "puppet": {"mouth": [x, y, width, height], "cover": [x, y, w, h], "skin": [x, y] (colour taken there), "stache": [x, y, w], "eyes": [[x, y, r], ..], "big": 1, "zoom": [from, to, x, y], "shake": 0..1}   (numbers in pixels of the picture)
const { createCanvas, loadImage } = require("@napi-rs/canvas"), fs = require("fs"), { spawn } = require("child_process"), [EP, N, TM, OUT] = process.argv.slice(2);
const e = JSON.parse(fs.readFileSync(EP)), s = e.shots.find((q) => q.n === +N), p = s.puppet, tm = JSON.parse(fs.readFileSync(TM)), F = 24, W = 1080, H = 1920, INK = "#0d0b0b", a = Math.round(s.from * F), n = Math.round(s.to * F) - a;
const ease = (t) => { t = Math.max(0, Math.min(1, t)); return t * t * (3 - 2 * t); }, hash = (k) => { const v = Math.sin(k * 127.1 + 11.7) * 43758.5; return v - Math.floor(v); };
(async () => {
  const im = await loadImage(s.pic), k = Math.max(W / im.width, H / im.height), c = createCanvas(W, H), x = c.getContext("2d"), t = createCanvas(im.width, im.height).getContext("2d"); t.drawImage(im, 0, 0); x.imageSmoothingQuality = "high"; x.lineJoin = x.lineCap = "round";
  const col = (q) => { const d = t.getImageData(q[0], q[1], 1, 1).data; return `rgb(${d[0]},${d[1]},${d[2]})`; }, skin = p.skin && col(p.skin);
  const stache = ([X, Y, w], up) => { const z = w / 170; x.save(); x.translate(X, Y - up); x.scale(z, z); x.beginPath(); x.moveTo(0, 4); x.bezierCurveTo(-20, -14, -46, -12, -62, 14); x.bezierCurveTo(-68, 26, -76, 32, -85, 32); x.bezierCurveTo(-80, 46, -52, 48, -36, 40); x.bezierCurveTo(-20, 34, -8, 26, 0, 20); x.bezierCurveTo(8, 26, 20, 34, 36, 40); x.bezierCurveTo(52, 48, 80, 46, 85, 32); x.bezierCurveTo(76, 32, 68, 26, 62, 14); x.bezierCurveTo(46, -12, 20, -14, 0, 4); x.closePath(); x.fillStyle = "#85898c"; x.fill(); x.lineWidth = 3.2 / z; x.strokeStyle = INK; x.stroke(); x.restore(); };
  const ff = spawn("ffmpeg", ["-v", "error", "-y", "-f", "image2pipe", "-c:v", "mjpeg", "-r", F, "-i", "-", "-c:v", "libx264", "-crf", "14", "-pix_fmt", "yuv420p", OUT], { stdio: ["pipe", "inherit", "inherit"] }); let m = 0;
  for (let i = 0; i < n; i++) {
    const T = i / F, v = s.quiet ? 0 : tm.mouth[a + i] || 0; m += (v - m) * (v > m ? 0.75 : 0.5); const z = p.zoom || [1, 1.05, im.width / 2, im.height * 0.42], q = z[0] + (z[1] - z[0]) * ease(i / n), sh = (p.shake || 0) * (s.quiet ? i / n : m) * 5;
    x.setTransform(1, 0, 0, 1, 0, 0); x.translate(W / 2 + Math.sin(T * 71) * sh, H / 2 + Math.cos(T * 83) * sh); x.scale(k * q, k * q); const cx = Math.max(W / 2 / k / q + 3, Math.min(im.width - W / 2 / k / q - 3, z[2])), cy = Math.max(H / 2 / k / q + 3, Math.min(im.height - H / 2 / k / q - 3, z[3])); x.translate(-(q > 1.02 ? cx : im.width / 2), -(q > 1.02 ? cy : im.height / 2)); x.drawImage(im, 0, 0);
    if (p.mouth) {
      const [X, Y, w, h] = p.mouth, o = h * m; x.fillStyle = skin; x.beginPath(); x.ellipse(p.cover[0], p.cover[1], p.cover[2], p.cover[3], 0, 0, 7); x.fill(); x.strokeStyle = INK; x.lineWidth = p.big ? 4 : 2.6;
      if (o < h * 0.12) { x.beginPath(); x.moveTo(X - w * 0.42, Y + 2); x.quadraticCurveTo(X, Y + (p.big ? -h * 0.1 : 5), X + w * 0.42, Y + 2); x.stroke(); }
      else { const y = Y, b = y + o, g = w * (0.5 - 0.1 * m), B = w * (p.big ? 0.62 : 0.4); x.save(); x.beginPath(); x.moveTo(X - g, y); x.quadraticCurveTo(X, y - o * 0.08, X + g, y); x.bezierCurveTo(X + B, y + o * 0.55, X + B * 0.9, b, X, b); x.bezierCurveTo(X - B * 0.9, b, X - B, y + o * 0.55, X - g, y); x.closePath(); x.fillStyle = "#2a0508"; x.fill(); x.save(); x.clip(); x.fillStyle = "#d8606c"; x.beginPath(); x.ellipse(X, b + o * 0.08, w * 0.34, o * 0.42, 0, 0, 7); x.fill(); x.fillStyle = "#fff"; x.fillRect(X - w, y - o * 0.1, 2 * w, Math.min(o * 0.26, h * 0.2)); x.restore(); x.stroke(); x.restore(); }
    }
    if (p.stache) stache(p.stache, m * (p.big ? 9 : 3));
    const bl = hash(Math.floor(T * 1.3) + s.n * 7) > 0.35 && (T * 1.3) % 1 < 0.14; if (p.eyes && bl) for (const [X, Y, r, c2] of p.eyes) { x.fillStyle = c2 ? col(c2) : skin; x.beginPath(); x.ellipse(X, Y, r, r, 0, 0, 7); x.fill(); x.strokeStyle = INK; x.lineWidth = r > 25 ? 4 : 2.6; x.beginPath(); x.moveTo(X - r * 0.8, Y + 2); x.quadraticCurveTo(X, Y + r * 0.5, X + r * 0.8, Y + 2); x.stroke(); }
    if (!ff.stdin.write(c.toBuffer("image/jpeg", 95))) await new Promise((r) => ff.stdin.once("drain", r));
  }
  ff.stdin.end(); ff.on("close", (q) => console.log("PUPPET", s.n, n, "pictures", q));
})();
