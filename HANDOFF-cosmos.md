# Cosmos video notes (read after HANDOFF.md)

The owner did not like the episode 1 style enough for Instagram. He asked for a stronger, viral, professional motion graphics video. This one replaces it as the first Reel.

- Topic: size comparison from Earth to the visible universe, then back to "you". Script: `cosmos/script.json`.
- Audio and textures: `cosmos/prepare.py`. 3D engine (three.js 0.170): `cosmos/engine.js`. Text and captions: `cosmos/index.jsx`. Render steps: `scripts/modes/cosmos.sh`.
- Run it with `cosmosfix N` in `run.txt` (applies `cosmos/patch.py`, renders, measures loudness); `cosmosfix N stills` renders preview stills only. Stills are saved as `cosmos/out/stills-RUN.jpg`, the video as the pre-release `cosmos-testRUN`. A full run takes about 10 minutes.
- Runs 5 and 6 worked (32.9 s, 1080x1920, about 42 MB). Faults seen in run 6 on 2026-12-22: the start of the galaxy scene was pure white, Jupiter was overexposed, the last scene showed the Atlantic instead of the Middle East.
- `cosmos/patch.py` fixes these and adds a pin on Baghdad at the end. Run 7 (`cosmosfix 1`) started 2026-12-22, 09:05 Baghdad. Check its stills, the video and the loudness at the end of `logs/last.txt`.
- To look at the video, add the release URL to the Stewdio file "شكد حجمك بالكون؟ - معاينة" with create_assets, place it in a composition, and use capture_node with times. That file is also how the owner previews it.
- Facts checked on 2026-12-22 against web sources: about 1,300 Earths in Jupiter and 1.3 million in the Sun by volume; Betelgeuse about 700 times the Sun (NASA); TON 618 at 40 to 66 billion solar masses is more than 20 times as wide as the orbit of Neptune; Milky Way 100 to 400 billion stars (NASA); the number of galaxies is an estimate, hundreds of billions up to 2 trillion.
- Earth textures come from the three.js repository examples.
- The Zapier draft "b30 Shorts to YouTube" also sends an Instagram Reel through Buffer. It is unpublished, with test values (PRIVACY private, INSTAGRAM_METHOD draft). For automatic public posting: `public` and `share_now`, then publish and enable.
- Next episode: `ocean/script.json`. All facts have sources. It waits for the owner's approval; no 3D scenes built yet.
- Do not publish on YouTube or Instagram, and do not turn on automatic posting, before the owner confirms.
