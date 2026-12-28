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
2. **No empty day and no bad film.** At 22:00 the evening before, a film that is not checked gives its place to its spare and moves two days or more. The spare is named in the plan from the start.
3. **Hot topic = fast lane.** One film a day at most may jump in (trend rule in brain.md). It goes through all six stages in one day; the film it pushes moves back, it is not thrown away.
4. **Scarce things go to the nearest date.** Free voices (20 files a day from 11:00) are given out by the board in that order; films recorded together count once.
5. **Reserve:** checked films ahead: Who Wins? 4, channel 1 seven, أبو فرحان 3. Below that, a reserve film comes before an experiment.
6. **One new thing for each film**, and a kind of film is judged at about ten (tries.py): clearly better = more of it, clearly worse = stop.
7. **Three delays in one stage in a week** (senses/db/board.jsonl): mend that stage before the next film.
8. **Who decides:** posts with a star alone, the others are checked (staff.md). The owner sees the first film of a new figure, and decides names, pictures of pages and anything that costs money. Everything else is the manager's.

## So that the firm wins, not only posts on time (the owner, 28-12: "what must be changed so that the firm succeeds?")
What our own numbers said that day: 20,253 views, 23 followers, 10 films; one film (Mexico) made 10,758 of the views; nearly no comments; 278 file changes to tools against 396 to films in the last two days.
9. **Every channel has a goal in views and followers** (`goals` in plan.json), shown next to the dates: middle of the last five films at 48 h (Who Wins? 5,000, the others 3,000) and 100 followers each by 31-1. A goal, never a promise.
10. **A hit gets a follower.** Three times the middle of the channel = the next film of the same shape with another story within 3 days ("after" in the plan). One hit proves nothing: if two followers stay under the middle, the shape was luck.
11. **The first three seconds are a gate.** The stranger says at which second he would leave ("swipe"). Under 3 the film is not checked: change the opening, show it to a new stranger. After ten films compare this with the real curve of YouTube; if it is no better than a coin, the gate goes.
12. **A lesson for every film after 48 h** ("lessons" in the plan, one sentence: where people left, what they wrote, what changes in the next film). The board asks for it until it is there.
15. **A lesson is a question that stops a film** (the owner, 28-12: "you do not learn"). `senses/lessons.json`: `python3 senses/board.py check ID` shows them; the answers with what was seen go into the plan ("checked"), without them the film is not checked from 29-12 on. Every new fault becomes a question the same hour and a line in `senses/db/found.jsonl` with who found it first. Two numbers judge the manager: faults the owner found before us (goal 0) and known lessons broken again (goal 0). At the end of each round: look at every film of the next two days with these questions BEFORE the owner sees it.
13. **Work goes to films:** 7 parts films with a date, 2 parts reserve, 1 part tools, and a tool only when a film on the board waits for it.
14. **One long film a week** from 2-1: only long films bring the watch hours for money.

## The day (Baghdad)
11:06 voices · 12:23 numbers of yesterday, comments, hot topic, board · 14:17 أبو فرحان (check 14:34) · 16:07 Who Wins? (check 16:21) · 17:47 channel 1 (check 17:58) · 20:52 hot topic, answers, board, spare decision until 22:00 · Thursday 20:41 numbers to the owner, six ideas for each channel.

## Is the system good? (look 11-1)
At least 9 of 10 planned films went out on their day; no day without a film; reserve full by 5-1.

Owner's page: artifact slug 130c316d-1e84-4958-887c-959537200260 (private, refreshed at 12:23 and 20:52).
