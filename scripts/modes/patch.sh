#!/bin/bash
# "patch N FIRST-LAST": applies the edits of flash/patch.json (file, old text, new text), saves them, then renders the episodes.
set -e
python3 - <<'PY'
import json
for path, old, new in json.load(open("flash/patch.json", encoding="utf-8")):
    s = open(path, encoding="utf-8").read()
    if old in s:
        open(path, "w", encoding="utf-8").write(s.replace(old, new))
        print("patched", path)
    elif new not in s:
        raise SystemExit(f"patch: not found in {path}: {old}")
PY
git config user.name "b30-bot"
git config user.email "b30-bot@users.noreply.github.com"
git add flash
git commit -q -m "Flash edits, run $RUN_NO" || true
for _ in 1 2 3 4 5; do git pull -q --rebase --autostash && git push -q && break; sleep 4; done
bash scripts/modes/flash.sh
