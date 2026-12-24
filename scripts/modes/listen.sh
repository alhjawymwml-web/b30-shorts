#!/bin/bash
# "listen N TAG TAG ...": prints what Whisper hears in finished releases, with times and without the script as a hint.
set -e
sudo apt-get update -qq
sudo apt-get install -y -qq ffmpeg > /dev/null 2>&1
python3 -m venv .venv
.venv/bin/pip install -q faster-whisper numpy
for tag in $(head -n 1 run.txt | cut -d' ' -f3-); do
  mkdir -p /tmp/l/$tag
  gh release download "$tag" --pattern '*.mp4' --dir /tmp/l/$tag --clobber
  ffmpeg -v error -y -i /tmp/l/$tag/*.mp4 -vn -ac 1 -ar 16000 -f f32le /tmp/l/$tag.raw
done
.venv/bin/python - $(head -n 1 run.txt | cut -d' ' -f3-) <<'PY'
import sys
import numpy as np
from faster_whisper import WhisperModel
m = WhisperModel("medium", device="cpu", compute_type="int8")
for tag in sys.argv[1:]:
    a = np.fromfile(f"/tmp/l/{tag}.raw", dtype=np.float32)
    segs, _ = m.transcribe(a, language="ar", beam_size=5, condition_on_previous_text=False)
    print(f"HEARD {tag} ({len(a) / 16000:.1f}s)", flush=True)
    for s in segs:
        print(f"  {s.start:.1f}-{s.end:.1f} {s.text.strip()}", flush=True)
PY
echo LISTEN_OK
