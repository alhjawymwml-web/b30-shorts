"""The EffectCraft trial (asked for on 25-12-2026): python3 ec.py CLI clean.mp4 t.json SECONDS out.mp4 -> the same pictures and words as our own film, put together by EffectCraft."""
import json, subprocess, sys, time
C, CLIP, TM, S, OUT = sys.argv[1:]; S = float(S); tm = json.load(open(TM)); P = "film.ecproj"; new = ["--empty", "--save-as", P]
def x(cmd, **p):
    global new
    r = subprocess.run([C, "exec", cmd, json.dumps(p, ensure_ascii=False), *(new or [P, "--save"]), "--json"], capture_output=True, text=True); new = None
    print(cmd, json.dumps(p, ensure_ascii=False)[:160], "->", (r.stdout or r.stderr).strip()[:260])
    try: d = json.loads(r.stdout); return d.get("result", d)
    except ValueError: return {}
t0 = time.time(); x("comp.new", name="Main", width=1080, height=1920, frameRate=24, duration=S)
i = x("file.import", paths=[CLIP]); ids = i.get("items") or i.get("imported") or [2]; one = ids[0]; one = one.get("id", one) if isinstance(one, dict) else one
l = x("layer.addItem", item=one); l = l.get("layer") or (l.get("layers") or ["#1"])[0]
for k in ("transform/scale",): x("prop.set", layer=l, path=k, value=[100, 100])
W = [w for w in tm["words"] if w["t"] < S]
for n, w in enumerate(W):
    L = [q for q in tm["words"] if q["g"] == w["g"]]; k = L.index(w); line = " ".join(q["w"] for q in L); a = len(" ".join(q["w"] for q in L[:k])) + (k > 0)
    s = [q for q in tm["scenes"] if q["t"] <= w["t"] + 1e-6][-1]; on = "#ffe04a" if s["who"] == "f" else "#6fd6ff"; end = min(S, tm["words"][n + 1]["t"] if n + 1 < len(tm["words"]) and k + 1 < len(L) else min(w["e"] + .3, tm["words"][n + 1]["t"] if n + 1 < len(tm["words"]) else S))
    if end - w["t"] < .05: continue
    for under in (1, 0):  # the outline of a letter covers its joined neighbour, so the outline lies in a layer of its own below the words
        y = x("layer.newText", text=line, size=90, fill="#171018" if under else "#ffffff", font="Alexandria", style="ExtraBold", position=[540, 1520]).get("layer"); x("layer.setText", layer=y, direction="rtl", justify="center")
        if under: x("layer.setText", layer=y, stroke="#171018", applyStroke=True, strokeWidth=24, strokeOverFill=False, lineJoin="round")
        else: x("layer.setText", layer=y, range=[a, a + len(w["w"])], fill=on)
        x("layer.timing", layer=y, **{"in": w["t"], "out": end})
        for q, v in ((w["t"], 100 if k else 70), (w["t"] + .12, 100)): x("prop.addKey", layer=y, path="transform/scale", time=round(q, 3), value=[v, v], timeBase="comp")
t1 = time.time(); r = subprocess.run([C, "render", P, "--comp", "Main", "--out", OUT], capture_output=True, text=True); print(r.stdout[-300:], r.stderr[-700:])
print(f"RESULT: building {t1 - t0:.1f} s, render {time.time() - t1:.1f} s for {S:g} s of film")
