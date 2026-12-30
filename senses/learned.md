# What our tools have learned, 2026-12-30

Made by `senses/learn.py`. Every tool has a data base in `senses/db` that only grows. A forecast is written down before the result is known and checked later.

## Lessons now

- Forecast from title, length and hour: right in 56 of 100 pairs of films it had never seen (coin 50, range 53 to 58). It may help to choose between two titles.
- Pushes a film up on Iraqi channels: politics x1.22, length under 12 s x1.11, food x1.11, known cartoon or game x1.11, brother/sister/children x1.10, money/prices x1.10, husband/wife/bride x1.10, somebody speaks in the title x1.07, school x1.06, laughing sign x1.06
- Pulls it down: football x0.91, length over 60 s x0.91, length under 60 s x0.93, number in the title x0.93, hour 22 to 24 x0.93
- A film grows from one age to the next (middle): 6-12 h x2.0 (744 films), 12-24 h x1.63 (662 films), 24-48 h x1.27 (460 films), 48-72 h x1.09 (388 films), 72-168 h x1.23 (17 films)
- Hot words still hot after 2 days: all 72 of 100 (34), under 5 channels 58 of 100 (22), first day 72 of 100 (34), everyday 67 of 100 (25), politics 80 of 100 (8), 5 or more channels 93 of 100 (12), leave alone 67 of 100 (1)
- Our films, whowins (middle 7,890 at 48 h): x1.39 They Said Mexico Has No Real Food.; x1.0 India Took Back the ZERO. Now a Mi; x0.15 They Said Ethiopia Gave Us Nothing; x0.15 Don't fall in the hole! 12 countri (forecast)
- Our films, abufarhan (middle 10 at 48 h): x1.0 أبو فرحان يبيع الطماطة بالمثقال 😂🍅
- Our films, altabiq (middle 1,738 at 48 h): x1.0 بالطابق الثامن، كل واحد فوگ راسه ر; x0.74 بالطابق التاسع، ممنوع تگول شبعت! 🍲
- Judge marks better than a coin (14 pairs; under 30 pairs this is a guess): drawing 0.68 of 14, surprise 0.64 of 14, laughs 0.61 of 14, funny 0.61 of 14, comments 0.57 of 14, tags 0.54 of 14
- Voices: 113 lines heard, middle 7.1 of 10; feelings that come out best: crying 8.8, smile 8.3, child 8.2, stretched 8.2, rage 8.1, screams 8.1; worst: explodes 6.1, laughing 6.3, relaxed 6.7, sweet 6.8
- Followers: Who Wins?: 16 (+2 in 3 days, 0.22 for 1,000 views); أبو فرحان: 0 (+0 in 3 days, 0.0 for 1,000 views); الطابق الجاي: 14 (+0 in 3 days, 0.0 for 1,000 views)
- Drawings: 16 of 100 are used as they are (154 judged), 98 were corrected, 31 drawn again. One shot needs about 13 tries to be 90% sure.
- Faults that come back: wrong thing 8x, wrong moustache 5x, double part 4x, weak face 3x (0% with our sentence against 40% without), moustache lost 2x, missing hand 2x, broken body 1x
- Used at once: talk of hands 11% (100) against 26% (54), strong feeling 5% (22) against 18% (132), long text 12% (69) against 20% (85), something in the hand 13% (67) against 18% (87), close-up 22% (37) against 15% (117)
- Drawing time of one 576x1024 picture: klein4 with 0 model picture(s) 16 min (15), klein3 with 0 model picture(s) 24 min (2), klein4 with 1 model picture(s) 25 min (23)
- Moving: the free model gave 9 of 22 clips that were asked for (its minutes run out), our own code moved 103 of 103.
- Machine time goes to: draw 25.6 h (middle 39 min), race 8.0 h (middle 2 min), render 6.4 h (middle 3 min), farhan 5.2 h (middle 34 min), farhan-post 3.4 h (middle 1 min); fails most: remix 3 of 3, open-voice 2 of 6, talk 3 of 11
- Views at 48 h by kind of picture (1.0 = middle of the channel): farhan 3D x1.0 (1), floor x0.87 (2)
- Try story-or-game: Does a story of countries beat a ball game? story 4, game 3 films; watched 0.88 against 0.60 (2 and 2 films). TOO EARLY, decide nothing by it
- Try floor-or-fact: Does a floor story beat a fact? floor story 2, fact 1 films. TOO EARLY, decide nothing by it
- Try hamni-or-old: Does Hamni beat what the channel posted before? Hamni 0, facts and floors 3 films. TOO EARLY, decide nothing by it
- Try hit-at-start: Does a hard hit in the first half second hold people? with hit 0, without 1 films. TOO EARLY, decide nothing by it
- Try 2d-or-3d: Does the drawn 2D أبو فرحان beat the 3D one? 2D 0, 3D 0 films. TOO EARLY, decide nothing by it
- Staff: manager 43 of 60 ⭐, forecaster 52 of 100 ⛔, viewers 5.5 of 14 ⛔, scout 0 of 0 🆕, artist 62 of 80 🟡, picture-check 9 of 18 ⛔, voice 29 of 60 🔧, mover 103 of 103 ⭐, builder 53 of 60 🟡, publisher 8 of 10 🟡, writer 2 of 2 🟡, stranger 15 of 15 ⭐
- Decisions: opinion right 0 of 10, test right 4.5 of 5, numbers right 2 of 3; 3 to look at today, 25 running, 106 conclusions kept (senses/mind.md)

## School report

- film forecast: 3 forecasts, 3 checked, 67 of 100 right
- growth forecast: 7 forecasts, 6 checked, 67 of 100 right
- trend stays 2 days: 102 forecasts, 0 checked, no result yet
- picture eye: 264 forecasts, 73 checked, 88 of 100 right

## Data bases

- art: 449
- asks: 68
- board: 3
- decisions: 46
- films: 5,029
- followers: 9
- forecasts: 112
- found: 40
- guesses: 60
- ideas: 61
- judge: 14
- knowledge: 106
- moves: 229
- other-platforms: 99
- ours: 14
- profiles: 5
- speed: 882
- staff: 17
- stay: 8
- steps: 424
- tags: 10
- trends: 188
- voices: 113
- watched: 63

## Day by day

| day | films known | film forecast right | judge pairs | lines in all data bases |
|---|---|---|---|---|
| 2026-12-28 | 2906 | 0.517 | 14 | 5,257 |
| 2026-12-29 | 4065 | 0.563 | 14 | 6,721 |
| 2026-12-30 | 5029 | 0.555 | 14 | 8,049 |
