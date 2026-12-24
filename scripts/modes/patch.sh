#!/bin/bash
# "patch N FIRST-LAST": applies the edits below to flash/index.jsx, saves the file, then renders the given episodes.
set -e
python3 - <<'PY'
p = "flash/index.jsx"
s = open(p, encoding="utf-8").read()
def sub(old, new):
    global s
    if new in s:
        return
    if s.count(old) != 1:
        raise SystemExit(f"patch: {s.count(old)} matches for {old}")
    s = s.replace(old, new)
sub("nl > 11 ? 130 : nl > 7 ? 168 : 214", "nl > 9 ? 134 : nl > 7 ? 160 : 214")
sub("toLocaleString(\"en-US\", { maximumFractionDigits", "toLocaleString(\"en-US\", { useGrouping: ![1750, 2560, 1883, 2007].includes(sc.big), maximumFractionDigits")
sub("const [x, y] = at(e);", "const [x, y] = at(sc.i[2] ? e * 0.8 : e);")
sub("translate(540 ${sc.fy || 940})", "translate(540 ${sc.fy || 1030})")
sub("let row = 6, k = 0, y = 1300;", "let row = 6, k = 0, y = n < 12 ? 1080 : 1300;")
open(p, "w", encoding="utf-8").write(s)
PY
git config user.name "b30-bot"
git config user.email "b30-bot@users.noreply.github.com"
git add flash/index.jsx
git commit -q -m "Flash engine fixes, run $RUN_NO" || true
for _ in 1 2 3 4 5; do git pull -q --rebase --autostash && git push -q && break; sleep 4; done
bash scripts/modes/flash.sh
