"""Writes the numbers of the last posts on YouTube, TikTok and Instagram to b30/stats.json, from the free Buffer API.

One line for each post and run: age in hours and every number Buffer has. Compare posts at the same age.
DRY=1 only prints. It changes nothing in Buffer and does not touch queue.json or state.json.
"""
import json, os, subprocess, sys, time
from datetime import datetime
import post as P

FILE = os.environ.get("STATS", "b30/stats.json")  # farhan-post.yml: farhan/stats.json
Q = "query Ps($first: Int, $input: PostsInput!) { posts(first: $first, input: $input) { edges { node { id text sentAt externalLink metricsUpdatedAt metrics { name value } } } } }"


def rows(now):
    good, bad = P.channels(P.load(P.STATE)["youtube"])
    for s, m in bad.items():
        print(f"{s}: {m}")
    out = []
    for s, c in good.items():
        r = P.gql(Q, first=30, input={"organizationId": c["org"], "filter": {"channelIds": [c["id"]], "status": ["sent"]}, "sort": [{"field": "createdAt", "direction": "desc"}]})
        for e in r["posts"]["edges"]:
            n = e["node"]
            if not n.get("sentAt"):
                continue
            age = (now - datetime.fromisoformat(n["sentAt"].replace("Z", "+00:00")).timestamp()) / 3600
            out.append({"on": s, "id": n["id"], "title": " ".join((n["text"] or "").split())[:60], "link": n.get("externalLink"), "age_h": round(age, 1), "read": n.get("metricsUpdatedAt"), "n": {m["name"]: m["value"] for m in n.get("metrics") or []}})
    return out


def main():
    new = rows(time.time())
    for r in new:
        print("STAT", json.dumps(r, ensure_ascii=False))
    if os.environ.get("DRY"):
        return
    try:
        old = P.load(FILE)
    except FileNotFoundError:
        old = []
    seen = {(r["id"], r["read"]) for r in old}
    add = [r for r in new if r["n"] and (r["id"], r["read"]) not in seen]
    if not add:
        print("no new numbers")
        return
    with open(FILE, "w", encoding="utf-8") as f:
        f.write("[\n" + ",\n".join(json.dumps(r, ensure_ascii=False) for r in (old + add)[-6000:]) + "\n]\n")
    run = lambda *a: subprocess.run(a, check=False).returncode == 0
    run("git", "config", "user.name", "b30-bot"); run("git", "config", "user.email", "b30-bot@users.noreply.github.com")
    run("git", "add", FILE); run("git", "commit", "-q", "-m", "b30: numbers")
    for _ in range(5):
        if run("git", "pull", "-q", "--rebase", "--autostash", "origin", "main") and run("git", "push", "-q", "origin", "HEAD:main"):
            print("STATS_OK", len(add)); return
        time.sleep(4)
    raise P.Stop("the numbers were not saved")


if __name__ == "__main__":
    try:
        main()
    except (P.Stop, P.Unknown) as e:
        print("::warning::" + str(e)); sys.exit(1)
