#!/bin/bash
# "ocean N" renders stills, then the full video as a pre-release. "ocean N stills" stops after the stills.
set -e
share() {
  git config user.name "b30-bot"
  git config user.email "b30-bot@users.noreply.github.com"
  git add -f "$@"
  git commit -q -m "Ocean files, run $RUN_NO" || return 0
  for _ in 1 2 3; do git pull -q --rebase --autostash && git push -q && return 0; sleep 3; done
}
sudo apt-get update -qq
sudo apt-get install -y -qq ffmpeg libnss3 libdbus-1-3 libatk1.0-0 libatk-bridge2.0-0 libasound2t64 libxrandr2 libxkbcommon0 libxfixes3 libxcomposite1 libxdamage1 libgbm1 libcups2 libcairo2 libpango-1.0-0 > /dev/null 2>&1
npm install --no-audit --no-fund --loglevel=error > /dev/null
mkdir -p public/ocean ocean/out
python3 -m venv .venv
.venv/bin/pip install -q edge-tts==7.4.2 numpy pillow
.venv/bin/python ocean/prepare.py
npx remotion bundle ocean/index.jsx --out-dir=/tmp/site --log=error > /dev/null
FLAGS="--props=props-ocean.json --gl=swangle --timeout=180000 --log=error"
mkdir -p /tmp/st
FR=$(python3 - <<'PY'
import json
p = json.load(open("props-ocean.json"))
out = [0]
for s in p["scenes"][1:]:
    d = s["end"] - s["start"]
    out += [s["start"] + int(d * .4), s["start"] + int(d * .85)]
print(*out)
PY
)
n=10
bad=0
for f in $FR; do
  t0=$(date +%s)
  npx remotion still /tmp/site Ocean /tmp/st/$n.png --frame=$f --scale=0.3334 $FLAGS > /dev/null || { echo "STILL FAILED at frame $f"; bad=1; }
  echo "still $f took $(( $(date +%s) - t0 ))s"
  n=$((n+1))
  if [ "$bad" = "1" ]; then exit 1; fi
done
ffmpeg -v error -y -pattern_type glob -i '/tmp/st/*.png' -vf "tile=5x3" -frames:v 1 -q:v 3 ocean/out/stills-$RUN_NO.jpg
echo "frames: $FR" > ocean/out/stills-$RUN_NO.txt
share ocean/out
if grep -q stills run.txt; then exit 0; fi
time npx remotion render /tmp/site Ocean out/ocean.mp4 --crf=17 --concurrency=3 $FLAGS > /dev/null
ffprobe -v error -show_entries format=duration,size -of default=nw=1 out/ocean.mp4
ffmpeg -hide_banner -nostats -i out/ocean.mp4 -af ebur128=peak=true -vn -f null - 2>&1 | grep -E 'I:|Peak:'
cat > /tmp/notes.txt <<'TXT'
من سطح البحر لأغمج نقطة بالكرة الأرضية، بـ 30 ثانية.
لو عندك غواصة، تنزل لو تخاف؟ اكتبلي بالتعليقات.

الأرقام من NOAA وغينيس ودراسة علمية من 2025، والمشاهد محاكاة 3D مو بمقياس حقيقي.
الصوت مولّد بالذكاء الاصطناعي.
#البحر #المحيط #معلومات #هل_تعلم
TXT
gh release create "ocean-test$RUN_NO" out/ocean.mp4 --prerelease --title "شنو أكو بقاع البحر؟ 🌊 #shorts" --notes-file /tmp/notes.txt
echo OCEAN_OK
