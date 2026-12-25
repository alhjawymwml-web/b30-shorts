#!/bin/bash
# run.txt: "story N ep1". Makes the mystery story story/ep1.json as a pre-release story-ID-RUN. Posts nothing.
set -e
EP=$(head -n 1 run.txt | cut -d' ' -f3); ROOT=$PWD; D=/tmp/story; mkdir -p $D
sudo apt-get update -qq; sudo apt-get install -y -qq ffmpeg > /dev/null 2>&1
python3 -m venv .venv; .venv/bin/pip install -q numpy fonttools==4.69.1
curl -sSfL --retry 5 "https://raw.githubusercontent.com/google/fonts/main/ofl/alexandria/Alexandria%5Bwght%5D.ttf" -o $D/var.ttf
.venv/bin/python -m fontTools.varLib.instancer $D/var.ttf wght=800 -o $D/bold.ttf > /dev/null 2>&1
(cd $D; npm init -y > /dev/null; npm install --no-audit --no-fund --loglevel=error @napi-rs/canvas@1.2.1)
.venv/bin/python story/build.py story/$EP.json $D
cd $D; node $ROOT/story/draw.js $ROOT/story/$EP.json t.json audio.wav story.mp4
L=$(ffprobe -v error -show_entries format=duration -of csv=p=0 story.mp4)
ffmpeg -v error -y -i story.mp4 -vf "fps=16/$L,scale=300:-1,tile=8x2" -frames:v 1 -q:v 4 sheet.jpg
ID=$(python3 -c "import json;print(json.load(open('$ROOT/story/$EP.json'))['id'])"); TITLE=$(python3 -c "import json;print(json.load(open('$ROOT/story/$EP.json'))['title'])")
python3 -c "import json;print(json.load(open('$ROOT/story/$EP.json'))['notes'])" > $D/notes.txt  # the description of the post
cd $ROOT; gh release create "story-$ID-$RUN_NO" $D/story.mp4 $D/sheet.jpg $D/t.json --prerelease --title "$TITLE" --notes-file $D/notes.txt > /dev/null
echo "STORY_OK story-$ID-$RUN_NO $L s"
