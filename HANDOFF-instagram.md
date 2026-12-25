# Instagram notes (read after HANDOFF.md)

Status on 2026-12-22:
- The Instagram account is now @b30sec. Its old name was jhv.as, and Buffer still shows the old name (checked 2026-12-25: jhv.as no longer exists as a public profile, and @b30sec has the two episodes that were posted through Buffer). It is a professional account. It is connected to Buffer with the Instagram login, without a Facebook Page, because linking Facebook failed.
- Buffer is connected to Zapier. Use the Zapier action "Add to Queue" (app Buffer, action key `update`) with `ig_post_type: reels` and `scheduling_type: direct`. Look up the organization and channel IDs with inspect_zapier_actions.
- Episode 01 was saved in Buffer as a draft Reel. The upload from the GitHub release URL worked. Check whether it was published before posting it again.
- `brand/avatar3d.png` was checked and is good. It is the profile picture for YouTube and Instagram.

Next:
1. Publish episode 01 as a Reel only after the owner confirms.
2. Add an Instagram step to the Zapier workflow "b30 Shorts to YouTube" so that each new episode goes to both platforms. Test it, and ask before turning on automatic public posting.
3. Later: automatic replies to comments and direct messages with Manychat. Follow the Meta rules (one private reply per comment, 24-hour window) and tell people that replies are automatic.
