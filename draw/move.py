"""Makes a drawn picture move and speak: one picture + one piece of our own sound -> a clip with the mouth on the words.
Runs on a free public Space of Hugging Face (LTX-2.5; free account 5 minutes of its machine a day, without an account 2). Only our own cartoon pictures and made voices go there.
python3 draw/move.py ID OUTDIR   -> OUTDIR/ID.mp4      clips: draw/clips.json [{"id","image":"TAG/NAME","audio":"TAG/NAME","from","to","quiet","prompt","res","seed"}]"""
import json, os, shutil, subprocess, sys, time

SPACE = os.environ.get("SPACE", "naicoi/ltx25-image-audio-to-video")


def asset(a, d):
    if os.path.exists(a): return a  # a picture that lies in the repo (draw/pic: corrected by hand)
    tag, name = a.split("/"); os.makedirs(d, exist_ok=True); subprocess.run(["gh", "release", "download", tag, "-p", name, "-D", d, "--clobber"], check=True); return f"{d}/{name}"


if __name__ == "__main__":
    from gradio_client import Client, handle_file
    c = next(x for x in json.load(open("draw/clips.json", encoding="utf-8")) if x["id"] == sys.argv[1]); out = sys.argv[2]; os.makedirs(out, exist_ok=True)
    img = asset(c["image"], "in"); snd = asset(c["audio"], "in"); cut = f"in/{c['id']}.wav"
    subprocess.run(["ffmpeg", "-v", "error", "-y", "-i", snd, "-ss", str(c.get("from", 0)), *(["-to", str(c["to"])] if "to" in c else []), *(["-af", "volume=0"] if c.get("quiet") else ["-af", f"volume=0:enable='lt(t,{c['still']})'"] if c.get("still") else []), "-ac", "1", "-ar", "48000", cut], check=True)
    if "to" in c and c["to"] - c.get("from", 0) < 1.3:  # the Space wants more than one second: silence behind it, join.py cuts it off again
        subprocess.run(["ffmpeg", "-v", "error", "-y", "-i", cut, "-af", "apad=whole_dur=1.3", cut + ".long.wav"], check=True); cut += ".long.wav"
    k = os.environ.get("HF_TOKEN") or None; print("ACCOUNT", "yes" if k else "no", flush=True)
    cl = Client(SPACE, token=k) if k else Client(SPACE); t = time.time()
    job = cl.submit(image=handle_file(img), audio=handle_file(cut), prompt=c["prompt"], aspect_ratio="9:16", resolution=c.get("res", "768p"), seed=c.get("seed", 7), loras=None, api_name="/generate"); last = ""
    while not job.done():
        p = job.status().progress_data; d = p[-1].desc if p else str(job.status().code)
        if d != last: print(round(time.time() - t), "s", d, flush=True); last = d
        time.sleep(1)
    v, frame, seed = job.result(); v = v["video"] if isinstance(v, dict) else v
    shutil.copy(v, f"{out}/{c['id']}.mp4"); print("MOVED", c["id"], "seed", seed, round(time.time() - t), "s", flush=True)
