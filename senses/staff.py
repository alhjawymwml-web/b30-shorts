"""The firm: every tool has a post, a score from its own data base and the power it has earned. Runs at the end of learn.py, writes senses/staff.md (Arabic, for the owner).

A worker made of code is not moved by praise. So the reward is power and budget (it decides alone, gets more of the free voices, machines and film days), the penalty is that nobody asks it any more until it passes an exam.
  a judge (says which is better):  70 of 100 and 20 cases = decides alone | 60 = is heard | less = suspended (a coin has 50)
  a maker (makes something):       90 of 100 = works without a check | 60 = every piece is looked at | less = in training
  hired for a task:                senses/db/staff.jsonl holds each task and whether its result was used; three used in a row = asked every time, three unused = let go
  python3 senses/staff.py hired writer yes "what it brought"     writes a task down"""
import datetime as D, json, sys
from pathlib import Path
HERE = Path(__file__).resolve().parent; ROOT = HERE.parent; F = HERE / "db" / "staff.jsonl"; DAY = (D.datetime.now(D.timezone.utc) + D.timedelta(hours=3)).strftime("%Y-%m-%d")
read = lambda p: [json.loads(l) for l in p.read_text(encoding="utf-8").splitlines() if l.strip()] if p.exists() else []
db = lambda n: read(HERE / "db" / f"{n}.jsonl")
BUILD = ("render", "floor", "farhan", "make", "film", "hero", "join", "recap", "long", "remix")


def score(w):
    """(right, cases) from the data base of the tool."""
    k = w.get("score")
    if w.get("exam"): return tuple(w["exam"])
    if k == "guesses": r = [x for x in db("guesses") if "right" in x]; return sum(x["right"] for x in r), len(r)
    if k == "art": r = [x for x in db("art") if "faults" in x][-80:]; return sum(not x["faults"] for x in r), len(r)  # without a fault, not "chosen": of two drawings of one scene only one can be chosen
    if k == "voices": r = [x for x in db("voices") if x.get("fits") is not None and x.get("natural") is not None][-60:]; return sum(x["fits"] >= 7 and x["natural"] >= 7 for x in r), len(r)
    if k == "moves": r = [x for x in db("moves") if x.get("how") == "code"]; return sum(bool(x["ok"]) for x in r), len(r)
    if k == "builds": r = [x for x in db("steps") if x["n"] in BUILD][-60:]; return sum(x["ok"] for x in r), len(r)
    if k == "trends": q = json.loads((HERE / "learned.json").read_text(encoding="utf-8")).get("school", {}).get("trend stays 2 days", {}); return (q.get("right") or 0) * q.get("checked", 0), q.get("checked", 0)
    if k == "days":  # a day counts when the film of that day really went out
        last = D.date.fromisoformat(DAY) - D.timedelta(days=1); days = [(last - D.timedelta(days=i)).isoformat() for i in range(30)]; days = [d for d in days if d >= "2026-12-25"]
        race = {x["date"] for x in json.loads((ROOT / "race/posted.json").read_text(encoding="utf-8"))["posted"]}; b = {x["at"][:10] for x in db("ours") if x["c"] == "altabiq"}; return sum(d in race for d in days) + sum(d in b for d in days), 2 * len(days)
    if k == "hired": r = [x for x in read(F) if x["id"] == w["id"]]; return sum(x["used"] for x in r), len(r)
    return 0, 0


def place(w, a, n):
    p = a / n if n else 0
    if w["kind"] == "hired":
        r = [x["used"] for x in read(F) if x["id"] == w["id"]][-3:]; return ("🆕", "ما جربناه بعد") if not r else ("⭐", "ينطلب بكل فيلم") if len(r) == 3 and all(r) else ("⛔", "انتهى عقده") if len(r) == 3 and not any(r) else ("🟡", "بالتجربة")
    if n < (20 if w["kind"] == "maker" or not w.get("exam") else 10): return ("🆕", "ينتظر أرقام") if n < 6 else ("🟡", "أرقام قليلة، نفحص وراه")
    if w["kind"] == "judge": return ("⭐", "يقرر وحده") if p >= .7 and n >= 20 else ("🟡", "نسمع رأيه بس") if p >= .6 else ("⛔", "موقوف عن هالشغلة")
    return ("⭐", "يشتغل بدون فحص كل قطعة") if p >= .9 else ("🟡", "كل قطعة تنفحص") if p >= .6 else ("🔧", "يتدرب")


def learn():
    W = json.loads((HERE / "staff.json").read_text(encoding="utf-8")); out = []
    for w in W: a, n = score(w); out.append({"id": w["id"], "right": round(a, 1), "of": n, "sign": place(w, a, n)[0], "place": place(w, a, n)[1]})
    md = [f"# الشركة، {DAY}", "", "تنكتب وحدها من `senses/staff.py`. كل موظف درجته من قاعدة بياناته، والمكافأة صلاحية وحصة أكبر من الأصوات والأجهزة وأيام النشر.", "", "| الموظف | شغله | الدرجة | مكانه |", "|---|---|---|---|"]
    for w, o in zip(W, out): md.append(f"| {w['name']} | {w['does']} | " + (f"{o['right']:g} من {o['of']}" if o["of"] else "بعد ماكو") + f" | {o['sign']} {o['place']} |")
    T = read(F)
    if T: md += ["", "## شغل الموظفين المؤقتين", ""] + [f"- {x['d']} {next(w['name'] for w in W if w['id'] == x['id'])}: {x['what']} ({'استخدمناه' if x['used'] else 'ما استخدمناه'})" for x in T[::-1][:20]]
    (HERE / "staff.md").write_text("\n".join(md) + "\n", encoding="utf-8")
    return out, ["Staff: " + ", ".join(f"{o['id']} {o['right']:g} of {o['of']} {o['sign']}" for o in out)]


if __name__ == "__main__":
    a = sys.argv[1:]
    if a[:1] == ["hired"]:
        if a[1] not in [w["id"] for w in json.loads((HERE / "staff.json").read_text(encoding="utf-8")) if w["kind"] == "hired"]: raise SystemExit("nobody hired has this name")
        F.write_text((F.read_text(encoding="utf-8") if F.exists() else "") + json.dumps({"id": a[1], "d": DAY, "used": a[2] == "yes", "what": a[3]}, ensure_ascii=False) + "\n", encoding="utf-8")
    learn(); print((HERE / "staff.md").read_text(encoding="utf-8"))
