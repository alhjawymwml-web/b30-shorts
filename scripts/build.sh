#!/bin/bash
set -e
if [ "$EVENT" = "push" ] && grep -q '^avatar3d' run.txt; then
  sudo apt-get update -qq
  sudo apt-get install -y -qq libxi6 libxxf86vm1 libxkbcommon0 libsm6 libgl1 libegl1 libxrender1 libxfixes3 > /dev/null
  curl -fsSL https://download.blender.org/release/Blender4.2/blender-4.2.3-linux-x64.tar.xz | tar xJ -C /tmp
  mkdir -p brand
  if ! /tmp/blender-4.2.3-linux-x64/blender -b --python-exit-code 1 -P scripts/avatar3d.py > /tmp/blender.log 2>&1; then
    tail -n 60 /tmp/blender.log
    exit 1
  fi
  tail -n 5 /tmp/blender.log
  exit 0
fi
if [ "$EVENT" = "push" ] && grep -q '^brand' run.txt; then
  npm install --no-audit --no-fund --loglevel=error
  mkdir -p brand
  npx remotion still src/brand.jsx Avatar brand/avatar.png --log=warn
  npx remotion still src/brand.jsx Banner brand/banner.png --log=warn
  ls -la brand
  echo BRAND_OK
  exit 0
fi
sudo apt-get update -qq
sudo apt-get install -y -qq ffmpeg libnss3 libdbus-1-3 libatk1.0-0 libatk-bridge2.0-0 libasound2t64 libxrandr2 libxkbcommon0 libxfixes3 libxcomposite1 libxdamage1 libgbm1 libcups2 libcairo2 libpango-1.0-0 > /dev/null
python3 -m venv .venv
.venv/bin/pip install -q edge-tts==7.4.2 numpy
.venv/bin/python scripts/prepare.py
source env.sh
if [ "$SKIP" = "1" ]; then exit 0; fi
npm install --no-audit --no-fund --loglevel=error
npx remotion render src/index.jsx Short out/video.mp4 --props=props.json --crf=18 --log=warn > /dev/null
ffprobe -v error -show_entries format=duration,size -of default=nw=1 out/video.mp4
ffmpeg -v error -y -i out/video.mp4 -vf "fps=2/3,scale=270:-1,tile=6x4" -frames:v 1 preview.jpg
if [ "$EVENT" = "push" ]; then
  gh release create "ep$EP-test$RUN_NO" out/video.mp4 --prerelease --title "$(cat title.txt)" --notes-file notes.txt
else
  gh release create "ep$EP-r$RUN_NO" out/video.mp4 --title "$(cat title.txt)" --notes-file notes.txt
  python3 - "$EP" <<'PY'
import json, sys
s = json.load(open("state.json"))
s["done"].append(sys.argv[1])
json.dump(s, open("state.json", "w"))
PY
fi
echo BUILD_OK
