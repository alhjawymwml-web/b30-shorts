#!/bin/bash
# Save our work next to the bot's: bash .github/save.sh "message file or text". Two saves in one minute never stop it: senses/join.py joins the data bases.
cd "$(dirname "$0")/.." || exit 1
git add -A; git diff --cached --quiet || git commit -q -F <([ -f "$1" ] && cat "$1" || printf '%s\n' "$1")
for i in 1 2 3 4; do
  git fetch -q origin main
  if ! git merge -q --no-edit FETCH_HEAD >/dev/null 2>&1; then
    python3 senses/join.py || exit 1; git add -A; git commit -q --no-edit
  fi
  git push -q origin HEAD:claude/wonderful-pascal-u19bq2 && git push -q origin HEAD:main && { echo SAVED; exit 0; }
  sleep 3
done
echo "NOT SAVED"; exit 1
