# Publishing log and automatic posting (newest notes; read after HANDOFF.md)

## Status on 2026-12-22, 10:00 Baghdad
- Cosmos version 8 is PUBLISHED on both platforms. Do not post it again. Instagram: Buffer post 6b2a1aa7cf19cfddfe098272. YouTube: https://www.youtube.com/watch?v=Vey1OZjSrx0 (uploaded by hand by the owner).
- At 09:54 the owner asked to keep posting also when he is away. So the Zapier workflow "b30 Shorts to YouTube" is published and ON, with public values. Trigger status: active.
- `ocean 1` (first render of the ocean video) started at 10:00. NOT checked yet.

## How automatic posting works
1. A video is rendered as a pre-release (test). Zapier skips pre-releases.
2. After it was looked at and is good, add its tag to `queue` in `queue.json`, for example `"ocean-test9"`. Only checked videos go in the queue.
3. Monday, Wednesday and Saturday at 16:00 UTC (19:00 Baghdad), `scripts/post_next.sh` takes the first tag and makes a full release `post-TAG`. Zapier then posts it to Instagram (Buffer, share now) and YouTube (public).
4. An empty queue means that nothing is posted. The log of the last scheduled run is `logs/last-post.txt`.
- The queue script has not run yet. Check the first scheduled run.

## Known problem
- Uploads through Zapier to YouTube fail with error 429 (too many requests); five failures on 2026-12-22 up to 09:55, also with a small file. Instagram works. The workflow tries YouTube again every 3 hours, up to 8 times, only for error 429. If it still fails, the owner must upload by hand.
- To test: run the workflow with input `b30_test: true` (private YouTube upload, Instagram draft).
- A test draft "تجربة خاصة - للحذف" is in Buffer. The owner can delete it.

## Ocean video
- Script `ocean/script.json`, engine `ocean/engine.js`, text `ocean/index.jsx`, audio `ocean/prepare.py` (reuses cosmos/prepare.py), render `scripts/modes/ocean.sh`. Run with `ocean N` or `ocean N stills` in run.txt. Stills: `ocean/out/stills-RUN.jpg`. Video: pre-release `ocean-testRUN`.
- Next ideas in the same style: journey to the center of the Earth, inside the human body.
