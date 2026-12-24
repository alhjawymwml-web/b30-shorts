#!/bin/bash
set -e
if [ "$GITHUB_EVENT_NAME" != "schedule" ] && grep -q "^post" race/run.txt; then bash race/post.sh; exit 0; fi
if [ "$GITHUB_EVENT_NAME" = "schedule" ]; then echo "daily posting is not on yet"; exit 0; fi
grep -q END_PART2 race/part2.js || { echo "part2.js is not complete"; exit 1; }
sudo apt-get update -qq
sudo apt-get install -y -qq ffmpeg > /dev/null
pip install --break-system-packages -q fonttools
D=/tmp/race
mkdir -p $D
sed -n "/race.js <<'JS'/,\$p" .github/workflows/race.yml | tail -n +2 | sed 's/^ \{10\}//' | sed '/^hits.forEach/,$d' > $D/all.js
sed '/^\/\/ The seed/,$d' $D/all.js > $D/race.js
cat >> $D/race.js <<'JS'
// Many races are simulated and the most exciting one is used. The score never looks at which color wins.
let best = null, tried = 0;
const first = Number(process.env.GITHUB_RUN_ID || 1) % 1000000, T0 = Date.now();
for (let s = first; s < first + 1500 && Date.now() - T0 < 240000; s++) {
  const r = sim(s); if (!r) continue;
  tried++;
  const sec = (r.win - GATE) / 60, late = GATE + (r.win - GATE) * 0.75;
  let changes = 0, lead = -1, close = 0, count = 0, lateLead = -1, gap = 0;
  for (let n = GATE + 60; n <= r.win; n += 10) {
    const o = [0, 1, 2, 3, 4, 5].sort((a, b) => r.pos[n][b * 2 + 1] - r.pos[n][a * 2 + 1]);
    gap = r.pos[n][o[0] * 2 + 1] - r.pos[n][o[1] * 2 + 1];
    if (o[0] !== lead) { if (lead >= 0) changes++; lead = o[0]; }
    if (n <= late) lateLead = o[0];
    count++; if (gap < 220) close++;
  }
  const score = 2 * Math.min(changes, 8) + (14 * close) / Math.max(1, count) + (lateLead !== r.order[0] ? 5 : 0) + 8 * Math.max(0, 1 - gap / 300) - 0.8 * Math.abs(sec - 22);
  if (!best || score > best.score) best = { ...r, score, sec, changes, gap };
}
if (!best) { console.log("NO_RACE"); process.exit(1); }
console.log("tried", tried, "score", best.score.toFixed(1), "lead changes", best.changes, "final gap", Math.round(best.gap));
JS
sed -n '/^const { pos, hits, order, win }/,$p' $D/all.js >> $D/race.js
cat >> $D/race.js <<'JS'
hits.forEach((h) => {
  const t = h.n / 60; if (t - lastHit < 0.04) return; lastHit = t;
  note(t, hz(64 + [0, 2, 4, 7, 9][Math.floor(Math.abs(h.x) / 50) % 5] + 12 * Math.min(1, Math.floor((h.y / END) * 2))), 0.28, Math.min(0.24, 0.03 * h.v));
});
[72, 76, 79, 84, 88, 91].forEach((m, i) => note(win / 60 + i * 0.09, hz(m), 0.9, 0.24));
const pcm = Buffer.alloc(au.length * 2);
for (let i = 0; i < au.length; i++) pcm.writeInt16LE(Math.round(Math.tanh(au[i]) * 32000), i * 2);
fs.writeFileSync("audio.raw", pcm);
JS
cat race/part2.js >> $D/race.js
cat >> $D/race.js <<'JS'

(async () => {
  const args = `-v error -y -f rawvideo -pix_fmt rgba -s ${W}x${H} -r 60 -i - -f s16le -ar 44100 -ac 1 -i audio.raw -af loudnorm=I=-14:TP=-1.5:LRA=9 -ar 44100 -c:v libx264 -preset veryfast -crf 18 -pix_fmt yuv420p -c:a aac -b:a 192k -movflags +faststart -shortest race.mp4`.split(" ");
  const ff = spawn("ffmpeg", args, { stdio: ["pipe", "inherit", "inherit"] });
  const done = new Promise((ok, no) => ff.on("close", (c) => (c ? no(new Error("ffmpeg " + c)) : ok())));
  for (let n = 0; n < N; n++) {
    frame(n);
    const d = x.getImageData(0, 0, W, H).data;
    if (!ff.stdin.write(Buffer.from(d.buffer, d.byteOffset, d.byteLength))) await new Promise((r) => ff.stdin.once("drain", r));
  }
  ff.stdin.end(); await done; console.log("VIDEO_OK");
})().catch((e) => { console.error(e); process.exit(1); });
JS
cd $D
curl -sSfL "https://github.com/google/fonts/raw/main/ofl/alexandria/Alexandria%5Bwght%5D.ttf" -o var.ttf
python3 -m fontTools.varLib.instancer var.ttf wght=800 -o bold.ttf
npm init -y > /dev/null
npm install --no-audit --no-fund --loglevel=error matter-js@0.19.0 @napi-rs/canvas
node race.js
S=$(ffprobe -v error -show_entries format=duration -of csv=p=0 race.mp4)
ffmpeg -v error -y -i race.mp4 -vf "fps=10/$S,scale=360:-1,tile=5x2" -frames:v 1 -q:v 3 sheet.jpg
cd "$GITHUB_WORKSPACE"
gh release create "race-test-$GITHUB_RUN_NUMBER" $D/race.mp4 $D/sheet.jpg --prerelease --title "Which color wins? | يا لون يفوز؟ #shorts" --notes "Race test, $S seconds. Not posted."
echo "RACE_OK"
