"""Comments of channel 1 (and of أبو فرحان with its own key) on YouTube, TikTok and Instagram, with the free Buffer API.

Every run writes the open comments to b30/inbox.json, and sends the replies that wait in b30/replies.json:
  [{"on": "youtube", "at": "2026-12-22T10:56:42", "comment": "the full text", "reply": "..."}]
A reply is sent only when exactly one open comment has this platform, time and text. Each one is tried ONCE (list "tried"
in inbox.json, saved to GitHub before sending), so a comment never gets two replies. No reply is written by this script.
"""
import json, os, subprocess, sys, time
import post as P

INBOX, REPLIES = os.environ.get("INBOX") or "b30/inbox.json", os.environ.get("REPLIES") or "b30/replies.json"  # another channel: STATE, INBOX, REPLIES say where its files are
Q = "query C($i: EngagementInboxByChannelIdsInput!) { engagementInboxByChannelIds(first: 50, input: $i) { edges { node { __typename ... on Comment { id status isOwnEngagement publishedAt text publicUrl } } } } }"


def save(d):
    with open(INBOX, "w", encoding="utf-8") as f:
        json.dump(d, f, ensure_ascii=False, indent=1); f.write("\n")
    run = lambda *a: subprocess.run(a, check=False).returncode == 0
    run("git", "config", "user.name", "b30-bot"); run("git", "config", "user.email", "b30-bot@users.noreply.github.com")
    run("git", "add", INBOX)
    if run("git", "diff", "--cached", "--quiet"):
        return
    run("git", "commit", "-q", "-m", "b30: comments")
    for _ in range(5):
        if run("git", "pull", "-q", "--rebase", "--autostash", "origin", "main") and run("git", "push", "-q", "origin", "HEAD:main"):
            return
        time.sleep(4)
    raise P.Stop("the comments were not saved, so no reply is sent")


def read(good):
    out = []
    for s, c in good.items():
        for e in P.gql(Q, i={"organizationId": c["org"], "channelIds": [c["id"]], "engagementType": "comment"})["engagementInboxByChannelIds"]["edges"]:
            n = e["node"]
            if n.get("status") == "unreplied" and not n["isOwnEngagement"]:
                out.append({"on": s, "at": n["publishedAt"][:19], "comment": n["text"] or "", "link": n["publicUrl"], "id": n["id"]})
    return out


def main():
    good, bad = P.channels(P.load(P.STATE)["youtube"])
    for s, m in bad.items():
        print(f"::warning::{s}: {m}")
    try:
        tried = P.load(INBOX)["tried"]
    except FileNotFoundError:
        tried = []
    open_, key = read(good), lambda r: f"{r['on']} {r['at']} {' '.join(r['comment'].split())}"
    todo = []
    for r in P.load(REPLIES):
        hit = [c for c in open_ if key(c) == key(r)]
        if key(r) in tried or not r["reply"].strip():
            continue
        if len(hit) != 1:
            print(f"NO_MATCH {r['on']} {r['at']}: {len(hit)} open comments")
            continue
        todo.append((hit[0], r)); tried.append(key(r))
    save({"open": open_, "tried": tried})
    failed = 0
    for c, r in todo:
        try:
            a = P.gql("mutation R($i: ReplyToEngagementInput!) { replyToEngagement(input: $i) { __typename } }", i={"engagementId": c["id"], "engagementType": "comment", "text": r["reply"]})["replyToEngagement"]
            ok = "Error" not in a["__typename"]
            print("REPLY_SENT" if ok else "REPLY_FAILED", c["on"], c["at"], a["__typename"])
        except (P.Stop, P.Unknown) as e:
            ok = False; print("REPLY_FAILED", c["on"], c["at"], e)
        failed += not ok
        time.sleep(3)
    if todo:
        time.sleep(15); open_ = read(good); save({"open": open_, "tried": tried})
    print(f"COMMENTS_OK open {len(open_)}, sent {len(todo) - failed}, failed {failed}")
    return failed


def schema():
    """What a post may carry (is there a free first comment?). Changes nothing."""
    for t in ("InstagramPostMetadataInput", "YoutubePostMetadataInput", "TikTokPostMetadataInput", "TiktokPostMetadataInput", "PostInputMetaData", "CreatePostInput"):
        r = P.gql("query T($n: String!) { __type(name: $n) { name inputFields { name type { name kind ofType { name } } } } }", n=t)["__type"]
        print(t, [f"{f['name']}:{f['type']['name'] or (f['type']['ofType'] or {}).get('name')}" for f in r["inputFields"]] if r else None)


if __name__ == "__main__":
    if sys.argv[1:] == ["schema"]:
        schema(); sys.exit(0)
    try:
        P.SERVICES[:] = P.load(P.STATE).get("services", P.SERVICES)
        sys.exit(1 if main() else 0)
    except (P.Stop, P.Unknown) as e:
        print("::error::" + str(e)); sys.exit(1)
