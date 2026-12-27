"""Puts the films with the quieter music (TAGm, made by flash/remix.py) in place of TAG in queue.json: python3 b30/newmix.py   Same order. Only when the release has a film and the same title."""
import json, subprocess
R = "repos/alhjawymwml-web/b30-shorts/releases/tags/"; q = json.load(open("queue.json", encoding="utf-8")); left = []


def look(t):
    r = subprocess.run(["gh", "api", R + t], capture_output=True, text=True); return json.loads(r.stdout) if r.returncode == 0 else None


for i, t in enumerate(q["queue"]):
    if t.endswith("m") or not t.startswith(("flash-", "story-")): continue
    a, b = look(t), look(t + "m")
    if b and b["prerelease"] and a["name"] == b["name"] and a["body"].strip() == b["body"].strip() and sum(x["name"].endswith(".mp4") for x in b["assets"]) == 1: q["queue"][i] = t + "m"; print("NEW", t + "m")
    else: left.append(t)
json.dump(q, open("queue.json", "w", encoding="utf-8"), ensure_ascii=False); print("STILL OLD", left)
