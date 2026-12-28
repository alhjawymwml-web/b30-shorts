"""The workshop: learns from everything we draw, move and produce, and helps with the next film. Its data bases (senses/db: art, moves, steps) only grow; senses/learn.py runs it three times a day.

  python3 studio/studio.py collect            every drawing, every moved clip and every machine run into the data bases
  python3 studio/studio.py lessons            what it knows now
  python3 studio/studio.py before draw/f07.json   before drawing: what we already have, what will go wrong, how long it takes
  python3 studio/studio.py look TAG DIR       the eye: marks new pictures and names their faults (needs GEMINI_API_KEY) -> DIR/eye.json
How it learns: a fault that comes back (studio/faults.txt, seen by eye) puts a sentence into the next prompt; the sentence stays only while it helps. The marks of the eye are written down before I choose and are checked against my choice."""
import collections, json, math, os, re, statistics as st, subprocess, sys
from concurrent.futures import ThreadPoolExecutor
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent; REPO = "repos/" + os.environ.get("GITHUB_REPOSITORY", "alhjawymwml-web/b30-shorts"); sys.path.insert(0, str(ROOT / "senses")); sys.path.insert(0, str(ROOT / "radar"))
CURE = {"moustache lost": "The big grey moustache is complete and clearly visible under the nose, also above an open mouth.", "wrong moustache": "The young man is clean-shaven: no moustache and no beard at all.", "missing hand": "Every sleeve ends in one complete hand with five fingers.", "weak face": "The feeling is extreme and clear at first sight, much stronger than in real life.",
        "wrong thing": "The thing in the hand has exactly the described shape, nothing is added to it.", "double part": "One single head with one single cap, nothing is doubled.", "broken body": "The body is complete, with clean edges behind the table.", "extra person": "Nobody else is in the picture."}
HAS = {"moustache lost": r"big grey moustache", "wrong moustache": r"young|nephew|customer", "missing hand": r"\bhands?\b|finger|fist|holds", "weak face": r"explod|scream|shout|furious|angry|crying", "wrong thing": r"\bholds?\b|holding|glass|\bcup\b", "double part": r"close-up", "broken body": r"counter|table", "extra person": r"alone"}


def gh(path, raw=False):
    r = subprocess.run(["gh", "api", f"{REPO}/{path}", *(["-H", "Accept: application/octet-stream"] if raw == "bytes" else ["-H", "Accept: application/vnd.github.raw+json"] if raw else [])], capture_output=True, timeout=90)
    if r.returncode: return None
    return r.stdout if raw == "bytes" else r.stdout.decode("utf-8", "replace") if raw else json.loads(r.stdout or b"null")


def runs(flow, pages=1): return [r for p in range(1, pages + 1) for r in (gh(f"actions/workflows/{flow}.yml/runs?per_page=100&page={p}") or {}).get("workflow_runs", [])]


def secs(run, word):
    """NAME -> seconds from the logs of a finished run: lines "DREW out/x.png 512 s", "MOVED x.mp4 63 s"."""
    j = (gh(f"actions/runs/{run}/jobs?per_page=100") or {}).get("jobs", []); out = {}
    for t in ThreadPoolExecutor(8).map(lambda x: gh(f"actions/jobs/{x['id']}/logs", True) or "", [x for x in j if x["status"] == "completed"]):
        for m in re.finditer(word + r" \S*?([\w.-]+\.(?:png|mp4)) (\d+) s", t): out[m[1]] = int(m[2])
    return out


def chosen():
    """What the episodes use now: (episode, shot) -> picture and clip."""
    c = {}
    for f in sorted((ROOT / "draw").glob("f[0-9][0-9].json")):
        e = json.loads(f.read_text(encoding="utf-8"))
        for s in e["shots"]: c[(e["id"], s["n"])] = (s.get("pic"), s.get("clip"))
    return c


def feats(p):
    q = p.lower(); return [k for k, r in {"close-up": r"close-up", "strong feeling": HAS["weak face"], "something in the hand": HAS["wrong thing"], "talk of hands": HAS["missing hand"], "long text": r"(?s)^.{1100,}"}.items() if re.search(r, q)]


def collect(load, save):
    A, M, T, C = load("art"), load("moves"), load("steps"), chosen(); new = {}
    for r in runs("draw"):
        n = r["run_number"]; tag = f"draw-{n}"
        if r["status"] != "completed" or any(x["run"] == n for x in A.values()): continue
        rel = gh(f"releases/tags/{tag}"); jobs = gh(f"contents/draw/jobs.json?ref={r['head_sha']}", True)
        if not rel or not jobs: continue
        J, S = {j["id"]: j for j in json.loads(jobs)}, secs(r["id"], "DREW"); E = next((json.loads(gh(f"releases/assets/{a['id']}", "bytes")) for a in rel["assets"] if a["name"] == "eye.json"), {})
        for a in rel["assets"]:
            m = re.fullmatch(r"(.+)-(\d+)\.png", a["name"]); j = J.get(m[1]) if m else None
            if not j: continue
            q = re.fullmatch(r"([a-z]\d\d)-(\d\d)", m[1]); k = f"{tag}/{a['name']}"
            A[k] = {"id": k, "run": n, "d": r["created_at"][:10], "ep": q[1] if q else None, "shot": int(q[2]) if q else None, "seed": int(m[2]), "model": j["model"], "px": j.get("w", 720) * j.get("h", 1280), "refs": len(j.get("refs", [])), "secs": S.get(a["name"]), "feats": feats(j["prompt"]), "cure": j.get("cure", []), "prompt": j["prompt"][-700:], **({"eye": E[a["name"]]} if a["name"] in E else {})}
    seen = {}
    for l in (ROOT / "studio/faults.txt").read_text(encoding="utf-8").splitlines():
        if l and l[0] != "#": k, f = l.split(" ", 1); seen[k] = [] if f.strip() == "ok" else [x.strip() for x in f.split(",")]
    last = collections.defaultdict(int)
    for x in A.values(): last[(x["ep"], x["shot"])] = max(last[(x["ep"], x["shot"])], x["run"])
    for k, x in A.items():
        if k in seen: x["faults"] = seen[k]
        p = C.get((x["ep"], x["shot"]), (None,))[0]
        if p: x["used"] = "yes" if p == k else "fixed" if p.startswith("draw/pic") and x["run"] == last[(x["ep"], x["shot"])] else "no"
    for r in runs("move"):
        n = r["run_number"]
        if r["status"] != "completed" or f"run {n}" in M: continue
        rel, jobs = gh(f"releases/tags/move-{n}"), gh(f"contents/draw/clips.json?ref={r['head_sha']}", True); J = json.loads(jobs) if jobs else []; got = {a["name"] for a in (rel or {}).get("assets", [])}
        M[f"run {n}"] = {"id": f"run {n}", "run": n, "d": r["created_at"][:10], "asked": len(J), "got": sum(j["id"] + ".mp4" in got for j in J)}
        for j in J: k = f"move-{n}/{j['id']}.mp4"; M[k] = {"id": k, "run": n, "how": "model", "len": round(j["to"] - j["from"], 2) if "to" in j else None, "ok": j["id"] + ".mp4" in got}
    for r in runs("make"):  # films of the one button: which shots moved by themselves, which stayed still
        k = f"make {r['run_number']}"
        if r["status"] != "completed" or k in M: continue
        line = (gh(f"contents/studio/make.txt?ref={r['head_sha']}", True) or "").split(); rel = gh(f"releases/tags/{line[2]}") if len(line) > 2 else None; d = next((json.loads(gh(f"releases/assets/{a['id']}", "bytes")) for a in (rel or {}).get("assets", []) if a["name"] == "made.json"), None)
        M[k] = {"id": k, "d": r["created_at"][:10], "film": line[2] if len(line) > 2 else None, "gate": "PASS" in (d or {}).get("gate", ""), "secs": (d or {}).get("steps")}
        for n, how in (d or {}).get("shots", {}).items(): M[f"{line[2]}/{n}"] = {"id": f"{line[2]}/{n}", "how": "code" if how == "code" else how, "ok": how != "still"}
    for (e, n), (p, c) in C.items():
        if not c: continue
        if c.startswith("draw/pic"): M[c] = {"id": c, "how": "code", "ok": True, "used": True}
        elif c in M: M[c]["used"] = True
    for r in [q for p in range(1, 11 if len(T) < 200 else 3) for q in (gh(f"actions/runs?per_page=100&page={p}") or {}).get("workflow_runs", [])]:
        if r["status"] == "completed" and r["conclusion"] in ("success", "failure"):
            s = lambda t: sum(a * int(b) for a, b in zip((86400, 3600, 60, 1), (t[8:10], t[11:13], t[14:16], t[17:19]))); m = (s(r["updated_at"]) - s(r["run_started_at"])) / 60
            if 0 <= m < 400: T[str(r["id"])] = {"id": str(r["id"]), "n": r["name"], "at": r["created_at"][:16], "min": round(m, 1), "ok": r["conclusion"] == "success"}
    for name, x in (("art", A), ("moves", M), ("steps", T)): new[name] = save(name, x)
    return new


def rate(rows, bad): return (sum(bad(x) for x in rows) / len(rows), len(rows)) if rows else (0, 0)


def known(A):
    """Faults: how often, with and without the sentence against it, and whether the sentence goes into the next prompt."""
    J = [x for x in A.values() if "faults" in x]; out = {}
    for f, cure in CURE.items():
        fit = [x for x in J if re.search(HAS[f], x["prompt"], re.I)]; a, b = [x for x in fit if f not in x.get("cure", [])], [x for x in fit if f in x.get("cure", [])]; hit = lambda x: f in x["faults"]
        (ra, na), (rb, nb) = rate(a, hit), rate(b, hit); n = sum(map(hit, J))
        if n: out[f] = {"times": n, "without": [round(ra, 2), na], "with": [round(rb, 2), nb], "say": n >= 2 and ra >= 0.1 and not (nb >= 8 and rb >= ra)}
    return out


def pace(A):
    """Seconds for one million pixels, by the number of pictures to keep to."""
    q = collections.defaultdict(list)
    for x in A.values():
        if x.get("secs"): q[(x["model"], min(2, x["refs"]))].append(x["secs"] / x["px"] * 1e6)
    return {k: (st.median(v), len(v)) for k, v in q.items()}


def lessons(load, ours=()):
    A, M, T = load("art"), load("moves"), load("steps"); J = [x for x in A.values() if x.get("used")]; good = lambda x: x["used"] == "yes"; r, n = rate(J, good); F = known(A); out, les = {"drawings": len(A), "judged": n, "usable": round(r, 2), "faults": F}, []
    if n: les.append(f"Drawings: {100 * r:.0f} of 100 are used as they are ({n} judged), {sum(x['used'] == 'fixed' for x in J)} were corrected, {sum(x['used'] == 'no' for x in J)} drawn again. One shot needs about {max(1, math.ceil(math.log(0.1) / math.log(max(0.02, 1 - r)))) if r < 1 else 1} tries to be 90% sure.")
    if F: les.append("Faults that come back: " + ", ".join(f"{k} {v['times']}x" + (f" ({100 * v['with'][0]:.0f}% with our sentence against {100 * v['without'][0]:.0f}% without)" if v["with"][1] >= 4 else "") for k, v in sorted(F.items(), key=lambda q: -q[1]["times"])))
    by = []
    for f in ("close-up", "strong feeling", "something in the hand", "talk of hands", "long text"):
        a, b = rate([x for x in J if f in x["feats"]], good), rate([x for x in J if f not in x["feats"]], good)
        if a[1] >= 5 and b[1] >= 5: by.append((a[0] - b[0], f, a, b))
    if by: les.append("Used at once: " + ", ".join(f"{f} {100 * a[0]:.0f}% ({a[1]}) against {100 * b[0]:.0f}% ({b[1]})" for d, f, a, b in sorted(by)))
    P = pace(A); out["pace"] = {f"{a} {b} refs": [round(s), k] for (a, b), (s, k) in P.items()}
    if P: les.append("Drawing time of one 576x1024 picture: " + ", ".join(f"{a} with {b} model picture(s) {s * 0.59 / 60:.0f} min ({k})" for (a, b), (s, k) in sorted(P.items(), key=lambda q: q[1][0])))
    e = [x for x in A.values() if x.get("eye") and "faults" in x]; ok = [(not x["eye"].get("faults")) == (not x["faults"]) for x in e]; out["eye"] = {"made": sum("eye" in x for x in A.values()), "checked": len(ok), "right": round(sum(ok) / len(ok), 2) if ok else None}
    m = [x for x in M.values() if x.get("how") == "model"]; c = [x for x in M.values() if x.get("how") == "code"]
    if m: out["moves"] = [sum(x["ok"] for x in m), len(m), len(c)]; les.append(f"Moving: the free model gave {sum(x['ok'] for x in m)} of {len(m)} clips that were asked for (its minutes run out), our own code moved {sum(x['ok'] for x in c)} of {len(c) + sum(x.get('how') == 'still' for x in M.values())}.")
    q = collections.defaultdict(list)
    for x in T.values(): q[x["n"]].append(x)
    top = sorted(q.items(), key=lambda z: -sum(x["min"] for x in z[1]))[:5]; out["steps"] = {k: {"runs": len(v), "middle": round(st.median(x["min"] for x in v), 1), "failed": sum(not x["ok"] for x in v)} for k, v in q.items()}
    if top: les.append("Machine time goes to: " + ", ".join(f"{k} {sum(x['min'] for x in v) / 60:.1f} h (middle {st.median(x['min'] for x in v):.0f} min)" for k, v in top) + "; fails most: " + ", ".join(f"{k} {sum(not x['ok'] for x in v)} of {len(v)}" for k, v in sorted(q.items(), key=lambda z: -sum(not x["ok"] for x in z[1]) / len(z[1]))[:4] if len(v) >= 3 and any(not x["ok"] for x in v)))
    s = style(ours); out["styles"] = s
    if len(s) > 1: les.append("Views at 48 h by kind of picture (1.0 = middle of the channel): " + ", ".join(f"{k} x{v[0]} ({v[1]})" for k, v in s.items()))
    return out, les


def style(ours):
    """Posted film -> the kind of picture it was made with, from the name of its release."""
    tag = {}
    for f in ("farhan/state.json", "b30/state.json"):
        if not (ROOT / f).exists(): continue
        for x in json.loads((ROOT / f).read_text(encoding="utf-8")).get("log", []):
            m = re.search(r"(?:v=|shorts/|youtu\.be/)([\w-]{11})", json.dumps(x)); t = x.get("tag", "")
            if m: tag[m[1]] = "farhan 2D" if t.endswith("2d") else "farhan 3D" if t.startswith("farhan") else "hamni" if "hamni" in t else re.split(r"[-\d]", t)[0]
    q = collections.defaultdict(list)
    for r in ours:
        if r.get("measured") and r["id"] in tag: q[tag[r["id"]]].append(r["x"])
    return {k: [round(st.median(v), 2), len(v)] for k, v in q.items()}


def before(ep, load):
    A = load("art"); e = json.loads(Path(ep).read_text(encoding="utf-8")); K, P = known(A), pace(A); W = lambda t: set(re.findall(r"[a-z]{4,}", re.sub(r"\{\w+\}", "", t.lower()))) - {"with", "from", "this", "that", "picture", "medium", "shot", "front", "alone", "shop"}
    bank = [(x, W(x["prompt"])) for x in A.values() if x.get("used") == "yes"]; out = {}
    for s in e["shots"]:
        if s.get("pic") or s.get("own") or not s.get("draw"): continue
        d = s["draw"]; w = W(d); names = [e["people"][k].split(",")[0].lower() for k in e["people"] if "{" + k + "}" in d]; full = d + " " + " ".join(v for k, v in e["people"].items() if "{" + k + "}" in d); like = sorted(((len(w & b) / max(1, len(w)), x["id"]) for x, b in bank if all(n in x["prompt"].lower() for n in names)), reverse=True)[:1]
        out[s["n"]] = {"cure": [f for f, v in K.items() if v["say"] and re.search(HAS[f], full, re.I)], "like": like[0] if like and like[0][0] >= 0.45 else None}
    px = math.prod(e.get("size", [720, 1280])); r = 1 if e.get("refs") else 0; p = P.get((e.get("model", "klein3"), r)) or P.get((e.get("model", "klein3"), 0))
    return out, round(p[0] * px / 1e6 / 60, 1) if p else None


EYE = """You are a careful inspector of cartoon drawings. After each text with a NAME comes its picture; the text is what was ordered. First only say what you really SEE, do not guess from the order. Zoom in on every face, right under the nose: is there hair on the upper lip?
Answer only with JSON, one entry for every NAME: {"NAME": {"faces": [{"who": "a few words", "moustache": "none" or "thin" or "big", "feeling": "what the face really shows, 1 to 3 words", "strong": 0 to 10}], "sleeves": how many sleeve ends are visible, "hands": how many complete hands are visible, "doubled": "a part that is there twice, or empty", "broken": "a part that is cut off, floats or ends in rags, or empty", "not_ordered": ["things that nobody ordered"], "missing": ["ordered things that are not there"], "writing": true or false, "fit": 0 to 10, "why": "at most 12 words"}}"""


def verdict(a, order):
    """What the inspector saw against the order: the code decides, not the model."""
    o = re.sub(r"\(exactly the same person.*?\)", "", order).lower(); F = [f for f in a.get("faces") or [] if isinstance(f, dict)]; m = [f.get("moustache") for f in F]; bad = []
    if "big grey moustache" in o and F and "big" not in m: bad.append("moustache lost")
    if any(x in ("thin", "big") for x in m) and "moustache" not in o: bad.append("wrong moustache")
    if (a.get("sleeves") or 0) > (a.get("hands") or 0) and "pocket" not in o and "hand" not in str(a.get("broken")).lower() and (a.get("hands") or 0) == 0: bad.append("missing hand")
    real = lambda t: str(t or "").strip().lower() not in ("", "empty", "none", "no", "null")
    if real(a.get("doubled")): bad.append("double part")
    if real(a.get("broken")): bad.append("missing hand" if "hand" in str(a["broken"]).lower() else "broken body")
    if a.get("writing"): bad.append("writing")
    if re.search(HAS["weak face"], o) and F and max((f.get("strong") or 0) for f in F) < 7: bad.append("weak face")
    return {"mark": max(0, (a.get("fit") or 0) - 2 * len(bad)), "faults": sorted(set(bad)), "ask": a.get("missing") or [], "why": a.get("why"), "saw": {k: a.get(k) for k in ("faces", "sleeves", "hands", "doubled", "broken", "not_ordered", "missing")}}


def look(jobs, folder, names=None):
    import base64
    from judge import ask
    J = {j["id"]: j for j in jobs}; F = sorted(names or [p.name for p in Path(folder).glob("*.png") if not p.name.endswith("-big.png")]); use = alive(); out = {}
    for i in range(0, len(F), 6):
        p = [{"text": EYE}]
        for f in F[i:i + 6]:
            j = J.get(re.sub(r"-\d+\.png$", "", f), {}); img = subprocess.run(["ffmpeg", "-v", "error", "-i", str(Path(folder) / f), "-vf", "scale=576:-2", "-q:v", "3", "-f", "mjpeg", "-"], capture_output=True).stdout
            p += [{"text": f"NAME {f}. ORDER: {j.get('prompt', '')[-900:]}"}, {"inlineData": {"mimeType": "image/jpeg", "data": base64.b64encode(img).decode()}}]
        while use[0] != "END":
            a = ask(use[0], p, 0.1)
            if isinstance(a, dict): out.update({k: verdict(v, J.get(re.sub(r"-\d+\.png$", "", k), {}).get("prompt", "")) for k, v in a.items() if k in F and isinstance(v, dict)}); break
            use.pop(0)
    return out


FACE = """In this cartoon picture one person (or a thing with a face) speaks. Find the parts of the face of the biggest face. Boxes are [ymin, xmin, ymax, xmax], 0 to 1000 of the whole picture.
Answer only with JSON: {"mouth": box around the WHOLE mouth from corner to corner with lips, teeth and tongue, or around the mouth line (without the moustache), "mouth_open": true or false, "moustache": box or null, "eyes": [box of each eyeball with its lid], "glasses": true if an eye is behind glasses or any lens, "chin_skin": [y, x] a point of plain skin between the mouth and the chin}"""


LIVE = []


def alive():
    """The models that still answer today; a model that said no is not asked again in this run."""
    from watch import models
    if not LIVE: LIVE.extend([m for m in models() if "flash" in m and not re.search("tts|image|live|audio", m)] + ["END"])
    return LIVE


def flesh(pic, box, w, h):
    """A point with the colour of the skin around the mouth: the commonest colour there. The point that the model names often lies on the outline."""
    q = subprocess.run(["ffmpeg", "-v", "error", "-i", str(pic), "-f", "rawvideo", "-pix_fmt", "rgb24", "-"], capture_output=True).stdout; x0, y0, x1, y1 = box; W, H = max(30, x1 - x0), max(14, y1 - y0); bins = collections.defaultdict(list)
    for y in range(int(y0 + H * 0.3), min(h, int(y1 + H * 0.35 + 6))):
        for x in range(max(0, int(x0 - W * 0.3)), min(w, int(x1 + W * 0.3))):
            c = q[(y * w + x) * 3:(y * w + x) * 3 + 3]
            if not (x0 - 2 < x < x1 + 2 and y < y1 + 2) and max(c) > 110 and min(c) < 215 and max(c) - min(c) > 25: bins[tuple(v // 12 for v in c)].append((x, y))
    if not bins: return None
    b = max(bins.values(), key=len); cx = (x0 + x1) / 2; return min(b, key=lambda p: abs(p[0] - cx) + abs(p[1] - y1 - 6))


def grown(pic, box, skin, w, h):
    """The whole drawn mouth with its lips (the model often names only a part), and where the chin ends: from the box outward until real skin comes."""
    x0, y0, x1, y1 = (int(round(v)) for v in box); W, H = x1 - x0, y1 - y0; q = subprocess.run(["ffmpeg", "-v", "error", "-i", str(pic), "-f", "rawvideo", "-pix_fmt", "rgb24", "-"], capture_output=True).stdout; px = lambda x, y: q[(y * w + x) * 3:(y * w + x) * 3 + 3]; k = px(*skin); tol = round(w * 0.028); dark = lambda c: max(c) < 110
    seen, todo = {tuple(skin)}, [tuple(skin)]  # the face: everything up to its black outline
    while todo and len(seen) < w * h * 0.4:
        x, y = todo.pop()
        for a, b in ((x + 1, y), (x - 1, y), (x, y + 1), (x, y - 1)):
            if 0 <= a < w and 0 <= b < h and (a, b) not in seen and not dark(px(a, b)): seen.add((a, b)); todo.append((a, b))
    span = {}
    for x, y in seen: l, r = span.get(y, (x, x)); span[y] = (min(l, x), max(r, x))
    if len(seen) >= w * h * 0.4: span = {}  # the outline has a hole: no edge is known
    edge = lambda y: span.get(y, (0, w))

    def go(x, y, dx, dy, most):
        last = 0
        for n in range(1, most):
            a, b = x + dx * n, y + dy * n
            if not (0 <= a < w and 0 <= b < h): return None
            if dx and not edge(b)[0] + 5 < a < edge(b)[1] - 5: return last if n - last > 6 else None  # the outline of the face is no mouth
            c = px(a, b)
            if (dark(c) or min(c) > 200) and sum(abs(c - d) for c, d in zip(c, k)) > 110: last = n  # an outline, the dark inside or teeth; red cheeks are skin
            elif n - last > tol: return last
        return None  # never came to skin: that is the edge of the face
    rows, cols = range(y0 + int(H * 0.5), y1 + 1, 2), range(x0 + W // 3, x1 - W // 3 + 1, 2); far = lambda v: max([x for x in v if x is not None], default=0); L, R, D = far(go(x0, y, -1, 0, int(W * 0.6) + tol) for y in rows), far(go(x1, y, 1, 0, int(W * 0.6) + tol) for y in rows), far(go(x, y1, 0, 1, int(H * 0.4) + tol) for x in cols)
    end = min((next((y for y in range(y1 + D + 4, min(h, y1 + D + H + 90)) if dark(px(x, y))), h) for x in cols), default=h); X0, X1, Y1 = x0 - L, x1 + R, y1 + D; c = (X0 + X1) / 2
    face = [[y, *edge(y)] for y in range(max(0, y0 - H), min(h, end + 12), 6) if y in span]; return X0, y0, X1, Y1, end, face, q


def tache(q, box, eyes, w, h, out, skin=None):
    """The moustache and the eyebrows of the picture itself as a cut-out, to lie over the new mouth and the closed eyes. False if there is no moustache in the box."""
    px = lambda x, y: q[(y * w + x) * 3:(y * w + x) * 3 + 3]; done = set(); bins = collections.Counter(); k = skin and px(*skin)
    for y in range(int(box[1]), int(box[3]), 2):
        for x in range(int(box[0]), int(box[2]), 2):
            c = px(min(x, w - 1), min(y, h - 1))
            if not k or sum(abs(a - b) for a, b in zip(c, k)) > 110: bins[tuple(v // 20 for v in c)] += 1
    if not bins: return False
    hair = [v * 20 + 10 for v in bins.most_common(1)[0][0]]; grey = lambda c: sum(abs(a - b) for a, b in zip(c, hair)) < 80  # the colour of this moustache, grey or black

    def parts(x0, y0, x1, y1, most):
        out = []
        for y in range(max(0, int(y0)), min(h, int(y1)), 3):
            for x in range(max(0, int(x0)), min(w, int(x1)), 3):
                if (x, y) in done or not grey(px(x, y)): continue
                part, todo = {(x, y)}, [(x, y)]
                while todo and len(part) < most:
                    X, Y = todo.pop()
                    for a, b in ((X + 1, Y), (X - 1, Y), (X, Y + 1), (X, Y - 1)):
                        if 0 <= a < w and 0 <= b < h and (a, b) not in part and grey(px(a, b)): part.add((a, b)); todo.append((a, b))
                done.update(part)
                if 40 < len(part) < most: out.append(part)
        return out
    x0, y0, x1, y1 = box; W, H = x1 - x0, y1 - y0; best = max(parts(x0, y0 - H * 0.3, x1, y1 + H * 0.6, W * H * 3 + 400), key=len, default=set())
    if len(best) < W * H * 0.2: return False
    for a, b, c, d in eyes: best = best.union(*[g for g in parts(a - (c - a) * 0.3, b - (d - b) * 0.9, c + (c - a) * 0.3, (b + d) / 2, W * H * 2 + 400) if not any(a + (c - a) * 0.2 < x < c - (c - a) * 0.2 and y > b + (d - b) * 0.3 for x, y in g)])
    r = max(2, round(w / 200)); big = {(x + a, y + b) for x, y in best for a in range(-r, r + 1) for b in range(-r, r + 1) if 0 <= x + a < w and 0 <= y + b < h}; im = bytearray(w * h * 4)
    for x, y in big: k = (y * w + x) * 4; im[k:k + 3] = px(x, y); im[k + 3] = 255
    subprocess.run(["ffmpeg", "-v", "error", "-y", "-f", "rawvideo", "-pix_fmt", "rgba", "-s", f"{w}x{h}", "-i", "-", str(out)], input=bytes(im), check=True); return True


def fit(a, pic, w, h):
    """The boxes the model named -> the numbers of draw/puppet.js."""
    n = lambda *v: [round(q) for q in v]; ok = lambda b: isinstance(b, list) and len(b) == 4; B = lambda b: (b[1] * w / 1000, b[0] * h / 1000, b[3] * w / 1000, b[2] * h / 1000); m = B(a["mouth"]); sk = a.get("chin_skin") or []; eyes = [B(e) for e in a.get("eyes") or [] if ok(e)]
    skin = list(flesh(pic, m, w, h) or ()) or n(sk[1] * w / 1000, sk[0] * h / 1000) if len(sk) == 2 else n((m[0] + m[2]) / 2, m[3] + (m[3] - m[1]) * 0.4 + 6); x0, y0, x1, y1, chin, line, q = grown(pic, m, skin, w, h)
    white = lambda x, r: 0 <= x < w and any(min(q[(y * w + x) * 3:(y * w + x) * 3 + 3]) > 205 for y in range(int(r[1]), int(r[3]) + 1, 2)); wide = lambda r: (r[0] - next((k for k in range(1, 40) if not white(int(r[0]) - k, r)), 0) + 1, r[1], r[2] + next((k for k in range(1, 40) if not white(int(r[2]) + k, r)), 0) - 1, r[3]); eyes = [wide(r) for r in eyes]  # the whole white of the eye
    W, H, cx = x1 - x0, y1 - y0, (x0 + x1) / 2; gap = abs(eyes[0][0] + eyes[0][2] - eyes[1][0] - eyes[1][2]) / 2 if len(eyes) == 2 else 0; op = a.get("mouth_open"); M = max(W * (0.86 if op else 1), gap * 0.4); top, low = y0 - H * 0.12 - 4, min(y1 + H * 0.12 + 5, chin - 3); Y = y0 if op else (y0 + y1) / 2 - 2
    p = {"mouth": n(cx, Y, M, min(max(H * 0.85, M * 0.55), chin - Y - 6)), "cover": n(cx, (top + low) / 2, W * 0.6 + 6, (low - top) / 2), "skin": skin, "eyes": [] if a.get("glasses") or any(q[2] - q[0] > w * 0.13 for q in eyes) else [n((q[0] + q[2]) / 2, (q[1] + q[3]) / 2, max(q[2] - q[0], q[3] - q[1]) * 0.55 + 3) for q in eyes], "zoom": [1, 1.06, round(cx), round((y0 + y1) / 2)]}
    if W > 90: p["big"] = 1
    if line: p["face"] = line
    if ok(a.get("moustache")):
        b = B(a["moustache"]); f = str(pic).rsplit(".", 1)[0] + "-over.png"
        if tache(q, b, eyes, w, h, f, skin):
            p["over"] = f; top = min(top, (b[1] + b[3]) / 2); p["cover"][1], p["cover"][3] = n((top + low) / 2, (low - top) / 2)  # the moustache lies on top, so the cover may reach under it
        else: p["stache"] = n((b[0] + b[2]) / 2, b[1], b[2] - b[0])
    return p


def face(pic):
    """A drawing -> the numbers that draw/puppet.js needs to let it speak."""
    import base64
    from judge import ask
    w, h = map(int, subprocess.run(["ffprobe", "-v", "error", "-select_streams", "v", "-show_entries", "stream=width,height", "-of", "csv=p=0", str(pic)], capture_output=True, text=True).stdout.strip().split(",")[:2])
    img = subprocess.run(["ffmpeg", "-v", "error", "-i", str(pic), "-q:v", "2", "-f", "mjpeg", "-"], capture_output=True).stdout; use = alive()
    while use[0] != "END":
        a = ask(use[0], [{"inlineData": {"mimeType": "image/jpeg", "data": base64.b64encode(img).decode()}}, {"text": FACE}], 0.1)
        if isinstance(a, dict) and len(a.get("mouth") or []) == 4: return {**fit(a, pic, w, h), "said": a}
        use.pop(0)


if __name__ == "__main__":
    from learn import load, save
    c = sys.argv[1] if len(sys.argv) > 1 else "lessons"
    if c == "collect": print("STUDIO", collect(load, save))
    if c in ("collect", "lessons"): print("\n".join("- " + x for x in lessons(load)[1]))
    if c == "before":
        o, m = before(sys.argv[2], load); print("minutes for one picture:", m)
        for n, x in o.items(): print("shot", n, "| already have:", x["like"], "| against:", x["cure"])
    if c == "look":
        d = sys.argv[3]; r = look(json.loads((ROOT / "draw/jobs.json").read_text(encoding="utf-8")), d); Path(d, "eye.json").write_text(json.dumps(r, ensure_ascii=False, indent=1), encoding="utf-8")
        for k, v in sorted(r.items()): print("EYE", k, v.get("mark"), v.get("faults"), v.get("why"))
    if c == "exam":  # the eye against what I saw myself: DIR/draw-N/*.png
        A = load("art"); T = {l.split(" ", 1)[0]: l.split(" ", 1)[1].strip() for l in (ROOT / "studio/faults.txt").read_text(encoding="utf-8").splitlines() if l and l[0] != "#"}; n = same = hit = bad = calm = clean = 0
        for d in sorted(Path(sys.argv[2]).iterdir()):
            r = look([{"id": re.sub(r"-\d+$", "", k.split("/")[1][:-4]), "prompt": x["prompt"]} for k, x in A.items() if k.startswith(d.name + "/")], d)
            for f, v in sorted(r.items()):
                t = T.get(f"{d.name}/{f}")
                if t is None: continue
                says = bool(v.get("faults")); real = t != "ok"; n += 1; same += says == real; bad += real; hit += says and real; clean += not real; calm += not real and not says
                print("EXAM", "RIGHT" if says == real else "WRONG", f"{d.name}/{f}", "| I saw:", t, "| it says:", v.get("mark"), v.get("faults"), json.dumps(v.get("saw"))[:330], flush=True)
        print(f"EXAM_RESULT right {same} of {n}; found {hit} of {bad} faulty; left {calm} of {clean} good ones alone")
    if c == "face":
        for f in sys.argv[2:]: print("FACE", f, json.dumps(face(f)), flush=True)
