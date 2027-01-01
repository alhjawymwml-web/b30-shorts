"""From which country does the voice sound?   python3 voices/accent.py DIR [REAL_PER_COUNTRY]
An open classifier with 20 Arabic countries (NAMAA-Space/nadi26-adi20-whisper-small, Apache-2.0, safetensors, "IRA" = Iraq) hears every wav or mp3 of DIR. First it is measured itself on real people (SWivid/Habibi, test part): if it does not know real Iraqis, its opinion about our voices is worth nothing.
Its makers say: 85% right on recordings like those it learned from, 38% on others. So: a hint, never a verdict. Runs on GitHub in a job without keys. Needs torch, transformers, datasets, soundfile, numpy, ffmpeg."""
import re, subprocess, sys
from pathlib import Path
import numpy as np, torch
from transformers import AutoFeatureExtractor, AutoModelForAudioClassification

R = "NAMAA-Space/nadi26-adi20-whisper-small"; fe = AutoFeatureExtractor.from_pretrained(R); M = AutoModelForAudioClassification.from_pretrained(R).eval(); N = M.config.id2label; I = {v: k for k, v in N.items()}["IRA"]
pcm = lambda x: np.frombuffer(subprocess.run(["ffmpeg", "-v", "error", "-i", "-", "-af", "silenceremove=1:0:-45dB,loudnorm=I=-18", "-ac", "1", "-ar", "16000", "-f", "f32le", "-"], input=x, check=True, capture_output=True).stdout, dtype=np.float32).copy()


def hear(a):
    with torch.no_grad(): p = M(**fe(a[:480000], sampling_rate=16000, return_tensors="pt")).logits.softmax(-1)[0].numpy()
    return float(p[int(I)]), " ".join(f"{N[int(i)]} {p[i]:.2f}" for i in p.argsort()[::-1][:3])


k = int(sys.argv[2]) if len(sys.argv) > 2 else 0
if k:
    from datasets import Audio, load_dataset
    for c in ("IRQ", "SAU", "EGY", "MSA"):
        try: d = load_dataset("SWivid/Habibi", c, split="test", streaming=True).cast_column("audio", Audio(decode=False))
        except Exception as x: print("REAL", c, type(x).__name__, str(x)[:160], flush=True); continue
        r = []
        for x in d:
            if len(r) >= k: break
            try: r.append(hear(pcm(x["audio"]["bytes"])))
            except Exception: pass
        print("REAL", c, len(r), "people's clips, heard as Iraqi:", sum(t.startswith("IRA") for _, t in r), "middle chance", round(float(np.median([a for a, _ in r])), 2) if r else "", "|", [t.split()[0] for _, t in r], flush=True)
G = {}  # single lines of one actor (live-MODEL-s.wav, live-MODEL-m.wav) are heard together: one second is too short for an accent
for f in sorted(x for x in Path(sys.argv[1]).rglob("*") if x.suffix in (".wav", ".mp3")):
    G.setdefault(re.sub(r"-(s\d?|m|f)$", "", str(f.relative_to(sys.argv[1]).with_suffix(""))), []).append(f)
for g, F in G.items():
    p, t = hear(np.concatenate([pcm(f.read_bytes()) for f in F])); print("ACCENT", g, "Iraqi", round(p, 2), "|", t, flush=True)
