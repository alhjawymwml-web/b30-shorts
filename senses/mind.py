"""The memory of the manager's thinking: every decision with its reason, what was expected, what really happened and the lesson. So nothing starts from zero again.
  python3 senses/mind.py about WORD [WORD..]   -> BEFORE a decision: what we decided and learned about it, and how often that way of deciding was right
  python3 senses/mind.py new '{"id":"..","ask":"..","options":["..",".."],"choice":"..","how":"test","why":"..","expect":"..","look":"2027-01-09","tags":["hamni"],"test":{..}}'
  python3 senses/mind.py know '{"id":"..","about":["hamni"],"say":"..","proof":"..","sure":"measured"}'      -> a conclusion that is not a decision (sure: measured | official | owner | seen | guess; an old id is replaced and its old text kept)
  python3 senses/mind.py result ID yes|no|partly "what happened" "lesson"
  python3 senses/mind.py                       -> checks what can be checked from our numbers, writes senses/mind.md (also run by learn.py three times a day)
how: opinion (only thought) | test (made both and looked) | numbers (measured before) | owner (the owner chose).
test, checked alone from senses/db/ours.jsonl at 48 hours: {"c":"whowins","match":"They Said","n":5,"over":5000} = the middle of the first n films whose title holds the words; "ids":[..] in place of match; "times":2,"last":6 in place of over = against the middle of the last films before them."""
import collections, datetime as D, json, sys
from pathlib import Path

HERE = Path(__file__).resolve().parent; FILE = HERE / "db" / "decisions.jsonl"; KNOW = HERE / "db" / "knowledge.jsonl"; DAY = (D.datetime.now(D.timezone.utc) + D.timedelta(hours=3)).strftime("%Y-%m-%d"); HOWS = ("opinion", "test", "numbers", "owner")
WORD = {"yes": "right", "no": "WRONG", "partly": "partly right"}
ALSO = {"حمني": "hamni", "فرحان": "farhan", "طابق": "altabiq", "فلوس": "money", "ربح": "money", "ارباح": "money", "طماطة": "tomato", "صوت": "voice", "علم": "flag", "اعلام": "flag", "رسم": "drawing", "تحريك": "moving", "متابعين": "followers", "مشتركين": "followers", "تعليقات": "comments", "نشر": "posting", "وقت": "hour", "طول": "length", "عنوان": "title", "اسم": "name", "ترند": "trend", "سياسة": "politics", "موسيقى": "music", "رمضان": "ramadan", "كرة": "football", "ضحك": "laugh", "بداية": "hook", "مالك": "owner", "ادوات": "tools", "طويل": "long"}
SURE = {"official": "official", "measured": "measured", "owner": "the owner said it", "seen": "seen, not measured", "guess": "only a guess"}
load = lambda f=None: [json.loads(l) for l in (f or FILE).read_text(encoding="utf-8").splitlines() if l.strip()] if (f or FILE).exists() else []
save = lambda r, f=None: (f or FILE).write_text("".join(json.dumps(x, ensure_ascii=False, separators=(",", ":")) + "\n" for x in r), encoding="utf-8")
mid = lambda v: (sorted(v)[len(v) // 2] + sorted(v)[(len(v) - 1) // 2]) / 2 if v else None


def check(x, films, at_age):
    """The result of one decision from our own numbers, or None while films are missing or too young."""
    t = x["test"]; mine = sorted((r for r in films if r["c"] == t["c"]), key=lambda r: r["at"]); hit = [r for r in mine if (r["id"] in t["ids"] if "ids" in t else t["match"].lower() in r["t"].lower())][:t["n"]]; v = [at_age(r["v"], 48) for r in hit]
    if len(v) < t["n"] or None in v: return None
    m = mid(v)
    if "over" in t: return m >= t["over"], f"middle {m:,.0f} views at 48 h ({len(v)} films), hoped for {t['over']:,}"
    old = [n for r in mine if r["at"] < hit[0]["at"] and (n := at_age(r["v"], 48)) is not None][-t["last"]:]
    return (m >= t["times"] * mid(old), f"middle {m:,.0f} views at 48 h against {mid(old):,.0f} before: x{m / max(1, mid(old)):.1f}, hoped for x{t['times']}") if old else None


def score(rows):
    q = collections.OrderedDict((h, [0, 0]) for h in HOWS)
    for x in rows:
        if x.get("right"): q[x["how"]][0] += {"yes": 1, "partly": 0.5, "no": 0}[x["right"]]; q[x["how"]][1] += 1
    return {k: (a, n) for k, (a, n) in q.items() if n}


def learn(films=(), at_age=None):
    rows = load(); new = []
    for x in rows:
        if x.get("right") or not x.get("test") or not at_age: continue
        r = check(x, films, at_age)
        if r: x["right"], x["real"], x["done"] = ("yes" if r[0] else "no"), r[1], DAY; new.append(x["id"])
    save(rows) if new else None; s = score(rows); due = [x for x in rows if not x.get("right") and x.get("look", "9") <= DAY]; wait = [x for x in rows if not x.get("right") and x.get("look", "9") > DAY]; done = [x for x in rows if x.get("right")]
    md = [f"# How the manager thinks, {DAY}", "", "Made by `senses/mind.py` from `senses/db/decisions.jsonl`. Read it before every decision (`mind.py about WORD`), write the decision down before the result is known.", "", "## Which way of deciding is right how often", ""] + [f"- {k}: {a:g} of {n}" for k, (a, n) in s.items()]
    if n := sum(1 for x in done if x.get("after")): md += ["", f"({n} of these were filled in on 28-12 from memory, and mistakes are remembered better: only the later ones are a fair count.)"]
    md += ["", "## Rules we paid for", ""] + [f"- **{x['lesson']}** ({x['d']}, {x['id']})" for x in done if x.get("lesson")]
    md += ["", "## Look today", ""] + ([f"- {x['id']}: {x['ask']} We chose: {x['choice']}. Expected: {x['expect']}" for x in due] or ["- nothing"]) + ["", "## Still running", ""] + [f"- {x['look']} {x['id']}: {x['choice']}. Expected: {x['expect']}" for x in sorted(wait, key=lambda x: x["look"])]
    md += ["", "## All decisions with a result", "", "| Day | Question | Choice | How | Result |", "|---|---|---|---|---|"] + [f"| {x['d']} | {x['ask']} | {x['choice']} | {x['how']} | {WORD[x['right']]}: {x['real']} |" for x in done[::-1]]
    kn = load(KNOW); old = [k for k in kn if k.get("again", "9") <= DAY]; md += ["", f"## What we know ({len(kn)} conclusions)", ""] + [f"- **{k['id']}** ({SURE[k['sure']]}, {k['d']}): {k['say']}. Proof: {k['proof']}" for k in sorted(kn, key=lambda k: (k["about"][0], k["id"]))]
    if old: md += ["", "## Measure again, it may have changed", ""] + [f"- {k['id']}: {k['say']}" for k in old]
    got = sorted(load(HERE / "db" / "ours.jsonl"), key=lambda f: f["at"], reverse=True)
    if got: md += ["", f"## What we posted on YouTube ({len(got)} films, newest number)", "", "| Day | Channel | Film | Seconds | Views | After hours |", "|---|---|---|---|---|---|"] + [f"| {f['at'][:10]} | {f['c']} | {f['t'].replace('|', '/').splitlines()[0][:70]} | {f['s']} | {f['v'][-1][1]:,} | {f['v'][-1][0]:.0f} |" for f in got if f.get("v")]
    last = max([x["d"] for x in rows + kn] + [x.get("done", "") for x in rows] or [""]); quiet = (D.date.fromisoformat(DAY) - D.date.fromisoformat(last)).days if last else 0
    (HERE / "mind.md").write_text("\n".join(md) + "\n", encoding="utf-8")
    lines = ["Decisions: " + ", ".join(f"{k} right {a:g} of {n}" for k, (a, n) in s.items()) + f"; {len(due)} to look at today, {len(wait)} running, {len(kn)} conclusions kept (senses/mind.md)"] + ([f"- NOTHING WRITTEN INTO mind.py FOR {quiet} DAYS: write down what was decided and learned"] if quiet > 2 else []) if rows else []
    return {"made": len(rows), "right": {k: [a, n] for k, (a, n) in s.items()}, "due": [x["id"] for x in due], "new": new}, lines


def about(words):
    rows = load(); w = [q.lower() for q in words]; w += [e for q in w for e in ALSO.get(q.removeprefix("ال"), "").split()]
    for k in load(KNOW):
        if any(q in json.dumps(k, ensure_ascii=False).lower() for q in w): print(f"KNOWN [{SURE[k['sure']]}, {k['d']}] {k['say']}. ({k['proof']})")
    hit = [x for x in rows if any(q in json.dumps(x, ensure_ascii=False).lower() for q in w)]
    for x in hit: print(f"{x['d']} [{x['how']}] {x['ask']}\n   chose: {x['choice']} | why: {x['why']}\n   " + (f"{WORD[x['right']]}: {x['real']}" + (f"\n   LESSON: {x['lesson']}" if x.get("lesson") else "") if x.get("right") else f"running until {x.get('look')}: {x['expect']}"))
    print(f"-- {len(hit)} decisions about it. Right so far: " + ", ".join(f"{k} {a:g} of {n}" for k, (a, n) in score(rows).items()))


def new(x):
    rows = load(); need = ("id", "ask", "options", "choice", "how", "why", "expect", "look", "tags"); miss = [k for k in need if not x.get(k)]
    if miss: raise SystemExit("missing: " + ", ".join(miss))
    if x["how"] not in HOWS or len(x["options"]) < 2 or any(r["id"] == x["id"] for r in rows): raise SystemExit("how is not known, or fewer than two options, or the id is used")
    if x["how"] == "opinion":
        a, n = score(rows).get("opinion", (0, 0)); print(f"CAREFUL: opinion alone was right {a:g} of {n} times. Can it be tested cheaply first?")
    for r in rows:
        if r.get("lesson") and set(r["tags"]) & set(x["tags"]): print("REMEMBER:", r["lesson"])
    for k in load(KNOW):
        if set(k["about"]) & set(x["tags"]): print("KNOWN:", k["say"])
    save(rows + [{"d": DAY, **x}]); print("NOTED", x["id"])


def know(x):
    miss = [k for k in ("id", "about", "say", "proof", "sure") if not x.get(k)]
    if miss or x["sure"] not in SURE: raise SystemExit("missing or wrong: " + ", ".join(miss or ["sure"]))
    kn = load(KNOW); o = next((k for k in kn if k["id"] == x["id"]), None); was = (o.get("was", []) + [[o["d"], o["say"]]]) if o and o["say"] != x["say"] else (o or {}).get("was", [])
    save([k for k in kn if k is not o] + [{"d": DAY, **x, **({"was": was} if was else {})}], KNOW); print("KNOWN NOW", x["id"], "(it was different before)" if o and was else "")


def result(i, right, real, lesson=""):
    rows = load(); x = next((r for r in rows if r["id"] == i), None)
    if not x or right not in WORD: raise SystemExit("no such decision, or not yes, no, partly")
    x.update({"right": right, "real": real, "done": DAY, **({"lesson": lesson} if lesson else {})}); save(rows); print("RESULT", i, WORD[right])


if __name__ == "__main__":
    a = sys.argv[1:]
    if a[:1] == ["about"]: about(a[1:])
    elif a[:1] == ["new"]: new(json.loads(a[1])); learn()
    elif a[:1] == ["know"]: know(json.loads(a[1])); learn()
    elif a[:1] == ["result"]: result(*a[1:5]); learn()
    else:
        sys.path.insert(0, str(HERE)); import learn as T
        print(json.dumps(learn(list(T.load("ours").values()), T.at_age)[0], ensure_ascii=False))
