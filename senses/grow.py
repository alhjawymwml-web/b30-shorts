"""Followers: what brings them, how fast, and what to do now. After senses/ear.py: python3 senses/grow.py -> senses/grow.json (log) + senses/grow.md. No keys, no bots, no bought followers.
Counts followers for each 1,000 views, finds the film that runs now (then its next part must come fast), and lists comments that wait for an answer."""
import datetime as D, json
from pathlib import Path

HERE = Path(__file__).resolve().parent; NOW = D.datetime.now(D.timezone.utc); load = lambda f, d: json.loads((HERE / f).read_text(encoding="utf-8")) if (HERE / f).exists() else d
when = lambda s: D.datetime.fromisoformat(s.replace("Z", "+00:00")); GOAL = 1000


def main():
    ear, log = load("ear.json", {}), load("grow.json", {"log": []}); at = ear["at"]; new = {"at": at, **{c: [x["subs"], x["views"], {v["id"]: v["view"] for v in x["last"]}] for c, x in ear["channels"].items()}}
    if not log["log"] or log["log"][-1]["at"] != at: log["log"] = (log["log"] + [new])[-400:]
    L = log["log"]; md = [f"# Followers, {when(at) + D.timedelta(hours=3):%Y-%m-%d %H:%M} Baghdad", "", "Made by `senses/grow.py`. Goal of each channel: 1,000 followers.", ""]
    for c, x in ear["channels"].items():
        a = next((r for r in L if c in r and when(at) - when(r["at"]) <= D.timedelta(days=7, hours=1)), new); days = max((when(at) - when(a["at"])).total_seconds() / 86400, 0); ds, dv = x["subs"] - a[c][0], x["views"] - a[c][1]; per = 1000 * x["subs"] / max(1, x["views"])
        md += [f"## {c}: {x['subs']} followers", "", f"- All time: {per:.1f} followers for 1,000 views. " + (f"Last {days:.1f} days: {ds:+d} followers, {dv:+,} views ({1000 * ds / max(1, dv):.1f} for 1,000)." if days > 0.5 else "The log is new, the pace comes tomorrow.")]
        if per: md.append(f"- At this rate 1,000 followers need about {(GOAL - x['subs']) / per * 1000:,.0f} more views.")
        p = next((r for r in reversed(L[:-1]) if c in r and when(at) - when(r["at"]) >= D.timedelta(hours=5)), None); run = []
        for v in x["last"]:
            h = (when(at) - when(v["at"])).total_seconds() / 3600; now = (v["view"] - p[c][2].get(v["id"], v["view"])) / max(1, (when(at) - when(p["at"])).total_seconds() / 3600) if p else v["view"] / max(1, h); run.append((now, v))
        run.sort(key=lambda q: -q[0]); mid = sorted(q[0] for q in run)[len(run) // 2] if run else 0
        if run and run[0][0] > 40 and run[0][0] > 3 * max(mid, 1): md.append(f"- **RUNS NOW: {run[0][1]['t'][:60]}**, {run[0][0]:.0f} views an hour. Make its next part within two days, say so in the first comment, answer every comment today.")
        lazy = [v for v in x["last"] if v["view"] > 300 and v["comment"] * 1000 < v["view"]]
        if lazy: md.append(f"- {len(lazy)} films with fewer than 1 comment for 1,000 views: the question at the end does not work, ask an easier one (yes/no, which one, tag somebody).")
        wait = [q["text"][:90] for q in x["comments"] if NOW - when(q["at"]) < D.timedelta(days=3) and len(q["text"]) > 3][:6]; md += [f"- Newest comments: " + " / ".join(wait)] if wait else []
        md.append("")
    (HERE / "grow.json").write_text(json.dumps(log, ensure_ascii=False) + "\n", encoding="utf-8"); (HERE / "grow.md").write_text("\n".join(md) + "\n", encoding="utf-8"); print("GROW_OK", {c: x["subs"] for c, x in ear["channels"].items()}, "log", len(L))


if __name__ == "__main__": main()
