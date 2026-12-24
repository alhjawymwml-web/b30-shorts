#!/bin/bash
# "sheets N TAG TAG ...": makes one contact sheet (8 frames for each video) from finished releases.
set -e
sudo apt-get update -qq
sudo apt-get install -y -qq ffmpeg > /dev/null 2>&1
mkdir -p flash/out /tmp/s
n=10
for tag in $(head -n 1 run.txt | cut -d' ' -f3-); do
  mkdir -p /tmp/s/$tag
  gh release download "$tag" --pattern '*.mp4' --dir /tmp/s/$tag
  f=$(ls /tmp/s/$tag/*.mp4)
  d=$(ffprobe -v error -show_entries format=duration -of csv=p=0 "$f")
  ffmpeg -v error -y -i "$f" -vf "fps=8/$d,scale=225:-1,tile=8x1" -frames:v 1 /tmp/s/$n.png
  echo "$tag ${d}s"
  n=$((n+1))
done
ffmpeg -v error -y -pattern_type glob -i '/tmp/s/*.png' -vf "tile=1x$((n-10))" -frames:v 1 -q:v 4 flash/out/check-$RUN_NO.jpg
git config user.name "b30-bot"
git config user.email "b30-bot@users.noreply.github.com"
git add -f flash/out
git commit -q -m "Contact sheet, run $RUN_NO"
for _ in 1 2 3 4 5; do git pull -q --rebase --autostash && git push -q && break; sleep 4; done
echo "SHEET check-$RUN_NO.jpg"
