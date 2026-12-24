# Publishing log and automatic posting (newest notes; where other notes differ, this file is right)

## Voice (changed on 2026-12-24)
- The owner REJECTED the old edge-tts voice: it sounded Egyptian and many Iraqi words were wrong. Never post a release with the old voice (flash releases with a run number below 32, `ocean-test10`, `cosmos-test8`).
- He chose the Gemini voice "Puck" (`gemini-3.8-flash-tts`) and approved publishing with it after hearing episodes 01 and 03.
- Gemini reads the prompt word for word. Send only the script, never instructions.
- The free limit is 10 audio files a day (it resets at about 11:00 Baghdad) and about 3 a minute.
- The Zapier workflow "b30 Voice Maker" runs at 12:00 Baghdad. It makes voices for flash episodes that are missing in `voices/flash.json` (at most 10), saves the links, and writes `flash TIME IDS` to `run.txt` for a test render. It posts nothing and does not change the queue.
- `flash/voice.py` downloads the voice, finds the word times and cuts the scenes to fit.
- The Gemini key is only in the Zapier connection. This repository is public: never put keys here.

## Status on 2026-12-24
- Cosmos and ocean (old voice) are public on YouTube and Instagram. Cosmos is also public on TikTok. Do not post them again there.
- The ocean video is being rendered again with the new voice (`ocean-testRUN`).
- `queue.json` holds episodes 01 to 08 with the new voice, one a day from 2026-12-25. Episode 08 is about the new year, so it must go out on 2027-01-01 (place 8).
- Episodes 09 to 28 still need the new voice. After Voice Maker renders them: look at the contact sheets, then add the tags to `queue.json`.
- The Zapier trial ends on 2027-01-05. Posting may stop then.

## Daily posting
1. The Zapier workflow "b30 Daily Post" runs at 18:00 Baghdad (15:00 UTC) and writes `post TIME` to `run.txt`.
2. This push runs `scripts/modes/post.sh`, then `scripts/post_next.sh`. It takes the first tag of `queue.json` and makes the full release `post-TAG`.
3. The Zapier workflow "b30 Shorts to YouTube" posts each full release to TikTok and Instagram (Buffer) and YouTube (public).
4. The GitHub timer (Monday, Wednesday, Saturday 16:00 UTC, often hours late) is only a backup. `post_next.sh` posts at most one video in 16 hours.
- To stop: turn off "b30 Daily Post" in Zapier and empty `queue` in `queue.json`.
- YouTube uploads through Zapier are often refused with error 429. The workflow tries again every 3 hours, up to 8 times. The ocean video went through on try 5.

## Flash series
- 28 episodes, about 20 seconds each. Scripts: `flash/eps/week1.json` to `week4.json`. Engine: `flash/index.jsx` (layouts hero, rain, vs, bar, grid, path, size, ring, stack, zoom, earth, ask). Music and icons: `flash/prepare.py`. Icons: Microsoft Fluent Emoji (MIT).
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
