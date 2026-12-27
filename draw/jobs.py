"""The shots of a 2D episode -> draw/jobs.json: python3 draw/jobs.py draw/f05.json [1,2,5]   (only these shots). "ref" of a shot or of a person = a picture to keep the same face."""
import json, sys
e = json.load(open(sys.argv[1], encoding="utf-8")); only = [int(x) for x in sys.argv[2].split(",")] if len(sys.argv) > 2 else None; R = e.get("refs", {}); out = []
for s in e["shots"]:
    if s.get("image") or (only and s["n"] not in only): continue
    who = [k for k in e["people"] if "{" + k + "}" in s["draw"]]; refs = s.get("ref") or [R[k] for k in who if k in R]; d = s["draw"].replace("{shop}", e.get("shop", "")); W, H = e.get("size", [720, 1280])
    for k in who: d = d.replace("{" + k + "}", e["people"][k] if k not in R or s.get("ref") else e["people"][k] + f" (exactly the same person as in reference picture {refs.index(R[k]) + 1}: same face, nose, eyebrows, moustache, cap and clothes, same drawing style)")
    out.append({"id": f"{e['id']}-{s['n']:02d}", "model": e.get("model", "klein3"), "prompt": f"{e['look']} {d}", "w": W, "h": H, "seeds": s.get("seeds", [7]), **({"refs": refs} if refs else {})})
json.dump(out, open("draw/jobs.json", "w", encoding="utf-8"), ensure_ascii=False, indent=1); print(len(out), "pictures")
