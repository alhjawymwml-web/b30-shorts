// Starts a few Chrome windows that draw the frames in turn, and hands them out in order.
const http = require("http"), fs = require("fs"), path = require("path");
module.exports = async (data) => {
  const { chromium } = require(path.resolve("node_modules/playwright-core"));
  Object.assign(data, { w: +(process.env.W3 || 1080), h: Math.round((+(process.env.W3 || 1080) * 16) / 9) });
  const json = JSON.stringify(data), root = path.resolve("."), type = { ".js": "text/javascript", ".html": "text/html" };
  const srv = http.createServer((q, r) => {
    if (q.url === "/data.json") return r.end(json);
    const f = q.url === "/" ? path.join(__dirname, "scene.html") : path.join(root, path.normalize(q.url));
    fs.readFile(f, (e, b) => { r.writeHead(e ? 404 : 200, { "content-type": type[path.extname(f)] || "application/octet-stream" }); r.end(e ? "" : b); });
  }).listen(0, "127.0.0.1");
  await new Promise((ok) => srv.once("listening", ok));
  const n = +(process.env.TABS || 4), pages = [], all = [];
  for (let i = 0; i < n; i++) {
    const b = await chromium.launch({ executablePath: process.env.CHROME || "/opt/pw-browsers/chromium", args: ["--no-sandbox", "--use-angle=swiftshader", "--enable-unsafe-swiftshader", "--ignore-gpu-blocklist"] });
    const p = await b.newPage({ viewport: { width: data.w, height: data.h } });
    p.on("pageerror", (e) => { console.error("PAGE", e.message); process.exit(1); });
    all.push(b); pages.push(p);
  }
  await Promise.all(pages.map(async (p) => { await p.goto(`http://127.0.0.1:${srv.address().port}/`); await p.waitForFunction("window.ready", null, { timeout: 120000 }); }));
  let list = [], next = 0, taken = 0; const box = new Map(), wait = new Map(), t0 = Date.now();
  const work = async (p) => { while (next < list.length) {
    if (next - taken > 60) { await new Promise((r) => setTimeout(r, 50)); continue; }
    const v = list[next++], r = await p.evaluate((q) => window.shot(q), v), o = { img: Buffer.from(r.img.split(",")[1], "base64"), at: r.at };
    if (wait.has(v)) { wait.get(v)(o); wait.delete(v); } else box.set(v, o);
  } };
  return {
    plan: (l) => { list = l; pages.forEach((p) => work(p).catch((e) => { console.error(e); process.exit(1); })); },
    get: (v) => { if (++taken % 200 === 0) console.log("frame", taken, ((Date.now() - t0) / 1000).toFixed(0) + " s"); if (box.has(v)) { const o = box.get(v); box.delete(v); return o; } return new Promise((ok) => wait.set(v, ok)); },
    close: async () => { console.log("3D frames", taken, "in", ((Date.now() - t0) / 1000).toFixed(0), "s"); srv.close(); await Promise.all(all.map((b) => b.close())); },
  };
};
