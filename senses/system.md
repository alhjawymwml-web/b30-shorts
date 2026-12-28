# The system of the firm (the owner, 28-12: "you must make a proper system")

One plan (`senses/plan.json`), one board (`senses/board.py` -> `senses/board.md`), one way for every film. The board reads the real files and releases: a stage is done when its result exists, not when somebody says so.

## The way of a film
| Stage | Done when | At the latest | Who |
|---|---|---|---|
| 1 Text | one message, chosen from two ideas, lines in hero/, stick/hamni/ or drama/ | 3 days before | writer, manager |
| 2 Drawing | every shot has its picture, looked at one by one (2D only) | 2 days before | artist |
| 3 Voice | talk- or voice- release, feelings heard | 2 days before | voice |
| 4 Cut | the film release is newer than the voice | 1 day before | mover, builder |
| 5 Check | gate.py, the stranger, then the manager's own eyes; "ok" in plan.json | 1 day before, 21:00 | stranger, manager |
| 6 Queue | its tag stands on its day | 1 day before, 22:00 | publisher |
Then posted, and after 48 h its numbers go to everybody who worked on it.

## Rules
1. **Red first.** Nothing new is begun while a film is late.
2. **No empty day and no bad film** (Who Wins? see 17). At 22:00 the evening before, a film that is not checked gives its place to its spare and moves two days or more. The spare is named in the plan from the start.
3. **Hot topic = fast lane.** One film a day at most may jump in (trend rule in brain.md). It goes through all six stages in one day; the film it pushes moves back, it is not thrown away.
4. **Scarce things go to the nearest date.** Free voices (20 files a day from 11:00) are given out by the board in that order; films recorded together count once.
5. **Reserve:** checked films ahead: Who Wins? 4, channel 1 seven, أبو فرحان 3. Below that, a reserve film comes before an experiment.
6. **One new thing for each film**, and a kind of film is judged at about ten (tries.py): clearly better = more of it, clearly worse = stop.
7. **Three delays in one stage in a week** (senses/db/board.jsonl): mend that stage before the next film.
8. **Who decides:** posts with a star alone, the others are checked (staff.md). The owner sees the first film of a new figure, and decides names, pictures of pages and anything that costs money. Everything else is the manager's.

## So that the firm wins, not only posts on time (the owner, 28-12: "what must be changed so that the firm succeeds?")
What our own numbers said that day: 20,253 views, 23 followers, 10 films; one film (Mexico) made 10,758 of the views; nearly no comments; 278 file changes to tools against 396 to films in the last two days.
9. **Every channel has a goal in views and followers** (`goals` in plan.json), shown next to the dates: middle of the last five films at 48 h (Who Wins? 5,000, the others 3,000) and 100 followers each by 31-1. A goal, never a promise.
10. **A hit gets a follower.** Three times the middle of the channel = within 3 days a film with the same figures or the same first picture, but ANOTHER situation and ANOTHER ending (YouTube pays nothing for one plot told again, and Ethiopia, the same plot as Mexico, had a tenth of its views) ("after" in the plan). One hit proves nothing: if two followers stay under the middle, the shape was luck.
11. **The first three seconds are a gate.** The stranger says at which second he would leave ("swipe"). Under 3 the film is not checked: change the opening, show it to a new stranger. After ten films compare this with the real curve of YouTube; if it is no better than a coin, the gate goes.
12. **A lesson for every film after 48 h** ("lessons" in the plan, one sentence: where people left, what they wrote, what changes in the next film). The board asks for it until it is there.
15. **A lesson is a question that stops a film** (the owner, 28-12: "you do not learn"). `senses/lessons.json`: `python3 senses/board.py check ID` shows them; the answers with what was seen go into the plan ("checked"), without them the film is not checked from 29-12 on. Every new fault becomes a question the same hour and a line in `senses/db/found.jsonl` with who found it first. Two numbers judge the manager: faults the owner found before us (goal 0) and known lessons broken again (goal 0). At the end of each round: look at every film of the next two days with these questions BEFORE the owner sees it.
13. **Work goes to films:** 7 parts films with a date, 2 parts reserve, 1 part tools, and a tool only when a film on the board waits for it.
14. **One long film a week** from 2-1: only long films bring the watch hours for money.

## So that the channels may earn (the owner, 28-12: "do not forget YouTube's rules for earning")
Read on 28-12: support.google.com/youtube/answer/1311392 (originality), 12504220 (Shorts), 72851 (numbers), 14328491 (AI label), 6162278 (advertisers). A person looks at the whole channel: main theme, most viewed, newest, longest watched, titles, descriptions, About page. Read these pages again on the first Thursday of every month.
16. **No plot twice within ten films.** The five "you gave us nothing -> I take it back" dramas are one plot: after China (1-1) it rests until Peru (10-1). Abu Farhan may keep his sentence, but never two films in a row that end with the same scream.
17. **Games that make themselves: once in 7 days at most** on Who Wins? (race/daily.py stops by itself). A day without a story stays empty there: three or four stories of our own a week and one long film are worth more than a filler. Fact films stop when channel 1 becomes Hamni.
18. **The money is in long films.** From 1-2-2027 a new channel needs 1,000 subscribers and 8,000 hours of long films (or 20M Shorts views in 90 days), and Shorts ads are only shared with channels that have 10M Shorts views in 90 days. Shorts bring people, long films earn.
19. **Before we apply:** no strike, About page says who writes and draws, films that look like a template are looked at first (never delete while the channel is being reviewed).

## What the owner asked for (the owner, 28-12: "I am tired of reminding you")
20. **Every ask gets a line the minute it is said** (`senses/asks.py add`, `senses/db/asks.jsonl`), with a day. CLAUDE.md loads the open ones into every session by itself; the board prints those that are due; his page shows all.
21. **Done means it can be opened:** a file, a release, a link, a number. Never from memory.
22. **A film cannot take the day of a promised one.** Whoever moves a film runs `asks.py about NAME` first; a promise that moves is told to the owner in the same hour.

## The day (Baghdad)
11:06 voices · 12:23 numbers of yesterday, comments, hot topic, board · 14:17 أبو فرحان (check 14:34) · 16:07 Who Wins? (check 16:21) · 17:47 channel 1 (check 17:58) · 20:52 hot topic, answers, board, spare decision until 22:00 · Thursday 20:41 numbers to the owner, six ideas for each channel.

## Is the system good? (look 11-1)
At least 9 of 10 planned films went out on their day; no day without a film; reserve full by 5-1.

Owner's page: artifact slug 130c316d-1e84-4958-887c-959537200260 (private, refreshed at 12:23 and 20:52).
