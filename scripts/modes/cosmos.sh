#!/bin/bash
# Renders preview stills first and pushes them, then the full video.
set -e
share() {
  git config user.name "b30-bot"
  git config user.email "b30-bot@users.noreply.github.com"
  git add -f "$@"
  git commit -q -m "Cosmos files, run $RUN_NO" || return 0
  for _ in 1 2 3; do git pull -q --rebase --autostash && git push -q && return 0; sleep 3; done
}
# One-time source edits; later runs change nothing.
# 1. The galaxy placement loop in deep() must always be able to end.
sed -i 's/< 1\.7 + Math\.max(0, z) \* 0\.05);/< Math.min(1.7 + Math.max(0, z) * 0.05, reach * 0.6));/' cosmos/engine.js
# 2. Camera a little farther away, so that the text stays clear of the planets.
sed -i 's/F = 7\.2;/F = 8;/; s/mix(4\.1, F \* 0\.92, q)/mix(4.6, F * 0.92, q)/; s/mix(22, 6\.2, q)/mix(22, F, q)/' cosmos/engine.js
# 3. Title visible from the first frame, captions lower, smaller size for long titles, darker top.
sed -i 's/sc\.id === "earth" ? 6 :/sc.id === "earth" ? -14 :/; s/top: 1420,/top: 1470,/; s/: long ? 138 : 200/: String(n).length > 10 ? 116 : long ? 138 : 200/; s/rgba(0,0,10,\.55) 0%, rgba(0,0,10,0) 30%/rgba(0,0,10,.72) 0%, rgba(0,0,10,0) 34%/' cosmos/index.jsx
grep -q 'reach \* 0\.6' cosmos/engine.js
grep -q 'F = 8;' cosmos/engine.js
grep -q 'mix(4\.6, F' cosmos/engine.js
grep -q 'mix(22, F, q)' cosmos/engine.js
grep -q '? -14 :' cosmos/index.jsx
grep -q 'top: 1470' cosmos/index.jsx
grep -q '> 10 ? 116' cosmos/index.jsx
grep -q '10,\.72) 0%' cosmos/index.jsx
sudo apt-get update -qq
sudo apt-get install -y -qq ffmpeg libnss3 libdbus-1-3 libatk1.0-0 libatk-bridge2.0-0 libasound2t64 libxrandr2 libxkbcommon0 libxfixes3 libxcomposite1 libxdamage1 libgbm1 libcups2 libcairo2 libpango-1.0-0 > /dev/null 2>&1
npm install --no-audit --no-fund --loglevel=error > /dev/null &
mkdir -p public/cosmos cosmos/out
BASE=https://raw.githubusercontent.com/mrdoob/three.js/r170/examples/textures/planets
curl -fsSL $BASE/earth_atmos_2048.jpg -o public/cosmos/earth_day.jpg
curl -fsSL $BASE/earth_lights_2048.png -o public/cosmos/earth_night.png
curl -fsSL $BASE/earth_clouds_1024.png -o /tmp/clouds.png
curl -fsSL $BASE/earth_specular_2048.jpg -o public/cosmos/earth_spec.jpg
python3 -m venv .venv
.venv/bin/pip install -q edge-tts==7.4.2 numpy pillow
# The cloud picture keeps its soft edges in the alpha channel, so flatten it over black.
.venv/bin/python - <<'PY'
from PIL import Image, ImageFilter
im = Image.open("/tmp/clouds.png")
print("clouds", im.mode, im.size, "alpha", im.convert("RGBA").getchannel("A").getextrema())
im = im.convert("RGBA")
flat = Image.alpha_composite(Image.new("RGBA", im.size, (0, 0, 0, 255)), im).convert("L")
flat = flat.resize((2048, 1024), Image.LANCZOS).filter(ImageFilter.GaussianBlur(0.8))
flat.convert("RGB").save("public/cosmos/earth_clouds.png")
PY
.venv/bin/python cosmos/prepare.py
wait
npx remotion bundle cosmos/index.jsx --out-dir=/tmp/site --log=error > /dev/null
FLAGS="--props=props-cosmos.json --gl=swangle --timeout=180000 --log=error"
mkdir -p /tmp/st
FR=$(python3 - <<'PY'
import json
p = json.load(open("props-cosmos.json"))
out = [0]
for s in p["scenes"][1:]:
    d = s["end"] - s["start"]
    out += [s["start"] + int(d * .3), s["start"] + int(d * .85)]
print(*out)
PY
)
n=10
for f in $FR; do
  t0=$(date +%s)
  npx remotion still /tmp/site Cosmos /tmp/st/$n.png --frame=$f --scale=0.3334 $FLAGS > /dev/null || echo "STILL FAILED at frame $f"
  echo "still $f took $(( $(date +%s) - t0 ))s"
  n=$((n+1))
done
ffmpeg -v error -y -pattern_type glob -i '/tmp/st/*.png' -vf "tile=5x3" -frames:v 1 -q:v 3 cosmos/out/stills-$RUN_NO.jpg
echo "frames: $FR" > cosmos/out/stills-$RUN_NO.txt
share cosmos/out cosmos/engine.js cosmos/index.jsx
if grep -q stills run.txt; then exit 0; fi
time npx remotion render /tmp/site Cosmos out/cosmos.mp4 --crf=17 --concurrency=3 $FLAGS > /dev/null
ffprobe -v error -show_entries format=duration,size -of default=nw=1 out/cosmos.mp4
cat > /tmp/notes.txt <<'TXT'
المشتري، الشمس، منكب الجوزاء، ثقب أسود، مجرتنا... وبالأخير أنت.
يا مشهد صدمك أكثر؟ اكتبلي بالتعليقات.

الأرقام تقديرات علمية، والمشاهد محاكاة 3D.
الصوت مولّد بالذكاء الاصطناعي.
#الفضاء #الكون #معلومات #هل_تعلم
TXT
gh release create "cosmos-test$RUN_NO" out/cosmos.mp4 --prerelease --title "شكد حجمك بالكون؟ 🌌 #shorts" --notes-file /tmp/notes.txt
echo COSMOS_OK
