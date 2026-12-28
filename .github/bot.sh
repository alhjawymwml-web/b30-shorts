#!/bin/bash
# A robot saves what it learned: bash .github/bot.sh "message" PATH...   (merges with work that was saved at the same minute: senses/join.py)
git config user.name b30-bot; git config user.email b30-bot@users.noreply.github.com
M=$1; shift; git add "$@"; git diff --cached --quiet && { echo "nothing new"; exit 0; }
git commit -q -m "$M"; git stash -q -u 2>/dev/null
for i in 1 2 3 4 5 6; do
  git fetch -q origin main
  if ! git merge -q --no-edit FETCH_HEAD >/dev/null 2>&1; then python3 senses/join.py || exit 1; git add -A senses; git commit -q --no-edit; fi
  git push -q origin HEAD:main && { echo SAVED; exit 0; }
  sleep $((i * 3))
done; exit 1
