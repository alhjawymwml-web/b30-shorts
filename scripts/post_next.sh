#!/bin/bash
# Posts the first video in queue.json. Each entry is the tag of a checked test release.
# A new full release starts the Zapier workflow, which posts to Instagram and YouTube.
# Two timers can start this script (Zapier every day, GitHub as a backup), so it posts at most once in 16 hours.
set -e
# b30/post.py does the posting now. Only one of the two may be on.
if python3 -c "import json, sys; sys.exit(0 if json.load(open('b30/state.json'))['enabled'] else 1)"; then
  echo "OFF: b30/post.py does the posting (b30/state.json)"
  exit 0
fi
WAIT=$(python3 -c "import json, time; d = json.load(open('queue.json')); print(int(time.time() - d.get('last', 0) < 16 * 3600))")
if [ "$WAIT" = "1" ]; then
  echo "ALREADY_POSTED: a video was posted less than 16 hours ago"
  exit 0
fi
TAG=$(python3 -c "import json; q = json.load(open('queue.json'))['queue']; print(q[0] if q else '')")
if [ -z "$TAG" ]; then
  echo "QUEUE_EMPTY: nothing to post"
  exit 0
fi
if gh release view "post-$TAG" > /dev/null 2>&1; then
  echo "post-$TAG exists already, so it is not posted again"
else
  mkdir -p /tmp/post
  gh release download "$TAG" --pattern '*.mp4' --dir /tmp/post --clobber
  gh release view "$TAG" --json body --jq .body > /tmp/post/notes.txt
  TITLE=$(gh release view "$TAG" --json name --jq .name)
  gh release create "post-$TAG" /tmp/post/*.mp4 --title "$TITLE" --notes-file /tmp/post/notes.txt
fi
python3 - "$TAG" <<'PY'
import json, sys, time
d = json.load(open("queue.json"))
d["queue"] = [t for t in d["queue"] if t != sys.argv[1]]
if sys.argv[1] not in d["posted"]:
    d["posted"].append(sys.argv[1])
d["last"] = int(time.time())
json.dump(d, open("queue.json", "w"))
print("left in queue:", len(d["queue"]))
PY
echo "POSTED $TAG"
