# Publishing log and automatic posting (newest notes; where other notes differ, this file is right)

## Status on 2026-12-22, 13:20 Baghdad
- Cosmos version 8 is PUBLISHED on both platforms. Do not post it again. Instagram: Buffer post 6b2a1aa7cf19cfddfe098272. YouTube: https://www.youtube.com/watch?v=Vey1OZjSrx0 (uploaded by hand by the owner).
- Automatic posting: the Zapier workflow "b30 Shorts to YouTube" is published and ON, with public values. The owner asked for this at 09:54.
- Ocean: `ocean-test10` was checked in 16 frames (Stewdio file "شنو أكو بقاع البحر؟ - معاينة", composition "البحر - نسخة 2"), 33.9 s, -13.9 LUFS. It is in `queue.json` and is due on Wednesday 2026-12-23 at 19:00 Baghdad. If the owner asks for changes, take it out of the queue first.
- After Wednesday the queue is empty. No new episode is built yet.

## How automatic posting works
1. A video is rendered as a pre-release (test). Zapier skips pre-releases.
2. After it was looked at and is good, add its tag to `queue` in `queue.json`. Only checked videos go in the queue.
3. Monday, Wednesday and Saturday at 16:00 UTC (19:00 Baghdad), `scripts/post_next.sh` takes the first tag and makes a full release `post-TAG`. Zapier then posts it to Instagram (Buffer, share now) and YouTube (public).
4. An empty queue means that nothing is posted. The log of the last scheduled run is `logs/last-post.txt`.
- The queue script has not run yet. Check the first scheduled run on 2026-12-23.

## Known problem
- Uploads through Zapier to YouTube are refused: error 429 (too many requests) in the morning, and "This action has been throttled without retry" at 13:15. No upload through Zapier has worked since the first episode. Instagram works.
- The workflow tries YouTube again every 3 hours, up to 8 times, for error 429 and, since 13:16, also for "throttled". If it still fails, the owner must upload by hand in the YouTube app.
- To test: run the workflow with input `b30_test: true` (private YouTube upload, Instagram draft).
- Buffer holds two drafts: the test "تجربة خاصة - للحذف" (the owner can delete it) and episode 01 (never posted on Instagram).

## Ocean video
- Script `ocean/script.json`, engine `ocean/engine.js`, text `ocean/index.jsx`, audio `ocean/prepare.py` (reuses cosmos/prepare.py), render `scripts/modes/ocean.sh`. Run with `ocean N` or `ocean N stills` in run.txt. Stills: `ocean/out/stills-RUN.jpg`. Video: pre-release `ocean-testRUN`.
- Next ideas in the same style: journey to the center of the Earth, inside the human body.
