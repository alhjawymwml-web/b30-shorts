# Uses the voice, music and timing code of cosmos/prepare.py with the ocean script.
# The voice is one Gemini audio file, cut into scenes by flash/voice.py.
import json, os, sys

VOICE_URL = "https://zapier-dev-files.s3.amazonaws.com/cli-platform/20811/JwsuR3_Uv4tGn6XfTQuVAO3HcC-OLOuiwpLmQZ1ejvAN3iF0CWZl71BhgLfe_R8cgE9ehaptZDdCbv_Llfg2FFwbyy1CDops4zBlnILMgZPIUssVxnUZq8Njw-LCqnARitmGQ6-9DDh8gcmDxgkOozdSJ648Zqv6Ww2tQpApFvg"
src = open("cosmos/prepare.py", encoding="utf-8").read()
head, tail = src.split("\nfor f in (jupiter", 1)


def swap(old, new):
    global head
    if old not in head:
        raise SystemExit(f"ocean/prepare.py: not found in cosmos/prepare.py: {old}")
    head = head.replace(old, new)


swap("cosmos/script.json", "ocean/script.json")
swap("public/cosmos/mix.wav", "public/ocean/mix.wav")
swap("props-cosmos.json", "props-ocean.json")
# Chords go down with the dive, then open again for the last scene.
swap("roots = [33, 33, 36, 38, 40, 41, 43, 45]", "roots = [45, 43, 41, 40, 38, 36, 33, 40]")
os.makedirs("public/ocean", exist_ok=True)
os.makedirs("/tmp/flash", exist_ok=True)
links = json.load(open("voices/flash.json", encoding="utf-8"))
links["ocean"] = VOICE_URL
json.dump(links, open("voices/flash.json", "w", encoding="utf-8"), indent=1)
sys.path.insert(0, "flash")

voice = '''

from voice import voiceover


def _decode(path):
    return np.frombuffer(run_ff(["-i", path, "-ac", "1", "-ar", str(SR), "-f", "f32le", "-"]), np.float32).copy()


_parts = voiceover({"id": "ocean", "s": json.load(open("ocean/script.json", encoding="utf-8"))["scenes"]}, _decode, SR)


async def speak(text, path):
    words, a = _parts[int(path.split("/c")[1].split(".")[0])]
    run_ff(["-f", "f32le", "-ar", str(SR), "-ac", "1", "-i", "-", path], a.astype(np.float32).tobytes())
    return words
'''
exec(compile(head + voice + "\n\nasyncio.run(main())\n", "ocean-prepare", "exec"))
