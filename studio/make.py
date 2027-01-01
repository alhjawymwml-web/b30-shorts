"""One button: a written and drawn episode -> the finished film.   python3 studio/make.py "f07 talk-f07-5 farhan-f07-2d [code]"
f07 = hero/f07.json (words, feelings) + draw/f07.json (shots with "pic"); talk-... = the voice takes (the best one by ear is taken; "-" = the take that stands in the episode); then the name of the new release; "code" = no clip of the moving model, all faces move by our code.
Steps: best take -> sound -> times of the shots -> every face is found and moved (a finished "clip" or "puppet" of a shot wins) -> joined -> captions -> gate -> contact sheet. Writes OUT/: film.mp4, sheet.jpg, t.json, audio.wav, made.json (what was done, how long; senses/learn.py learns from it)."""
import json, os, subprocess, sys, time
from concurrent.futures import ThreadPoolExecutor
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent; os.chdir(ROOT); sys.path[:0] = [str(ROOT / k) for k in ("studio", "senses", "radar", "draw")]
import studio
ep, talk, out, *more = sys.argv[1].split(); code = "code" in more; W = Path("w"); O = W / "out"; IN = W / "in" / out; made = {"ep": ep, "tag": out, "steps": {}, "shots": {}, "notes": []}; t0 = time.time()
for d in (O, IN, W / "f", Path("/tmp/flash")): d.mkdir(parents=True, exist_ok=True)


def run(*a, **k): return subprocess.run([str(x) for x in a], check=True, **k)


def step(name):
    global t0
    made["steps"][name] = round(time.time() - t0, 1); print("STEP", name, made["steps"][name], "s", flush=True); t0 = time.time()


from mend import mend


def fetch(a, d):
    if os.path.exists(a) or a.startswith("draw/pic/"): return a
    tag, name = a.split("/"); p = W / "in" / tag
    if not (p / name).exists(): p.mkdir(parents=True, exist_ok=True); run("gh", "release", "download", tag, "-p", name, "-D", p)
    return str(p / name)


def plan(o):
    if isinstance(o, dict): return [o] if o.get("id") == ep and "date" in o else [f for v in o.values() for f in plan(v)]
    return [f for v in o for f in plan(v)] if isinstance(o, list) else []


said = {k for f in plan(json.loads(Path("senses/plan.json").read_text(encoding="utf-8"))) for k, v in (f.get("checked") or {}).items() if v}  # 1-1: two films in a row went to the owner with these questions unanswered, and both were weak at the start
LOW = 1580  # of 1,920: under this line YouTube, Instagram and TikTok lay their own title and buttons over the picture (1-1: eleven captions of four films stood there)
if need := [k for k in ("first", "pull", "point", "end") if k not in said]: sys.exit(f"NOT BUILT: {ep} has no answer to {need}: python3 senses/board.py say {ep} ...")
felt = ep[0] == "h" and not Path(f"draw/{ep}.json").exists()  # a Hamni film with draw/hNN.json is drawn by our own code like those of the house (hero/hNN.json has its words); hNN = a puppet film of حمني: stick/hamni/hNN.json holds words and stage, stick/hamni/film.py moves the puppets
H = json.loads(Path(f"stick/hamni/{ep}.json" if felt else f"hero/{ep}.json").read_text(encoding="utf-8")); D = {"shots": []} if felt else json.loads(Path(f"draw/{ep}.json").read_text(encoding="utf-8"))
if deep := [f"shot {s.get('n')} {s['cap']}" for s in D["shots"] if s.get("cap", 0) > LOW]: made["notes"].append("words under the title of the app: " + ", ".join(deep))
if "/" in talk: H["take"] = talk  # one named take
elif talk != "-": L = json.loads(Path(fetch(talk + "/listen.json", 0)).read_text(encoding="utf-8")); H["take"] = f"{talk}/{L['best']}"; made["score"] = max(x["score"] for x in L["takes"])
if H.get("take"): made["take"] = H["take"]; Path(f"/tmp/flash/voice-{ep}.wav").write_bytes(Path(fetch(H["take"], 0)).read_bytes())
if H.get("take") and Path(f"hero/ends/{ep}.wav").exists():  # a last line that was recorded later is put behind the old take (same voice, already at its loudness, 0.9 s of silence in front)
    import wave; q = f"/tmp/flash/voice-{ep}.wav"; a = wave.open(q); b = wave.open(f"hero/ends/{ep}.wav"); assert a.getparams()[:3] == b.getparams()[:3], "the two recordings differ"; WP, WD = a.getparams(), a.readframes(a.getnframes()) + b.readframes(b.getnframes()); a.close()
    o = wave.open(q, "wb"); o.setparams(WP); o.writeframes(WD); o.close(); made["notes"].append("last line joined")
hp, dp = W / f"{ep}.json", W / f"draw-{ep}.json"; hp.write_text(json.dumps(H, ensure_ascii=False), encoding="utf-8"); run(sys.executable, "hero/build.py", hp, IN); step("sound")
if not felt: dp.write_text(json.dumps(D, ensure_ascii=False), encoding="utf-8"); run(sys.executable, "draw/times.py", dp, IN / "t.json", out); D = json.loads(dp.read_text(encoding="utf-8")); step("times")


def ready(s):
    if s.get("own"): return "own"  # drawn whole by our own program
    if s.get("clip") and not code: return "clip"
    s.pop("clip", None)
    if not s.get("pic"): return "EMPTY"
    if not s.get("hd"):  # draw/hd.py makes a sharp one and says so in the shot
        try: s["hd"] = fetch(s["pic"].replace(".png", "-big.png"), 0)
        except subprocess.CalledProcessError: pass
    s["pic"] = fetch(s["pic"], 0)
    if s.get("hd") and not os.path.exists(s["hd"]): s.pop("hd")
    if s.get("mend"): s["pic"], s["hd"], s["puppet"] = mend(s["pic"], s.get("hd") or s["pic"], s["mend"], W / "in" / "mend")
    if not s.get("puppet"):
        try: s["puppet"] = studio.face(s["pic"])
        except Exception as x: s["puppet"] = None; made["notes"].append(f"shot {s['n']}: face {type(x).__name__}")
    if not s.get("puppet"): s.pop("puppet"); return "still"
    return "code"


for s in D["shots"]: made["shots"][s["n"]] = ready(s)
assert "EMPTY" not in made["shots"].values(), ("shots without a picture", made["shots"]); dp.write_text(json.dumps(D, ensure_ascii=False), encoding="utf-8"); step("faces")


def move(s): c = f"w/in/{ep}-{s['n']:02d}.mp4"; run("node", s.get("own", "draw/puppet.js"), dp, s["n"], IN / "t.json", c); s["clip"] = c


list(ThreadPoolExecutor(4).map(move, [s for s in D["shots"] if made["shots"][s["n"]] in ("code", "own")])); dp.write_text(json.dumps(D, ensure_ascii=False), encoding="utf-8"); step("moving")
run(sys.executable, *(["stick/hamni/film.py", hp, IN / "t.json", W / "f"] if felt else ["draw/join.py", dp, W])); step("puppets" if felt else "join")
if D.get("board"): (W / "f" / "board.json").write_text(json.dumps(D["board"], ensure_ascii=False), encoding="utf-8")
if H.get("note"): os.environ["NOTE"] = H["note"]
run("node", "hero/cap.js", IN / "t.json", W / "f", IN / "audio.wav", O / "film.mp4", os.environ["FONT"], *H["end"]); step("captions")
g = subprocess.run([sys.executable, "senses/gate.py", str(O / "film.mp4")], capture_output=True, text=True); made["gate"] = (g.stdout.strip().splitlines() or ["GATE nothing"])[-1]; print(made["gate"])
run("ffmpeg", "-v", "error", "-y", "-i", O / "film.mp4", "-vf", "fps=2,scale=216:-1,tile=10x6", "-frames:v", 1, "-q:v", 3, O / "sheet.jpg"); step("gate and sheet")
for n in ("t.json", "audio.wav"): (O / n).write_bytes((IN / n).read_bytes())
made["puppets"] = {s["n"]: s["puppet"] for s in D["shots"] if s.get("puppet")}; (O / "made.json").write_text(json.dumps(made, ensure_ascii=False, indent=1), encoding="utf-8"); print("MADE", json.dumps({k: made[k] for k in ("steps", "shots", "notes", "gate")}, ensure_ascii=False)); sys.exit(g.returncode)
