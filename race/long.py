"""Long films (16:9, 4 to 15 minutes) of Who Wins?. One Short a day stays the work of daily.py; this is for the big films.
python3 race/long.py test l01     makes drama/l01.json, checks it, keeps it as pre-release long-l01. Posts nothing.
python3 race/long.py post         posts the film of race/long.json whose day has come, from its pre-release: the film that was seen is the film that goes out. Never twice.
race/long.json: {"plan": [{"id": "l01", "date": "2027-01-02", "ok": true}], "posted": []}   "ok" = looked at and approved."""
import datetime as dt, json, os, re, subprocess, sys, time
from pathlib import Path
import daily as D  # the same Zernio account, the same way to wait for an answer

ROOT, STATE, WORK = D.ROOT, D.HERE / "long.json", Path(os.environ.get("RACE_WORK", "/tmp/race")) / "long"
load = lambda: json.loads(STATE.read_text(encoding="utf-8"))
story = lambda i: json.loads((ROOT / "drama" / f"{i}.json").read_text(encoding="utf-8"))
clock = lambda s: f"{int(s) // 60}:{int(s) % 60:02d}"


def text(e, t):
    """The words under the film. Chapters: the first scene of each part, YouTube wants 0:00 first, three or more, each 10 s or longer."""
    at = {s["name"]: s["t"] for s in t["scenes"]}; ch = [(at[a], b) for a, b in e["chapters"].items()]
    if ch[0][0] != 0 or len(ch) < 3 or any(b[0] - a[0] < 10 for a, b in zip(ch, ch[1:])): D.fail("the chapters are wrong")
    return "\n".join([e["intro"], "", "True story behind the joke:", *e["true"], "", e["ask"] + " 👇", "", *[f"{clock(a)} {b}" for a, b in ch], "", "Sources: " + " , ".join(e["source"]), "", e["hashtags"]])


def srt(t):
    f = lambda s: f"{int(s // 3600):02d}:{int(s // 60) % 60:02d}:{int(s) % 60:02d},{int(s % 1 * 1000):03d}"; g = {}
    for w in t["words"]: g.setdefault(w["g"], []).append(w)
    g = [g[k] for k in sorted(g)]
    return "\n".join(f"{i + 1}\n{f(q[0]['t'])} --> {f(min(q[-1]['e'] + 0.4, g[i + 1][0]['t'] if i + 1 < len(g) else 1e9))}\n{' '.join(w['w'] for w in q)}\n" for i, q in enumerate(g))


def quality(d, e, t, cast):
    bad = []; ok = lambda c, m: None if c else bad.append(m); f = d / "film.mp4"
    info = json.loads(D.sh("ffprobe", "-v", "error", "-show_streams", "-show_format", "-of", "json", str(f))); st = {s["codec_type"]: s for s in info["streams"]}; v, a, sec = st.get("video", {}), st.get("audio", {}), float(info["format"]["duration"])
    ok(240 <= sec <= 890, f"length is {sec:.0f} s")  # an account without a phone number may upload up to 15 minutes
    ok((v.get("width"), v.get("height"), v.get("codec_name"), v.get("pix_fmt")) == (1920, 1080, "h264", "yuv420p"), "wrong picture format"); ok(a.get("codec_name") == "aac", "no sound")
    ok(abs(float(v.get("duration", 0)) - float(a.get("duration", 0))) < 0.4, "sound and picture have different lengths"); ok(abs(sec - t["total"]) < 1, "a part is missing")
    p = subprocess.run(["ffmpeg", "-v", "info", "-nostats", "-xerror", "-i", str(f), "-vf", "fps=10,scale=320:-2,blackdetect=d=0.4:pix_th=0.06,freezedetect=n=0.0005:d=3", "-af", "silencedetect=n=-45dB:d=1.6,ebur128=peak=true:framelog=quiet", "-f", "null", "-"], text=True, capture_output=True); log = p.stderr
    ok(p.returncode == 0, "the file does not decode"); num = lambda r: float((re.findall(r, log) or ["nan"])[-1])
    for k in ("black_start", "freeze_start", "silence_start"): q = re.findall(k + r": ?([\d.]+)", log); ok(not q, f"{k[:-6]} at {', '.join(q[:6])} s")
    I, P = num(r"I:\s+(-?[\d.]+) LUFS"), num(r"Peak:\s+(-?[\d.]+) dBFS"); ok(-17 <= I <= -12, f"loudness {I} LUFS"); ok(P <= -0.9, f"peak {P} dB")
    ok(cast["flags"] and not D.NO_FLAG & set(cast["flags"]), "a forbidden or a missing flag"); ok(len([x for x in e["lines"] if not x.get("with") and not x.get("cut")]) == len([s for s in t["scenes"] if not s.get("with")]), "a scene is missing"); ok(len(t["words"]) > 300, "too few words")
    ok(20 <= len(e["title"]) <= 100 and "#shorts" not in e["title"].lower(), "the title"); ok(len(text(e, t)) < 4900, "the text is too long"); ok(10_000 < (d / "thumb.jpg").stat().st_size < 2_000_000, "the outside picture")
    print(f"QUALITY {'BAD' if bad else 'OK'}: {clock(sec)}, {I} LUFS, peak {P} dB, {len(t['words'])} words. {'; '.join(bad)}"); return bad


def test(i):
    e = story(i); WORK.mkdir(parents=True, exist_ok=True); env = {**os.environ, "WIDE": "1", "NODE_PATH": str(WORK.parent / "node_modules"), "FONT": str(WORK.parent / "bold.ttf")}
    if subprocess.run(["bash", str(ROOT / "drama/make.sh"), i, str(WORK)], env=env).returncode: D.fail("the film was not made")
    subprocess.run(["node", f"drama/{i}.js", f"drama/{i}.json", str(WORK / "t.json"), str(WORK / "audio.wav"), str(WORK / "thumb.jpg")], cwd=ROOT, env={**env, "THUMB": e.get("thumb", "a")}, check=True)
    t, cast = (json.loads((WORK / f).read_text(encoding="utf-8")) for f in ("t.json", "cast.json")); (WORK / "film.srt").write_text(srt(t), encoding="utf-8"); (WORK / "text.txt").write_text(e["title"] + "\n\n" + text(e, t), encoding="utf-8"); bad = quality(WORK, e, t, cast)
    D.sh("ffmpeg", "-v", "error", "-y", "-i", str(WORK / "film.mp4"), "-vf", f"fps=48/{t['total']},scale=480:-1,tile=6x8", "-frames:v", "1", "-q:v", "3", str(WORK / "sheet.jpg"))
    tag, files = "long-" + i, [str(WORK / f) for f in ("film.mp4", "thumb.jpg", "film.srt", "text.txt", "sheet.jpg", "t.json", "cast.json")]
    if not D.release(tag): D.sh("gh", "release", "create", tag, "--prerelease", "--title", e["title"], "--notes", "Not posted.")
    D.sh("gh", "release", "upload", tag, *files, "--clobber"); D.sh("gh", "release", "edit", tag, "--title", e["title"], "--notes", ("NOT GOOD: " + "; ".join(bad)) if bad else "Checked. Not posted.")
    print("TEST_BAD" if bad else "TEST_OK", "nothing was posted:", tag); sys.exit(1 if bad else 0)


def put(f, kind):
    c, d = D.call("POST", "/media/presign", {"filename": f.name, "contentType": kind, "size": f.stat().st_size}, timeout=60)
    if c not in (200, 201) or not d.get("uploadUrl"): D.fail(f"Zernio upload of {f.name}: HTTP {c} {str(d.get('error'))[:200]}")
    print("::add-mask::" + d["uploadUrl"])
    if subprocess.run(["curl", "-sS", "--fail", "--retry", "3", "-X", "PUT", "-H", "Content-Type: " + kind, "--data-binary", f"@{f}", d["uploadUrl"], "-o", "/dev/null"]).returncode: D.fail("Uploading to Zernio failed")
    return d["publicUrl"]


def post():
    now, s = dt.datetime.now(dt.timezone.utc) + dt.timedelta(hours=3), load(); today, done = now.strftime("%Y-%m-%d"), {p["id"] for p in s["posted"]}  # Baghdad
    job = next((p for p in s["plan"] if p.get("ok") and p["date"] <= today and p["id"] not in done), None)
    if not job: return print("No long film for today.")
    if any(p["date"] == today for p in s["posted"]): return print("One long film was posted today already.")
    i, ext = job["id"], "whowin-long-" + job["id"]; e, acc, old = story(i), D.account(), D.existing("whowin-long-" + job["id"]); live = [p for p in old if p.get("status") not in ("failed", "cancelled")]
    if live: url = D.settle(live[0]["_id"])  # an earlier run posted it and stopped before saving
    else:
        WORK.mkdir(parents=True, exist_ok=True); D.sh("gh", "release", "download", "long-" + i, "--dir", str(WORK), "--clobber"); t, cast = (json.loads((WORK / f).read_text(encoding="utf-8")) for f in ("t.json", "cast.json"))
        if bad := quality(WORK, e, t, cast): D.fail("not posted: " + "; ".join(bad))
        item = {"type": "video", "url": put(WORK / "film.mp4", "video/mp4")}; pic = {} if old else {"thumbnail": put(WORK / "thumb.jpg", "image/jpeg")}  # an earlier try failed: this one goes without the outside picture (YouTube takes one only from a channel with a confirmed phone number)
        yt = {"title": e["title"], "visibility": "public", "madeForKids": False, "containsSyntheticMedia": False, "categoryId": "1", "defaultLanguage": "en", "defaultAudioLanguage": "en", **({"firstComment": e["comment"]} if e.get("comment") else {})}
        sub = [{"url": put(WORK / "film.srt", "application/x-subrip"), "language": "en"}]
        sub = {"subtitles": sub}
        for k in range(3):  # without the subtitles or the outside picture only if they are the reason
            extra = {**pic, **sub}
            c, d = D.call("POST", "/posts", {"content": text(e, t), "tags": e["tags"], "externalId": ext, "publishNow": True, "mediaItems": [{**item, **extra}], "platforms": [{"platform": "youtube", "accountId": acc, "platformSpecificData": yt}]}, {"Idempotency-Key": f"{ext}-{len(old)}-{k}"})
            print("Zernio HTTP", c, str(d.get("warnings") or "")[:300])
            why = json.dumps(d).lower()
            if c == 400 and sub and "subtitle" in why: sub = {}
            elif c == 400 and pic and "thumbnail" in why: pic = {}
            else: break
        p = (d.get("post") or {}).get("_id")
        if not p and (c == 0 or c >= 500 or c == 409): time.sleep(30); p = next((q["_id"] for q in D.existing(ext) if q.get("status") not in ("failed", "cancelled")), None)
        if not p: D.fail(f"Zernio refused the film: HTTP {c} {str(d.get('error'))[:300]}")
        url = D.settle(p)
    s["posted"].append({"id": i, "date": today, "title": e["title"], "url": url}); STATE.write_text(json.dumps(s, ensure_ascii=False, indent=1) + "\n", encoding="utf-8")
    D.git("config", "user.name", "race-bot"); D.git("config", "user.email", "race-bot@users.noreply.github.com"); D.git("add", "race/long.json"); D.git("commit", "-q", "-m", f"Long film {i} posted")
    for k in range(6):
        D.git("pull", "-q", "--rebase", "--autostash", "origin", "main")
        if D.git("push", "-q", "origin", "HEAD:main").returncode == 0: break
        time.sleep(5 * (k + 1))
    else: D.fail("The film is posted, but race/long.json was not saved. The next run saves it")
    subprocess.run(["gh", "release", "edit", "long-" + i, "--notes", "POSTED " + url], stdout=subprocess.DEVNULL); print("POST_OK", url)


if __name__ == "__main__":
    a = sys.argv[1:]
    if a[:1] == ["test"] and re.fullmatch(r"l\d\d", (a + [""])[1]): test(a[1])
    elif a == ["post"]: post()
    else: D.fail("Use: long.py test l01 | long.py post")
