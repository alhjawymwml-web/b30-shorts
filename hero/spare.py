"""A free spare voice (Bassel, Iraqi) for each person of a comedy episode who has no Gemini file yet: python3 hero/spare.py hero/h01.json"""
import asyncio, json, os, subprocess, sys
import edge_tts

ep = json.load(open(sys.argv[1], encoding="utf-8"))
HOW = {"c": ("+22%", "+28Hz"), "p": ("-4%", "-32Hz"), "h": ("+12%", "+8Hz")}


async def main():
    for w in ep["voices"]:
        f = f"/tmp/flash/voice-{ep['id']}{w}.wav"
        if os.path.exists(f):
            continue
        parts = []
        for k, l in enumerate(l for l in ep["lines"] if l["who"] == w):
            m = f"/tmp/flash/{w}{k}.mp3"
            for n in range(4):
                try:
                    await edge_tts.Communicate(l["say"], "ar-IQ-BasselNeural", rate=HOW[w][0], pitch=HOW[w][1]).save(m); break
                except Exception as e:
                    print("retry", type(e).__name__); await asyncio.sleep(3 * n + 3)
            parts.append(m)
        inp = [a for m in parts for a in ("-i", m)]
        flt = "".join(f"[{k}:a]aresample=24000,silenceremove=start_periods=1:start_threshold=-45dB,apad=pad_dur=0.5[a{k}];" for k in range(len(parts))) + "".join(f"[a{k}]" for k in range(len(parts))) + f"concat=n={len(parts)}:v=0:a=1"
        subprocess.run(["ffmpeg", "-v", "error", "-y", *inp, "-filter_complex", flt, "-ac", "1", f], check=True); print("SPARE_VOICE", w)


asyncio.run(main())
