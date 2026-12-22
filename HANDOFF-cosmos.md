# Cosmos video notes

DONE. Version 8 (`cosmos-test8`) is published on YouTube and Instagram. Do not post it again.
Newest status, queue and ocean notes: `HANDOFF-publish.md`.

- Script: `cosmos/script.json`. Audio and textures: `cosmos/prepare.py`. 3D engine (three.js 0.170): `cosmos/engine.js`. Text and captions: `cosmos/index.jsx`. Render steps: `scripts/modes/cosmos.sh`.
- Run with `cosmosfix N` in `run.txt`; `cosmosfix N stills` renders preview stills only. A full run takes about 10 minutes.
- To look at a video, add the release URL to a Stewdio file with create_assets, place it in a composition with anchor="0 0" on both the composition and the video, and use capture_node with times.
- Facts checked on 2026-12-22: about 1,300 Earths in Jupiter and 1.3 million in the Sun by volume; Betelgeuse about 700 times the Sun (NASA); TON 618 at 40 to 66 billion solar masses is more than 20 times as wide as the orbit of Neptune; Milky Way 100 to 400 billion stars (NASA); the number of galaxies is an estimate, hundreds of billions up to 2 trillion.
- Earth textures come from the three.js repository examples.
