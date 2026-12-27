"""How long people stay: at every second of a film, how many of 100 viewers still watch. Data base: senses/db/stay.jsonl (only grows).

  python3 senses/stay.py                 in the cloud: reads Who Wins? through Zernio (key ZERNIO_API_KEY), then the report
  python3 senses/stay.py --add FILE      adds curves read elsewhere: {"YOUTUBEID": [100 numbers]} (channel 1 comes this way)
  python3 senses/stay.py --report        only the report

A number above 100 at the start means that people watched the start again (a loop). A fall right after it is partly these second views ending."""
import json, os, sys, time, urllib.error, urllib.parse, urllib.request
from pathlib import Path
DB = Path(__file__).resolve().parent / "db"; F = DB / "stay.jsonl"; WHO = "UCKcA8PkB3xUHkvoJ29kV42Q"


def rows(p): return {r["id"]: r for r in map(json.loads, p.read_text(encoding="utf-8").splitlines())} if p.exists() else {}


def call(path):
    q = urllib.request.Request("https://zernio.com/api/v1" + path, headers={"Authorization": "Bearer " + os.environ["ZERNIO_API_KEY"], "User-Agent": "b30-shorts"})
    try:
        with urllib.request.urlopen(q, timeout=90) as r: return r.status, json.loads(r.read())
    except urllib.error.HTTPError as e:
        b = e.read().decode("utf-8", "replace")
        try: return e.code, json.loads(b)
        except ValueError: return e.code, {"error": b[:200]}


def numbers(d):
    """The curve wherever it stands in the answer: a list of points with the watch ratio."""
    if isinstance(d, list) and len(d) >= 20 and isinstance(d[0], dict):
        k = next((k for k in d[0] if "watchratio" in k.lower().replace("_", "")), None)
        if k: return [round(float(x[k]), 4) for x in d]
    for v in d.values() if isinstance(d, dict) else d if isinstance(d, list) else ():
        if isinstance(v, (dict, list)) and (n := numbers(v)): return n
    return []


def add(S, i, curve):
    if len(curve) >= 20: S[i] = {"id": i, "read": time.strftime("%Y-%m-%d", time.gmtime()), "curve": curve}


def cloud(S, ours):
    c, d = call("/accounts?platform=youtube"); acc = [a["_id"] for a in d.get("accounts", []) if WHO in json.dumps(a)] if c == 200 else []
    if not acc: return print("Zernio: account not found", c)
    for i in [k for k, r in ours.items() if r["c"] == "whowins"]:
        c, d = call(f"/analytics/youtube/video-retention?accountId={acc[0]}&videoId={i}&toDate={time.strftime('%Y-%m-%d', time.gmtime())}"); n = numbers(d) if c == 200 else []
        print("Zernio", i, "HTTP", c, len(n), "points", "" if n else json.dumps({k: d[k] for k in list(d)[:6] if k in ("error", "code", "message", "note", "type")})[:300]); add(S, i, n)
        if c in (401, 402, 403): break


def report(S, ours):
    out = []
    for i, r in S.items():
        o = ours.get(i, {}); s = o.get("s") or 30; c = r["curve"]; n = len(c); at = lambda t: c[min(n - 1, int(t / s * n))]; w = max(1, round(n / s))
        falls = sorted(((at(t) - at(t + 1), t) for t in range(1, s - 1)), reverse=True); top = []
        for x, t in falls:
            if all(abs(t - q) > 2 for _, q in top): top.append((x, t))
            if len(top) == 2: break
        out.append({"id": i, "c": o.get("c"), "t": o.get("t", ""), "s": s, "start": c[0], "s3": at(3), "half": at(s / 2), "end": at(s - 1), "mean": sum(c) / n, "falls": [[t, round(x, 3)] for x, t in top]})
    return sorted(out, key=lambda x: -x["mean"])


if __name__ == "__main__":
    S, ours = rows(F), rows(DB / "ours.jsonl"); old = len(S)
    if "--add" in sys.argv:
        for i, c in json.loads(Path(sys.argv[sys.argv.index("--add") + 1]).read_text()).items(): add(S, i, c)
    elif "--report" not in sys.argv and os.environ.get("ZERNIO_API_KEY"): cloud(S, ours)
    assert len(S) >= old
    if S and "--report" not in sys.argv: F.write_text("".join(json.dumps(S[k], ensure_ascii=False, separators=(",", ":")) + "\n" for k in sorted(S)), encoding="utf-8")
    for x in report(S, ours): print(f"{x['c']} {x['id']} {x['s']} s: watched {100 * x['mean']:.0f}%, start {100 * x['start']:.0f}, at 3 s {100 * x['s3']:.0f}, middle {100 * x['half']:.0f}, end {100 * x['end']:.0f}; biggest falls at " + ", ".join(f"{t}-{t + 1} s (-{100 * v:.0f})" for t, v in x["falls"]) + f" | {x['t'][:45]}")
