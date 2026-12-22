# Cosmos video notes (read after HANDOFF.md)

The owner did not like the episode 1 style enough for Instagram. He asked for a stronger, viral, professional motion graphics video. This one replaces it as the first Reel.

- Topic: size comparison from Earth to the visible universe, then back to "you". Script: `cosmos/script.json`.
- Audio and textures: `cosmos/prepare.py`. 3D engine (three.js 0.170): `cosmos/engine.js`. Text and captions: `cosmos/index.jsx`. Render steps: `scripts/modes/cosmos.sh`.
- Run it with `cosmos N` in `run.txt`; `cosmos N stills` renders preview stills only. Stills are saved as `cosmos/out/stills-RUN.jpg`, the video as the pre-release `cosmos-testRUN`.
- Status on 2026-12-22, 05:45 Baghdad: first run started, result not checked. Check the stills and `logs/last.txt`, fix errors, then show the owner the video.
- Facts used: about 1,300 Earths in Jupiter and 1.3 million in the Sun by volume; Betelgeuse about 640 to 880 times as wide as the Sun; TON 618 at 40 to 66 billion solar masses is more than 20 times as wide as the orbit of Neptune; at least 100 billion stars in the Milky Way; the number of galaxies is an estimate.
- Earth textures come from the three.js repository examples.
- Do not publish on YouTube or Instagram before the owner confirms.
