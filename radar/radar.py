"""Free daily radar: how fast do our Shorts and those of other channels grow? Reads only the public feeds of YouTube, no key and no account.
In: radar/channels.txt. Out: radar/data.json (views of every video at every run) and radar/report.md (what to read).
We look for formats that grow. We never copy a video. Run by .github/workflows/radar.yml every day."""
import json, os, re, statistics as st, subprocess, sys, time, urllib.request
import xml.etree.ElementTree as ET
from concurrent.futures import ThreadPoolExecutor
from datetime import datetime, timezone, timedelta
from pathlib import Path

HERE = Path(__file__).resolve().parent
DATA, REPORT = HERE / "data.json", HERE / "report.md"
NS = {"a": "http://www.w3.org/2005/Atom", "y": "http://www.youtube.com/xml/schemas/2015", "m": "http://search.yahoo.com/mrss/"}
KEEP_DAYS = 45
KIND = {"ours_b30": "قناة الطابق الجاي", "ours_who": "Who Wins?", "more": "Who has more (balls on a scale)", "drama": "Small history dramas with balls", "long": "Long country-ball films", "flags": "Tricks with flags", "race": "Marble races",
        "planets": "One thing on every planet (Arabic)", "body": "A small thing in the body (Arabic)", "facts": "Curiosity (Arabic)", "rule": "Stories with one strange rule (Arabic)", "iraq_story": "Iraqi stories", "iraq_fun": "Iraqi comedy"}


def feed(cid):
    """The 15 newest Shorts of a channel. UUSH... is YouTube's own list of its Shorts; the normal feed is the spare one. None: YouTube is busy, ask again later."""
    err, kind, cid = "empty", "UULF" if cid.endswith("/long") else "UUSH", cid[:24]  # UULF... is the list of the long videos
    for q in ("playlist_id=" + kind + cid[2:], "channel_id=" + cid):
        for k in range(2):
            try:
                with urllib.request.urlopen(urllib.request.Request("https://www.youtube.com/feeds/videos.xml?" + q, headers={"User-Agent": "Mozilla/5.0"}), timeout=25) as r:
                    root = ET.fromstring(r.read())
                out = []
                for e in root.findall("a:entry", NS):
                    s = e.find(".//m:statistics", NS)
                    out.append({"id": e.find("y:videoId", NS).text, "title": e.find("a:title", NS).text or "", "at": e.find("a:published", NS).text, "views": int(s.get("views")) if s is not None else 0})
                if out:
                    return out
                break
            except Exception as x:
                err = f"{type(x).__name__} {getattr(x, 'code', '')}"
                if getattr(x, "code", 0) in (429, 503):
                    return None
                if getattr(x, "code", 0) == 404:
                    break
                time.sleep(2 + 3 * k)
    print("NO FEED", cid, err)
    return []


def feeds_of(cids):
    """All feeds. When YouTube is busy: a pause, then the rest again with fewer questions at a time."""
    got, left = {}, list(dict.fromkeys(cids))
    for wait, many in ((0, 6), (60, 3), (120, 2)):
        if not left:
            break
        time.sleep(wait)
        with ThreadPoolExecutor(many) as ex:
            got.update(zip(left, ex.map(feed, left)))
        left = [c for c in left if got[c] is None]
        print(f"feeds: {len(got) - len(left)} of {len(got)} answered, {len(left)} busy", flush=True)
    return [got[c] or [] for c in cids]


def at_age(v, t0, h):
    """Views at the age of h hours, between two measured points. None when it was not measured near that age."""
    p = [(0.0, 0)] + [((t - t0) / 3600, n) for t, n in v]
    for (a, x), (b, y) in zip(p, p[1:]):
        if a <= h <= b and b - a <= 30:
            return x + (y - x) * (h - a) / max(b - a, 1e-6)
    return None


def main():
    now = time.time()
    chans = [l.split(None, 2) for l in (HERE / "channels.txt").read_text(encoding="utf-8").splitlines() if l.strip() and l[0] != "#"]
    old = json.loads(DATA.read_text(encoding="utf-8")) if DATA.exists() else {}
    feeds = feeds_of([c[1] + ("/long" if c[0] == "long" else "") for c in chans])
    missing = [c[2].strip() for c, f in zip(chans, feeds) if not f]
    if len(missing) > len(chans) / 2:
        sys.exit(f"YouTube gave no feed for {len(missing)} of {len(chans)} channels: nothing saved")
    for (g, cid, name), f in zip(chans, feeds):
        for e in f:
            o = old.setdefault(e["id"], {"c": cid, "t": e["title"][:110], "p": int(datetime.fromisoformat(e["at"]).timestamp()), "v": []})
            o["t"] = e["title"][:110]
            if not o["v"] or now - o["v"][-1][0] > 3600 * 3:
                o["v"].append([int(now), e["views"]])
            else:
                o["v"][-1] = [int(now), e["views"]]
    ours = {c[1] for c in chans if c[0].startswith("ours")}
    old = {i: o for i, o in old.items() if o["c"] in ours or now - o["p"] < KEEP_DAYS * 86400 or now - o["v"][-1][0] < 3 * 86400}
    DATA.write_text("{\n" + ",\n".join(json.dumps(i) + ": " + json.dumps(o, ensure_ascii=False, separators=(",", ":")) for i, o in sorted(old.items())) + "\n}\n", encoding="utf-8")

    by = {}
    for i, o in old.items():
        by.setdefault(o["c"], []).append((i, o))
    n = lambda x: f"{x / 1e6:.1f}M" if x >= 1e6 else f"{x / 1e3:.0f}K" if x >= 1e4 else f"{x / 1e3:.1f}K" if x >= 1e3 else str(int(x))
    clean = lambda t: re.sub(r"[|\[\]]", " ", t)[:70].strip()
    link = lambda i, t: f"[{clean(t)}](https://www.youtube.com/shorts/{i})"
    L = [f"# Radar, {datetime.fromtimestamp(now, timezone(timedelta(hours=3))):%Y-%m-%d %H:%M} Baghdad", "", "Made by `radar/radar.py` from public YouTube feeds. Do not edit. Growth is views per hour since the last run.", ""]
    if missing:
        L += ["No feed today: " + ", ".join(missing), ""]

    def speed(o):
        v = o["v"]
        if len(v) > 1:
            return (v[-1][1] - v[-2][1]) / max((v[-1][0] - v[-2][0]) / 3600, 0.1)
        return v[-1][1] / max((v[-1][0] - o["p"]) / 3600, 1)
    for g, cid, name in chans:
        if not g.startswith("ours"):
            continue
        rows = sorted(by.get(cid, []), key=lambda x: -x[1]["p"])
        L += [f"## Ours: {name}", "", "| Video | Age | Views | An hour | At 24 h | At 48 h |", "|---|---|---|---|---|---|"]
        for i, o in rows[:20]:
            a, b = (at_age(o["v"], o["p"], h) for h in (24, 48))
            L.append(f"| {link(i, o['t'])} | {(now - o['p']) / 3600:.0f} h | {o['v'][-1][1]:,} | {speed(o):.0f} | {n(a) if a is not None else '-'} | {n(b) if b is not None else '-'} |")
        L.append("")
    L += ["## Which format grows? (Shorts of the last 14 days, seen after at least 24 hours)", "", "| Format | Channels | Shorts | Middle | Over 100K | Over 1M | Best channel by its middle |", "|---|---|---|---|---|---|---|"]
    med, fmt = {}, []
    for g, cid, name in chans:
        ripe = [o["v"][-1][1] for _, o in by.get(cid, []) if o["v"][-1][0] - o["p"] > 86400]
        med[cid] = st.median(ripe) if len(ripe) >= 3 else None
    for g in dict.fromkeys(c[0] for c in chans):
        cs = [c for c in chans if c[0] == g]
        vs = [o["v"][-1][1] for c in cs for _, o in by.get(c[1], []) if now - o["p"] < 14 * 86400 and o["v"][-1][0] - o["p"] > 86400]
        if vs:
            best = max(cs, key=lambda c: med[c[1]] or 0)
            fmt.append((st.median(vs), f"| {KIND.get(g, g)} | {len(cs)} | {len(vs)} | {n(st.median(vs))} | {100 * sum(v >= 1e5 for v in vs) / len(vs):.0f}% | {100 * sum(v >= 1e6 for v in vs) / len(vs):.0f}% | {best[2].strip()} ({n(med[best[1]] or 0)}) |"))
    L += [r for _, r in sorted(fmt, key=lambda x: -x[0])] + [""]
    hot = []
    for g, cid, name in chans:
        for i, o in by.get(cid, []):
            age = (now - o["p"]) / 3600
            if cid not in ours and age < 14 * 24 and med[cid] and o["v"][-1][1] >= 20000:
                hot.append((o["v"][-1][1] / max(med[cid], 1), speed(o), g, name.strip(), i, o, age))
    L += ["## Hits against the channel's own middle (last 14 days)", "", "| Times | Views | An hour | Age | Format | Channel | Video |", "|---|---|---|---|---|---|---|"]
    L += [f"| {r:.1f}x | {n(o['v'][-1][1])} | {n(s)} | {a / 24:.0f} d | {g} | {c} | {link(i, o['t'])} |" for r, s, g, c, i, o, a in sorted(hot, key=lambda x: -x[0])[:25]] + [""]
    L += ["## Fastest now (new videos, last 72 hours)", "", "| An hour | Views | Age | Format | Channel | Video |", "|---|---|---|---|---|---|"]
    L += [f"| {n(s)} | {n(o['v'][-1][1])} | {a:.0f} h | {g} | {c} | {link(i, o['t'])} |" for r, s, g, c, i, o, a in sorted([h for h in hot if h[6] < 72], key=lambda x: -x[1])[:20]] + [""]
    REPORT.write_text("\n".join(L), encoding="utf-8")
    print("\n".join(L))
    if os.environ.get("DRY"):
        return
    run = lambda *a: subprocess.run(a, check=False).returncode == 0
    run("git", "config", "user.name", "b30-bot"); run("git", "config", "user.email", "b30-bot@users.noreply.github.com")
    run("git", "add", str(DATA), str(REPORT)); run("git", "commit", "-q", "-m", "Radar: numbers of the day")
    for _ in range(5):
        if run("git", "pull", "-q", "--rebase", "--autostash", "origin", "main") and run("git", "push", "-q", "origin", "HEAD:main"):
            return print("RADAR_OK", len(old), "videos")
        time.sleep(4)
    sys.exit("the radar was not saved")


if __name__ == "__main__":
    main()
