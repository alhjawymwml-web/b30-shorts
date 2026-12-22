#!/bin/bash
# Applies cosmos/patch.py, then does the normal cosmos render and measures the loudness.
set -e
python3 cosmos/patch.py
bash scripts/modes/cosmos.sh
if [ -f out/cosmos.mp4 ]; then
  ffmpeg -hide_banner -nostats -i out/cosmos.mp4 -af ebur128=peak=true -vn -f null - 2>&1 | tail -n 14
fi
