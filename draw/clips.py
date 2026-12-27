"""The chosen pictures of an episode -> draw/clips.json: python3 draw/clips.py draw/f03.json [1,3,5]   (only shots that have "pic" and no "clip")
In a shot: "pic" = "draw-N/NAME.png" (the picture I looked at and chose), "clip" = "move-N/NAME.mp4" (done and good), "quiet" = the mouth stays shut (silence goes in)."""
import json, sys
e = json.load(open(sys.argv[1], encoding="utf-8")); only = [int(x) for x in sys.argv[2].split(",")] if len(sys.argv) > 2 else None; out = []
for s in e["shots"]:
    if not s.get("pic") or s.get("clip") or (only and s["n"] not in only): continue
    a = {"audio": e["sound"] + "/audio.wav", "from": s["from"], "to": s["to"]}
    out.append({"id": f"{e['id']}-{s['n']:02d}", "image": s["pic"], **a, **({"quiet": 1} if s.get("quiet") else {}), **({"still": s["still"]} if s.get("still") else {}), "res": e.get("res", "768p"), "seed": s.get("seed", 7),
                "prompt": "2D animated cartoon, clean ink outlines, warm light. " + s["move"] + " The drawing style, the face and the clothes stay the same. No text."})
json.dump(out, open("draw/clips.json", "w", encoding="utf-8"), ensure_ascii=False, indent=1); print(len(out), "clips", round(sum(c["to"] - c["from"] for c in out), 1), "s")
