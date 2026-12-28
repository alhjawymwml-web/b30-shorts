"""The manager's own eye, tested: two films of the same small Iraqi channel, one had at least five times the views of the other. Which one? The numbers are shown only after the answer.

  python3 senses/guess.py ask 20                         prints pairs without numbers (written down in db/guesses.jsonl as open)
  python3 senses/guess.py answer ABBA.. "the rule I used"   checks, counts, shows what was right
Every pair is asked once. Under 30 answers the count means little."""
import json, random, sys
from pathlib import Path
DB = Path(__file__).resolve().parent / "db"; F = DB / "guesses.jsonl"
rd = lambda p: [json.loads(l) for l in p.read_text(encoding="utf-8").splitlines() if l.strip()] if p.exists() else []
wr = lambda r: F.write_text("".join(json.dumps(x, ensure_ascii=False, separators=(",", ":")) + "\n" for x in r), encoding="utf-8")


def ask(n):
    old = rd(F)
    if any("right" not in x for x in old): raise SystemExit("answer the open pairs first")
    used = {i for x in old for i in (x["A"], x["B"])}; g = {}
    for f in rd(DB / "films.jsonl"):
        if f["v"] and f["v"][-1][0] >= 72 and f["v"][-1][1] >= 50 and f["id"] not in used and len(f["t"].strip()) > 14: g.setdefault(f["c"], []).append(f)
    R = random.Random(len(old) + 11); C = [c for c in g if len(g[c]) >= 10]; new = []
    for _ in range(4000):
        if len(new) == n: break
        a, b = R.sample(g[R.choice(C)], 2); x, y = a["v"][-1][1], b["v"][-1][1]
        if max(x, y) < 5 * min(x, y) or {a["id"], b["id"]} & used: continue
        used |= {a["id"], b["id"]}; new.append({"A": a["id"], "B": b["id"], "win": "A" if x > y else "B"}); say = lambda f: f"{f['s']}s {f['h']}h | " + f["t"].replace("\n", " ")[:120]
        print(f"{len(new)}. A) {say(a)}\n   B) {say(b)}")
    wr(old + new)


def answer(s, rule):
    rows = rd(F); op = [x for x in rows if "right" not in x]
    if len(s) != len(op): raise SystemExit(f"{len(op)} answers needed")
    for x, q in zip(op, s.upper()): x["said"], x["right"], x["rule"] = q, q == x["win"], rule
    wr(rows); print("right:", sum(x["right"] for x in op), "of", len(op), "| wrong ones:", [i + 1 for i, x in enumerate(op) if not x["right"]]); done = [x for x in rows if "right" in x]; print("all time:", sum(x["right"] for x in done), "of", len(done), "(coin: half)")


if __name__ == "__main__":
    a = sys.argv[1:]
    if a[:1] == ["ask"]: ask(int(a[1]))
    elif a[:1] == ["answer"]: answer(a[1], a[2] if len(a) > 2 else "")
    else: print(__doc__)
