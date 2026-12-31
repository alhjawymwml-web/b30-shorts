"""The board of the firm: where every film stands, who has it in hand, by when, and what is late. Reads the real files and releases, nobody types a state.

python3 senses/board.py            -> senses/board.md (Arabic) + senses/board.json, prints what is late
python3 senses/board.py --page F   also writes the page for the owner (senses/board.html + the data) to F
Plan: senses/plan.json. Rules: senses/system.md."""
import collections, datetime as D, json, re, subprocess, sys
from pathlib import Path
HERE = Path(__file__).resolve().parent; ROOT = HERE.parent; NOW = D.datetime.now(D.timezone.utc) + D.timedelta(hours=3); DAY = NOW.date()
J = lambda p, d=None: json.loads((ROOT / p).read_text(encoding="utf-8")) if (ROOT / p).exists() else d
# stage, days before the posting day, who
STAGES = [("النص", 3, "المدير وكاتب النكات"), ("الرسم", 2, "الرسام"), ("الصوت", 2, "المعلّق"), ("المونتاج", 1, "المحرّك والمنتج"), ("الفحص", 1, "المشاهد الغريب والمدير"), ("الطابور", 1, "الناشر")]
CH = {"whowins": ("Who Wins?", "16:07"), "altabiq": ("الطابق الجاي ← حمني", "17:47"), "abufarhan": ("أبو فرحان", "14:17")}


def releases():
    out = {}
    for p in range(1, 9):
        r = subprocess.run(["gh", "api", f"repos/alhjawymwml-web/b30-shorts/releases?per_page=100&page={p}", "--jq", '.[]|[.tag_name,([.published_at,(.assets[].updated_at)]|max),.name]|@tsv'], capture_output=True, text=True)
        if r.returncode: raise SystemExit("board: GitHub did not answer: " + r.stderr[:120])
        rows = [l.split("\t") for l in r.stdout.splitlines()]; out.update({x[0]: (x[1], x[2] if len(x) > 2 else "") for x in rows})
        if len(rows) < 100: break
    return out


ASK = json.loads((HERE / "lessons.json").read_text(encoding="utf-8"))["ask"]
open_ = lambda f: [q for q in ASK if f["c"] in q.get("c", CH) and not f.get("checked", {}).get(q["id"])] if f["date"] >= "2026-12-29" else []  # the questions nobody has answered yet
good = lambda f: bool(f.get("ok")) and f.get("swipe", 9) >= 3 and not open_(f)  # a film that a stranger leaves before second 3 is not checked, however nice the rest is


def look(f, R, S):
    """What is really done for one film: a list of six yes or no, and whether it is posted."""
    i, d = f["id"], f["date"]; new = lambda pre: max((v[0] for k, v in R.items() if k.startswith(pre)), default="")
    if f.get("auto"): return [True] * 6, d in S["race"]
    if i[0] == "f" and i[1:].isdigit():
        dr = J(f"draw/{i}.json", {}).get("shots", []); v = new(f"talk-{i}-") or ("0" if (HERE.parent / f"hero/takes/{i}.wav").exists() else ""); m = max((v[0] for k, v in R.items() if re.match(rf"farhan-{i}-\d+[a-z]?$", k)), default="")
        return [bool(J(f"hero/{i}.json")), bool(dr) and all(s.get("pic") or s.get("own") for s in dr), bool(v), bool(m) and m > v, good(f), any(re.match(rf"farhan-{i}-\d+[a-z]?$", t) for t in S["fq"] + S["fp"])], any(t.startswith(f"farhan-{i}-") for t in S["fp"])
    if i[0] == "h" and i[1:].isdigit():
        v = new(f"talk-{i}-"); m = new(f"hamni-{i}"); return [bool(J(f"stick/hamni/{i}.json")), bool(f.get("art")), bool(v), bool(m) and m > v, good(f), any(t.startswith(f"hamni-{i}") for t in S["bq"] + S["bp"])], any(t.startswith(f"hamni-{i}") for t in S["bp"])
    if i[0] in "dl" and i[1:].isdigit():
        e = J(f"drama/{i}.json", {}); w = [new(f"voice-{i}{k}-") for k in e.get("voices", {})]; f["files"] = sum(not x for x in w); full = bool(w) and all(w)
        m = R.get("long-" + i if f.get("long") else "race-" + d, ("",))[0]; q = any(x["id"] == i and x.get("ok") for x in S["long"]) if f.get("long") else S["themes"].get(d, {}).get("drama") == i
        return [bool(e.get("lines")), (ROOT / f"drama/{i}.js").exists(), full, full and m > max(w), good(f), q], (i in S["longp"]) if f.get("long") else d in S["race"]
    return [i in R] * 6, i in S["bp"]  # an older film that is one finished release


def result(P, R):
    """Not whether a film was on time, but whether it won: views, followers, the hit that wants a follower, the lesson that is missing."""
    ours = collections.defaultdict(list)
    for l in (HERE / "db/ours.jsonl").read_text(encoding="utf-8").splitlines():
        if l.strip(): x = json.loads(l); ours[x["c"]].append(x)
    subs = {}
    for l in (HERE / "db/followers.jsonl").read_text(encoding="utf-8").splitlines():
        if l.strip(): x = json.loads(l); subs[{"Who Wins?": "whowins", "الطابق الجاي": "altabiq", "حمني": "altabiq"}.get(x["c"], "abufarhan")] = x["subs"]
    mid = lambda a: sorted(a)[len(a) // 2] if len(a) % 2 else sum(sorted(a)[len(a) // 2 - 1:len(a) // 2 + 1]) / 2
    G = P["goals"]; out = {}; hits = []; todo = []; answered = {f.get("after") for f in P["films"]}
    for c in CH:
        a = sorted(ours[c], key=lambda x: x["at"]); v = [x["v"][-1][1] for x in a]; out[c] = {"subs": subs.get(c, 0), "subs_goal": G["followers"], "middle": round(mid(v[-5:])) if v else None, "goal": G["middle"][c], "best": max(v, default=None), "films": len(a)}
        for k, x in enumerate(a):
            old = v[max(0, k - 10):k]
            if len(old) >= 2 and v[k] >= 3 * mid(old): hits.append({"id": x["id"], "c": c, "t": x["t"], "views": v[k], "times": round(v[k] / mid(old), 1), "answered": x["id"] in answered})
            if x["at"][:10] >= P["lessons_from"] and (NOW - D.timedelta(hours=3)).replace(tzinfo=None) - D.datetime.fromisoformat(x["at"][:19]) >= D.timedelta(hours=48) and x["id"] not in P["lessons"]: todo.append({"id": x["id"], "t": x["t"]})
    week = (NOW - D.timedelta(days=7)).strftime("%Y-%m-%dT"); made = {m.group(1) for t, z in R.items() for m in [re.match(r"(farhan-f\d+|hamni-h\d+|floor-e\d+|story-s\d+|long-l\d+|race-20\S+)", t)] if m and z[0] >= week}
    found = [json.loads(l) for l in (HERE / "db/found.jsonl").read_text(encoding="utf-8").splitlines() if l.strip()]; found = [x for x in found if x["d"] > (NOW - D.timedelta(days=7)).strftime("%Y-%m-%d")]
    out_found = {"all": len(found), "owner": sum(x["by"] == "owner" for x in found), "again": sum(x["again"] for x in found)}
    return {"found": out_found, "channels": out, "day": G["day"], "earn": P["earn"], "hits": hits, "lessons_missing": todo, "made7": len(made)}


def people():
    try:
        sys.path.insert(0, str(HERE)); import staff; s = J("senses/staff.json"); s = s["staff"] if isinstance(s, dict) else s; return {w["name"]: [round(x, 1) for x in staff.score(w)] for w in s}
    except Exception as e: print("staff:", type(e).__name__); return {}


def make():
    P = J("senses/plan.json"); R = releases(); b, q, r, l = J("b30/state.json", {}), J("queue.json"), J("race/posted.json"), J("race/long.json"); fq = J("farhan/queue.json"); T = {t["date"]: t for t in J("race/themes.json")["themes"] if t.get("date")}
    T.update({t["date"]: t for t in J("race/themes.json")["themes"] if t.get("date") and t.get("engine") == "drama"})
    S = {"race": {x["date"] for x in r["posted"]}, "bq": q["queue"], "bp": q["posted"], "fq": fq["queue"], "fp": fq["posted"], "themes": T, "long": l["plan"], "longp": [x["id"] if isinstance(x, dict) else x for x in l["posted"]]}
    films = P["films"]; last = D.date.fromisoformat(max(f["date"] for f in films)); busy = {(f["c"], f["date"]) for f in films}; named = {f["id"] for f in films}; old = [t for t in q["queue"] if not t.startswith("hamni") and t not in named]; day = DAY
    sent = {x["at"][:10] for x in (json.loads(z) for z in (HERE / "db/ours.jsonl").read_text(encoding="utf-8").splitlines() if z.strip()) if x["c"] == "altabiq"}
    if day.isoformat() in sent: day += D.timedelta(days=1)
    games = [x["date"] for x in r["posted"] if not x["theme"].startswith("drama-")] + [f["date"] for f in films if f.get("auto")]
    while day <= last:  # every other day of channel 1 takes the next one of its queue until it becomes Hamni; Who Wins? makes a ball game by itself
        s = day.isoformat()
        if ("altabiq", s) not in busy and "reserve" not in q: films.append({"id": old.pop(0), "c": "altabiq", "date": s} if old and s < "2027-01-09" else {"id": "?", "c": "altabiq", "date": s, "name": "ماكو فيلم"})
        if ("whowins", s) not in busy and all(abs((day - D.date.fromisoformat(g)).days) >= 7 for g in games): games.append(s); films.append({"id": "game", "c": "whowins", "date": s, "name": "لعبة كرات (تنصنع وحدها)", "auto": 1})  # once in 7 days at most: YouTube pays nothing for template videos
        day += D.timedelta(days=1)
    out = []
    for f in films:
        d = D.date.fromisoformat(f["date"]); done, posted = look(f, R, S)
        if d < DAY and posted: continue
        n = next((k for k, x in enumerate(done) if not x), 6); due = d - D.timedelta(days=STAGES[n][1]) if n < 6 else None
        f.update(done=done, n=n, posted=posted, name=f.get("name") or re.sub(r"#\S+|\s+$", "", R.get(f["id"], ("", f["id"]))[1]).strip(), at=CH[f["c"]][1] if not f.get("long") else "18:37", due=due and due.isoformat(), mark="posted" if posted else "ready" if n == 6 else "late" if due < DAY else "today" if due == DAY else "fine"); out.append(f)
    out.sort(key=lambda f: (f["date"], f["at"]))
    odd = []; days = [f for f in out if f["c"] == "altabiq" and not f["posted"]]  # does the queue really post what the plan says on that day?
    for k, t in enumerate(q["queue"][:len(days)]):
        if "reserve" in q:  # few and strong (28-12): every film of the queue has its own day
            w = next((f for f in days if f["date"] == q["dates"].get(t)), None)
            if not w or not (t == w["id"] or re.match(rf"hamni-{w['id']}\b", t)): odd.append({"date": q["dates"].get(t, "?"), "plan": w["name"] if w else "-", "queue": t})
            continue
        want = days[k]["id"]
        if not (t == want or re.match(rf"hamni-{want}\b", t)): odd.append({"date": days[k]["date"], "plan": days[k]["name"], "queue": t}); break
    fact = next((t for t in old), None)
    for f in out:
        if f["c"] == "altabiq" and f["n"] < 6 and fact: f.setdefault("spare", "المعلومة الجاية بالطابور")
        if f["c"] == "abufarhan" and not f["posted"]:
            tags = [t for t, d in fq["dates"].items() if d == f["date"] and t in fq["queue"]]
            if tags and not tags[0].startswith(f"farhan-{f['id']}-"): odd.append({"date": f["date"], "plan": f["name"], "queue": tags[0]})
    free, slot = P["voice_files_a_day"], DAY; voice = []
    for f in out:  # the scarce thing goes to the nearest date first
        if f["done"][2] or not f["done"][0] or not f.get("files"): continue
        need = f["files"]
        while need > 0:
            if not free: slot += D.timedelta(days=1); free = P["voice_files_a_day"]
            k = min(free, need); free -= k; need -= k
        voice.append({"id": f["id"], "name": f["name"], "files": f["files"], "day": slot.isoformat(), "in_time": slot <= D.date.fromisoformat(f["date"]) - D.timedelta(days=1)})
    keep = {c: {"have": sum(f["c"] == c and f["n"] >= 5 and not f["posted"] and not f.get("auto") for f in out) + (len(old) if c == "altabiq" else 0), "want": w} for c, w in P["keep"].items()}
    return {"made": NOW.strftime("%Y-%m-%d %H:%M"), "films": out, "voice": voice, "keep": keep, "odd": odd, "staff": people(), "result": result(P, R), "asks": [json.loads(l) for l in (HERE / "db/asks.jsonl").read_text(encoding="utf-8").splitlines() if l.strip()]}


def md(B):
    M = {"posted": "✅ نزل", "ready": "🟢 جاهز", "fine": "⚪ بوقته", "today": "🟡 آخر يوم اليوم", "late": "🔴 متأخر"}; s = lambda d: f"{int(d[8:])}-{int(d[5:7])}"
    L = [f"# لوحة الشركة، {B['made']}", "", "تنكتب وحدها من `senses/board.py`. القواعد بـ `senses/system.md`، والخطة بـ `senses/plan.json`.", "", "| اليوم | القناة | الفيلم | وين وصل | باقي عند منو | لازم يخلص |", "|---|---|---|---|---|---|"]
    for f in B["films"]:
        n = f["n"]; L.append(f"| {s(f['date'])} {f['at']} | {CH[f['c']][0]} | {f['name']} | {M[f['mark']]} | {'' if n == 6 or f['posted'] else STAGES[n][0] + ': ' + STAGES[n][2]} | {s(f['due']) if f['due'] and not f['posted'] else ''} |")
    L += ["", "## دور الأصوات (الأقرب موعداً أول، 20 ملف مجاني باليوم من الـ11)", ""] + [f"- {s(v['day'])}: {v['name']}, {v['files']} {'' if v['in_time'] else '🔴 ما يلحگ'}" for v in B["voice"]]
    L += ["", "## الاحتياطي (أفلام مفحوصة وجاهزة)", ""] + [f"- {CH[c][0]}: {k['have']} من {k['want']} {'✅' if k['have'] >= k['want'] else '🔴'}" for c, k in B["keep"].items()]
    r = B["result"]; L += ["", f"## النتيجة (الهدف لحد {s(r['day'])})", "", "| القناة | المتابعين | الوسط لآخر 5 أفلام | أعلى فيلم |", "|---|---|---|---|"] + [f"| {CH[c][0]} | {x['subs']} من {x['subs_goal']} | {x['middle'] or 'بعده ماكو'} من {x['goal']} | {x['best'] or ''} |" for c, x in r["channels"].items()]
    L += ["", f"أفلام خلصت بآخر 7 أيام: {r['made7']}"] + [f"- 🔥 {h['t']}: {h['views']} مشاهدة، {h['times']} أضعاف الوسط. {'وراه فيلم' if h['answered'] else '🔴 يريد فيلم وراه خلال 3 أيام'}" for h in r["hits"]] + [f"- 🔴 يريد درس بعد 48 ساعة: {x['t']}" for x in r["lessons_missing"]]
    z = r["found"]; L += [f"- الأخطاء بآخر 7 أيام: {z['all']}، المالك لگه منها {z['owner']} قبلنا، و{z['again']} چنا نعرف درسها وتكررت (الهدف صفر للاثنين)"]
    return "\n".join(L) + "\n"


def learn():
    B = make(); (HERE / "board.json").write_text(json.dumps(B, ensure_ascii=False, indent=1) + "\n", encoding="utf-8"); (HERE / "board.md").write_text(md(B), encoding="utf-8")
    F = HERE / "db/board.jsonl"; rows = [json.loads(l) for l in F.read_text(encoding="utf-8").splitlines() if l.strip()] if F.exists() else []; day = DAY.isoformat()  # one line a day: what was late, so that the weekly review sees which stage is the slow one
    rows = [r for r in rows if r["day"] != day] + [{"day": day, "late": [[f["id"], STAGES[f["n"]][0]] for f in B["films"] if f["mark"] == "late" and not f["posted"]], "keep": {c: k["have"] for c, k in B["keep"].items()}}]
    F.write_text("".join(json.dumps(r, ensure_ascii=False) + "\n" for r in rows), encoding="utf-8"); return B


if __name__ == "__main__":
    if sys.argv[1:2] == ["say"]:  # python3 senses/board.py say f11 '{"checked": {"voice": "..."}, "ok": "2026-12-28"}'  -> into the one line of this film
        p = HERE / "plan.json"; L = p.read_text(encoding="utf-8").split("\n"); i = next(i for i, x in enumerate(L) if x.startswith(f'  {{"id": "{sys.argv[2]}"')); f, new = json.loads(L[i].rstrip(",")), json.loads(sys.argv[3])
        ids = {q["id"] for q in ASK}; bad = set(new.get("checked", {})) - ids; assert not bad, f"no such question: {bad}"; f.setdefault("checked", {}).update(new.pop("checked", {})); f.update(new); L[i] = "  " + json.dumps(f, ensure_ascii=False) + ("," if L[i].endswith(",") else ""); p.write_text("\n".join(L), encoding="utf-8"); print("SAID", f["id"], "open:", *[q["id"] for q in ASK if f["c"] in q.get("c", [f["c"]]) and q["id"] not in f["checked"]]); sys.exit()
    if sys.argv[1:2] == ["check"]:  # the questions of one film that nobody has answered yet
        f = next(f for f in json.loads((HERE / "plan.json").read_text(encoding="utf-8"))["films"] if f["id"] == sys.argv[2]); [print(q["id"], "|", q["q"], "|", f.get("checked", {}).get(q["id"], "NOT ANSWERED")) for q in ASK if f["c"] in q.get("c", CH)]; sys.exit()
    B = learn()
    for f in B["films"]:
        if f["mark"] in ("late", "today") and not f["posted"]: print(f["mark"].upper(), f["date"], f["id"], "waits for", STAGES[f["n"]][0], "due", f["due"], "| spare:", f.get("spare", "NONE"))
    for o in B["odd"]: print("ORDER", o["date"], "the plan says", o["plan"], "but the queue would post", o["queue"])
    import ninety; ninety.show()  # the plan of 90 days (1-1): promised against done, next gate, late steps
    z = B["result"]["found"]; print("LEARN of", z["all"], "faults in 7 days the owner found", z["owner"], "first (goal 0), and", z["again"], "were known lessons (goal 0). Questions of a film: python3 senses/board.py check ID")
    for h in B["result"]["hits"]:
        if not h["answered"]: print("HIT", h["id"], h["views"], "views,", h["times"], "times the middle: give it a follower within 3 days (\"after\" in plan.json)")
    for x in B["result"]["lessons_missing"]: print("LESSON missing", x["id"], x["t"])
    import asks  # what the owner asked for and still waits for
    for x in sorted((x for x in asks.load() if x["state"] == "open" and x["due"] <= DAY.isoformat()), key=lambda x: x["due"]): print("OWED to the owner", x["due"], x["id"], x["ask"])
    if asks.said(): print("NOT WRITTEN DOWN: messages of the owner, python3 senses/asks.py new")
    for c, k in B["keep"].items(): print("KEEP", c, k["have"], "of", k["want"])
    if "--page" in sys.argv:
        t = (HERE / "board.html").read_text(encoding="utf-8"); Path(sys.argv[sys.argv.index("--page") + 1]).write_text(t.replace("/*DATA*/null", json.dumps(B, ensure_ascii=False).replace("<", "\\u003c")), encoding="utf-8")
