"""Tries: one question, two kinds of film, and a verdict only when it is more than luck. Runs at the end of learn.py, by itself: a film belongs to a side by its tag (senses/tries.json).

Why: in 2,906 films of 43 Iraqi channels two films of ONE channel differ x4 by luck alone. Is something really twice as good, then after one film of each kind the better kind looks better in 68 of 100 cases,
after 3 in 74, after 10 in 83. So one film proves nothing, and how much of a film is watched is counted too, not only its views. `--power` works these numbers out again."""
import json, random, re, sys
from pathlib import Path
HERE = Path(__file__).resolve().parent; ROOT = HERE.parent
mid = lambda v: (sorted(v)[len(v) // 2] + sorted(v)[(len(v) - 1) // 2]) / 2


def luck(a, b, rounds=4000):
    """How often would pure luck give a difference this large? (ranks shuffled, both directions)"""
    al = sorted(a + b); rank = {x: (al.index(x) + len(al) - 1 - al[::-1].index(x)) / 2 for x in al}; r = [rank[x] for x in a + b]; n = len(a); m = sum(r) / len(r) * n; d = abs(sum(r[:n]) - m); g = random.Random(3); hit = 0
    for _ in range(rounds): g.shuffle(r); hit += abs(sum(r[:n]) - m) >= d - 1e-9
    return hit / rounds


def posted():
    """Every film we posted by itself: channel, tag, YouTube id, Instagram post."""
    out = []
    for c, p in (("altabiq", "b30/state.json"), ("abufarhan", "farhan/state.json")):
        s = json.loads((ROOT / p).read_text(encoding="utf-8")) if (ROOT / p).exists() else {}
        for x in s.get("log", []) + ([s["current"]] if s.get("current") else []): d = x.get("done", {}); out.append((c, x["tag"], (d.get("youtube", {}).get("link") or "")[-11:], d.get("instagram", {}).get("id")))
    for x in json.loads((ROOT / "race/posted.json").read_text(encoding="utf-8"))["posted"]: out.append(("whowins", x["theme"], (x.get("url") or "")[-11:], None))
    return out


def learn(load, at_age):
    """load: learn.load. Returns results and lines for the lessons."""
    ours = load("ours"); curve = load("stay"); insta = {}; films = posted(); res = []; les = []
    for r in load("other-platforms").values():
        w = r["n"].get("Avg. Watch Time (sec)")
        if r["on"] == "instagram" and w and r["n"].get("Views", 0) >= 100 and r["age_h"] >= 18 and r["age_h"] > insta.get(r["post"], (0,))[0]: insta[r["post"]] = (r["age_h"], w)
    for q in json.loads((HERE / "tries.json").read_text(encoding="utf-8")):
        side = {s: [f for f in films if f[0] == q["c"] and re.search(q[s + "_tag"], f[1])] for s in "ab"}; out = {"id": q["id"], "ask": q["ask"], "films": [len(side["a"]), len(side["b"])], "need": q["need"]}
        views = {s: [v for f in side[s] if f[2] in ours and (v := at_age(ours[f[2]]["v"], 48))] for s in "ab"}
        watch = {s: [x for f in side[s] if f[2] in ours and (x := (sum(curve[f[2]]["curve"]) / len(curve[f[2]]["curve"]) if q["c"] == "whowins" and f[2] in curve else insta[f[3]][1] / ours[f[2]]["s"] if f[3] in insta else None))] for s in "ab"}
        for name, m in (("views", views), ("watched", watch)):
            if m["a"] and m["b"]: out[name] = {"a": round(mid(m["a"]), 3), "b": round(mid(m["b"]), 3), "n": [len(m["a"]), len(m["b"])], "luck": round(luck(m["a"], m["b"]), 3)}
        done = {k: min(out[k]["n"]) for k in ("views", "watched") if k in out}; clear = [k for k in done if done[k] >= 5 and out[k]["luck"] <= 0.1]
        out["say"] = (" and ".join(f"{q['a'] if out[k]['a'] > out[k]['b'] else q['b']} is better in {k} (luck in {100 * out[k]['luck']:.0f} of 100)" for k in clear) if clear else "no real difference seen, take the cheaper one" if done and min(done.values()) >= q["need"] else "TOO EARLY, decide nothing by it")
        res.append(out); les.append(f"Try {q['id']}: {q['ask']} {q['a']} {out['films'][0]}, {q['b']} {out['films'][1]} films" + "".join(f"; {k} {out[k]['a']:,.2f} against {out[k]['b']:,.2f} ({out[k]['n'][0]} and {out[k]['n'][1]} films)" for k in done) + f". {out['say']}")
    return res, les


def power():
    import math
    rows = [json.loads(l) for l in (HERE / "db" / "films.jsonl").read_text(encoding="utf-8").splitlines()]; g = {}; R = random.Random(1)
    for f in rows:
        if f["v"] and f["v"][-1][1] > 0: g.setdefault(f["c"], []).append(math.log(f["v"][-1][1]))
    C = [[x - mid(v) for x in v] for v in g.values() if len(v) >= 15]; print(len(C), "channels")
    for k in (1.5, 2, 3): print(f"really x{k}: the better kind looks better after", ", ".join(f"{n} films in {sum(mid(R.sample(c, n)) + math.log(k) > mid(R.sample(c, n)) for c in R.choices(C, k=3000)) / 30:.0f} of 100" for n in (1, 3, 5, 10)))


if __name__ == "__main__":
    import learn as T
    if sys.argv[1:] == ["--power"]: power()
    else: print("\n".join(learn(T.load, T.at_age)[1]))
