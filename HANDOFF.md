# b30-shorts: project notes for the next chat

The owner writes Iraqi Arabic, works only from an Android phone, and has no computer. Reply in Iraqi Arabic.

## Goal
A YouTube Shorts channel named "ب30 ثانية" (@anbqi): Arabic motion graphics, about 30 seconds each, made and published automatically.

## How it works
1. `episodes/NN.json` holds the script. Each scene has `art`, `bg`, `say`, and optional `big` and `unit`.
2. `scripts/prepare.py` makes the voice (edge-tts, ar-IQ-BasselNeural), the music, the sound effects and the timing.
3. Remotion (`src/index.jsx`, `src/Art.jsx`) renders the video. Art names: scroll, hour, calendar, hourglass, daynight, books, bed, ask. Several drawings are specific to episode 1, so new episodes need new art.
4. `.github/workflows/render.yml` runs `scripts/run.sh` on Monday, Wednesday and Saturday at 16:00 UTC (19:00 Baghdad), and on every change to `run.txt`.
5. A scheduled run renders the first episode not listed in `state.json`, publishes a GitHub release, and marks the episode as done. No episode left means no video.
6. The Zapier workflow "b30 Shorts to YouTube" uploads the mp4 of each new release to YouTube and skips pre-releases.

## run.txt commands (change the number to run again)
- `01 2`: test render of episode 01, made as a pre-release
- `brand 2`: flat avatar and banner, saved in `brand/`
- `avatar3d 2`: Blender 3D avatar, saved as `brand/avatar3d.png`

The log of the last run is `logs/last.txt`. A contact sheet of the last video is `preview.jpg`.

## Status on 2026-12-22
- Episode 01 is public: https://www.youtube.com/watch?v=cRBssBHQcA4
- Channel name, description and keywords are set. The owner must upload the avatar and banner by hand in the YouTube app.
- The Zapier workflow is an unpublished draft and is OFF. Its code has `PRIVACY = "private"`; automatic public posting needs `public`, then publish and enable.
- The owner asked for full automation, but has not yet answered the last question on turning on automatic public posting. Confirm first.
- The 3D avatar was started and not yet checked.

## Next steps
1. Check `brand/avatar3d.png` and fix it if needed.
2. Write three episodes with new art: why you wake up tired, where your salary goes, the year 2026 in 30 seconds. Check facts first.
3. Test each one, then turn on the Zapier workflow after the owner confirms.

## Limits
- Zapier cannot edit files under `.github/workflows/`; the owner must do that in the GitHub website.
- edge-tts uses an unofficial Microsoft Edge service. Check the terms for commercial use before monetization.
- GitHub turns off schedules in public repositories after 60 days without activity.
- This repository is public. Never store passwords or keys here.
