"""The second at which people leave: YouTube's own retention curve of our Who Wins? films, read through Zernio (read only, posts nothing).
ZERNIO_API_KEY=... python3 senses/hold.py [VIDEOID ...]     without ids: the newest 12 films of race/posted.json
Prints one line HOLD {json} for each film. Never prints the key or an address with a token."""
import json, os, sys, time, urllib.error, urllib.parse, urllib.request
from pathlib import Path
ROOT, API, KEY = Path(__file__).resolve().parent.parent, "https://zernio.com/api/v1", os.environ.get("ZERNIO_API_KEY", "")


def get(path, **q):
    r = urllib.request.Request(API + path + ("?" + urllib.parse.urlencode(q) if q else ""), headers={"Authorization": "Bearer " + KEY, "User-Agent": "b30"})
    for k in range(3):
        try:
            with urllib.request.urlopen(r, timeout=60) as a: return a.status, json.loads(a.read() or b"{}")
        except urllib.error.HTTPError as e:
            b = e.read()[:600].decode("utf-8", "replace")
            if e.code in (429, 500, 502, 503) and k < 2: time.sleep(8 * (k + 1)); continue
            return e.code, {"error": b}
        except OSError as e: err = str(e); time.sleep(5)
    return 0, {"error": err}


def clean(d, n): return json.dumps({k: v for k, v in d.items() if k != "accountId"}, ensure_ascii=False)[:n]


def main():
    if not KEY: sys.exit("ZERNIO_API_KEY is missing")
    c, d = get("/accounts"); acc = next((a for a in d.get("accounts", []) if a.get("platform") == "youtube"), None)
    if not acc: sys.exit(f"no YouTube account: HTTP {c}")
    posted = json.loads((ROOT / "race/posted.json").read_text(encoding="utf-8"))["posted"]
    ids = sys.argv[1:] or [p["url"].split("v=")[-1].split("/")[-1].split("&")[0] for p in posted if p.get("url")][-12:]
    today = time.strftime("%Y-%m-%d", time.gmtime())
    for v in ids:
        c, d = get("/analytics/youtube/video-retention", accountId=acc["_id"], videoId=v, toDate=today)
        if c != 200: print("HOLD", json.dumps({"id": v, "http": c, "error": str(d.get("error"))[:400]})); continue
        cur, L = d.get("retentionCurve") or [], d.get("durationSeconds") or 0; at = lambda s: next((round(p["audienceWatchRatio"], 2) for p in cur if p["elapsedVideoTimeRatio"] * L >= s), None)
        print("HOLD", json.dumps({"id": v, "title": (d.get("title") or "")[:70], "seconds": L, "note": d.get("note"), "at": {s: at(s) for s in (1, 2, 3, 5, 8, 12, 16, 20, 25, 30) if s < L}, "against_others": round(sum(p.get("relativeRetentionPerformance") or 0 for p in cur) / len(cur), 2) if cur else None, "curve": [round(p["audienceWatchRatio"], 2) for p in cur]}, ensure_ascii=False))
    c, d = get("/analytics/youtube/daily-views", accountId=acc["_id"], videoId=ids[-1]); print("DAILY", c, clean(d, 900))
    c, d = get("/analytics/youtube/channel-insights", accountId=acc["_id"]); print("CHANNEL", c, clean(d, 1500))
    c, d = get("/analytics/youtube/demographics", accountId=acc["_id"]); print("WHO", c, clean(d, 1500))


if __name__ == "__main__": main()
