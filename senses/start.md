# Start page: read only this at the beginning of a conversation (1-1-2027)

The owner is tired of repeating; tokens are limited. This page + `senses/asks.md` (loaded alone) are enough to begin. Before words or pictures: `senses/taste.md` (what he liked and refused, in his words). **The plan of 90 days, 1-1 to 31-3: `senses/plan90.md`**, counted by `python3 senses/ninety.py` (the board prints it): promised against done, next gate, late steps. The long files (`HANDOFF-publish.md`, `senses/mind.md`, `senses/brain.md`) are searched, never read whole: `python3 senses/mind.py about WORD`, `grep -n WORD HANDOFF-publish.md | cut -c1-300`.
Keep this page under 7,000 letters. Whoever changes a state below changes the line, and adds none for history.

## The three channels
| | Who | Goes out (Baghdad) | How |
|---|---|---|---|
| Who Wins? `@whowin121` | English, countryballs, foreigners | daily 16:07; long film 18:37 | race.yml (`race/themes.json`), long.yml (`race/long.json`) |
| الطابق الجاي `@altabiq.aljay1` | becomes «حمني» on 9-1 | 17:47 on planned days | b30.yml, `queue.json` |
| أبو فرحان `@abufarhan.t`, insta `abufarhan.iq` | Iraqi satire, drawn family | 14:17 on planned days | farhan-post.yml, `farhan/queue.json` |

Posting runs alone since 1-1: GitHub timers come 5 to 11 hours late, so there are nine early ones and one waits for the minute. If at the hour nothing runs: `gh api -X POST repos/alhjawymwml-web/b30-shorts/actions/workflows/NAME.yml/dispatches -f ref=main -f 'inputs[mode]=daily'` (now) or `wait` (up to 5.5 h early); never posts twice. After it: every platform "sent", links to the owner.
Plan and what is late: `python3 senses/board.py` (long: `| head -20`).

## How a film is made (owner's rules, all learned the hard way)
1. First to the owner, in text: the joke in two lines, the first 3 seconds, the end. No voice, no drawing before his yes.
2. Second 0 is a shock or a question, never calm. Something in the film makes one wait for the end.
3. One sentence that people repeat. The person is dead serious. Place, clothes and talk from the Iraqi street: no studio, no suit. Five questions: `senses/iraqis.md`.
4. His own jokes are better than ours: use his words as they are.
5. The finished film goes to him before posting. No = it does not go out. One round of mending, no more.
6. Before it is sent, look at the whole film as a stranger and tell him honestly its weakest thing. A weak film is not sent: made anew or cancelled, the day stays empty.
7. Black comedy, fun and bitter life together, one real pain with a number, for one group of people (`senses/plan90.md`). Every Thursday: seven jokes with numbers, he picks; what worked, what failed, why.
8. `senses/board.py say ID '{"checked":{...}}'`: without first, pull, point, end `studio/make.py` builds nothing.
Everything 2D. أبو فرحان: forty, moustache, dishdasha, voice Charon, acted (see the machine), with the southern `base` of `hero/f15.json`, says «عمك», `draw/house.js` (family), `draw/home.js` (scenes). **Topics come from the owner** (2-1: "تأليفك فاشل"): no film from an idea of our own; we draw, voice and time his. **Hamni is new** (`looks.home` in `draw/hamni4.js`: undershirt, straw fan; serious like أبو نمر and أبو خنجر, complains like أبو حمره; never their names or sentences); first film waits for his topic.

## The machine
- words `hero/fNN.json` + shots `draw/fNN.json` -> voices: `voices/talk.txt` "hero/fNN.json live1" (Google's live models ACT each line; the owner chose this voice blind on 1-1; free at any hour; write `acts` for every person and a situation in every `act`) -> release talk-fNN-RUN (listen.json) -> film: `studio/make.txt` "fNN talk-fNN-RUN/fNN-takeK.wav farhan-fNN-NEWNUMBER code" -> release. Each starts by a push. Try the pictures first: `STILLS=0.5 node draw/home.js ...`.
- Ball dramas `drama/dNN.js/json`: voices ACTED too, `voices/talk.txt` "drama/dNN.json act" (long films "drama/lNN.json act"; "act jp,us" = only these balls), then a test: race.yml `mode=test` `day=DATE` -> release race-DATE. Never push talk.txt while a talk run is going.
- Captions never lower than 1580 of 1920, never over the title; the finished film is looked at whole (24 pictures) and by the agent `stranger` before the owner sees it.
- Save: `bash .github/save.sh "message"`. The reading voices ("hero/fNN.json 3", root `run.txt` "voice N dNN") are only the way back if the live ones are closed; they start again about 11:00.
- Never: payment, keys in files, flags with holy text (Iraq = plain ball), match footage, photo or copied voice of a real person, swearing, sect, party, war, death.

## State now
- Ready: l01 (2-1 18:37). Channel 1 has nothing planned until the new Hamni is there.
- Made on 1-1, sent to the owner, wait for his word (posts written in the queues' `texts`): f16-5 «مبيّن عايش» 8-1, f17-7 «ضربة جزاء» 10-1 before 16:30, f18-3 «خل تشتغل» 12-1. At his yes: into `queue` and `dates`. h10 «نفر ونمشي» waits for the new drawing.
- Who Wins? has all voices: d10 3-1, d09 4-1, d08 16-1 (a war comedy, moved because of the real one), d11 breakfast 8-1, d05 10-1, d12 islands 13-1; long l02 9-1 (tested, looked at, ok).
- f19 `farhan-f19-4` posts 2-1 at 21:00 on four platforms; the owner decided it again knowing of the war (strikes on Iran and in Iraq since 2-1). No film about the war.
- f15 «حلقت أباطي» (joke and end chosen by the owner): `farhan-f15-9`, approved by him 1-1, in the queue for 5-1 14:17.
- Numbers of channel 1 through Zapier end 5-1. Name change 9-1. Reckoning with the owner 10-1: at least one film over 1,000 views, else the idea of that channel changes.
- **YouTube:** the free Buffer refuses YouTube since 29-12. أبو فرحان goes there through Zernio by itself (connected 2-1, both free places are full now); round 1 goes to YouTube on 6-1 after 14:00 by itself (`missed` with `from` in farhan/state.json). Channel 1: on its day, after b30 posted TikTok and Instagram, upload by hand with Zapier `youtube_upload_video` (until 5-1), then clear `missed` in b30/state.json and put the link in its log. From 9-1 a new way is needed.
- أبو فرحان posts on four platforms since 2-1: YouTube through Zernio, Instagram, TikTok (shown as .3jer) and the Facebook page through Buffer. Round 1 goes to the other three on 6-1 by itself (`missed`).

## Only once (due 2-1, `ninety.py` asks for it)
The daily tasks still wake the old, long conversation: expensive. A new conversation needs nothing from the owner: `create_session` with `source_url` https://github.com/alhjawymwml-web/b30-shorts (tested 1-1: repository, saving, scheduled tasks, Zapier, vidIQ are there). Then list_triggers: every enabled task whose persistent_session_id is session_013DXcH85K1LxVuABDVNwcdX is made again for the new one (same time, short prompt: what this page does not say), then the old one is switched off (`enabled` false; deleting was blocked once). Leave "Morning brief" and "Heartbeat" alone. A task that opens a fresh conversation by itself has no repository: useless here. Then delete this part.
- The daily look runs in its own short conversation since 2-1: `senses/watch.md`.
