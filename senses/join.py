"""Two of us saved at the same minute: joins the data bases line by line (id by id) and makes the made files again. Run inside a git merge that stopped: python3 senses/join.py
For every id: the side that changed it wins; both changed it -> the longer line (more points, more words). Nothing is lost. Any other file in conflict stops it (exit 1)."""
import json, subprocess, sys
from pathlib import Path
MADE = "senses/asks.md senses/learned.json senses/learned.md senses/mind.md senses/staff.md senses/board.md senses/board.json senses/trends.md senses/trends.json senses/eye.md senses/people.md senses/grow.md".split()


def git(*a): return subprocess.run(["git", *a], capture_output=True, text=True)


def rows(stage, f): return {json.loads(x)["id"]: x for x in git("show", f":{stage}:{f}").stdout.splitlines() if x.strip()}


bad = []
for f in git("diff", "--name-only", "--diff-filter=U").stdout.split():
    if f.startswith("senses/db/") and f.endswith(".jsonl"):
        base, a, b = (rows(k, f) for k in (1, 2, 3)); out = {}
        for k in {**a, **b}:
            x, y, z = a.get(k), b.get(k), base.get(k); out[k] = y if x is None or x == z else x if y is None or y == z else max(x, y, key=len)
        Path(f).write_text("".join(out[k] + "\n" for k in sorted(out)), encoding="utf-8"); print("JOINED", f, len(a), len(b), "->", len(out))
    elif f in MADE or (f.startswith("senses/") and f.count("/") == 1 and f.endswith((".md", ".json")) and f not in ("senses/plan.json", "senses/system.md", "senses/brain.md")): git("checkout", "--theirs", "--", f)
    else: bad.append(f)
if bad: print("CONFLICT, mend by hand:", *bad); sys.exit(1)
for t in ("learn", "asks", "board"): subprocess.run([sys.executable, f"senses/{t}.py"], stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL)
