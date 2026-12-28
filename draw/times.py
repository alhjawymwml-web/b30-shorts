"""Shot times from the finished sound: python3 draw/times.py draw/f05.json t.json RELEASE   ("at" of a shot = a scene of the sound, a number = seconds just before the next scene, null = the quiet end after the last words; "hush": the mouth stays shut until this scene, somebody else speaks; "at": "scene:word-0.1" = this word of a scene; "word": "x" gives the drawing the time of a word as "show", "x>" the time when it ends)"""
import json, re, sys
p, e, t = sys.argv[1], json.load(open(sys.argv[1], encoding="utf-8")), json.load(open(sys.argv[2])); sc = {s["name"]: s for s in t["scenes"]}; S = e["shots"]; a = [None] * len(S)
def said(w, a, b):  # the first word that begins so between two times
    return next(q for q in t["words"] if a - 0.02 <= q["t"] < b and q["w"].startswith(w))
def moment(x):
    if ">" in x and ":" not in x: n, _, o = x.partition(">"); return sc[n]["t"] + sc[n]["end"] + float(o or 0)  # "power>+1.4" = this long after the last word of the scene
    n, _, w = x.partition(":"); s = sc[n]
    if not w: return s["t"]
    m = re.match(r"(.+?)([+-][\d.]+)?$", w); return said(m[1], s["t"], s["t"] + s["len"])["t"] + float(m[2] or 0)
for i in range(len(S) - 1, -1, -1):
    x = S[i]["at"]; a[i] = moment(x) if isinstance(x, str) else a[i + 1] - x if x else round(t["scenes"][-1]["t"] + t["scenes"][-1]["end"] + 0.25, 3)
for i, s in enumerate(S): s["from"], s["to"] = round(a[i], 3), round(a[i + 1] if i + 1 < len(S) else t["total"], 3); assert s["to"] - s["from"] > 0.3, ("too short", s["n"]); s.update({"still": round(sc[s["hush"]]["t"] - s["from"], 3)} if s.get("hush") else {})
for s in S:
    for k, o in (("word", "show"), ("word2", "show2")):
        if s.get(k): q = said(s[k].rstrip(">"), s["from"], 1e9); s[o] = q["e" if s[k].endswith(">") else "t"]
e["sound"] = sys.argv[3]
open(p, "w", encoding="utf-8").write("{\n" + ",\n".join(f" {json.dumps(k)}: " + ("[\n" + ",\n".join("  " + json.dumps(s, ensure_ascii=False) for s in v) + "\n ]" if k == "shots" else json.dumps(v, ensure_ascii=False)) for k, v in e.items()) + "\n}\n")
print([(s["n"], s["at"], s["from"], round(s["to"] - s["from"], 2)) for s in S])
