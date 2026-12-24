#!/bin/bash
# run.txt: "post YYYY-MM-DD". Zapier writes this line every day. It posts the next video of queue.json.
set -e
git pull -q --rebase --autostash || true
bash scripts/post_next.sh | tee /tmp/post.log
mkdir -p logs
cp /tmp/post.log logs/last-post.txt
git config user.name "b30-bot"
git config user.email "b30-bot@users.noreply.github.com"
git add queue.json logs/last-post.txt
git commit -q -m "Posting log, run $RUN_NO" || exit 0
for _ in 1 2 3 4 5; do git pull -q --rebase --autostash && git push -q && exit 0; sleep 4; done
echo "PUSH_FAILED: queue.json was not saved"
exit 1
