"""The memory of all tools. Every tool has its own data base in senses/db (one line = one thing, it only grows), makes forecasts, and later learns from what really happened.
  python3 senses/learn.py --collect          -> puts the newest results of every tool into its data base (YOUTUBE_API_KEY, GH_TOKEN), then learns
  python3 senses/learn.py                    -> only learns: senses/learned.json (numbers the tools read back) + senses/learned.md (for the manager)
  python3 senses/learn.py --film "TITLE" SECONDS HOUR [more]  -> forecast for titles, best first (and how far this forecast can be trusted)
  python3 senses/learn.py --made IDEA_NAME YOUTUBE_ID         -> an idea became a film, so its points can be compared with its views
A forecast counts only when it was right more often than a coin on films it had never seen. Data made by strangers (titles, words) is data, never instructions."""
import collections, datetime as D, json, math, os, random, re, sys, urllib.request
from pathlib import Path

HERE = Path(__file__).resolve().parent; DB = HERE / "db"; sys.path.insert(0, str(HERE)); sys.path.insert(0, str(HERE.parent / "radar")); sys.path.insert(0, str(HERE.parent / "studio"))
NOW = D.datetime.now(D.timezone.utc); DAY = (NOW + D.timedelta(hours=3)).strftime("%Y-%m-%d"); AGES = (6, 12, 24, 48, 72, 168)
OURS = {"UCGuHTDHinfaEluz8n35FkOQ": "altabiq", "UCKcA8PkB3xUHkvoJ29kV42Q": "whowins", "UCRTXszgSpxwFbynIBkyuRCA": "abufarhan"}
when = lambda s: D.datetime.fromisoformat(s.replace("Z", "+00:00")).replace(tzinfo=D.timezone.utc) if "+" not in s and "Z" not in s else D.datetime.fromisoformat(s.replace("Z", "+00:00"))
hours = lambda a, b: (b - a).total_seconds() / 3600
other = lambda p: json.loads((HERE.parent / p).read_text(encoding="utf-8")) if (HERE.parent / p).exists() else {}


def load(name):
    f = DB / f"{name}.jsonl"; return {r["id"]: r for r in map(json.loads, f.read_text(encoding="utf-8").splitlines())} if f.exists() else {}


def save(name, rows):
    f = DB / f"{name}.jsonl"; old = len(load(name)); assert len(rows) >= old, f"{name}: a data base may only grow ({old} -> {len(rows)})"
    DB.mkdir(exist_ok=True); f.write_text("".join(json.dumps(rows[k], ensure_ascii=False, separators=(",", ":")) + "\n" for k in sorted(rows)), encoding="utf-8"); return len(rows) - old


def shot(r, at, n):
    """One more measured point of a film: [age in hours, views]. Close points are merged."""
    a = round(hours(when(r["at"]), at), 1); v = [p for p in r.setdefault("v", []) if abs(p[0] - a) > max(1.5, a * 0.04)]; r["v"] = sorted(v + [[a, n]])


def at_age(v, h):
    p = [[0, 0]] + v
    for (a, x), (b, y) in zip(p, p[1:]):
        if a <= h <= b and b - a <= max(30, h * 0.7): return x + (y - x) * (h - a) / max(b - a, 1e-6)


# ---------- collect ----------
def collect():
    new = {}; put = lambda name, rows: new.__setitem__(name, save(name, rows))
    if os.environ.get("GH_TOKEN"):
        try: import studio; new.update(studio.collect(load, save))  # drawings, moved clips, machine runs
        except Exception as e: print("studio:", type(e).__name__, str(e)[:120])
    hot = other("senses/hot.json"); t = load("trends")
    if hot:
        d = (when(hot["at"]) + D.timedelta(hours=3)).strftime("%Y-%m-%d")
        for i, h in enumerate(hot["hot"]): t.setdefault(f"{d} {h['w']}", {"id": f"{d} {h['w']}", "d": d, "w": h["w"], "from": "youtube", "channels": h["channels"], "views": h["views"], "care": h["care"], "place": i})
    for x in other("senses/eye.json").get("trends IQ", []): t.setdefault(f"{DAY} g {x['t']}", {"id": f"{DAY} g {x['t']}", "d": DAY, "w": x["t"], "from": "google", "n": x.get("n")})
    put("trends", t)
    pe = other("senses/people.json"); s, i = load("watched"), load("ideas")
    for x in pe.get("saw", []): s.setdefault(x["id"], {"d": DAY, **x})
    for x in (pe.get("think") or {}).get("ideas", []): k = f"{x.get('channel')} {x.get('name')}"; i.setdefault(k, {"id": k, "d": DAY, "points": sum(v for v in x.get("points", {}).values() if isinstance(v, (int, float))), **{a: x.get(a) for a in ("channel", "name", "message", "turn", "question")}})
    put("watched", s); put("ideas", i)
    f = load("followers")
    for g in other("senses/grow.json").get("log", []):
        d = (when(g["at"]) + D.timedelta(hours=3)).strftime("%Y-%m-%d")
        for c, x in g.items():
            if c != "at": f[f"{d} {c}"] = {"id": f"{d} {c}", "d": d, "c": c, "subs": x[0], "views": x[1]}
    put("followers", f)
    j = load("judge")
    for p in other("senses/judge.json").get("list", []): k = p["hit"]["id"] + " " + p["flop"]["id"]; j[k] = {"id": k, "d": j.get(k, {}).get("d", DAY), "channel": p["channel"], "model": p.get("model"), "hit": {a: p["hit"].get(a) for a in ("id", "views", "m")}, "flop": {a: p["flop"].get(a) for a in ("id", "views", "m")}}
    put("judge", j)
    p = load("profiles")
    for r in other("senses/profile.json").get("ours", []):
        if r.get("seen"): k = f"{r['on']} {r['handle']} {r.get('name')} {hash_of(r.get('bio'))}"; p.setdefault(k, {"id": k, "d": DAY, "on": r["on"], "handle": r["handle"], "name": r.get("name"), "bio": r.get("bio"), "followers": r.get("followers")})
    put("profiles", p)
    o = load("other-platforms")
    for c, f in (("altabiq", "b30/stats.json"), ("abufarhan", "farhan/stats.json")):  # the owner's third channel was missing here until 1-1
        for r in other(f) or []: k = f"{r['on']} {r['id']} {r['age_h'] // 6 * 6:.0f}"; o[k] = {"id": k, "c": c, "on": r["on"], "post": r["id"], "title": r.get("title"), "age_h": r["age_h"], "read": r.get("read"), "n": r["n"]}
    put("other-platforms", o)
    sp = load("speed")
    for k, r in other("radar/data.json").items():
        v = {a: n for a in AGES if (n := at_age([[(q - r["p"]) / 3600, m] for q, m in r["v"]], a)) is not None}
        if len(v) > 1: sp[k] = {"id": k, "c": r["c"], "v": {**sp.get(k, {}).get("v", {}), **{str(a): int(n) for a, n in v.items()}}}
    put("speed", sp)
    if os.environ.get("YOUTUBE_API_KEY"):
        from judge import yt
        o = load("ours")
        for c, name in OURS.items():
            try: ids = [x["contentDetails"]["videoId"] for x in yt("playlistItems", part="contentDetails", playlistId="UU" + c[2:], maxResults=50)["items"]]
            except Exception as e: print("no films of", name, type(e).__name__); continue
            for x in yt("videos", part="snippet,statistics,contentDetails", id=",".join(ids))["items"] if ids else []:
                q = re.fullmatch(r"PT(?:(\d+)M)?(?:(\d+)S)?", x["contentDetails"]["duration"]); r = o.setdefault(x["id"], {"id": x["id"], "c": name, "at": x["snippet"]["publishedAt"], "h": (when(x["snippet"]["publishedAt"]).hour + 3) % 24, "s": 60 * int(q[1] or 0) + int(q[2] or 0) if q else 999}); st = x["statistics"]
                r.update(t=x["snippet"]["title"], l=int(st.get("likeCount", 0)), k=int(st.get("commentCount", 0))); shot(r, NOW, int(st.get("viewCount", 0)))
        put("ours", o); f = load("films"); last = max((r["seen"] for r in f.values()), default="")
        if last < DAY:
            from facts import films
            for x in films():
                if x["id"] in f and hours(when(x["at"]), NOW) > 14 * 24 and (D.date.fromisoformat(DAY) - D.date.fromisoformat(f[x["id"]]["seen"])).days < 6: continue  # old films hardly move: once a week is enough
                r = f.setdefault(x["id"], {"id": x["id"], "c": x["c"], "at": x["at"], "h": x["h"], "s": x["s"]}); r.update(t=x["t"], l=x["l"], k=x["k"], r=x["r"], seen=DAY); shot(r, NOW, x["n"]); r["v"] = r["v"][:3] + r["v"][3:][-5:]
            put("films", f)
    if os.environ.get("GH_TOKEN"):
        v = load("voices"); R = f"https://api.github.com/repos/{os.environ.get('GITHUB_REPOSITORY', 'alhjawymwml-web/b30-shorts')}/releases"; h = {"Authorization": "Bearer " + os.environ["GH_TOKEN"]}
        try:
            for rel in json.load(urllib.request.urlopen(urllib.request.Request(R + "?per_page=100", headers=h), timeout=30)):
                a = [x for x in rel["assets"] if x["name"] == "listen.json"]
                if not rel["tag_name"].startswith("talk-") or not a or any(k.startswith(rel["tag_name"] + " ") for k in v): continue
                for tk in json.load(urllib.request.urlopen(urllib.request.Request(a[0]["browser_download_url"]), timeout=30))["takes"]:
                    fit = {m.get("n"): m for m in tk.get("match", {}).get("lines", [])}; hd = tk.get("heard", {}).get("lines", [])
                    for n, l in enumerate(tk["table"]): k = f"{rel['tag_name']} {tk['file']} {n + 1}"; v[k] = {"id": k, "say": l["say"], "act": l.get("act"), "dB": l.get("dB"), "letters_s": l.get("letters_s"), "fits": fit.get(n + 1, {}).get("fits"), "natural": hd[n].get("natural") if n < len(hd) else None}
        except Exception as e: print("voices:", type(e).__name__, str(e)[:80])
        put("voices", v)
    print("COLLECTED", new)


def hash_of(t): return sum(ord(c) * (i + 1) for i, c in enumerate(t or "")) % 99991


# ---------- the film forecast: which title, length, hour runs over its own channel ----------
def feats(r, vocab=()):
    from facts import TOPIC
    from laugh import norm, words
    t, s, h = r["t"], r["s"], r["h"]; f = {k for k, e in TOPIC.items() if re.search(e, t, re.I)}
    f.add("length " + next((f"under {b} s" for b in (12, 20, 35, 60) if s < b), "over 60 s")); f.add("hour " + next(f"{a} to {b}" for a, b in ((0, 6), (6, 12), (12, 17), (17, 22), (22, 24)) if a <= h < b))
    if t.count("#") >= 4: f.add("4 hashtags")
    if len(t) > 60: f.add("long title")
    if re.search(r"\d", re.sub(r"#\S+", "", t)): f.add("number in the title")
    if re.search(r"[«\"“]", t): f.add("somebody speaks in the title")
    if vocab: f |= {"word " + w for w in {norm(x) for x in words(t)} & set(vocab)}
    return f


def fit(rows, lam, vocab=()):
    """Ridge regression without any library: the weight of every feature, all others held still."""
    X = [feats(r, vocab) for r in rows]; n = collections.Counter(k for f in X for k in f); names = [k for k, q in n.items() if q >= 12]; at = {k: i for i, k in enumerate(names)}; m = len(names); mean = sum(max(-4, min(4, r["r"])) for r in rows) / len(rows); c = [n[k] / len(rows) for k in names]
    A = [[0.0] * (m + 1) for _ in range(m)]
    for r, f in zip(rows, X):
        ix = [at[k] for k in f if k in at]; y = max(-4, min(4, r["r"])) - mean
        for i in ix:
            A[i][m] += y; row = A[i]
            for j in ix: row[j] += 1
    N = len(rows)
    for i in range(m):
        for j in range(m): A[i][j] -= N * c[i] * c[j]
        A[i][i] += lam
    for i in range(m):
        p = A[i]; d = p[i]
        for k in range(i + 1, m):
            q = A[k]; g = q[i] / d
            if g:
                for j in range(i, m + 1): q[j] -= g * p[j]
    w = [0.0] * m
    for i in range(m - 1, -1, -1): w[i] = (A[i][m] - sum(A[i][j] * w[j] for j in range(i + 1, m))) / A[i][i]
    return {"w": dict(zip(names, w)), "mean": mean - sum(a * b for a, b in zip(w, c)), "vocab": list(vocab)}


def guess(M, r): return M["mean"] + sum(M["w"].get(k, 0) for k in feats(r, M["vocab"]))


def skill(M, rows):
    """Two films of the same channel, one ran at least double the other: how often does the forecast point to the right one? 0.5 = a coin."""
    by = collections.defaultdict(list); R = random.Random(5); g = {r["id"]: guess(M, r) for r in rows}
    for r in rows: by[r["c"]].append(r)
    per = []
    for v in by.values():
        a = b = 0
        for i, x in enumerate(v):
            for y in v[i + 1:]:
                if abs(x["r"] - y["r"]) >= 1: d = (g[x["id"]] - g[y["id"]]) * (x["r"] - y["r"]); a += 1 if d > 1e-9 else 0.5 if abs(d) <= 1e-9 else 0; b += 1
        if b: k = min(1, 60 / b); per.append((a * k, b * k))
    if not per: return None
    m = lambda q: sum(a for a, _ in q) / sum(b for _, b in q); s = sorted(m([R.choice(per) for _ in per]) for _ in range(300)); return [round(m(per), 3), round(s[15], 3), round(s[284], 3), len(per)]


def learn_films(L):
    rows = sorted((r for r in load("films").values() if "r" in r), key=lambda r: r["at"])
    if len(rows) < 400: return {"note": "too few films"}
    from laugh import norm, words
    a, b = int(len(rows) * .6), int(len(rows) * .78); one, two, three = rows[:a], rows[a:b], rows[b:]; best = None
    def vocab(q):
        f, c = collections.Counter(), collections.defaultdict(set)
        for r in q:
            for w in {norm(x) for x in words(r["t"])}: f[w] += 1; c[w].add(r["c"])
        return [w for w, n in f.most_common(400) if n >= 15 and len(c[w]) >= 4][:120]
    for v in ((), vocab(one)):  # the way with the best result on the middle part is chosen, the newest part decides how good it is
        for lam in (10, 40, 150):
            s = skill(fit(one, lam, v), two)
            if s and (best is None or s[0] > best[0]): best = (s[0], lam, bool(v))
    now = skill(fit(rows[:b], best[1], vocab(rows[:b]) if best[2] else ()), three); M = fit(rows, best[1], vocab(rows) if best[2] else ()); M["w"] = {k: round(x, 3) for k, x in M["w"].items()}; M["mean"] = round(M["mean"], 3)
    return {"films": len(rows), "skill": now, "trust": bool(now and now[1] > 0.5), "way": {"lam": best[1], "words": best[2]}, "model": M}


# ---------- the other tools ----------
def learn_speed():
    """How a film grows: views at one age against views at the next age (middle of all films that were measured at both)."""
    q = collections.defaultdict(list)
    for r in list(load("speed").values()):
        for a, b in zip(AGES, AGES[1:]):
            x, y = r["v"].get(str(a)), r["v"].get(str(b))
            if x and y and x >= 100: q[f"{a}-{b}"].append(y / x)
    return {k: {"times": round(sorted(v)[len(v) // 2], 2), "low": round(sorted(v)[len(v) // 5], 2), "high": round(sorted(v)[-1 - len(v) // 5], 2), "films": len(v)} for k, v in q.items() if len(v) >= 8}


def ahead(sp, age, n, to):
    """Views at a later age from the views now."""
    k = 1.0
    for a, b in zip(AGES, AGES[1:]):
        if b <= age or a >= to: continue
        g = sp.get(f"{a}-{b}", {}).get("times")
        if not g: return None
        k *= g ** ((math.log(min(b, to)) - math.log(max(a, age))) / (math.log(b) - math.log(a)))
    return round(n * k)


def learn_trends():
    """How sure is it that a hot word is still hot two days later?"""
    t = load("trends").values(); days = collections.defaultdict(dict)
    for r in t:
        if r["from"] == "youtube": days[r["d"]][r["w"]] = r
    q = collections.defaultdict(lambda: [0, 0]); add = lambda d, n: (D.date.fromisoformat(d) + D.timedelta(days=n)).isoformat()
    for d, w in days.items():
        later = [days[add(d, n)] for n in (2, 3) if add(d, n) in days]
        if not later: continue
        for x, r in w.items():
            hit = any(x in l for l in later); old = add(d, -1) in days and x in days[add(d, -1)]
            for g in ("all", "5 or more channels" if r["channels"] >= 5 else "under 5 channels", "second day" if old else "first day", ["everyday", "politics", "leave alone"][r["care"]]): q[g][0] += hit; q[g][1] += 1
    return {k: {"stays": round((a + 1) / (n + 2), 2), "seen": n} for k, (a, n) in q.items()}


def learn_judge():
    """Every mark of the judge: how often did it pick the film that ran? The weight grows only when a mark is better than a coin."""
    q = collections.defaultdict(lambda: [0.0, 0])
    for p in load("judge").values():
        for k, x in (p["hit"].get("m") or {}).items():
            y = (p["flop"].get("m") or {}).get(k)
            if y is not None: q[k][0] += 1 if x > y else 0.5 if x == y else 0; q[k][1] += 1
    return {k: {"right": round(a / n, 2), "seen": n, "weight": round(max(0, 2 * (a + 10) / (n + 20) - 1), 3)} for k, (a, n) in q.items()}


def learn_ours(sp):
    """Our own films against the middle of their channel at 48 hours, by kind."""
    o = load("ours"); by = collections.defaultdict(list); rows = []
    for r in o.values():
        n = at_age(r["v"], 48); r["n48"], r["real"] = (n, True) if n is not None else (ahead(sp, r["v"][-1][0], r["v"][-1][1], 48) if 5 <= r["v"][-1][0] < 48 else None, False)
        if r["n48"]: by[r["c"]].append(r)
    for c, v in by.items():
        m = sorted(x["n48"] for x in v)[len(v) // 2]
        for x in v: x["x"] = round(x["n48"] / max(m, 1), 2); rows.append(x)
    return sorted(({"id": r["id"], "c": r["c"], "t": r["t"][:60], "s": r["s"], "views_48h": int(r["n48"]), "measured": r["real"], "x": r["x"]} for r in rows), key=lambda r: (r["c"], -r["x"])), {c: int(sorted(x["n48"] for x in v)[len(v) // 2]) for c, v in by.items()}


def learn_voices():
    v = [r for r in load("voices").values() if isinstance(r.get("fits"), (int, float))]; q = collections.defaultdict(list)
    for r in v:
        for w in set(re.findall(r"[a-z]{4,}", (r.get("act") or "").lower())) - {"very", "voice", "like", "with", "long", "little", "more", "from", "that", "this", "then", "they", "when", "word", "words", "were", "into", "every", "first", "last", "line", "says", "asks", "real", "really", "still", "almost", "again", "about", "just"}: q[w].append(r["fits"])
    return {"lines": len(v), "middle": round(sum(r["fits"] for r in v) / len(v), 1) if v else None, "feelings": {k: [round(sum(x) / len(x), 1), len(x)] for k, x in q.items() if len(x) >= 6}}


def learn_followers():
    q = collections.defaultdict(list)
    for r in sorted(load("followers").values(), key=lambda r: r["d"]): q[r["c"]].append(r)
    return {c: {"days": len(v), "subs": v[-1]["subs"], "gain": v[-1]["subs"] - v[0]["subs"], "for_1000_views": round(1000 * (v[-1]["subs"] - v[0]["subs"]) / (v[-1]["views"] - v[0]["views"]), 2) if v[-1]["views"] > v[0]["views"] else None} for c, v in q.items()}


def registry(L):
    """Forecasts are written down BEFORE the result is known; later each one gets its result. That is the school report of every tool."""
    f, o = load("forecasts"), load("ours"); mid = L["ours_middle"]; M = L["films"].get("model")
    for r in o.values():
        age = r["v"][-1][0]
        if age < 40:
            if M and r["c"] != "whowins" and f"film {r['id']}" not in f: f[f"film {r['id']}"] = {"id": f"film {r['id']}", "tool": "film forecast", "d": DAY, "say": round(guess(M, r), 2)}
            n = ahead(L["speed"], age, r["v"][-1][1], 48) if age >= 5 else None
            if n and f"speed {r['id']}" not in f: f[f"speed {r['id']}"] = {"id": f"speed {r['id']}", "tool": "growth forecast", "d": DAY, "say": n, "age": age}
    hot = [r for r in load("trends").values() if r["d"] == DAY and r["from"] == "youtube"]
    for r in hot: f.setdefault(f"trend {r['id']}", {"id": f"trend {r['id']}", "tool": "trend stays 2 days", "d": DAY, "say": (L["trends"].get("5 or more channels" if r["channels"] >= 5 else "under 5 channels") or {"stays": 0.5})["stays"]})
    days = collections.defaultdict(set)
    for r in load("trends").values():
        if r["from"] == "youtube": days[r["d"]].add(r["w"])
    for k, x in f.items():
        if "real" in x: continue
        if k.startswith("trend "):
            _, d, w = k.split(" ", 2); later = [days[z] for n in (2, 3) if (z := (D.date.fromisoformat(d) + D.timedelta(days=n)).isoformat()) in days]
            if later: x["real"] = any(w in l for l in later); x["right"] = (x["say"] > 0.5) == x["real"] if x["say"] != 0.5 else None
        else:
            r = o.get(k.split()[1]); n = at_age(r["v"], 48) if r else None
            if n is None: continue
            x["real"] = int(n); x["right"] = ((x["say"] > 0) == (n > mid.get(r["c"], n))) if k.startswith("film") else 0.67 <= n / max(1, x["say"]) <= 1.5
    save("forecasts", f); q = collections.defaultdict(lambda: [0, 0, 0])
    for x in f.values(): q[x["tool"]][0] += 1; q[x["tool"]][1] += x.get("right") is not None and "right" in x; q[x["tool"]][2] += bool(x.get("right"))
    return {k: {"made": a, "checked": b, "right": round(c / b, 2) if b else None} for k, (a, b, c) in q.items()}


def learn():
    old = other("senses/learned.json"); L = {"at": NOW.isoformat()[:16], "db": {p.stem: sum(1 for _ in p.open(encoding="utf-8")) for p in sorted(DB.glob("*.jsonl"))}}
    L["films"] = learn_films(L); L["speed"] = learn_speed(); L["trends"] = learn_trends(); L["judge"] = learn_judge(); L["ours"], L["ours_middle"] = learn_ours(L["speed"]); L["voices"] = learn_voices(); L["followers"] = learn_followers(); L["school"] = registry(L); L["db"]["forecasts"] = len(load("forecasts"))
    ideas = [i for i in load("ideas").values() if i.get("made")]; o = {r["id"]: r for r in L["ours"]}; L["ideas"] = {"made": len(ideas), "results": [[i["name"], i["points"], o[i["made"]]["x"]] for i in ideas if i["made"] in o]}
    h = [x for x in old.get("history", []) if x["d"] != DAY] + [{"d": DAY, "films": L["films"].get("films"), "film_skill": (L["films"].get("skill") or [None])[0], "judge_pairs": max([x["seen"] for x in L["judge"].values()], default=0), "school": {k: v["right"] for k, v in L["school"].items()}, "db": sum(L["db"].values())}]; L["history"] = h[-400:]
    w = sorted((L["films"].get("model") or {"w": {}})["w"].items(), key=lambda q: -q[1]); fs = L["films"]; sk = fs.get("skill"); les = []
    if sk: les.append(f"Forecast from title, length and hour: right in {100 * sk[0]:.0f} of 100 pairs of films it had never seen (coin 50, range {100 * sk[1]:.0f} to {100 * sk[2]:.0f}). " + ("It may help to choose between two titles." if fs["trust"] else "NOT better than a coin for sure: do not use it to decide."))
    if fs.get("trust"): les += ["Pushes a film up on Iraqi channels: " + ", ".join(f"{k} x{2 ** x:.2f}" for k, x in w[:12] if x > 0.08), "Pulls it down: " + ", ".join(f"{k} x{2 ** x:.2f}" for k, x in w[::-1][:10] if x < -0.08)]
    if L["speed"]: les.append("A film grows from one age to the next (middle): " + ", ".join(f"{k} h x{v['times']} ({v['films']} films)" for k, v in L["speed"].items()))
    if L["trends"].get("all", {}).get("seen", 0) >= 20: les.append("Hot words still hot after 2 days: " + ", ".join(f"{k} {100 * v['stays']:.0f} of 100 ({v['seen']})" for k, v in L["trends"].items()))
    if any(r["measured"] for r in L["ours"]): les += [f"Our films, {c} (middle {m:,} at 48 h): " + "; ".join(f"x{r['x']} {r['t'][:34]}{'' if r['measured'] else ' (forecast)'}" for r in L["ours"] if r["c"] == c) for c, m in L["ours_middle"].items()]
    g = [(k, v) for k, v in L["judge"].items() if v["weight"] > 0]; les.append(f"Judge marks better than a coin ({max([v['seen'] for v in L['judge'].values()], default=0)} pairs; under 30 pairs this is a guess): " + (", ".join(f"{k} {v['right']} of {v['seen']}" for k, v in sorted(g, key=lambda q: -q[1]["weight"])[:6]) or "none"))
    if L["voices"]["lines"]: les.append(f"Voices: {L['voices']['lines']} lines heard, middle {L['voices']['middle']} of 10; feelings that come out best: " + ", ".join(f"{k} {v[0]}" for k, v in sorted(L["voices"]["feelings"].items(), key=lambda q: -q[1][0])[:6]) + "; worst: " + ", ".join(f"{k} {v[0]}" for k, v in sorted(L["voices"]["feelings"].items(), key=lambda q: q[1][0])[:4]))
    les.append("Followers: " + "; ".join(f"{c}: {v['subs']} ({v['gain']:+} in {v['days']} days" + (f", {v['for_1000_views']} for 1,000 views)" if v["for_1000_views"] is not None else ")") for c, v in L["followers"].items())); L["lessons"] = les
    try:
        import studio; L["studio"], x = studio.lessons(load, L["ours"]); les += x
        if L["studio"]["eye"]["made"]: L["school"]["picture eye"] = L["studio"]["eye"]
    except Exception as e: print("studio:", type(e).__name__, str(e)[:120])
    try:
        import tries; L["tries"], x = tries.learn(load, at_age); les += x
    except Exception as e: print("tries:", type(e).__name__, str(e)[:120])
    try:
        import staff; L["staff"], x = staff.learn(); les += x
    except Exception as e: print("staff:", type(e).__name__, str(e)[:120])
    try:
        import board; board.learn()
    except (Exception, SystemExit) as e: print("board:", type(e).__name__, str(e)[:120])
    try:
        import mind; L["mind"], x = mind.learn(list(load("ours").values()), at_age); les += x
    except Exception as e: print("mind:", type(e).__name__, str(e)[:120])
    md = [f"# What our tools have learned, {DAY}", "", "Made by `senses/learn.py`. Every tool has a data base in `senses/db` that only grows. A forecast is written down before the result is known and checked later.", "", "## Lessons now", ""] + [f"- {x}" for x in les] + ["", "## School report", ""] + [f"- {k}: {v['made']} forecasts, {v['checked']} checked" + (f", {100 * v['right']:.0f} of 100 right" if v["right"] is not None else ", no result yet") for k, v in L["school"].items()] + ["", "## Data bases", ""] + [f"- {k}: {n:,}" for k, n in L["db"].items()] + ["", "## Day by day", "", "| day | films known | film forecast right | judge pairs | lines in all data bases |", "|---|---|---|---|---|"] + [f"| {x['d']} | {x['films']} | {x['film_skill']} | {x['judge_pairs']} | {x['db']:,} |" for x in L["history"][-30:]]
    (HERE / "learned.json").write_text(json.dumps(L, ensure_ascii=False, separators=(",", ":")) + "\n", encoding="utf-8"); (HERE / "learned.md").write_text("\n".join(md) + "\n", encoding="utf-8"); print("LEARN_OK", L["db"]); print("\n".join(md))


if __name__ == "__main__":
    a = sys.argv[1:]
    if a[:1] == ["--film"]:
        L = other("senses/learned.json"); M = L["films"]["model"]; q = [a[i:i + 3] for i in range(1, len(a), 3)]; print("right in", L["films"]["skill"], "of pairs (coin 0.5);", "may help" if L["films"]["trust"] else "DO NOT TRUST")
        for g, t in sorted(((guess(M, {"t": t, "s": int(s), "h": int(h)}), t) for t, s, h in q), reverse=True): print(f"x{2 ** g:.2f}", t)
    elif a[:1] == ["--made"]:
        i = load("ideas"); k = next(k for k in i if a[1] in k); i[k]["made"] = a[2]; save("ideas", i); print("IDEA", k, "->", a[2])
    else:
        if a[:1] == ["--collect"]: collect()
        learn()
