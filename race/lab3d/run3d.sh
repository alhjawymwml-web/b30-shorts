#!/bin/bash
# Makes the 3D trial video. Posts nothing. Use: bash race/lab3d/run3d.sh TOPIC SEED FOLDER
set -eo pipefail
HERE=$(cd "$(dirname "$0")" && pwd); D=${3:-/tmp/race3d}; mkdir -p "$D"; cd "$D"
[ -f bold.ttf ] || { curl -sSfL --retry 5 "https://raw.githubusercontent.com/google/fonts/main/ofl/alexandria/Alexandria%5Bwght%5D.ttf" -o var.ttf; python3 -m fontTools.varLib.instancer var.ttf wght=800 -o bold.ttf > /dev/null 2>&1; }
[ -d node_modules/three ] || { npm init -y > /dev/null; npm install --no-audit --no-fund --loglevel=error matter-js@0.19.0 @napi-rs/canvas@1.2.1 flag-icons@7.9.0 three@0.170.0 playwright-core@1.56.1; }
python3 - "$HERE/../themes.json" "${1:-world}" "${2:-1}" <<'PY'
import json, sys
d = json.load(open(sys.argv[1], encoding="utf-8")); t = next(x for x in d["themes"] if x["id"] == sys.argv[2])
json.dump({"date": "trial", "seed": int(sys.argv[3]), "theme": t, "question": t.get("question") or d["questions"][0]}, open("job.json", "w"))
PY
node "$HERE/make3d.js"
