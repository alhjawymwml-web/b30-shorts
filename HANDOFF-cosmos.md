# Cosmos video notes (read after HANDOFF.md)

The owner did not like the episode 1 style enough for Instagram. He asked for a stronger, viral, professional motion graphics video. This one replaces it as the first Reel.

- Topic: size comparison from Earth to the visible universe, then back to "you". Script: `cosmos/script.json`.
- Audio and textures: `cosmos/prepare.py`. 3D engine (three.js 0.170): `cosmos/engine.js`. Text and captions: `cosmos/index.jsx`. Render steps: `scripts/modes/cosmos.sh`.
- Run it with `cosmos N` in `run.txt`; `cosmos N stills` renders preview stills only. Stills are saved as `cosmos/out/stills-RUN.jpg`, the video as the pre-release `cosmos-testRUN`.
- First run (run 4) failed: "waiting for the page to render" timed out. Likely cause, found by reading the code: the galaxy placement loop in `deep()` could never end for galaxies close to the camera. `cosmos.sh` now patches `engine.js` and commits it.
- Second run (`cosmos 2`) started 2026-12-22, 08:07 Baghdad: result not checked. Check the stills, the time per still in `logs/last.txt`, and the release. The GitHub job stops after 45 minutes.
- Facts checked on 2026-12-22 against web sources: about 1,300 Earths in Jupiter and 1.3 million in the Sun by volume; Betelgeuse about 640 to 764 times as wide as the Sun (NASA says about 700); TON 618 at 40 to 66 billion solar masses is more than 20 times as wide as the orbit of Neptune; the number of galaxies is an estimate, hundreds of billions up to 2 trillion. The Milky Way figure (at least 100 billion stars) was not checked again.
- Earth textures come from the three.js repository examples.
- The Zapier draft "b30 Shorts to YouTube" now also sends an Instagram Reel through Buffer. It is unpublished, with test values (YouTube private, Buffer draft).
- Do not publish on YouTube or Instagram, and do not turn on automatic posting, before the owner confirms.
