# Uses the voice, music and timing code of cosmos/prepare.py with the ocean script.
import os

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
exec(compile(head + "\n\nasyncio.run(main())\n", "ocean-prepare", "exec"))
