"""Daily video for the YouTube channel Who Wins? (@whowin121): a ball drama (drama/), "who has more?" (duel.js) or a marble race (engine.js, ring.js, lab3d).

  daily.py test DATE   make the video of that day and put it in the pre-release race-DATE. Never posts.
  daily.py daily       post today's video through Zernio, once. Does nothing before START.

Every problem ends with exit code 1, so the workflow fails and GitHub sends an email.
Releases are always PRE-releases: a full release would start the Zapier workflow of the other channel.
"""
import datetime as dt, hashlib, json, os, re, subprocess, sys, time, urllib.error, urllib.parse, urllib.request
from pathlib import Path

START = "2026-12-26"  # every day from here
EXTRA = ["2026-12-25"]  # single days before START that the owner asked for
CHANNEL_ID = "UCKcA8PkB3xUHkvoJ29kV42Q"  # Who Wins? @whowin121
FIRST_VIDEO = "-6EbOKlxrqE"  # posted on this channel through Zernio on 2026-12-24
API = "https://zernio.com/api/v1"
HERE = Path(__file__).resolve().parent
ROOT = HERE.parent
WORK = Path(os.environ.get("RACE_WORK", "/tmp/race"))
STATE = HERE / "posted.json"
MIN_S, MAX_S = 25, 35
DUEL_S = 10, 26  # "who has more?" (duel.js)
DRAMA_S = 15, 38  # a story with talking balls (drama/)
# Fixed rule of the owner: never a flag with the name of God or a religious text. engine.js has the same list.
NO_FLAG = {"iq", "sa", "ir", "af", "bn", "sv", "do"}


def fail(msg):
    print(f"::error::{msg}", flush=True)
    sys.exit(1)


def sh(*a, **k):
    return subprocess.run(a, check=True, text=True, capture_output=True, **k).stdout


def load():
    return json.loads(STATE.read_text(encoding="utf-8"))


def digest(f):
    return hashlib.sha256(Path(f).read_bytes()).hexdigest()


# ---------- plan ----------
def plan(date, state, skip=()):
    """The topic of the day. skip = topics that could not be made today."""
    data = json.loads((HERE / "themes.json").read_text(encoding="utf-8"))
    themes, posted = [t for t in data["themes"] if t["id"] not in skip], state["posted"]
    special = [t for t in themes if t.get("date") == date]
    last = {p["theme"]: i for i, p in enumerate(posted)}
    # A duel is a fact and a drama is a story, so they are never shown twice. A race can come again on a new track.
    normal = [t for t in themes if "date" not in t and not (t.get("engine") in ("duel", "drama") and t["id"] in last)]
    # New topics first, in the order of the file. After that, the one used longest ago, on a new track.
    theme = special[0] if special else min(normal, key=lambda t: last.get(t["id"], -1))
    return {
        "date": date, "seed": theme.get("seed") or int(date.replace("-", "")) * 10, "theme": theme,
        "question": theme.get("question") or data["questions"][len(posted) % len(data["questions"])],
        "usedTracks": [p["track"] for p in posted if "track" in p],
        "again": sum(p["theme"] == theme["id"] for p in posted),
    }


def name(s):
    return s if len(s) <= 3 else s.title().replace("i\u0307", "i")


def story(t):
    return json.loads((ROOT / "drama" / f"{t['drama']}.json").read_text(encoding="utf-8"))


def texts(job):
    t, q = job["theme"], job["question"]
    if t.get("engine") == "drama":
        e = story(t)
        return t["title"], "\n".join([e["intro"], "", "True story behind the joke: " + e["true"], "", e["ask"] + " 👇", "", e["hashtags"]])
    if t.get("engine") == "duel":
        a, b = ([name(x[0]) for x in t[k]["balls"]] for k in "ab")
        text = [f"{' + '.join(a)} against {' + '.join(b)}. {t['ask'].capitalize()} Guess before the scale stops! 👇", "", f"Numbers: {t['source']}.", "", "Which country should play next? Write it in the comments!", "", "#countryballs #geography #countries #whowins #shorts"]
        return t["title"], "\n".join(text)
    title = t["title"]
    if job["again"]:
        title = title.replace(" #shorts", f" (Round {job['again'] + 1}) #shorts")
    lines = [f"{len(t['teams'])} start, only 1 wins. Pick yours before the race starts! 👇", "اختار الفائز قبل لا يبدي السباق، واكتبه بالتعليقات.", ""]
    if t.get("engine") == "ring":
        lines = [f"{len(t['teams'])} balls, one hole. Fall through and you are out. The last one wins! 👇", "كرة وحدة بس تبقى. اختار دولتك قبل لا تبدي اللعبة، واكتبها بالتعليقات.", ""]
    if t.get("keep") or t.get("engine") == "ring":
        lines += ["In the race: " + ", ".join(x[1].title() if len(x[1]) > 3 else x[1] for x in t["teams"]).replace("i\u0307", "i") + ".", ""]
    lines += [f"{q[0].capitalize()} {q[1]}", "", "#marblerace #countries #whowins #shorts #سباق #تحدي"]
    return title, "\n".join(lines)


# ---------- quality check ----------
def quality(folder, job, state):
    f, r = folder / "race.mp4", json.loads((folder / "result.json").read_text())
    bad = []
    ok = lambda c, m: None if c else bad.append(m)
    info = json.loads(sh("ffprobe", "-v", "error", "-show_streams", "-show_format", "-of", "json", str(f)))
    v = next((s for s in info["streams"] if s["codec_type"] == "video"), {})
    a = next((s for s in info["streams"] if s["codec_type"] == "audio"), {})
    sec = float(info["format"]["duration"])
    duel, drama = (job["theme"].get("engine") == x for x in ("duel", "drama"))
    lo, hi = DUEL_S if duel else DRAMA_S if drama else (MIN_S, MAX_S)
    ok(lo <= sec <= hi, f"length is {sec:.1f} s, not {lo}-{hi}")
    ok((v.get("width"), v.get("height")) == (1080, 1920), "size is not 1080x1920")
    ok(v.get("codec_name") == "h264" and v.get("pix_fmt") == "yuv420p", "wrong video format")
    ok(v.get("avg_frame_rate") == "60/1", "not 60 frames a second")
    ok(a.get("codec_name") == "aac", "no sound")
    ok(abs(float(v.get("duration", 0)) - float(a.get("duration", 0))) < 0.3, "sound and picture have different lengths")
    ok(2e6 < f.stat().st_size < 2e8, "strange file size")
    p = subprocess.run(["ffmpeg", "-v", "info", "-xerror", "-i", str(f), "-vf", "scale=270:-2,blackdetect=d=0.2,freezedetect=n=0.0005:d=1.2",
                        "-af", "silencedetect=n=-45dB:d=1.2,ebur128=peak=true", "-f", "null", "-"], text=True, capture_output=True)
    log = p.stderr
    ok(p.returncode == 0, "the file does not decode")
    ok("black_start" not in log, "black frames")
    ok("freeze_start" not in log, "the picture freezes")
    ok("silence_start" not in log, "a silent part")
    loud = re.findall(r"I:\s+(-?[\d.]+) LUFS", log)
    ok(loud and -18 <= float(loud[-1]) <= -11, f"loudness is {loud[-1:]} LUFS")
    if duel:
        t = job["theme"]
        A, B = t["a"]["balls"], t["b"]["balls"]
        sums = [sum(x[2] for x in k) for k in (A, B)]
        ok(r.get("engine") == "duel" and all(abs(x - y) < 0.01 for x, y in zip(r["sums"], sums)), "the numbers are not the ones of the topic")
        ok(r["order"][0] == t["ab"[sums[1] > sums[0]]]["name"], "the wrong side wins")
        ok(r["flags"] == [x[1] for x in A + B] and r["icons"] == len(A + B) and not NO_FLAG & set(r["flags"]), "a forbidden or a missing flag")
        ok(r["verdictAt"] < r["questionAt"] and sec - r["questionAt"] >= 1.5, "the question at the end is too short")
        ok(t.get("source"), "the numbers have no source")
    elif drama:
        e = story(job["theme"])
        ok(r.get("engine") == "drama" and r["flags"] and not NO_FLAG & set(r["flags"]), "a forbidden or a missing flag")
        ok(r["words"] >= 30 and r["scenes"] == len([x for x in e["lines"] if not x.get("with") and not x.get("cut")]), "a scene or the voices are missing")
        ok(r["lastSeconds"] >= 1.0, "the last scene is too short")
        ok(all(e.get(k) for k in ("true", "source", "intro", "ask", "hashtags", "tags")), "the story has no source or no text")
    else:
        n = len(job["theme"]["teams"])
        ok(r["icons"] == n and len(set(r["order"])) == n, "a racer or an icon is missing")
        # The owner allowed the flag of Iraq in the ring game only (2026-12-25).
        allowed = {"iq"} & set(job["theme"].get("flagOk", [])) if job["theme"].get("engine") == "ring" else set()
        ok(r.get("flags") == [t[3] for t in job["theme"]["teams"]] and not (NO_FLAG - allowed) & set(r["flags"]), "a forbidden flag, or a video from before the flag rule")
        ok(r["hookSeconds"] >= 1.5 and sec - r["questionAt"] >= 3.5, "the hook or the question is too short")
        ring = job["theme"].get("engine") == "ring"  # one ball out at a time, until one is left
        if ring:
            ok(r.get("engine") == "ring" and r["nearMisses"] >= 5 and 2 <= r["duelSeconds"] <= 9, "boring game: few near misses, or the last duel is too short or too long")
        else:
            ok(r["leadChanges"] >= 4 and r["finalGap"] <= 120, "boring race: few new leaders or no fight at the finish")
        keep = [*range(n, 0, -1)] if ring else [n, *job["theme"].get("keep", [])]
        ok(r["knockouts"] == [a - b for a, b in zip(keep, keep[1:])], "wrong knockouts")
    ok(r["date"] == job["date"] and r["theme"] == job["theme"]["id"], "this video is for another day or topic")
    h = digest(f)
    ok(all(p.get("sha256") != h for p in state["posted"]), "this same file was posted before")
    ok(all(p.get("track") != r["track"] for p in state["posted"]), "this same track was posted before")
    ok(all(p["date"] != job["date"] for p in state["posted"]), "this day was posted before")
    title, _ = texts(job)
    ok(len(title) <= 100, "the title is too long")
    ok(all(p.get("title") != title for p in state["posted"][-60:]), "this title was used before")
    print(f"QUALITY {'BAD' if bad else 'OK'}: {sec:.1f} s, {loud[-1:]} LUFS, winner {r['order'][0]}, {r['sums'] if duel else r['words'] if drama else r.get('leadChanges', r.get('nearMisses'))} {'the two sums' if duel else 'words' if drama else 'near misses' if ring else 'lead changes'}, {title}")
    return bad, r, h


# ---------- make ----------
def drama_film(j):
    """drama/make.sh: voices (made before by "voice N d01"), sounds, picture. The numbers for quality() come from its files."""
    t, d = j["theme"], WORK / "drama"
    env = {**os.environ, "NODE_PATH": str(WORK / "node_modules"), "FONT": str(WORK / "bold.ttf")}
    if subprocess.run(["bash", str(ROOT / "drama" / "make.sh"), t["drama"], str(d)], env=env).returncode:
        return False
    (d / "film.mp4").replace(WORK / "race.mp4")
    x, cast = (json.loads((d / f).read_text(encoding="utf-8")) for f in ("t.json", "cast.json"))
    s = [k for k in x["scenes"] if not k.get("with")]
    (WORK / "result.json").write_text(json.dumps({"date": j["date"], "theme": t["id"], "engine": "drama", "track": j["seed"], "race": j["seed"], "order": [t["hero"]],
                                                  "flags": cast["flags"], "seconds": x["total"], "words": len(x["words"]), "scenes": len(s), "lastSeconds": s[-1]["len"]}))
    return True


def make(job, state):
    bad = []
    for attempt in range(3):  # a bad race is replaced by another one
        j = dict(job, seed=job["seed"] + attempt)
        (WORK / "job.json").write_text(json.dumps(j, ensure_ascii=False), encoding="utf-8")
        for f in ("race.mp4", "result.json"):
            (WORK / f).unlink(missing_ok=True)
        if job["theme"].get("engine") == "drama":
            if not drama_film(j):
                bad = ["the engine stopped"]
                continue
        else:
            script = {"3d": str(HERE / "lab3d" / "make3d.js"), "ring": "ring.js", "duel": "duel.js"}.get(job["theme"].get("engine"), "race.js")
            if subprocess.run(["node", script], cwd=WORK).returncode:
                bad = ["the engine stopped"]
                continue
        bad, r, h = quality(WORK, job, state)
        if not bad:
            sec = r["seconds"]
            sh("ffmpeg", "-v", "error", "-y", "-i", str(WORK / "race.mp4"), "-vf", f"fps=12/{sec},scale=360:-1,tile=6x2", "-frames:v", "1", "-q:v", "3", str(WORK / "sheet.jpg"))
            return r, h
        print("quality problems:", "; ".join(bad))
    print("::warning::Not made, 3 tries: " + job["theme"]["id"] + ": " + "; ".join(bad))


def release(tag):
    p = subprocess.run(["gh", "release", "view", tag, "--json", "body,assets,isPrerelease"], text=True, capture_output=True)
    if p.returncode:
        if "not found" in p.stderr.lower():
            return None
        fail("GitHub did not answer: " + p.stderr[:200])
    return json.loads(p.stdout)


def ready(job, state, fresh=False):
    """The checked video of the day: the one in the release (so the one you saw is the one that goes out), or a new one. None when it cannot be made."""
    tag = "race-" + job["date"]
    old = release(tag)
    if old and not fresh and {"race.mp4", "result.json"} <= {a["name"] for a in old["assets"]}:
        d = WORK / "saved"
        d.mkdir(exist_ok=True)
        sh("gh", "release", "download", tag, "--dir", str(d), "--clobber")
        bad, r, h = quality(d, job, state)
        if not bad:
            return tag, d / "race.mp4", r, h
        print("the saved video is not used:", "; ".join(bad))
    new = make(job, state)
    if not new:
        return None
    r, h = new
    files = [str(WORK / n) for n in ("race.mp4", "sheet.jpg", "result.json")]
    if old:
        sh("gh", "release", "upload", tag, *files, "--clobber")
        sh("gh", "release", "edit", tag, "--title", texts(job)[0], "--notes", "Not posted.")
    else:
        sh("gh", "release", "create", tag, *files, "--prerelease", "--title", texts(job)[0], "--notes", "Not posted.")
    return tag, WORK / "race.mp4", r, h


# ---------- Zernio ----------
def call(method, path, body=None, headers=None, timeout=900):
    key = os.environ.get("ZERNIO_API_KEY") or fail("The secret ZERNIO_API_KEY is missing")
    q = urllib.request.Request(API + path, method=method, data=json.dumps(body).encode() if body is not None else None,
                               headers={"Authorization": "Bearer " + key, "Content-Type": "application/json", "User-Agent": "race-bot", **(headers or {})})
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


def account():
    """The Zernio account of the channel. Its name there can be an old one, so the fixed channel id decides:
    either the account shows the id, or it is the account that posted the known video FIRST_VIDEO."""
    c, d = call("GET", "/accounts?platform=youtube", timeout=60)
    if c != 200:
        fail(f"Zernio accounts: HTTP {c} {str(d.get('error'))[:200]}")
    hit = [a["_id"] for a in d["accounts"] if CHANNEL_ID in json.dumps(a)]
    how = "channel id"
    if not hit:
        how = "first video"
        c, q = call("GET", "/posts?platform=youtube&limit=100&sortBy=created-asc", timeout=60)
        ids = set()
        for p in q.get("posts", []):
            for t in p.get("platforms") or []:
                if FIRST_VIDEO in (str(t.get("platformPostId")) + str(t.get("platformPostUrl"))):
                    a = t.get("accountId")
                    ids.add(a.get("_id") if isinstance(a, dict) else a)
        hit = [a["_id"] for a in d["accounts"] if a["_id"] in ids]
    if len(hit) != 1:
        fail(f"Zernio: the channel {CHANNEL_ID} was not found among {len(d['accounts'])} YouTube accounts")
    print("Zernio channel found by its", how)
    return hit[0]


def target(post):
    return (post.get("platforms") or [{}])[0]


def existing(ext):
    c, d = call("GET", "/posts?view=summary&limit=50&externalId=" + urllib.parse.quote(ext), timeout=60)
    if c != 200:
        fail(f"Zernio posts: HTTP {c}. Nothing was posted")
    return [p for p in d.get("posts", []) if p.get("externalId") == ext]  # never trust the filter alone


def settle(pid):
    """Wait until Zernio says published or failed."""
    st, err = "unknown", ""
    for _ in range(60):
        c, d = call("GET", "/posts/" + pid, timeout=60)
        p = d.get("post") or {}
        t = target(p)
        st, err = t.get("status") or p.get("status") or st, t.get("errorMessage") or ""
        if c == 200 and st == "published":
            return t.get("platformPostUrl") or "https://www.youtube.com/watch?v=" + str(t.get("platformPostId"))
        if c == 200 and st in ("failed", "cancelled"):
            fail(f"YouTube post failed: {err[:300]}")
        time.sleep(15)
    fail(f"UNSURE: the post is still '{st}' after 15 minutes. The next run checks it again and does not post twice")


def upload(f):
    c, d = call("POST", "/media/presign", {"filename": "race.mp4", "contentType": "video/mp4", "size": f.stat().st_size}, timeout=60)
    if c not in (200, 201) or not d.get("uploadUrl"):
        fail(f"Zernio upload: HTTP {c} {str(d.get('error'))[:200]}")
    print("::add-mask::" + d["uploadUrl"])
    p = subprocess.run(["curl", "-sS", "--fail", "--retry", "3", "-X", "PUT", "-H", "Content-Type: video/mp4", "--data-binary", f"@{f}", d["uploadUrl"], "-o", "/dev/null"])
    if p.returncode:
        fail("Uploading the video to Zernio failed")
    return d["publicUrl"]


def post(job, f, acc, ext, tries):
    title, text = texts(job)
    yt = {"title": title, "visibility": "public", "madeForKids": False, "containsSyntheticMedia": False, "categoryId": "24"}
    if job["theme"].get("engine") == "drama":  # the question for the viewers as our own first comment: nobody opens the description of a Short
        yt |= {"firstComment": story(job["theme"])["ask"] + " 👇", "defaultLanguage": "en", "defaultAudioLanguage": "en"}
    tags = story(job["theme"])["tags"] if job["theme"].get("engine") == "drama" else ["countryballs", "geography", "country comparison", "who has more", "who wins", "shorts"] if job["theme"].get("engine") == "duel" else ["marble race", "countries", "country flags", "elimination", "who wins", "shorts"]
    body = {"content": text, "tags": tags, "externalId": ext, "publishNow": True,
            "mediaItems": [{"type": "video", "url": upload(f)}],
            "platforms": [{"platform": "youtube", "accountId": acc, "platformSpecificData": yt}]}
    # The same key gives back the same post, so a repeated request cannot make a second video.
    c, d = call("POST", "/posts", body, {"Idempotency-Key": f"{ext}-{tries}"})
    print("Zernio HTTP", c)
    if c == 400 and "firstComment" in yt:  # nothing was made: once more without the extras
        print("without the first comment:", str(d.get("error"))[:200])
        for k in ("firstComment", "defaultLanguage", "defaultAudioLanguage"):
            del yt[k]
        c, d = call("POST", "/posts", body, {"Idempotency-Key": f"{ext}-{tries}-b"})
        print("Zernio HTTP", c)
    p = d.get("post") or {}
    if p.get("_id"):
        return settle(p["_id"])
    if c == 0 or c >= 500 or c == 409:  # maybe it was made: look before saying anything
        time.sleep(30)
        live = [q for q in existing(ext) if q.get("status") not in ("failed", "cancelled")]
        if live:
            return settle(live[0]["_id"])
    fail(f"Zernio refused the post: HTTP {c} {str(d.get('error'))[:300]}")


# ---------- save ----------
def git(*a):
    return subprocess.run(["git", *a], cwd=ROOT, text=True, capture_output=True)


def save(job, r, h, url):
    s = load()
    s["posted"].append({"date": job["date"], "theme": r["theme"], "track": r["track"], "race": r["race"], "sha256": h,
                        "title": texts(job)[0], "order": r["order"], "url": url})
    rows = ",\n".join("    " + json.dumps(p, ensure_ascii=False) for p in s["posted"])
    head = json.dumps({k: v for k, v in s.items() if k != "posted"}, ensure_ascii=False)[1:-1]
    STATE.write_text("{" + head + ',\n  "posted": [\n' + rows + "\n]}\n", encoding="utf-8")
    git("config", "user.name", "race-bot")
    git("config", "user.email", "race-bot@users.noreply.github.com")
    git("add", "race/posted.json")
    git("commit", "-q", "-m", f"Race {job['date']} posted")
    for i in range(6):
        git("pull", "-q", "--rebase", "--autostash", "origin", "main")
        if git("push", "-q", "origin", "HEAD:main").returncode == 0:
            return
        time.sleep(5 * (i + 1))
    fail("The video is posted, but race/posted.json was not saved. The next run today saves it")


def daily():
    now = dt.datetime.now(dt.timezone.utc) + dt.timedelta(hours=3)  # Baghdad
    date, state = now.strftime("%Y-%m-%d"), load()
    if date < START and date not in EXTRA:
        return print(f"Posting starts on {START}. Nothing to do on {date}.")
    if not state.get("enabled", True):
        return print("Posting is turned off in race/posted.json.")
    if any(p["date"] == date for p in state["posted"]):
        return print(f"{date} is posted already.")
    if os.environ.get("GITHUB_EVENT_NAME") == "schedule" and now.hour < 12:
        return print("A very late timer from yesterday. Today's timer comes later.")
    ext, job = "whowin-" + date, plan(date, state)
    # YouTube pays nothing to a channel of interchangeable template videos (support.google.com/youtube/answer/1311392), so a game that makes itself goes out once in 7 days at most. The other days wait for a story.
    week = (now - dt.timedelta(days=6)).strftime("%Y-%m-%d")
    if "date" not in job["theme"] and any(p["date"] >= week and not p["theme"].startswith("drama-") for p in state["posted"]):
        return print("NO FILM TODAY on purpose: a game that makes itself went out in the last 7 days, and no story is planned for", date)
    acc, old = account(), existing(ext)
    live = [p for p in old if p.get("status") not in ("failed", "cancelled")]
    if live:  # an earlier run posted it and stopped before saving
        url = settle(live[0]["_id"])
        d = WORK / "saved"
        d.mkdir(exist_ok=True)
        sh("gh", "release", "download", "race-" + date, "--dir", str(d), "--clobber")
        r, h, tag = json.loads((d / "result.json").read_text()), digest(d / "race.mp4"), "race-" + date
    else:
        got, skip = ready(job, state), []
        while not got and len(skip) < 2:  # a day without a video is worse than another topic
            skip.append(job["theme"]["id"])
            job = plan(date, state, skip)
            print("::warning::Another topic today:", job["theme"]["id"])
            got = ready(job, state)
        if not got:
            fail("Three topics could not be made")
        tag, f, r, h = got
        url = post(job, f, acc, ext, len(old))
    save(job, r, h, url)
    subprocess.run(["gh", "release", "edit", tag, "--notes", "POSTED " + url], stdout=subprocess.DEVNULL)
    print("POST_OK", url)


if __name__ == "__main__":
    WORK.mkdir(exist_ok=True, parents=True)
    if sys.argv[1:2] == ["daily"]:
        daily()
    elif sys.argv[1:2] == ["test"] and re.fullmatch(r"\d{4}-\d\d-\d\d", (sys.argv + [""])[2]):
        s = load()
        job = plan(sys.argv[2], s)
        if any(p["date"] == job["date"] for p in s["posted"]):
            fail("This day is posted already")
        if os.environ.get("ZERNIO_API_KEY"):
            account()
            print("Zernio key and channel are fine")
        got = ready(job, s, fresh=True)
        print("TEST_OK, nothing was posted:", got[0]) if got else fail("The video was not made")
    else:
        fail("Use: daily.py daily | daily.py test YYYY-MM-DD")
