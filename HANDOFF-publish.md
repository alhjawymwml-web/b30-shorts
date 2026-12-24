# Publishing log and automatic posting (newest notes; where other notes differ, this file is right)

## Who Wins? (@whowin121), a second channel: daily knockout race (changed on 2026-12-25)
This is separate from the b30 system. It does not use `queue.json`, `run.txt`, `render.yml` or Zapier.
- **The owner rejected** the first version (animals and other small things, league with points). Do not bring back the league or such topics. He wants a strong race.
- **Why countries**: on 2026-12-25 vidIQ showed that Shorts with country flags and knockouts do best in this niche (410K views on a channel with 365 subscribers, 1.3M on one with 21K).
- **Video**: 25 to 35 s. Hook from the first knockout with WHO WINS?, countdown, 12 countries. At two closed gates only the first 8, then the first 4, are safe. Then the final, slow motion at each knockout and at the finish, the winner, and a question for the comments. The track is new every day.
- **What runs**: `.github/workflows/race.yml` (GitHub timers at 16:07, 17:37 and 19:37 Baghdad; often late) → `race/run.sh` → `race/daily.py daily`. The later timers only help when an earlier one failed.
- **Days**: `EXTRA` in `race/daily.py` has 2026-12-25 (the owner asked for it). Every day from `START`, 2026-12-26 (the owner said yes to 2026-12-26 too). To stop: `"enabled": false` in `race/posted.json`.
- **Files**: `race/engine.js` (physics, picture, sound), `race/themes.json` (16 country topics and the new year race), `race/posted.json` (everything posted; the workflow writes it).
- **New year**: `newyear` (2026 vs 2027) has the date 2027-01-01.
- **Flags**: npm `flag-icons` (MIT). Saudi Arabia and Afghanistan are left out on purpose: their flags carry the shahada, and putting it on a ball offends many people. Knocked out balls fade away in a puff of colour; the flag itself is not broken.
- **Quality check** (`quality` in `daily.py`): length, size, sound, loudness, black or frozen picture, flags, knockouts, a fight at the finish, title, and that the file, track, day and title are new. A bad race is made again, 3 times at most.
- **Never twice**: `posted.json`, then a Zernio search for `externalId` `whowin-DATE`, then an `Idempotency-Key`. It posts only to the channel id `UCKcA8PkB3xUHkvoJ29kV42Q` (Zernio shows an old channel name, بس العراقي يحلها, so do not check by name).
- **Errors**: any problem ends with exit code 1, so GitHub marks the run as failed and sends an email.
- **Releases `race-DATE` must stay PRE-releases.** A full release would start the Zapier workflow of b30 and post the race there.
- **Test**: write `test YYYY-MM-DD` in `race/run.txt`, or press Run workflow on GitHub. It makes the pre-release `race-DATE` and posts nothing. On that day the same checked video is posted.
- `race-test-4` (food) is public: https://www.youtube.com/watch?v=-6EbOKlxrqE. Do not post it again. The release `race-2026-12-27` still has the rejected animals video; `daily.py` replaces it on that day because the topic is different.
- Zernio's free plan covers 2 accounts with unlimited posts (web search, 2026-12-24). The key is only in the GitHub secret `ZERNIO_API_KEY`.

### Next for Who Wins?
1. 2026-12-25 after 16:07 Baghdad: check that the first race is public and that `race/posted.json` has it. This is the first real post by `daily.py` and the first start by the timer.
2. 2026-12-26: the Arab countries race goes out by itself. Check it.
3. 2027-01-01: check the new year race. After about 10 races compare the retention and make more of what works. The 16 topics end about 2027-01-10; after that they come back as "Round 2" on a new track.

### 3D trial (2026-12-25)
- `race/lab3d/` draws the same race in 3D (Three.js in headless Chrome, no graphics card). `make3d.js` takes `race/engine.js` as it is and swaps only the drawing. If `engine.js` changes, it may stop with "engine.js changed".
- `bash race/lab3d/run3d.sh TOPIC SEED FOLDER` makes the video, about 6 minutes on 4 cores. The daily race does not use it.
- One trial (world, seed 202612251, Germany wins, 30.4 s) was sent to the owner. It is not posted. Waiting for the answer. If yes: post one 3D race and compare it with the 2D ones. Not tried on GitHub Actions yet.

## b30 without Zapier (built on 2026-12-25, still OFF)
- `b30/post.py` and `.github/workflows/b30.yml` post the next video of `queue.json` to YouTube, TikTok and Instagram through the Buffer API (free plan: 3 channels, API key included). GitHub timers at 17:47, 19:17 and 21:17 Baghdad.
- It makes no full release, so the Zapier workflow does not start from it.
- **Needed from the owner**: connect the b30 YouTube channel in Buffer, and save a Buffer API key (publish.buffer.com/settings/api) as the GitHub secret `BUFFER_API_KEY`.
- **Then**: write anything in `b30/test.txt` on main. `test` makes and deletes a draft on each channel and posts nothing.
- **Switch, in this order, after TEST_OK**: turn off "b30 Daily Post" and "b30 Shorts to YouTube" in Zapier, then set `"enabled": true` in `b30/state.json`. Never have both on. The backup timer in `render.yml` makes full releases and pops the queue: remove its `schedule` at the same time. Do all this before 2027-01-05.
- It posts to YouTube only when the channel in Buffer is `UCGuHTDHinfaEluz8n35FkOQ` (b30), never to Who Wins?. A platform that fails is tried again by the later timers, alone. After 20 hours it is left out and written to `missed` in `b30/state.json`.
- Tested only with a fake Buffer (17 cases). The API shape is from Buffer's own npm package `@bufferapp/cli` 3.1.0.
- "b30 Voice Maker" also ends with Zapier. Voices 09 to 28 should be ready before that. For newer episodes a free Gemini key in a GitHub secret is needed.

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
- Episodes 09 to 28 still need the new voice (tried on 2026-12-25 at 02:47 Baghdad: the free day limit was used up; the noon run makes 09 to 18, the next day 19 to 28). After Voice Maker renders them: look at the contact sheets, then add the tags to `queue.json`.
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
