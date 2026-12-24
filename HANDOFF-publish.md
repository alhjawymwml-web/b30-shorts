# Publishing log and automatic posting (newest notes; where other notes differ, this file is right)

## Who Wins? (@whowin121), a second channel: daily marble race (written on 2026-12-24)
This is separate from the b30 system. It does not use `queue.json`, `run.txt`, `render.yml` or Zapier.
- **What runs**: `.github/workflows/race.yml` (GitHub timers at 16:07, 17:37 and 19:37 Baghdad; often late) → `race/run.sh` → `race/daily.py daily`. The first timer posts. The others only help when the first one failed: a posted day is never posted again.
- **Start**: `START` in `race/daily.py` is 2026-12-27. Before that day the timers do nothing. To stop: `"enabled": false` in `race/league.json`.
- **Files**: `race/engine.js` (physics, picture, sound; the old code inside `race.yml`, `part2.js` and `post.sh` was moved here or replaced), `race/themes.json` (34 topics and the new year race), `race/league.json` (points and everything posted; the workflow writes it).
- **Video**: 25 to 35 s. Hook from just before the finish with WHO WINS?, countdown, race, slow motion finish, winner, league table, question for the comments. The track is built from 8 kinds of blocks and changes every day.
- **League**: six fixed teams (RED, BLUE, GREEN, YELLOW, PURPLE, PINK). Each topic gives them six racers in this order. Points 10, 8, 6, 4, 2, 1. A season is 30 races. The code picks an exciting race and never looks at who wins.
- **New year**: `newyear` (2026 vs 2027) has the date 2027-01-01 and gives no points.
- **Quality check** (`quality` in `daily.py`): length, size, sound, loudness, black or frozen picture, icons, points, title, and that the file, track, day and title are new. A bad race is made again, 3 times at most.
- **Never twice**: `league.json`, then a Zernio search for `externalId` `whowin-DATE`, then an `Idempotency-Key`. It posts only to the channel id `UCKcA8PkB3xUHkvoJ29kV42Q` (Zernio shows an old channel name, بس العراقي يحلها, so do not check by name).
- **Errors**: any problem ends with exit code 1, so GitHub marks the run as failed and sends an email. For timers GitHub writes to the person who last changed the cron lines.
- **Releases `race-DATE` must stay PRE-releases.** A full release would start the Zapier workflow of b30 and post the race there.
- **Test**: write `test YYYY-MM-DD` in `race/run.txt`, or press Run workflow on GitHub. It makes the pre-release `race-DATE` and posts nothing. On that day the same checked video is posted, so what the owner saw is what goes out. If the league table changed after the test, the video is made again.
- `race-test-4` (food) is public: https://www.youtube.com/watch?v=-6EbOKlxrqE. Do not post it again. It is in `league.json`.
- Zernio's free plan covers 2 accounts with unlimited posts (web search, 2026-12-24). The key is only in the GitHub secret `ZERNIO_API_KEY`.

### Checked on 2026-12-24, and not checked yet
- Checked outside GitHub: a full video for 2026-12-27 (33.7 s, passed), pictures of four topics with the new year race, and 13 posting cases against a fake Zernio.
- Checked on GitHub (run 8): the test for 2026-12-27 passed, the Zernio key works and the channel was found by its id. The owner got the link of https://github.com/alhjawymwml-web/b30-shorts/releases/tag/race-2026-12-27
- Not checked yet: a real post by `daily.py`, and a run started by the timer. Both happen first on 2026-12-27.

### Next for Who Wins?
1. If the owner wants changes to the test video, make them before 2026-12-27 16:00 Baghdad and run the test again. Without changes this video is posted.
2. On 2026-12-27 look at the first real run. On 2027-01-01 look at the new year race.
3. After about 10 races compare the retention, and write more topics before the 34 are used (about 2027-01-30). After that topics come back as a rematch on a new track.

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
