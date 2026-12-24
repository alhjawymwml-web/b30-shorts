#!/bin/bash
# race/run.txt: line 1 "post TAG", line 2 the title, the other lines the description.
# Posts the video of that release to YouTube through Zernio, once only.
set -e
API=https://zernio.com/api/v1
TAG=$(head -n 1 race/run.txt | cut -d' ' -f2 | tr -d '\r')
[ -n "$ZERNIO_API_KEY" ] || { echo "NO KEY: add the secret ZERNIO_API_KEY"; exit 1; }
if gh release view "$TAG" --json body --jq .body | grep -qE "POSTED|POSTING"; then echo "$TAG was posted already"; exit 0; fi
mkdir -p /tmp/post
gh release download "$TAG" --pattern race.mp4 --dir /tmp/post --clobber
F=/tmp/post/race.mp4
curl -sS --fail-with-body -H "Authorization: Bearer $ZERNIO_API_KEY" "$API/accounts?platform=youtube" -o /tmp/post/acc.json || { echo "ACCOUNTS FAILED"; exit 1; }
ID=$(python3 -c "
import json
a = json.load(open('/tmp/post/acc.json'))['accounts']
assert len(a) == 1, 'expected 1 YouTube account, found %d' % len(a)
print(a[0]['_id'])")
curl -sS --fail-with-body -H "Authorization: Bearer $ZERNIO_API_KEY" -H "Content-Type: application/json" -d "{\"filename\":\"race.mp4\",\"contentType\":\"video/mp4\",\"size\":$(stat -c %s $F)}" "$API/media/presign" -o /tmp/post/up.json || { echo "PRESIGN FAILED"; exit 1; }
UP=$(python3 -c "import json; print(json.load(open('/tmp/post/up.json'))['uploadUrl'])")
curl -sS --fail -X PUT -H "Content-Type: video/mp4" --data-binary @$F "$UP" -o /dev/null
python3 - "$ID" <<'PY'
import json, sys
t = open("race/run.txt", encoding="utf-8").read().replace("\r", "").strip().split("\n")
url = json.load(open("/tmp/post/up.json"))["publicUrl"]
yt = {"title": t[1].strip()[:100], "visibility": "public", "madeForKids": False, "containsSyntheticMedia": False}
body = {"content": "\n".join(t[2:]).strip(), "tags": ["marble race", "race", "shorts"], "mediaItems": [{"type": "video", "url": url}],
        "platforms": [{"platform": "youtube", "accountId": sys.argv[1], "platformSpecificData": yt}], "publishNow": True}
json.dump(body, open("/tmp/post/body.json", "w"))
PY
gh release edit "$TAG" --notes "POSTING" > /dev/null
CODE=$(curl -sS --max-time 900 -w "%{http_code}" -H "Authorization: Bearer $ZERNIO_API_KEY" -H "Content-Type: application/json" -d @/tmp/post/body.json "$API/posts" -o /tmp/post/res.json || true)
echo "HTTP $CODE"
if [[ "$CODE" == 2* ]]; then
  R=$(python3 -c "
import json
p = json.load(open('/tmp/post/res.json')).get('post', {})
q = (p.get('platforms') or [{}])[0]
print(q.get('status') or p.get('status'), q.get('platformPostUrl') or '')")
  gh release edit "$TAG" --notes "POSTED $R" > /dev/null
  echo "POST_OK $R"
elif [[ "$CODE" == 4* ]]; then
  gh release edit "$TAG" --notes "Not posted. HTTP $CODE" > /dev/null
  head -c 600 /tmp/post/res.json; exit 1
else
  echo "UNSURE: check Zernio before trying again"; exit 1
fi
