"""The shots of a 2D episode -> draw/jobs.json: python3 draw/jobs.py draw/f05.json [1,2,5]   (only these shots). "ref" of a shot or of a person = a picture to keep the same face."""
import json, sys
from pathlib import Path
sys.path[:0] = [str(Path(__file__).resolve().parent.parent / k) for k in ("studio", "senses")]
import studio
from learn import load
e = json.load(open(sys.argv[1], encoding="utf-8")); only = [int(x) for x in sys.argv[2].split(",")] if len(sys.argv) > 2 else None; R = e.get("refs", {}); out = []; TIP, minutes = studio.before(sys.argv[1], load)  # the workshop: sentences against faults that came back
for s in e["shots"]:
    if s.get("image") or s.get("own") or not s.get("draw") or (only and s["n"] not in only): continue
    who = [k for k in e["people"] if "{" + k + "}" in s["draw"]]; refs = s.get("ref") or [R[k] for k in who if k in R]; d = s["draw"].replace("{shop}", e.get("shop", "")); W, H = e.get("size", [720, 1280])
    same = lambda t: ", ".join(["same face", "nose", "eyebrows", *(w for w in ("moustache", "cap", "glasses", "headscarf") if w in t.lower() and "no " + w not in t.lower())]) + " and clothes"  # never name a part that this person does not have: the customer got a moustache that way
    for k in who: d = d.replace("{" + k + "}", e["people"][k] if k not in R or s.get("ref") else e["people"][k] + f" (exactly the same person as in reference picture {refs.index(R[k]) + 1}: {same(e['people'][k])}, same drawing style)")
    c = s["cure"] if "cure" in s else TIP.get(s["n"], {}).get("cure", []); d = " ".join([d, *(studio.CURE[k] for k in c)])
    if TIP.get(s["n"], {}).get("like"): print("shot", s["n"], "we already have something like it:", TIP[s["n"]]["like"])
    out.append({"id": f"{e['id']}-{s['n']:02d}", "model": e.get("model", "klein3"), "prompt": f"{e['look']} {d}", "w": W, "h": H, "seeds": s.get("seeds", [7]), **({"cure": c} if c else {}), **({"refs": refs} if refs else {})})
json.dump(out, open("draw/jobs.json", "w", encoding="utf-8"), ensure_ascii=False, indent=1); print(len(out), "pictures,", "about", round(max((len(x["seeds"]) for x in out), default=0) * (minutes or 0)), "minutes")
