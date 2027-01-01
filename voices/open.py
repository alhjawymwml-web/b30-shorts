"""Trial of free speech models that run on GitHub's own machines, without a key and without a daily limit.   python3 voices/open.py ENGINE voices/open.json OUTDIR
ENGINE: habibi (SWivid/Habibi-TTS, Iraqi, Apache-2.0) | voxcpm (openbmb/VoxCPM2, Apache-2.0) | zonos (Zyphra/ZONOS3-Mini, Apache-2.0). Voices are designed from words or are the model's own voices: never copied from a person."""
import json, sys, time
from pathlib import Path

eng, J, out = sys.argv[1], json.loads(Path(sys.argv[2]).read_text(encoding="utf-8")), Path(sys.argv[3]); out.mkdir(parents=True, exist_ok=True); rep = []
t0 = time.time(); import numpy as np, soundfile as sf, torch
torch.set_num_threads(4)
if eng == "voxcpm":
    from voxcpm import VoxCPM
    m = VoxCPM.from_pretrained("openbmb/VoxCPM2", load_denoiser=False); sr = m.tts_model.sample_rate
    def say(p, l, ref):
        if ref is None: return m.generate(text=f"({p['design']}){l['say']}", cfg_value=2.0, inference_timesteps=10)
        return m.generate(text=f"({l['act']}){l['say']}", reference_wav_path=str(ref), cfg_value=2.0, inference_timesteps=10)
elif eng == "habibi":  # SWivid/Habibi-TTS, the Iraqi model (Apache-2.0), trained on people of Iraq; it continues a voice of ours ("ref" = a recording of our own Google voice, never of a person)
    from importlib.resources import files
    from cached_path import cached_path
    from f5_tts.infer.utils_infer import load_model, load_vocoder, preprocess_ref_audio_text
    from habibi_tts.infer.utils_infer import infer_process
    from hydra.utils import get_class
    from omegaconf import OmegaConf
    g = OmegaConf.load(str(files("f5_tts").joinpath("configs/F5TTS_v1_Base.yaml"))).model; H = "hf://SWivid/Habibi-TTS/Specialized/IRQ/"; vf = str(cached_path(H + "vocab.txt")); V = set(Path(vf).read_text(encoding="utf-8").split("\n")); print("LETTERS", {c: c in V for c in "چگپژؤةى"}, flush=True)
    m = load_model(get_class("f5_tts.model." + g.backbone), g.arch, str(cached_path(H + "model_100000.safetensors")), mel_spec_type=g.mel_spec.mel_spec_type, vocab_file=vf, device="cpu"); voc = load_vocoder(vocoder_name=g.mel_spec.mel_spec_type, device="cpu"); sr = 24000
    def say(p, l, ref):
        r, t = preprocess_ref_audio_text(p["ref"], p["text"]); return infer_process(r, t, l["say"], m, voc, mel_spec_type=g.mel_spec.mel_spec_type, nfe_step=32, device="cpu", dialect_id=None)[0]
else:
    from huggingface_hub import hf_hub_download
    from safetensors.torch import load_file
    from transformers import AutoProcessor, Zonos3MiniForConditionalGeneration
    I = "Zyphra/ZONOS3-Mini"; pr = AutoProcessor.from_pretrained(I); m = Zonos3MiniForConditionalGeneration.from_pretrained(I, dtype=torch.float32); sr = 44100
    print("VOICES", json.dumps(json.load(open(hf_hub_download(I, "voices/voices.json"))), ensure_ascii=False)[:4000], flush=True)
    def say(p, l, ref):
        v = load_file(hf_hub_download(I, f"voices/{p['zonos']}.safetensors")); c = [{"role": "user", "content": [{"type": "audio"}, {"type": "text", "text": l["say"]}]}]
        q = pr.apply_chat_template(c, tokenize=True, return_dict=True, processor_kwargs={"language": p["lang"], "speaker_audio_codes": [v["codes"]], **({"text_normalization": False} if p["lang"] == "ar" else {})}); o = m.generate(**q, return_dict_in_generate=True)
        f = out / "x.wav"; pr.save_audio(pr.decode(o.audio_sequences, o.sequences), str(f)); a, _ = sf.read(f); f.unlink(); return a
print("LOADED", round(time.time() - t0), "s", flush=True)
for p in J:
    ref = None; A = []
    for k, l in enumerate(p["lines"]):
        t = time.time()
        try: a = np.asarray(say(p, l, ref), dtype=np.float32).reshape(-1)
        except Exception as x: print("FAIL", p["id"], k, type(x).__name__, str(x)[:300], flush=True); continue
        s = len(a) / sr; rep.append({"who": p["id"], "line": k, "sound_s": round(s, 2), "made_in_s": round(time.time() - t, 1)}); print("MADE", json.dumps(rep[-1]), flush=True); A += [a, np.zeros(int(sr * .35), np.float32)]
        if ref is None: ref = out / f"{eng}-{p['id']}-ref.wav"; sf.write(ref, a, sr)
    if A: sf.write(out / f"{eng}-{p['id']}.wav", np.concatenate(A), sr)
    if ref is not None: ref.unlink(missing_ok=True)
(out / f"{eng}.json").write_text(json.dumps(rep)); print("OPEN_OK", len(rep), "lines", round(time.time() - t0), "s")
