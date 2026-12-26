// The canvas library does not draw SVG markers, and the 50 stars of the USA are markers in flag-icons. This writes them as plain paths.
// node stars.js   (once, after npm install; looks in NODE_PATH and in ./node_modules)
const fs = require("fs"), path = require("path");
for (const f of ["us", "um"]) {
  let p; try { p = require.resolve(`flag-icons/flags/1x1/${f}.svg`, { paths: [process.cwd(), ...(process.env.NODE_PATH || "").split(":").map((d) => path.join(d, ".."))] }); } catch (e) { console.error("::error::flag-icons is missing"); process.exit(1); }
  const s = fs.readFileSync(p, "utf8"), star = (s.match(/<marker[\s\S]*?\sd="([^"]+)"[\s\S]*?<\/marker>/) || [])[1], line = (s.match(/marker-mid="[^"]*" d="([^"]+)"/) || [])[1];
  if (!star || !line) { console.log(f, "stars are paths already"); continue; }
  let X = 0, Y = 0, V = []; for (const [, c, a] of line.matchAll(/([mhLvz])([^mhLvz]*)/g)) { const n = (a.match(/-?[\d.]+/g) || []).map(Number); if (c === "h") for (const d of n) V.push([(X += d), Y]); else if (c === "v") for (const d of n) V.push([X, (Y += d)]); else if (c === "L") for (let i = 0; i < n.length; i += 2) V.push([(X = n[i]), (Y = n[i + 1])]); else if (c === "m") for (let i = 0; i < n.length; i += 2) V.push([(X += n[i]), (Y += n[i + 1])]); }
  V.shift(); if (V.length !== 50) { console.error(`::error::${f}: ${V.length} stars`); process.exit(1); }
  fs.writeFileSync(p, s.replace(/<marker[\s\S]*?<\/marker>\s*/, "").replace(/<path fill="none" marker-mid[\s\S]*?\/>/, V.map(([a, b]) => `<path fill="#fff" d="${star}" transform="translate(${a} ${b})"/>`).join(""))); console.log(f, "50 stars written");
}
