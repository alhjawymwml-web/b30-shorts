"""Daily marble race for the YouTube channel Who Wins? (@whowin121).

  daily.py test DATE   make the video of that day and put it in the pre-release race-DATE. Never posts.
  daily.py daily       post today's video through Zernio, once. Does nothing before START.

Every problem ends with exit code 1, so the workflow fails and GitHub sends an email.
Releases are always PRE-releases: a full release would start the Zapier workflow of the other channel.
"""
import datetime as dt, hashlib, json, os, re, subprocess, sys, time, urllib.error, urllib.parse, urllib.request
from pathlib import Path

START = "2026-12-27"
CHANNEL_ID = "UCKcA8PkB3xUHkvoJ29kV42Q"  # Who Wins? @whowin121
FIRST_VIDEO = "-6EbOKlxrqE"  # posted on this channel through Zernio on 2026-12-24
ROUNDS = 30  # races in one league season
API = "https://zernio.com/api/v1"
HERE = Path(__file__).resolve().parent
ROOT = HERE.parent
WORK = Path(os.environ.get("RACE_WORK", "/tmp/race"))
STATE = HERE / "league.json"
MIN_S, MAX_S = 25, 35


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
def plan(date, state):
    data = json.loads((HERE / "themes.json").read_text(encoding="utf-8"))
    themes, posted = data["themes"], state["posted"]
    special = [t for t in themes if t.get("date") == date]
    normal = [t for t in themes if "date" not in t]
    last = {p["theme"]: i for i, p in enumerate(posted)}
    # New topics first, in the order of the file. After that, the one used longest ago, on a new track.
    theme = special[0] if special else min(normal, key=lambda t: last.get(t["id"], -1))
    season, rnd, points = state["season"], state["round"], state["points"]
    if not special:
        if rnd >= ROUNDS:
            season, rnd, points = season + 1, 0, [0] * 6
        rnd += 1
    n = len(posted)
    return {
        "date": date, "seed": int(date.replace("-", "")) * 10, "theme": theme,
        "question": theme.get("question") or data["questions"][n % len(data["questions"])],
        "season": season, "round": rnd, "rounds": ROUNDS, "points": points,
        "usedTracks": [p["track"] for p in posted if "track" in p],
        "again": sum(p["theme"] == theme["id"] for p in posted),
    }


def texts(job):
    t = job["theme"]
    again = f" (Rematch {job['again']})" if job["again"] else ""
    title = t.get("title") or f"Which {t['noun'].lower()} wins?{again} {t['emoji']} {t['ar']} #shorts"
    q = job["question"]
    lines = ["Pick your winner before the race starts! 👇", "اختار الفائز قبل لا يبدي السباق، واكتبه بالتعليقات.", ""]
    if not t.get("special"):
        lines += [f"🏆 League: season {job['season']}, race {job['round']} of {ROUNDS}. A new marble race every day.", ""]
    lines += [f"{q[0].capitalize()} {q[1]}", "", "#marblerace #whowins #shorts #سباق #تحدي"]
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
    ok(MIN_S <= sec <= MAX_S, f"length is {sec:.1f} s, not {MIN_S}-{MAX_S}")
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
    n = len(job["theme"]["teams"])
    ok(r["icons"] == n and len(set(r["order"])) == n, "a racer or an icon is missing")
    ok(r["hookSeconds"] >= 1.5 and sec - r["questionAt"] >= 4, "the hook or the question is too short")
    ok(r["leadChanges"] >= 2, "boring race: the leader changed less than 2 times")
    ok(r["date"] == job["date"] and r["theme"] == job["theme"]["id"], "this video is for another day or topic")
    ok([r["season"], r["round"], r["before"]] == [job["season"], job["round"], job["points"]], "the league table is out of date")
    ok(sum(r["gained"]) == (0 if r["special"] else 31), "wrong points")
    ok(r["after"] == [x + y for x, y in zip(r["before"], r["gained"])], "wrong points total")
    h = digest(f)
    ok(all(p.get("sha256") != h for p in state["posted"]), "this same file was posted before")
    ok(all(p.get("track") != r["track"] for p in state["posted"]), "this same track was posted before")
    ok(all(p["date"] != job["date"] for p in state["posted"]), "this day was posted before")
    title, _ = texts(job)
    ok(len(title) <= 100, "the title is too long")
    ok(all(p.get("title") != title for p in state["posted"][-60:]), "this title was used before")
    print(f"QUALITY {'BAD' if bad else 'OK'}: {sec:.1f} s, {loud[-1:]} LUFS, winner {r['order'][0]}, {r['leadChanges']} lead changes, {title}")
    return bad, r, h


# ---------- make ----------
def make(job, state):
    bad = []
    for attempt in range(3):  # a bad race is replaced by another one
        j = dict(job, seed=job["seed"] + attempt)
        (WORK / "job.json").write_text(json.dumps(j, ensure_ascii=False), encoding="utf-8")
        for f in ("race.mp4", "result.json"):
            (WORK / f).unlink(missing_ok=True)
        if subprocess.run(["node", "race.js"], cwd=WORK).returncode:
            bad = ["the engine stopped"]
            continue
        bad, r, h = quality(WORK, job, state)
        if not bad:
            sec = r["seconds"]
            sh("ffmpeg", "-v", "error", "-y", "-i", str(WORK / "race.mp4"), "-vf", f"fps=12/{sec},scale=360:-1,tile=6x2", "-frames:v", "1", "-q:v", "3", str(WORK / "sheet.jpg"))
            return r, h
        print("quality problems:", "; ".join(bad))
    fail("Quality check failed 3 times: " + "; ".join(bad))


def release(tag):
    p = subprocess.run(["gh", "release", "view", tag, "--json", "body,assets,isPrerelease"], text=True, capture_output=True)
    if p.returncode:
        if "not found" in p.stderr.lower():
            return None
        fail("GitHub did not answer: " + p.stderr[:200])
    return json.loads(p.stdout)


def ready(job, state, fresh=False):
    """The checked video of the day: the one in the release (so the one you saw is the one that goes out), or a new one."""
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
    r, h = make(job, state)
    files = [str(WORK / n) for n in ("race.mp4", "sheet.jpg", "result.json")]
    if old:
        sh("gh", "release", "upload", tag, *files, "--clobber")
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
    body = {"content": text, "tags": ["marble race", "who wins", "race", "shorts"], "externalId": ext, "publishNow": True,
            "mediaItems": [{"type": "video", "url": upload(f)}],
            "platforms": [{"platform": "youtube", "accountId": acc, "platformSpecificData": yt}]}
    # The same key gives back the same post, so a repeated request cannot make a second video.
    c, d = call("POST", "/posts", body, {"Idempotency-Key": f"{ext}-{tries}"})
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
    s.update(season=r["season"], round=r["round"], points=r["after"])
    s["posted"].append({"date": job["date"], "theme": r["theme"], "track": r["track"], "race": r["race"], "sha256": h,
                        "title": texts(job)[0], "order": r["order"], "url": url})
    rows = ",\n".join("    " + json.dumps(p, ensure_ascii=False) for p in s["posted"])
    head = json.dumps({k: v for k, v in s.items() if k != "posted"}, ensure_ascii=False)[1:-1]
    STATE.write_text("{" + head + ',\n  "posted": [\n' + rows + "\n]}\n", encoding="utf-8")
    git("config", "user.name", "race-bot")
    git("config", "user.email", "race-bot@users.noreply.github.com")
    git("add", "race/league.json")
    git("commit", "-q", "-m", f"Race {job['date']} posted")
    for i in range(6):
        git("pull", "-q", "--rebase", "--autostash", "origin", "main")
        if git("push", "-q", "origin", "HEAD:main").returncode == 0:
            return
        time.sleep(5 * (i + 1))
    fail("The video is posted, but race/league.json was not saved. The next run today saves it")


def daily():
    now = dt.datetime.now(dt.timezone.utc) + dt.timedelta(hours=3)  # Baghdad
    date, state = now.strftime("%Y-%m-%d"), load()
    if date < START:
        return print(f"Posting starts on {START}. Nothing to do on {date}.")
    if not state.get("enabled", True):
        return print("Posting is turned off in race/league.json.")
    if any(p["date"] == date for p in state["posted"]):
        return print(f"{date} is posted already.")
    if os.environ.get("GITHUB_EVENT_NAME") == "schedule" and now.hour < 12:
        return print("A very late timer from yesterday. Today's timer comes later.")
    ext, job = "whowin-" + date, plan(date, state)
    acc, old = account(), existing(ext)
    live = [p for p in old if p.get("status") not in ("failed", "cancelled")]
    if live:  # an earlier run posted it and stopped before saving
        url = settle(live[0]["_id"])
        d = WORK / "saved"
        d.mkdir(exist_ok=True)
        sh("gh", "release", "download", "race-" + date, "--dir", str(d), "--clobber")
        r, h, tag = json.loads((d / "result.json").read_text()), digest(d / "race.mp4"), "race-" + date
    else:
        tag, f, r, h = ready(job, state)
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
        print("TEST_OK, nothing was posted:", ready(job, s, fresh=True)[0])
    else:
        fail("Use: daily.py daily | daily.py test YYYY-MM-DD")
