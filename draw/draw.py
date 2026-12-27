"""Draws the pictures of draw/jobs.json with an open model on a free GitHub machine (processor only, no key, no money).
python3 draw/draw.py ID OUTDIR   -> OUTDIR/ID-SEED.png and the seconds it took
jobs.json: [{"id","model","prompt","w","h","seeds":[..],"steps","refs":["file in the repo or release:TAG/NAME"],"args":[more words for sd-cli],"up":1 = also NAME-big.png, four times as large}]"""
import json, os, subprocess, sys, time
HF = "https://huggingface.co/%s/resolve/main/%s"
UP = "https://github.com/xinntao/Real-ESRGAN/releases/download/v0.2.2.4/RealESRGAN_x4plus_anime_6B.pth"  # BSD licence
VAE2 = ("Comfy-Org/flux2-klein-4B", "split_files/vae/flux2-vae.safetensors")
M = {  # drawing part, text part, picture part, steps. Licences: klein4 and zimage Apache 2.0; klein3 FLUX Kommunity (small earners may sell what it draws, a person or Claude looks at each picture before posting, the film says AI)
    "klein3": (("unsloth/flux-3-image-klein-GGUF", "flux-3-image-klein-UD-Q4_K_XL.gguf"), ("Qwen/Qwen3-VL-4B-Instruct-GGUF", "Qwen3VL-4B-Instruct-Q4_K_M.gguf"), VAE2, 16),
    "klein4": (("leejet/FLUX.2-klein-4B-GGUF", "flux-2-klein-4b-Q8_0.gguf"), ("unsloth/Qwen3-4B-GGUF", "Qwen3-4B-Q4_K_M.gguf"), VAE2, 4),
    "zimage": (("leejet/Z-Image-Turbo-GGUF", "z_image_turbo-Q8_0.gguf"), ("unsloth/Qwen3-4B-GGUF", "Qwen3-4B-Q4_K_M.gguf"), ("Comfy-Org/z_image_turbo", "split_files/vae/ae.safetensors"), 8),
}


def get(f):
    p = "models/" + os.path.basename(f[1]); os.makedirs("models", exist_ok=True)
    if not os.path.exists(p): subprocess.run(["curl", "-sSfL", "--retry", "5", "-o", p, HF % f], check=True)
    return p


if __name__ == "__main__":
    j = next(x for x in json.load(open("draw/jobs.json", encoding="utf-8")) if x["id"] == sys.argv[1]); out = sys.argv[2]; os.makedirs(out, exist_ok=True)
    def grow(f, big):
        t = time.time(); u = "models/up.pth"; os.makedirs("models", exist_ok=True)
        if not os.path.exists(u): subprocess.run(["curl", "-sSfL", "--retry", "5", "-o", u, UP], check=True)
        subprocess.run([os.environ.get("SD", "sd/sd-cli"), "-M", "upscale", "-i", f, "--upscale-model", u, "-t", str(os.cpu_count()), "-o", big], check=True); print("GREW", f, round(time.time() - t), "s", flush=True)
    if j.get("grow"):  # nothing new is drawn: a finished picture is only made big and sharp
        r = j["grow"]
        if not os.path.exists(r): tag, name = r.split("/"); subprocess.run(["gh", "release", "download", tag, "-p", name, "-D", "refs", "--clobber"], check=True); r = "refs/" + name
        grow(r, f"{out}/{os.path.basename(r)[:-4]}-big.png"); sys.exit()
    dit, llm, vae, steps = M[j["model"]]; t = time.time(); a = [get(dit), get(llm), get(vae)]; print("GOT", round(time.time() - t), "s", flush=True); refs = []
    for r in j.get("refs", []):
        if r.startswith("release:"): tag, name = r[8:].split("/"); subprocess.run(["gh", "release", "download", tag, "-p", name, "-D", "refs", "--clobber"], check=True); r = "refs/" + name
        refs += ["-r", r]
    for s in j.get("seeds", [1]):
        t = time.time(); f = f"{out}/{j['id']}-{s}.png"
        subprocess.run([os.environ.get("SD", "sd/sd-cli"), "--diffusion-model", a[0], "--llm", a[1], "--vae", a[2], "-p", j["prompt"], "--cfg-scale", "1.0", "--steps", str(j.get("steps", steps)), "--sampling-method", "euler", "-W", str(j.get("w", 720)), "-H", str(j.get("h", 1280)), "-s", str(s), "-t", str(os.cpu_count()), "--diffusion-fa", "-o", f, *refs, *j.get("args", [])], check=True)
        print("DREW", f, round(time.time() - t), "s", flush=True)
        if j.get("up"): grow(f, f"{out}/{j['id']}-{s}-big.png")  # drawn small, made big and sharp by a model for cartoons
