# Reads the same opening with six voices, so that the owner can pick one by ear.
# Each line has its own speed, pitch and pause. Output: out/voices.mp4 and out/voice-N.mp3
import asyncio, os, subprocess
import numpy as np
import edge_tts
from PIL import Image, ImageDraw, ImageFont

SR = 44100
os.makedirs("out", exist_ok=True)

# text, extra speed (%), extra pitch (Hz), pause after (s)
LINES = [
    ("تخيل تنزل للبحر، بدون غواصة.", -6, -2, 0.75),
    ("بأول عشر أمتار، كلشي طبيعي.", 4, 2, 0.35),
    ("بس بعد شوية، صدرك يبدي ينضغط.", 2, 0, 0.45),
    ("والضوه فوگاك يصغر، ويصغر، لحد ما يختفي.", -8, -4, 0.8),
    ("وفجأة، تسمع صوت من الظلام.", -4, -6, 0.9),
    ("وما تعرف، هذا شنو.", -12, -8, 0.7),
    ("ماذا لو كملت للقاع؟", -6, 4, 0.6),
]

# number, voice, base speed (%), base pitch (Hz), bass boost (dB)
VOICES = [
    (1, "ar-IQ-BasselNeural", 2, -16, 5),
    (2, "ar-IQ-BasselNeural", 10, -4, 3),
    (3, "ar-SA-HamedNeural", 4, -12, 5),
    (4, "en-US-AndrewMultilingualNeural", 2, -6, 4),
    (5, "en-US-BrianMultilingualNeural", 2, -4, 4),
    (6, "ar-IQ-RanaNeural", 4, -6, 2),
]


def ff(args, data=None):
    return subprocess.run(["ffmpeg", "-v", "error", "-y", *args], input=data, check=True, capture_output=True).stdout


async def speak(text, voice, rate, pitch):
    for k in range(4):
        try:
            audio = b""
            async for ev in edge_tts.Communicate(text, voice, rate=f"{rate:+d}%", pitch=f"{pitch:+d}Hz").stream():
                if ev["type"] == "audio":
                    audio += ev["data"]
            if audio:
                return audio
        except Exception as e:
            print("retry", voice, k, e, flush=True)
        await asyncio.sleep(2 * (k + 1))
    raise RuntimeError("no audio from " + voice)


async def read(voice, rate, pitch):
    parts = [np.zeros(int(0.35 * SR), np.float32)]
    for text, dr, dp, pause in LINES:
        mp3 = await speak(text, voice, rate + dr, pitch + dp)
        a = np.frombuffer(ff(["-i", "-", "-ac", "1", "-ar", str(SR), "-f", "f32le", "-"], mp3), np.float32)
        loud = np.where(np.abs(a) > 0.008)[0]
        parts += [a[max(0, loud[0] - 700):loud[-1] + 3500], np.zeros(int(pause * SR), np.float32)]
    return np.concatenate(parts)


def card(n):
    im = Image.new("RGB", (1080, 1080), (3, 10, 24))
    d = ImageDraw.Draw(im)
    f = ImageFont.truetype("/usr/share/fonts/truetype/dejavu/DejaVuSans-Bold.ttf", 420)
    d.text((540, 340), str(n), font=f, fill=(255, 194, 74), anchor="mm")
    im.save(f"/tmp/card{n}.png")


async def main():
    done = []
    for n, voice, rate, pitch, bass in VOICES:
        try:
            a = await read(voice, rate, pitch)
        except Exception as e:
            print("SKIPPED", n, voice, e, flush=True)
            continue
        chain = (f"highpass=f=55,equalizer=f=115:t=q:w=1:g={bass},equalizer=f=320:t=q:w=1:g=-2,"
                 "equalizer=f=4200:t=q:w=1:g=3,acompressor=threshold=-20dB:ratio=3:attack=8:release=120:makeup=2,"
                 "aecho=0.9:0.6:45|75:0.07|0.04,loudnorm=I=-14:TP=-1.5")
        ff(["-f", "f32le", "-ar", str(SR), "-ac", "1", "-i", "-", "-af", chain, "-ar", str(SR), f"/tmp/v{n}.wav"], a.astype(np.float32).tobytes())
        ff(["-i", f"/tmp/v{n}.wav", "-b:a", "192k", f"out/voice-{n}.mp3"])
        card(n)
        ff(["-loop", "1", "-framerate", "30", "-i", f"/tmp/card{n}.png", "-i", f"/tmp/v{n}.wav", "-filter_complex",
            "[1:a]asplit[a][b];[b]showwaves=s=900x260:mode=cline:rate=30:colors=0x7fe9ff[w];[0:v][w]overlay=90:680:shortest=1,format=yuv420p[v]",
            "-map", "[v]", "-map", "[a]", "-c:v", "libx264", "-crf", "20", "-c:a", "aac", "-b:a", "192k", "-ac", "2", "-shortest", f"/tmp/p{n}.mp4"])
        done.append(n)
        print("voice", n, voice, "seconds", round(len(a) / SR, 1), flush=True)
    with open("/tmp/list.txt", "w") as f:
        f.writelines(f"file '/tmp/p{n}.mp4'\n" for n in done)
    ff(["-f", "concat", "-safe", "0", "-i", "/tmp/list.txt", "-c", "copy", "-movflags", "+faststart", "out/voices.mp4"])


asyncio.run(main())
