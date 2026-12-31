"""The 90 days (1-1 to 31-3-2027): what was promised for this week, what really went out, the next gate, the dated steps that are late.
python3 senses/ninety.py            prints it (board.py calls it too)
python3 senses/ninety.py week       Thursday: writes the row of this week into senses/db/ninety.jsonl, for the owner's report
python3 senses/ninety.py done DAY "proof"     a dated step is finished
Promises stand in senses/plan.json (days90), the plan in words in senses/plan90.md. Weeks run Friday to Thursday."""
import datetime as D, json, sys
from pathlib import Path
HERE = Path(__file__).resolve().parent; NOW = D.datetime.now(D.timezone.utc) + D.timedelta(hours=3); DAY = NOW.date(); d = D.date.fromisoformat
rows = lambda f: [json.loads(l) for l in (HERE / "db" / f).read_text(encoding="utf-8").splitlines() if l.strip()] if (HERE / "db" / f).exists() else []
local = lambda t: (D.datetime.fromisoformat(t[:19]) + D.timedelta(hours=3)).date()


def films():
    """Our films with the best number of any platform we can read."""
    out = [{"c": x["c"], "day": local(x["at"]), "long": x["s"] >= 180, "v": x["v"][-1][1], "t": x["t"], "on": "youtube"} for x in rows("ours.jsonl")]
    best = {}
    for c, f in (("altabiq", "b30/stats.json"), ("abufarhan", "farhan/stats.json")):
        for x in json.loads((HERE.parent / f).read_text(encoding="utf-8")) if (HERE.parent / f).exists() else []:
            if x["on"] == "youtube" or not x.get("title"): continue  # YouTube is counted from ours.jsonl
            b = best.setdefault((x["on"], x["id"]), {"c": c, "day": D.date(2026, 12, 31), "long": False, "v": 0, "t": x["title"], "on": x["on"]}); b["v"] = max(b["v"], x["n"].get("Views") or x["n"].get("Video Views") or 0)
            if x.get("read"): b["day"] = (D.datetime.fromisoformat(x["read"][:19]) + D.timedelta(hours=3 - x["age_h"])).date()
    out += best.values()
    return out


def state():
    P = json.loads((HERE / "plan.json").read_text(encoding="utf-8"))["days90"]; F = films(); a, z = d(P["from"]), d(P["to"]); n = (DAY - a).days // 7; s = a + D.timedelta(days=7 * n); e = min(s + D.timedelta(days=6), z)
    yt = [f for f in F if f["on"] == "youtube" and s <= f["day"] <= e]; got = {c: sum(f["c"] == c and not f["long"] for f in yt) for c in ("abufarhan", "whowins", "altabiq")}; got["long"] = sum(f["long"] for f in yt)
    want = {c: k for c, k in P["week"].items() if e >= d(P.get("week_from", {}).get(c, P["from"]))}
    G = []
    for g in P["gates"]:
        f = [x for x in F if x["c"] in g["c"] and x["day"] >= d(g.get("from", P["from"]))]
        if g.get("views"): now = f"{sum(x['v'] >= g['views'] for x in f)} of {g['films']} (best {max((x['v'] for x in f), default=0):,})"; ok = sum(x["v"] >= g["views"] for x in f) >= g["films"]
        elif g.get("middle"): v = sorted(x["v"] for x in sorted((x for x in f if x["on"] == "youtube"), key=lambda x: x["day"])[-10:]); now = f"middle {v[len(v) // 2] if v else 0:,} of {g['middle']:,}"; ok = bool(v) and v[len(v) // 2] >= g["middle"]
        else: now = f"{g['ready']} wanted, count them on the board"; ok = None
        G.append({**g, "now": now, "ok": ok})
    return {"week": n + 1, "from": s.isoformat(), "to": e.isoformat(), "want": want, "got": got, "gates": G, "late": [t for t in P["todo"] if not t["done"] and d(t["day"]) <= DAY], "next": next((t for t in P["todo"] if not t["done"] and d(t["day"]) > DAY), None)}


def show():
    if not d("2027-01-01") <= DAY <= d("2027-04-01"): return
    S = state(); print(f"PLAN90 week {S['week']} of 13 ({S['from'][5:]} to {S['to'][5:]}), out of promised:", ", ".join(f"{c} {S['got'][c]} of {k}" for c, k in S["want"].items()))
    g = next((g for g in S["gates"] if d(g["day"]) >= DAY), None); g and print("PLAN90 next gate", g["day"], g["goal"], "| now", g["now"], "| else:", g["else"])
    for g in S["gates"]:
        if d(g["day"]) < DAY and not g.get("told"): print("PLAN90 GATE PASSED", g["day"], g["goal"], "| now", g["now"], "| reached" if g["ok"] else f"| NOT reached: {g['else']}", '| told the owner? then "told": the day in plan.json')
    for t in S["late"]: print("PLAN90", "TODAY" if t["day"] == DAY.isoformat() else "LATE", t["day"], t["what"])
    if S["next"] and not S["late"]: print("PLAN90 next step", S["next"]["day"], S["next"]["what"])


if __name__ == "__main__":
    if sys.argv[1:2] == ["done"]:
        p = HERE / "plan.json"; L = p.read_text(encoding="utf-8").split("\n"); i = next(i for i, x in enumerate(L) if x.startswith(' "days90": ')); P = json.loads(L[i][len(' "days90": '):].rstrip(",")); t = next(t for t in P["todo"] if t["day"] == sys.argv[2] and not t["done"]); t["done"] = f"{DAY} {sys.argv[3]}"; L[i] = ' "days90": ' + json.dumps(P, ensure_ascii=False) + ","; p.write_text("\n".join(L), encoding="utf-8")
    if sys.argv[1:2] == ["week"]:
        S = state(); f = HERE / "db/ninety.jsonl"; A = [r for r in rows("ninety.jsonl") if r["week"] != S["week"]] + [{"week": S["week"], "to": S["to"], "want": S["want"], "got": S["got"], "late": [t["what"] for t in S["late"]], "gate": {g["day"]: g["now"] for g in S["gates"]}}]
        f.write_text("".join(json.dumps(r, ensure_ascii=False) + "\n" for r in A), encoding="utf-8")
    show()
