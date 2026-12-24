# Publishing log and automatic posting (newest notes; where other notes differ, this file is right)

## Status on 2026-12-24
- Cosmos and ocean are PUBLISHED on YouTube and Instagram. Do not post them again.
- Episode 01 of the first series (phone, 10 years) is on YouTube only. It is a draft in Buffer.
- On 2026-12-24 the owner said to decide freely and to build an automatic queue for 4 weeks.
- New series "flash": 28 episodes, about 20 seconds each, one a day. `queue.json` holds the order. Episode 08 is about the new year, so it must go out on 2027-01-01.

## Daily posting
1. The Zapier workflow "b30 Daily Post" runs at 18:00 Baghdad (15:00 UTC) and writes `post TIME` to `run.txt`.
2. This push runs `scripts/modes/post.sh`, then `scripts/post_next.sh`. It takes the first tag of `queue.json` and makes the full release `post-TAG`.
3. The Zapier workflow "b30 Shorts to YouTube" posts each full release to Instagram (Buffer) and YouTube (public).
4. The GitHub timer (Monday, Wednesday, Saturday 16:00 UTC, often hours late) is only a backup. `post_next.sh` posts at most one video in 16 hours.
- To stop: turn off "b30 Daily Post" in Zapier and empty `queue` in `queue.json`.
- YouTube uploads through Zapier are often refused with error 429. The workflow tries again every 3 hours, up to 8 times. The ocean video went through on try 5.

## Flash series
- Scripts: `flash/eps/week1.json` to `week4.json`. Engine: `flash/index.jsx` (layouts hero, rain, vs, bar, grid, path, size, ring, stack, zoom, earth, ask). Voice, music, icons: `flash/prepare.py`. Icons: Microsoft Fluent Emoji (MIT).
- `run.txt` commands: `flash N 01-07` renders pre-releases `flash-ID-RUN`; `patch N 01-07` first applies `flash/patch.json`; `sheets N TAG TAG` makes a contact sheet `flash/out/check-RUN.jpg`.
- Keep about 7 episodes in one run. A run stops after 45 minutes.
- Facts were checked with web searches. Sources are in the description of each video.

## Channel numbers on 2026-12-24
- Views: cosmos 1,918, ocean 962 after 6 hours, phone 916. 3 subscribers.
- Early data: about 2 of 3 viewers swipe away at the start. So flash episodes start with the hook and stay near 20 seconds.

## Next
1. After about 10 episodes, compare `engagedViews` and `averageViewPercentage` (YouTube Analytics) and make more of what works.
2. Write new episodes before the queue ends.
3. Automatic replies with Manychat.
