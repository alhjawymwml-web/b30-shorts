#!/bin/bash
# Installs what the race needs, then starts daily.py.
# Timer: "daily". Push: the first line of race/run.txt, and only "test YYYY-MM-DD" is allowed there.
# "Run workflow" button: the mode that was picked.
set -eo pipefail
case "$GITHUB_EVENT_NAME" in
  schedule) ARGS="daily" ;;
  workflow_dispatch) ARGS="${MODE:-test} ${DAY:-$(TZ=Asia/Baghdad date +%F)}"; [ "$MODE" = "daily" ] && ARGS="daily" ;;
  *) ARGS=$(head -n 1 race/run.txt | cut -d" " -f1,2 | tr -d '\r'); [[ "$ARGS" == test\ * ]] || { echo "race/run.txt: only 'test YYYY-MM-DD'"; exit 1; } ;;
esac
export RACE_WORK=/tmp/race
mkdir -p $RACE_WORK
command -v ffmpeg > /dev/null || { sudo apt-get update -qq; sudo apt-get install -y -qq ffmpeg > /dev/null; }
pip install --break-system-packages -q fonttools==4.69.1 numpy pocketsphinx
cp race/engine.js $RACE_WORK/race.js
cp race/ring.js race/duel.js race/ball.js race/stars.js race/dots.json $RACE_WORK/
( cd $RACE_WORK
  curl -sSfL --retry 5 --retry-all-errors "https://raw.githubusercontent.com/google/fonts/main/ofl/alexandria/Alexandria%5Bwght%5D.ttf" -o var.ttf
  python3 -m fontTools.varLib.instancer var.ttf wght=800 -o bold.ttf > /dev/null 2>&1
  npm init -y > /dev/null
  npm install --no-audit --no-fund --loglevel=error matter-js@0.19.0 @napi-rs/canvas@1.2.1 flag-icons@7.9.0 three@0.170.0 playwright-core@1.56.1 @lobehub/fluent-emoji-flat@1.1.0
  node stars.js )  # the flag of the USA with its stars
export CHROME=${CHROME:-$(command -v google-chrome || command -v chromium || echo /opt/pw-browsers/chromium)}  # only for 3D topics
python3 race/daily.py $ARGS
