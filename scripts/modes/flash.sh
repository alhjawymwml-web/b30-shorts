#!/bin/bash
# run.txt: "flash N 01-10" renders these episodes as pre-releases flash-ID-RUN, with a contact sheet for each one.
set -e
share() {
  git config user.name "b30-bot"
  git config user.email "b30-bot@users.noreply.github.com"
  git add -f "$@"
  git commit -q -m "Flash files, run $RUN_NO" || return 0
  for _ in 1 2 3 4 5; do git pull -q --rebase --autostash && git push -q && return 0; sleep 4; done
}
LIST=$(head -n 1 run.txt | cut -d' ' -f3)
sudo apt-get update -qq
sudo apt-get install -y -qq ffmpeg libnss3 libdbus-1-3 libatk1.0-0 libatk-bridge2.0-0 libasound2t64 libxrandr2 libxkbcommon0 libxfixes3 libxcomposite1 libxdamage1 libgbm1 libcups2 libcairo2 libpango-1.0-0 > /dev/null 2>&1
npm install --no-audit --no-fund --loglevel=error > /dev/null
python3 -m venv .venv
.venv/bin/pip install -q edge-tts==7.4.2 numpy
.venv/bin/python flash/prepare.py "$LIST"
npx remotion bundle flash/index.jsx --out-dir=/tmp/site --log=error > /dev/null
mkdir -p flash/out out
for id in $(cat /tmp/flash/ids); do
  t0=$(date +%s)
  npx remotion render /tmp/site Flash out/$id.mp4 --props=/tmp/flash/$id.json --crf=18 --concurrency=4 --timeout=120000 --log=error > /dev/null
  ffmpeg -v error -y -i out/$id.mp4 -vf "select='$(cat /tmp/flash/$id.mids)',scale=300:-1,tile=6x1" -fps_mode vfr -frames:v 1 -q:v 4 flash/out/$id.jpg
  gh release create "flash-$id-$RUN_NO" out/$id.mp4 --prerelease --title "$(cat /tmp/flash/$id.title)" --notes-file /tmp/flash/$id.notes > /dev/null
  echo "done $id in $(( $(date +%s) - t0 ))s, $(ffprobe -v error -show_entries format=duration -of csv=p=0 out/$id.mp4)s, $(ffmpeg -hide_banner -nostats -i out/$id.mp4 -af ebur128 -f null - 2>&1 | grep 'I:' | tail -1 | tr -s ' ')"
done
A=$(cut -d' ' -f1 /tmp/flash/ids)
ffmpeg -v error -y $(for id in $(cat /tmp/flash/ids); do echo -n "-i flash/out/$id.jpg "; done) -filter_complex "$(n=0; for id in $(cat /tmp/flash/ids); do echo -n "[$n:v]scale=1800:533[v$n];"; n=$((n+1)); done; k=0; while [ $k -lt $n ]; do echo -n "[v$k]"; k=$((k+1)); done; [ $n -gt 1 ] && echo -n "vstack=inputs=$n" || echo -n "null")" -frames:v 1 -q:v 4 flash/out/sheet-$RUN_NO.jpg || echo "no sheet"
share flash/out
echo "FLASH_OK first $A run $RUN_NO"
