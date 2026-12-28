#!/bin/bash
# Save our work next to the bot's: bash .github/save.sh "message file or text". Files that learn.py makes itself never stop a merge: they are made again.
cd "$(dirname "$0")/.." || exit 1
MADE="senses/asks.md senses/learned.json senses/learned.md senses/mind.md senses/staff.md senses/board.md senses/board.json senses/db/board.jsonl"
git add -A; git diff --cached --quiet || git commit -q -F <([ -f "$1" ] && cat "$1" || printf '%s\n' "$1")
for i in 1 2 3 4; do
  git fetch -q origin main
  if ! git merge -q --no-edit FETCH_HEAD >/dev/null 2>&1; then
    left=$(git diff --name-only --diff-filter=U | grep -vxF "$(tr ' ' '\n' <<<"$MADE")")
    [ -n "$left" ] && { echo "CONFLICT, mend by hand: $left"; exit 1; }
    git checkout -q --theirs $MADE 2>/dev/null; python3 senses/learn.py >/dev/null; python3 senses/asks.py >/dev/null; git add -A; git commit -q --no-edit
  fi
  git push -q origin HEAD:claude/wonderful-pascal-u19bq2 && git push -q origin HEAD:main && { echo SAVED; exit 0; }
  sleep 3
done
echo "NOT SAVED"; exit 1
