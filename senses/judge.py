"""The judge: five Iraqis watch a film they have never seen. Would it run in Iraq or not, and what must change?
  python3 senses/judge.py film.mp4 [more.mp4 or YouTube ids]   -> JUDGE lines, senses-judge.json (verdict, where they swipe, the message, the fixes)
  python3 senses/judge.py --calibrate [pairs]                  -> tests the judge on real hits and flops of the same small Iraqi channels (senses/iraq.txt) -> senses/judge.json with its real hit rate
  python3 senses/judge.py --duel [pairs]               -> second test: both films side by side, which one ran? -> "duel" in senses/judge.json
27-12: the marks picked the real hit in only 39% of 14 pairs (a coin gives 50%). So the marks are NO forecast. Use what it understood, what is unclear and the fixes; the numbers at 48 h and senses/facts.md decide. Needs GEMINI_API_KEY (free); --calibrate also YOUTUBE_API_KEY."""
import base64, datetime as D, json, os, re, subprocess, sys, time, urllib.parse, urllib.request
from pathlib import Path

HERE = Path(__file__).resolve().parent; sys.path.insert(0, str(HERE.parent / "radar"))
from watch import KEY, call, models

SEE = """You are five real Iraqis who scroll fast through Shorts on a phone. You see this film for the first time, with sound, nobody explains it. Be honest and hard: most films get swiped away.
A = school boy, 16, Baghdad. B = taxi driver, 44, Baghdad. C = mother of four, 38, Basra. D = girl at the university, 21, Mosul. E = worker, 29, Nasiriyah.
Answer only with JSON:
{"message": "the whole film in ONE short sentence as an Iraqi would tell a friend (Iraqi Arabic), or null if there is none",
 "understood_at": second when it is clear what the film is about,
 "things_to_understand": how many different things (jokes, topics, rules, texts) a viewer must follow,
 "viewers": [for A to E {"who": "A", "swipes_at": second or null if he stays to the end, "why": "at most 8 words", "laughs": 0-10, "tags_a_friend": true/false, "comment": "the comment he would really write in Iraqi, or null", "follows": true/false}],
 "first_2_seconds": 0-10 (would a thumb stop),
 "everyday": 0-10 (is it a thing from their own house, street, work),
 "simple": 0-10 (one idea, few words, clear without sound),
 "surprise": 0-10, "funny": 0-10, "ending": 0-10,
 "voice_fits": 0-10 (does the feeling in the voice fit the face and the words; null if nobody speaks), "voice_iraqi": 0-10 or null,
 "drawing": 0-10 (clear, lively, likeable; not: detailed), "music": "good / too loud / too quiet / none",
 "stays": 0-100 (how many of 100 Iraqis are still there at the end)}"""
FIX = """You are the best editor of short Iraqi comedy. Five test viewers saw this film; this is what they said: %s
Make it simpler and stronger: one message, few words, something people answer to or send to a friend. Keep the characters and the topic. No swearing, no faith, war, sect or party.
Answer only with JSON: {"keep": ["at most 3 things that work"], "cut": [[from second, to second, "why"]], "drawing": ["changes of the picture, at most 3"], "words": [["the line now", "the simpler, funnier line in Iraqi Arabic"]], "voice": ["line and the feeling it needs"], "story": "the better story in at most 3 sentences", "one_message": "the message in one Iraqi sentence", "question": "one easy question in Iraqi that people love to answer in the comments", "follow": "why somebody would follow for the next one, one Iraqi sentence", "title": "a better title in Iraqi, at most 45 letters"}"""


def part(film):
    if re.fullmatch(r"[\w-]{11}", film):
        return {"fileData": {"fileUri": "https://www.youtube.com/watch?v=" + film, "mimeType": "video/mp4"}}
    small = "/tmp/judge.mp4"
    subprocess.run(["ffmpeg", "-v", "error", "-y", "-i", film, "-vf", "scale=432:-2", "-r", "12", "-c:v", "libx264", "-crf", "30", "-preset", "veryfast", "-c:a", "aac", "-b:a", "96k", "-ac", "1", small], check=True)
    return {"inlineData": {"mimeType": "video/mp4", "data": base64.b64encode(Path(small).read_bytes()).decode()}}


def ask(name, parts, t=0.2):
    """JSON, or None when this model cannot any more (day limit) or does not answer."""
    for k in range(4):
        c, d = call(f"models/{name}:generateContent", {"contents": [{"parts": parts}], "generationConfig": {"responseMimeType": "application/json", "temperature": t}})
        x = "".join(p.get("text", "") for y in d.get("candidates", []) for p in y.get("content", {}).get("parts", []))
        if c == 200 and x:
            try:
                a = json.loads(x); return a[0] if isinstance(a, list) else a
            except ValueError: continue
        e = str(d.get("error") or d); print("HTTP", c, name, e[:150].replace("\n", " "), flush=True)
        if c in (400, 403, 404) or "PerDay" in e or c == 200: return None
        time.sleep(12)
    return None


def num(x): return float(x) if isinstance(x, (int, float)) and not isinstance(x, bool) else None


def marks(a):
    """The answers as numbers 0-10, more = better."""
    v = [x for x in a.get("viewers", []) if isinstance(x, dict)]; n = max(1, len(v)); g = lambda k: num(a.get(k))
    return {k: x for k, x in {"stays": (g("stays") or 0) / 10, "stay_count": 10 * sum(x.get("swipes_at") is None for x in v) / n, "tags": 10 * sum(bool(x.get("tags_a_friend")) for x in v) / n, "laughs": sum(num(x.get("laughs")) or 0 for x in v) / n, "comments": 10 * sum(bool(x.get("comment")) for x in v) / n,
            "first_2_seconds": g("first_2_seconds"), "everyday": g("everyday"), "simple": g("simple"), "surprise": g("surprise"), "funny": g("funny"), "ending": g("ending"), "voice_fits": g("voice_fits"), "drawing": g("drawing"), "few_things": max(0, 11 - 2 * (g("things_to_understand") or 3))}.items() if x is not None}


def total(m, use):
    """With 30 or more checked pairs every mark counts as much as it was right so far (senses/learn.py), before that all marks in "use" count the same."""
    f = HERE / "learned.json"; g = json.loads(f.read_text(encoding="utf-8")).get("judge", {}) if f.exists() else {}; w = {k: v["weight"] for k, v in g.items() if v["seen"] >= 30 and v["weight"] > 0 and k in m}
    if w: return sum(m[k] * a for k, a in w.items()) / sum(w.values())
    x = [m[k] for k in use if k in m]; return sum(x) / max(1, len(x))


def yt(path, **q):
    with urllib.request.urlopen(urllib.request.Request(f"https://www.googleapis.com/youtube/v3/{path}?" + urllib.parse.urlencode(q), headers={"X-Goog-Api-Key": os.environ["YOUTUBE_API_KEY"].strip()}), timeout=25) as r: return json.load(r)


def pairs():
    """A hit and a flop of the same channel, published close together, at least 4 days old: the size of the channel cannot explain the difference."""
    out, now = [], D.datetime.now(D.timezone.utc)
    for l in (HERE / "iraq.txt").read_text(encoding="utf-8").splitlines():
        if not l.startswith("UC"): continue
        c, name = l.split(None, 1)
        try:
            ids = [x["contentDetails"]["videoId"] for x in yt("playlistItems", part="contentDetails", playlistId="UU" + c[2:], maxResults=50)["items"]]; v = []
            for x in yt("videos", part="snippet,statistics,contentDetails", id=",".join(ids))["items"]:
                s = re.fullmatch(r"PT(?:(\d+)M)?(?:(\d+)S)?", x["contentDetails"]["duration"]); s = 60 * int(s[1] or 0) + int(s[2] or 0) if s else 999; age = (now - D.datetime.fromisoformat(x["snippet"]["publishedAt"].replace("Z", "+00:00"))).total_seconds() / 86400
                if 5 <= s <= 95 and 4 <= age <= 150: v.append((int(x["statistics"].get("viewCount", 0)), age, x["id"], s, x["snippet"]["title"][:50]))
        except Exception as e: print("skip", name, type(e).__name__, flush=True); continue
        v.sort(reverse=True); got = 0
        for h in v[: max(1, len(v) // 4)]:
            low = [f for f in v[len(v) // 2:] if h[0] >= 4 * max(1, f[0]) and abs(f[1] - h[1]) < 40 and h[0] > 3000 and f[2] not in [p[2][2] for p in out]]
            if low and got < 2: out.append((name, h, min(low, key=lambda f: abs(f[1] - h[1])))); got += 1
        print("channel", name, len(v), "films", got, "pairs", flush=True)
    return sorted(out, key=lambda p: -p[1][0] / max(1, p[2][0]))


def calibrate(want):
    names, ps, res = models(), pairs(), []; print(len(ps), "pairs"); t0 = time.time()
    seen, order = set(), []  # one pair of each channel first
    for p in ps: (order.insert(len(seen), p), seen.add(p[0])) if p[0] not in seen else order.append(p)
    for name, h, f in order[:want]:
        while names and time.time() - t0 < 2100:
            a = ask(names[0], [part(h[2]), {"text": SEE}]); b = a and ask(names[0], [part(f[2]), {"text": SEE}])
            if a and b: break
            a = None; print("next model after", names.pop(0), flush=True)
        else: break
        res.append({"channel": name, "model": names[0], "hit": {"id": h[2], "views": h[0], "t": h[4], "m": marks(a), "message": a.get("message")}, "flop": {"id": f[2], "views": f[0], "t": f[4], "m": marks(b), "message": b.get("message")}})
        print("PAIR", name, names[0], h[2], h[0], json.dumps(marks(a)), "|", f[2], f[0], json.dumps(marks(b)), flush=True)
    if len(res) < 4: sys.exit("Too few pairs answered")
    keys = list(res[0]["hit"]["m"]); rate, gap = {}, {}
    for k in keys:
        d = [p["hit"]["m"][k] - p["flop"]["m"][k] for p in res if k in p["hit"]["m"] and k in p["flop"]["m"]]; rate[k] = round(sum((x > 0) + 0.5 * (x == 0) for x in d) / max(1, len(d)), 2); gap[k] = round(sum(d) / max(1, len(d)), 2)
    def best(rs):
        r = {k: sum((p["hit"]["m"].get(k, 0) > p["flop"]["m"].get(k, 0)) + 0.5 * (p["hit"]["m"].get(k, 0) == p["flop"]["m"].get(k, 0)) for p in rs) for k in keys}; return sorted(keys, key=lambda k: -r[k])[:5]
    ok = 0  # honest test: the marks are chosen without the channel that is tested
    for p in res:
        u = best([q for q in res if q["channel"] != p["channel"]]); d = total(p["hit"]["m"], u) - total(p["flop"]["m"], u); ok += (d > 0) + 0.5 * (d == 0)
    use = best(res); hs, fs = sorted(total(p["hit"]["m"], use) for p in res), sorted(total(p["flop"]["m"], use) for p in res)
    r = {"at": D.date.today().isoformat(), "pairs": len(res), "right": round(ok / len(res), 2), "use": use, "hit_middle": round(hs[len(hs) // 2], 1), "flop_middle": round(fs[len(fs) // 2], 1), "right_by_mark": rate, "gap_by_mark": gap, "list": res}
    (HERE / "judge.json").write_text(json.dumps(r, ensure_ascii=False, indent=1) + "\n", encoding="utf-8"); print("CALIBRATED", json.dumps({k: r[k] for k in list(r)[:9]}, ensure_ascii=False))


DUEL = """Film 1 and film 2 are from the same small Iraqi channel, published close together. One of them got many times more views than the other. You know Iraqi people. What usually wins with them: one small human trick or lie from home, school or work that everybody has done, and it is exposed or turns against him; clear in the first two seconds; told with the picture. What usually loses: a lesson, a sad sermon, a story from history, nostalgia without a surprise.
Answer only with JSON: {"winner": 1 or 2, "sure": 50-100, "why": "at most 15 words"}"""


def duel(want):
    import random
    j = json.loads((HERE / "judge.json").read_text(encoding="utf-8")) if (HERE / "judge.json").exists() else {}; used = {p[k]["id"] for p in j.get("list", []) for k in ("hit", "flop")}; R, names, out = random.Random(7), models(), []
    ps = [p for p in pairs() if p[1][2] not in used and p[2][2] not in used]; print(len(ps), "new pairs that the lessons were not learned from")
    for name, h, f in ps[:want]:
        first = R.random() < 0.5; a = None
        while names and not (a := ask(names[0], [{"text": "Film 1:"}, part((h if first else f)[2]), {"text": "Film 2:"}, part((f if first else h)[2]), {"text": DUEL}])): names.pop(0)
        if not a: break
        ok = (a.get("winner") == 1) == first; out.append({"channel": name, "model": names[0], "hit": h[2], "hit_views": h[0], "flop": f[2], "flop_views": f[0], "right": ok, **a}); print("DUEL", "RIGHT" if ok else "WRONG", name, h[0], h[4], "|", f[0], f[4], "|", a, flush=True)
    j["duel"] = {"at": D.date.today().isoformat(), "pairs": len(out), "right": round(sum(o["right"] for o in out) / max(1, len(out)), 2), "list": out}; (HERE / "judge.json").write_text(json.dumps(j, ensure_ascii=False, indent=1) + "\n", encoding="utf-8"); print("DUEL_DONE", j["duel"]["pairs"], j["duel"]["right"])


def judge(films):
    names, out = models(), []; j = json.loads((HERE / "judge.json").read_text(encoding="utf-8")) if (HERE / "judge.json").exists() else {"use": ["stays", "simple", "funny", "tags", "first_2_seconds"], "hit_middle": 7, "flop_middle": 5, "right": None, "pairs": 0}
    for f in films:
        p, a = part(f), None
        while names and not (a := ask(names[0], [p, {"text": SEE}])): names.pop(0)
        if not a: print("NO_JUDGE", f); continue
        s = total(marks(a), j["use"]); mid = (j["hit_middle"] + j["flop_middle"]) / 2; v = "NO FORECAST" if (j.get("right") or 0) < 0.65 else "RUNS" if s >= j["hit_middle"] else "MAYBE" if s >= mid else "REDO"
        fix = ask(names[0], [p, {"text": FIX % json.dumps(a, ensure_ascii=False)}], 0.5); out.append({"film": Path(f).name, "score": round(s, 1), "verdict": v, "saw": a, "fix": fix, "model": names[0]})
        print("JUDGE", f, v, round(s, 1), f"(hits {j['hit_middle']}, flops {j['flop_middle']}; the judge was right in {j['right']} of {j['pairs']} real pairs)", names[0]); print("SAW", json.dumps(a, ensure_ascii=False)); print("FIX", json.dumps(fix, ensure_ascii=False), flush=True)
    Path("senses-judge.json").write_text(json.dumps(out, ensure_ascii=False, indent=1), encoding="utf-8")


if __name__ == "__main__":
    if not KEY: sys.exit("The secret GEMINI_API_KEY is missing")
    n = int(sys.argv[2]) if len(sys.argv) > 2 and sys.argv[2].isdigit() else 12
    calibrate(n) if sys.argv[1:2] == ["--calibrate"] else duel(n) if sys.argv[1:2] == ["--duel"] else judge(sys.argv[1:])
