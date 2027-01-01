"""b30: posts the next video of queue.json to TikTok, Instagram and YouTube with the free Buffer API. No Zapier.

python3 b30/post.py test    checks the key and the three channels with drafts, then deletes the drafts. Posts nothing.
python3 b30/post.py daily   posts today's video. Does nothing while "enabled" in b30/state.json is false.

Never twice: queue.json (last, posted), state.json (what is done on each platform), then a search in Buffer itself.
Every problem ends with exit code 1, so GitHub marks the run as failed and sends an email.
"""
import json, os, subprocess, sys, time, urllib.error, urllib.request

import zernio

API = "https://api.buffer.com"
REPO = os.environ.get("GITHUB_REPOSITORY", "alhjawymwml-web/b30-shorts")
SERVICES = ["youtube", "tiktok", "instagram"]
# Another channel uses the same program: STATE and QUEUE say where its files are, "services" in its state says where it posts.
STATE, QUEUE = os.environ.get("STATE") or "b30/state.json", os.environ.get("QUEUE") or "queue.json"
WAIT_HOURS = int(os.environ.get("GAP") or 16)      # at most one video in this time
GIVE_UP_HOURS = 20   # after this, a platform that keeps failing is left out and the next video may go
POLL_SECONDS, POLL_TIMES = 20, 30
AI_LINE = "الصوت مولّد بالذكاء الاصطناعي."
CLOSED = "not available on the Free plan"   # Buffer since 29-12-2026 for YouTube: such a film is kept under "missed" and goes out by b30/zernio.py once the channel is connected there
DONE, BUSY = {"sent"}, {"scheduled", "sending"}


class Stop(Exception):
    pass


class Unknown(Exception):
    """No clear answer. The post may exist, so look before trying again."""


def load(p):
    with open(p, encoding="utf-8") as f:
        return json.load(f)


def save(p, d):
    with open(p, "w", encoding="utf-8") as f:
        json.dump(d, f, ensure_ascii=False)


def http(url, body=None, headers=None):
    req = urllib.request.Request(url, data=None if body is None else json.dumps(body).encode(), headers={"Content-Type": "application/json", "Accept": "application/json", "User-Agent": "b30-shorts", **(headers or {})})
    with urllib.request.urlopen(req, timeout=120) as r:
        return json.loads(r.read().decode())


def gql(query, **variables):
    key = os.environ.get("BUFFER_API_KEY", "").strip()
    if not key:
        raise Stop("The GitHub secret BUFFER_API_KEY is missing")
    try:
        r = http(API, {"query": query, "variables": variables}, {"Authorization": "Bearer " + key})
    except urllib.error.HTTPError as e:
        text = e.read().decode(errors="replace")[:300].replace(key, "***")
        if e.code in (401, 403):
            raise Stop(f"Buffer refused the key ({e.code})")
        if e.code == 429:
            raise Stop("Buffer: too many requests, the next timer tries again")
        if e.code < 500:
            raise Stop(f"Buffer {e.code}: {text}")
        raise Unknown(f"Buffer {e.code}: {text}")
    except (urllib.error.URLError, TimeoutError, OSError, ValueError) as e:
        raise Unknown(f"No answer from Buffer: {type(e).__name__}")
    if r.get("errors"):
        raise Stop("Buffer: " + str(r["errors"][0].get("message"))[:300])
    return r["data"]


def channels(youtube_id):
    """Exactly one good channel for each platform. For YouTube it must be the b30 channel, not the owner's other one."""
    good, bad = {}, {}
    orgs = gql("query { account { organizations { id } } }")["account"]["organizations"]
    for o in orgs:
        for c in gql("query C($input: ChannelsInput!) { channels(input: $input) { id name service serviceId externalLink isDisconnected isLocked } }", input={"organizationId": o["id"]})["channels"]:
            s = c["service"]
            if s not in SERVICES:
                continue
            c["org"] = o["id"]
            print(f"channel {s}: {c['name']} (disconnected {c['isDisconnected']}, locked {c['isLocked']})")
            if s == "youtube" and youtube_id not in (c.get("serviceId") or "") + " " + (c.get("externalLink") or ""):
                bad[s] = "another YouTube channel is connected to Buffer"
            elif c["isDisconnected"] or c["isLocked"]:
                bad[s] = "the channel is disconnected or locked in Buffer"
            elif s in good:
                raise Stop(f"Two {s} channels in Buffer")
            else:
                good[s] = c
    return good, {s: bad.get(s, "not connected to Buffer") for s in SERVICES if s not in good}


def video(tag):
    r = http(f"https://api.github.com/repos/{REPO}/releases/tags/{tag}", headers={"Authorization": "Bearer " + os.environ["GH_TOKEN"]} if os.environ.get("GH_TOKEN") else {})
    mp4 = [a["browser_download_url"] for a in r["assets"] if a["name"].endswith(".mp4")]
    own = load(QUEUE).get("texts", {}).get(tag)  # title and description can also stand in the queue file
    if own and mp4:
        return {"title": own["title"][:100], "body": own["body"], "url": mp4[0], "category": own.get("category")}
    if not mp4 or not r["name"]:
        raise Stop(f"The release {tag} has no video or no title")
    return {"title": r["name"].strip()[:100], "body": (r["body"] or "").strip(), "url": mp4[0]}


def content(service, v):
    if service == "youtube":
        return v["body"], {"youtube": {"title": v["title"], "categoryId": v.get("category") or "27", "privacy": "public", "madeForKids": False}}
    text = (v["title"].replace("#shorts", "").strip() + "\n\n" + v["body"]).strip()
    # The voice is a realistic AI voice, so Instagram and TikTok get their own AI label. The line in the text is then not needed.
    text = "\n".join(l for l in text.split("\n") if l.strip() != AI_LINE)
    if service == "facebook":
        return text, {"facebook": {"type": "reel"}}
    return text, {"instagram": {"type": "reel", "shouldShareToFeed": True, "isAiGenerated": True}} if service == "instagram" else {"tiktok": {"isAiGenerated": True}}


def create(c, v, draft=False):
    text, meta = content(c["service"], v)
    i = {"channelId": c["id"], "text": text, "mode": "shareNow", "schedulingType": "automatic", "assets": [{"video": {"url": v["url"]}}]}
    if meta:
        i["metadata"] = meta
    if draft:
        i.update(mode="addToQueue", saveToDraft=True)
    errors = " ".join(f"... on {e} {{ message }}" for e in ("NotFoundError", "UnauthorizedError", "UnexpectedError", "RestProxyError", "LimitReachedError", "InvalidInputError"))
    r = gql("mutation CreatePost($input: CreatePostInput!) { createPost(input: $input) { __typename ... on PostActionSuccess { post { id status } } " + errors + " } }", input=i)["createPost"]
    if not r.get("post"):
        raise Stop(f"{r.get('__typename')}: {r.get('message')}")
    return r["post"]


def look(post_id):
    return gql("query P($input: PostInput!) { post(input: $input) { id status externalLink error { message } } }", input={"id": post_id})["post"]


def find(c, v):
    """A post of this video that Buffer already has on this channel. A failed one or a draft does not count."""
    text = " ".join(content(c["service"], v)[0].split())
    q = "query Ps($first: Int, $input: PostsInput!) { posts(first: $first, input: $input) { edges { node { id text status } } } }"
    r = gql(q, first=50, input={"organizationId": c["org"], "filter": {"channelIds": [c["id"]]}, "sort": [{"field": "createdAt", "direction": "desc"}]})
    for e in r["posts"]["edges"]:
        n = e["node"]
        if n["status"] in DONE | BUSY and " ".join((n["text"] or "").split()) == text:
            return n
    return None


def test():
    st, q = load(STATE), load(QUEUE)
    free = zernio.account(st["youtube"], st.get("handle", ""))
    good, bad = channels(st["youtube"])
    if free:
        good.pop("youtube", None), bad.pop("youtube", None)  # YouTube goes through Zernio; Buffer need not know the channel
    v = video((q["queue"] or q["posted"])[0])
    for s, c in good.items():
        try:
            p = create(c, v, draft=True)
            print(f"{s}: draft made ({p['status']})")
            find(c, v)
            look(p["id"])
            d = gql("mutation D($input: DeletePostInput!) { deletePost(input: $input) { __typename } }", input={"id": p["id"]})["deletePost"]
            print(f"{s}: draft deleted ({d['__typename']})")
            if d["__typename"] != "DeletePostSuccess":
                bad[s] = "the test draft was not deleted"
        except (Stop, Unknown) as e:
            bad[s] = str(e)
    if bad:
        raise Stop("TEST_FAILED " + " | ".join(f"{s}: {m}" for s, m in bad.items()))
    print("TEST_OK all channels work. Nothing was posted.")


def commit():
    if os.environ.get("NO_GIT"):
        return
    run = lambda *a: subprocess.run(a, check=False).returncode == 0
    run("git", "config", "user.name", "b30-bot")
    run("git", "config", "user.email", "b30-bot@users.noreply.github.com")
    run("git", "add", STATE, QUEUE)
    if run("git", "diff", "--cached", "--quiet"):
        return
    run("git", "commit", "-q", "-m", "b30: posting log")
    for _ in range(5):
        if run("git", "pull", "-q", "--rebase", "--autostash", "origin", "main") and run("git", "push", "-q", "origin", "HEAD:main"):
            return
        time.sleep(4)
    raise Stop("PUSH_FAILED: queue.json was not saved")


def late(st):
    """Films that a platform did not get on their day ("missed") go out later, one film in a run: YouTube through Zernio, the others through Buffer."""
    hour = time.strftime("%Y-%m-%d %H", time.gmtime(time.time() + 3 * 3600))  # "from" in a missed film: not before this hour in Baghdad
    m = next((x for x in st.get("missed", []) if x.get("from", "") <= hour and set(x["services"]) & set(SERVICES)), None)
    if not m:
        return
    v, links = video(m["tag"]), {}
    for s in [s for s in m["services"] if s in SERVICES]:
        try:
            if s == "youtube":
                acc = zernio.account(st["youtube"], st.get("handle", ""))
                if acc:
                    links[s] = {"id": "zernio", "status": "sent", "link": zernio.post(acc, m["tag"], v)}
                continue
            good, bad = channels(st["youtube"])
            if s not in good:
                raise Stop(bad.get(s))
            p = find(good[s], v) or create(good[s], v)
            for _ in range(POLL_TIMES):
                p = look(p["id"])
                if p["status"] not in BUSY:
                    break
                time.sleep(POLL_SECONDS)
            if p["status"] not in DONE:
                raise Stop(str((p.get("error") or {}).get("message") or p["status"]))
            links[s] = {"id": p["id"], "status": p["status"], "link": p.get("externalLink")}
        except (zernio.Zernio, OSError, Stop, Unknown) as e:
            print("::warning::LATE_NOT_OK", m["tag"], s, e)
    if not links:
        return
    m["services"] = [s for s in m["services"] if s not in links]
    st["missed"] = [x for x in st["missed"] if x["services"]]
    for x in [st.get("current") or {}] + st.get("log", []):
        if x.get("tag") == m["tag"]:
            x["done"].update(links)
    save(STATE, st)
    commit()
    for s, l in links.items():
        print("LATE_OK", m["tag"], s + ":", l["link"])


def daily(now=time.time):
    st, q = load(STATE), load(QUEUE)
    if st["enabled"]:
        try:
            late(st)
        except (zernio.Zernio, OSError, Stop) as e:
            print("::warning::LATE_NOT_OK", e)
    if not st["enabled"]:
        print("OFF: b30/state.json has enabled false, so Zapier still does the posting")
        return
    cur = st.get("current")
    if cur and cur["tag"] in q["posted"]:
        cur = None
    if cur and now() - cur["since"] > GIVE_UP_HOURS * 3600:
        left = [s for s in SERVICES if cur["done"].get(s, {}).get("status") not in DONE]
        print(f"GIVE_UP {cur['tag']}: not on {', '.join(left)}")
        st.setdefault("missed", []).append({"tag": cur["tag"], "services": left})
        finish(st, q, cur["tag"], cur["since"])
        cur = None
    day, when = time.strftime("%Y-%m-%d", time.gmtime(now() + 3 * 3600)), q.get("dates", {})
    if q["queue"] and when.get(q["queue"][0], "") > day and (due := [t for t in q["queue"] if when.get(t) == day]):  # the first one is for a later day: a film behind it whose day is today goes before it
        q["queue"].remove(due[0]); q["queue"].insert(0, due[0])
    first = (q["queue"] or [""])[0]
    if not cur and os.environ.get("GITHUB_EVENT_NAME") == "schedule" and time.gmtime(now() + 3 * 3600).tm_hour < 12:
        print("LATE_TIMER: a timer from yesterday started after midnight in Baghdad. Today's timer comes later")
        return
    if not cur and q.get("dates", {}).get(first, "") > time.strftime("%Y-%m-%d", time.gmtime(now() + 3 * 3600)):
        print(f"NOT_TODAY: {first} is planned for {q['dates'][first]}")
        return
    if not cur and day == when.get(first) and time.gmtime(now() + 3 * 3600).tm_hour < q.get("hours", {}).get(first, 0):  # "hours": {tag: 21} = on its day, but not before this hour in Baghdad
        print(f"NOT_YET: {first} waits for {q['hours'][first]}:00")
        return
    if not cur:
        if now() - q.get("last", 0) < WAIT_HOURS * 3600:
            print("ALREADY_POSTED: a video was posted less than", WAIT_HOURS, "hours ago")
            commit()
            return
        if not q["queue"]:
            commit()
            if "reserve" in q:  # few and strong (28-12): an empty queue is a quiet day, no fault
                print("QUIET_DAY: no finished film is planned")
                return
            raise Stop("QUEUE_EMPTY: no video is ready")
        cur = {"tag": q["queue"][0], "since": int(now()), "done": {}}
    st["current"] = cur
    try:
        v = video(cur["tag"])
        good, bad = channels(st["youtube"])
    except (urllib.error.URLError, OSError) as e:
        raise Stop(f"GitHub did not give the video: {e}")
    wait = {}
    for s in SERVICES:
        old = cur["done"].get(s, {})
        if old.get("status") in DONE or (s not in good and s != "youtube"):
            continue
        if s == "youtube":
            try:
                acc = zernio.account(st["youtube"], st.get("handle", ""))
                if acc:
                    cur["done"][s] = {"id": "zernio", "status": "sent", "link": zernio.post(acc, cur["tag"], v)}
                    print("youtube: sent", cur["done"][s]["link"])
                    save(STATE, st)
                    bad.pop(s, None)
                    continue
            except zernio.Zernio as e:  # it may have been made there, so Buffer must not try as well
                bad[s] = str(e)
                continue
            if s not in good:
                continue
        try:
            p = find(good[s], v)
            if not p:
                try:
                    p = create(good[s], v)
                except Unknown as e:
                    print(f"{s}: {e}. Looking if it was posted.")
                    time.sleep(POLL_SECONDS)
                    p = find(good[s], v)
                    if not p:
                        raise
            cur["done"][s] = {"id": p["id"], "status": p["status"]}
            wait[s] = p["id"]
        except (Stop, Unknown) as e:
            bad[s] = str(e)
        save(STATE, st)
    for _ in range(POLL_TIMES):
        for s, i in list(wait.items()):
            try:
                p = look(i)
            except (Stop, Unknown) as e:
                print(f"{s}: {e}")
                continue
            if p["status"] in BUSY:
                continue
            del wait[s]
            cur["done"][s] = {"id": i, "status": p["status"], "link": p.get("externalLink")}
            print(f"{s}: {p['status']} {p.get('externalLink') or ''}")
            if p["status"] not in DONE:
                bad[s] = str((p.get("error") or {}).get("message") or p["status"])
        if not wait:
            break
        time.sleep(POLL_SECONDS)
    bad.update({s: "still being sent, the next timer looks again" for s in wait})
    if all(cur["done"].get(s, {}).get("status") in DONE for s in SERVICES):
        finish(st, q, cur["tag"], int(now()))
        commit()
        print("POSTED", cur["tag"], "| left in queue:", len(q["queue"]))
        return
    left = [s for s in SERVICES if cur["done"].get(s, {}).get("status") not in DONE]
    if left == ["youtube"] and CLOSED in bad.get("youtube", ""):
        st.setdefault("missed", []).append({"tag": cur["tag"], "services": left})
        finish(st, q, cur["tag"], cur["since"])
        commit()
        print("::warning::KEPT_FOR_YOUTUBE", cur["tag"], "is out everywhere else. Buffer's free plan refuses YouTube; it goes out when the channel is connected at Zernio")
        return
    save(STATE, st)
    commit()
    raise Stop(f"NOT_COMPLETE {cur['tag']} " + " | ".join(f"{s}: {m}" for s, m in bad.items()))


def finish(st, q, tag, when):
    q["queue"] = [t for t in q["queue"] if t != tag]
    if tag not in q["posted"]:
        q["posted"].append(tag)
    q["last"] = when
    st["log"] = (st.get("log", []) + [{"tag": tag, "done": st["current"]["done"]}])[-60:]
    st["current"] = None
    save(QUEUE, q)
    save(STATE, st)


if __name__ == "__main__":
    try:
        SERVICES[:] = load(STATE).get("services", SERVICES)
        {"test": test, "daily": daily}[sys.argv[1]]()
    except (Stop, Unknown) as e:
        print("::error::" + str(e))
        sys.exit(1)
