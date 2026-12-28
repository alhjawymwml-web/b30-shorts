"""Everything the owner ever asked for, and what became of it. CLAUDE.md loads senses/asks.md by itself in every session, so nobody has to remember or remind.

  asks.py add '{"ask": .., "kind": "task|rule|question", "due": "YYYY-MM-DD"}'   in the same turn in which the owner says it
  asks.py done ID "proof"     only with something that can be opened: a file, a release, a link, a number
  asks.py move ID YYYY-MM-DD "why"     a new day is a broken promise: the owner is told the same hour
  asks.py no ID "why"         decided against it, and the owner was told
  asks.py new                 owner messages of this session's own log that nobody has written down yet
  asks.py about WORD | asks.py (writes asks.md, shows what is late)

Public repository: short words of our own, no names, no addresses, no keys."""
import datetime as D, glob, json, re, sys
from pathlib import Path
HERE = Path(__file__).resolve().parent; DB = HERE / "db/asks.jsonl"; NOW = D.datetime.now(D.timezone.utc) + D.timedelta(hours=3); DAY = NOW.strftime("%Y-%m-%d")
load = lambda: [json.loads(l) for l in DB.read_text(encoding="utf-8").splitlines() if l.strip()]
def save(A): DB.write_text("".join(json.dumps(a, ensure_ascii=False) + "\n" for a in A), encoding="utf-8"); (HERE / "asks.md").write_text(page(A), encoding="utf-8")


def page(A):
    o = sorted((a for a in A if a["state"] == "open"), key=lambda a: a["due"]); r = [a for a in A if a["state"] == "rule"]; n = lambda s: sum(a["state"] == s for a in A)
    L = ["# What the owner asked for (loaded in every session, made by senses/asks.py)", "", f"{len(A)} asks since 2026-12-25: {n('done')} done with proof, {len(o)} still owed, {len(r)} standing rules, {n('no')} decided against, {n('old')} replaced by a later wish. He must never have to remind: read this before answering, write a new ask down in the same turn, look back into `senses/db/asks.jsonl` before saying that something is done.", "", "## Still owed, nearest day first"]
    L += [f"- **{a['due']}** `{a['id']}` {a['ask']} | now: {a.get('now', '')}" for a in o] + ["", "## Standing rules (every day, no end)"] + [f"- {a['ask']}" for a in r]
    return "\n".join(L) + "\n"


def said():
    """Messages of the owner in the log of this machine that are newer than the last one written down (senses/db/asks-seen.txt)."""
    f = HERE / "db/asks-seen.txt"; seen = f.read_text().strip() if f.exists() else ""; out = {}
    for p in glob.glob("/root/.claude/projects/-home-user-b30-shorts/*.jsonl"):
        for l in open(p, encoding="utf-8"):
            m = re.search(r'"timestamp":"([^"]+)"', l)
            if not m or m.group(1) <= seen or not re.search(r'"type":"(user|queue-operation)"', l): continue
            d = json.loads(l); c = d.get("content") if d.get("type") == "queue-operation" else d.get("message", {}).get("content") if d.get("type") == "user" and not d.get("isMeta") and not d.get("isCompactSummary") else ""
            t = c if isinstance(c, str) else "\n".join(x.get("text", "") for x in c or [] if isinstance(x, dict) and x.get("type") == "text"); t = re.sub(r"<system-reminder.*?</system-reminder[^>]*>", "", t, flags=re.S).strip()
            if re.search("[\u0600-\u06ff]", t) and not t.startswith(("<", "This session", "[")): out.setdefault(t[:300], m.group(1))
    return sorted((v, k) for k, v in out.items())


if __name__ == "__main__":
    v = sys.argv[1:] or ["show"]; A = load(); by = {a["id"]: a for a in A}
    if v[0] == "add":
        x = json.loads(v[1]); x = {"id": x.get("id") or f"a{len(A) + 1:03d}", "day": x.get("day", DAY), "ask": x["ask"], "state": "rule" if x.get("kind") == "rule" else "open", "due": x.get("due", DAY), "now": x.get("now", "written down")}
        assert x["id"] not in by, "this id exists"; A.append(x); print("OWED", x["id"], x["due"])
    elif v[0] == "done": by[v[1]].update(state="done", proof=v[2], closed=DAY); print("DONE", v[1])
    elif v[0] == "no": by[v[1]].update(state="no", why=v[2], closed=DAY)
    elif v[0] == "move": a = by[v[1]]; a.setdefault("moved", []).append([a["due"], v[3]]); a["due"] = v[2]; print("MOVED: tell the owner in this hour")
    elif v[0] == "about": [print(a["state"].upper(), a["day"], a["id"], a["ask"], "|", a.get("proof") or a.get("why") or a.get("now", "")) for a in A if v[1].lower() in json.dumps(a, ensure_ascii=False).lower()]
    elif v[0] in ("new", "seen"):
        N = said(); [print(t[5:16], "|", s.replace("\n", " / ")[:300]) for t, s in N]
        if v[0] == "seen" and N: (HERE / "db/asks-seen.txt").write_text(N[-1][0] + "\n")
    save(A)
    if v[0] == "show":
        for a in sorted(A, key=lambda a: a.get("due", "")):
            if a["state"] == "open" and a["due"] <= DAY: print("OWED" if a["due"] == DAY else "OWED LATE", a["due"], a["id"], a["ask"], "|", a.get("now", ""))
        n = len(said()); n and print("NOT WRITTEN DOWN:", n, "new messages of the owner: python3 senses/asks.py new, add what he asks, then: asks.py seen")
