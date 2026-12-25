// Trial: the race of ../engine.js, drawn in 3D by scene.html in Chrome. It changes nothing in the daily videos.
// It takes engine.js as it is (race, timeline, sound, texts) and only swaps the drawing of the track.
// Use: node make3d.js, in a folder with job.json, bold.ttf and node_modules (see run3d.sh). STILLS=0.1,0.5 makes pictures only.
const fs = require("fs"), path = require("path");
let s = fs.readFileSync(path.join(__dirname, "../engine.js"), "utf8");
const sw = (a, b) => { if (s.split(a).length !== 2) throw new Error("engine.js changed: " + a); s = s.replace(a, () => b); };
sw("function world(n) {", `let VIEW = ""; const BG = { img: null, at: [] };
const D3 = { GATE, OBS, CUT, END, pos: pos.map((p) => [...p].map((q) => +q.toFixed(2))), out, cuts, open, TL, cams: [...cams], COL, RAD, order, win, nc, VH, hits,
  flags: T.map((t) => (t[3].startsWith("text:") ? t[3] : fs.readFileSync("node_modules/flag-icons/flags/1x1/" + t[3] + ".svg", "utf8"))) };
D3.camera = require(${JSON.stringify(path.join(__dirname, "camera.js"))})(D3);
console.log("camera: balls out of the picture", D3.camera.lost, "farthest", D3.camera.far, "mean", D3.camera.mean);
if (process.env.DUMP) { fs.writeFileSync(process.env.DUMP, JSON.stringify({ pos: D3.pos, out: D3.out, cuts, GATE, END, camera: D3.camera })); return; }
if (D3.camera.lost) throw new Error("A ball leaves the picture");
const L3 = await require(${JSON.stringify(path.join(__dirname, "chrome.js"))})(D3);
function world(n) {
  x.setTransform(1, 0, 0, 1, 0, 0); x.drawImage(BG.img, 0, 0, W, H); x.setTransform(K, 0, 0, K, 0, 0);
  const st = n < GATE; if (B > 6 && VIEW !== "hook") BG.at.forEach(([i, X, Y]) => { if (Y > 0.2) tx(T[i][0], X * 400, Y * VH - 9, st ? 11 : 13, "#fff", { line: st ? 3 : 4, lc: INK }); });
  return;`);
// the winner is a real 3D ball, so the flat one, the dark layer and the rays go away
s = s.replace(/    x\.fillStyle = `rgba\(10,12,40,\$\{dim\}\)`[\s\S]*?(?=    scaled\(200, 412)/, "");
sw("    frame(v);\n    const d = x", "    await bg(v); frame(v);\n    const d = x");
sw("frame(v); fs.writeFileSync(`still", "await bg(v); frame(v); fs.writeFileSync(`still");
sw("  if (process.env.STILLS)", "  const bg = async (v) => { const r = await L3.get(v); BG.img = await loadImage(r.img); BG.at = r.at; VIEW = TL[v].p; };\n  L3.plan(process.env.STILLS ? process.env.STILLS.split(\",\").map((q) => Math.min(N - 1, Math.round(q * N))) : [...Array(N).keys()]);\n  if (process.env.STILLS)");
sw("} return; }", "} await L3.close(); return; }");
sw("    if (B > 6) ID.forEach((i) => tx(T[i][0], pos[0][i * 2], 199", "    if (false) ID.forEach((i) => tx(T[i][0], pos[0][i * 2], 199");
sw("ff.stdin.end(); await done;", "ff.stdin.end(); await done; await L3.close();");
fs.writeFileSync("race3d.js", s);
require(path.resolve("race3d.js"));
