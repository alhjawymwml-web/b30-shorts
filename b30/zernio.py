"""YouTube through Zernio's free place. Since about 29-12-2026 the free Buffer refuses automatic posts to YouTube.

Used by b30/post.py when the channel of state.json ("youtube") is connected at Zernio; race/daily.py has its own way for Who Wins?.
Never twice: the release tag is the externalId and the Idempotency-Key.
"""
import json, os, subprocess, tempfile, time, urllib.error, urllib.parse, urllib.request
from pathlib import Path

API, DEAD = "https://zernio.com/api/v1", ("failed", "cancelled")


class Zernio(Exception):
    pass


def call(method, path, body=None, headers=None, timeout=900):
    q = urllib.request.Request(API + path, method=method, data=None if body is None else json.dumps(body).encode(),
                               headers={"Authorization": "Bearer " + os.environ["ZERNIO_API_KEY"], "Content-Type": "application/json", "User-Agent": "b30-shorts", **(headers or {})})
    try:
        with urllib.request.urlopen(q, timeout=timeout) as r:
            return r.status, json.loads(r.read() or b"{}")
    except urllib.error.HTTPError as e:
        try:
            return e.code, json.loads(e.read())
        except ValueError:
            return e.code, {}
    except (OSError, ValueError) as e:
        return 0, {"error": type(e).__name__}


def account(youtube_id, handle=""):
    """The account of exactly this channel, or None while it is not connected. The channel id or the handle must be in it."""
    if not os.environ.get("ZERNIO_API_KEY", "").strip():
        return None
    c, d = call("GET", "/accounts?platform=youtube", timeout=60)
    if c != 200:
        raise Zernio(f"Zernio accounts: HTTP {c} {str(d.get('error'))[:200]}")
    all_ = d.get("accounts", [])
    hit = [a["_id"] for a in all_ if youtube_id in json.dumps(a)]
    if not hit and handle:
        hit = [a["_id"] for a in all_ if handle.lower() in (str(a.get("username")).lstrip("@").lower(), str(a.get("profileUrl")).rsplit("@", 1)[-1].lower())]
    print(f"zernio: {len(all_)} YouTube accounts, this channel {'found' if len(hit) == 1 else 'NOT connected'}")
    return hit[0] if len(hit) == 1 else None


def existing(tag):
    c, d = call("GET", "/posts?view=summary&limit=50&externalId=" + urllib.parse.quote(tag), timeout=60)
    if c != 200:
        raise Zernio(f"Zernio posts: HTTP {c}. Nothing was posted")
    return [p for p in d.get("posts", []) if p.get("externalId") == tag and p.get("status") not in DEAD]


def settle(pid):
    st = "unknown"
    for _ in range(60):
        c, d = call("GET", "/posts/" + pid, timeout=60)
        p = d.get("post") or {}
        t = (p.get("platforms") or [{}])[0]
        st = t.get("status") or p.get("status") or st
        if c == 200 and st == "published":
            return t.get("platformPostUrl") or "https://www.youtube.com/watch?v=" + str(t.get("platformPostId"))
        if c == 200 and st in DEAD:
            raise Zernio(f"YouTube post failed: {str(t.get('errorMessage'))[:300]}")
        time.sleep(15)
    raise Zernio(f"still '{st}' after 15 minutes, the next run looks again")


def post(acc, tag, v):
    """Posts the film and gives back its link."""
    old = existing(tag)
    if old:
        return settle(old[0]["_id"])
    with tempfile.TemporaryDirectory() as w:
        f = Path(w) / "film.mp4"
        if subprocess.run(["curl", "-sSL", "--fail", "--retry", "3", "-o", str(f), v["url"]]).returncode:
            raise Zernio("The film could not be read from its release")
        c, d = call("POST", "/media/presign", {"filename": "film.mp4", "contentType": "video/mp4", "size": f.stat().st_size}, timeout=60)
        if c not in (200, 201) or not d.get("uploadUrl"):
            raise Zernio(f"Zernio upload: HTTP {c} {str(d.get('error'))[:200]}")
        print("::add-mask::" + d["uploadUrl"])
        if subprocess.run(["curl", "-sS", "--fail", "--retry", "3", "-X", "PUT", "-H", "Content-Type: video/mp4", "--data-binary", f"@{f}", d["uploadUrl"], "-o", "/dev/null"]).returncode:
            raise Zernio("Uploading the film to Zernio failed")
    yt = {"title": v["title"], "visibility": "public", "madeForKids": False, "categoryId": v.get("category") or "27"}
    body = {"content": v["body"], "externalId": tag, "publishNow": True, "mediaItems": [{"type": "video", "url": d["publicUrl"]}],
            "platforms": [{"platform": "youtube", "accountId": acc, "platformSpecificData": yt}]}
    c, d = call("POST", "/posts", body, {"Idempotency-Key": tag})
    pid = (d.get("post") or {}).get("_id")
    if not pid and (c == 0 or c >= 500 or c == 409):  # maybe it was made: look before saying anything
        time.sleep(30)
        pid = (existing(tag) or [{}])[0].get("_id")
    if not pid:
        raise Zernio(f"Zernio refused the post: HTTP {c} {str(d.get('error'))[:300]}")
    return settle(pid)
