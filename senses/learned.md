# What our tools have learned, 2027-01-01

Made by `senses/learn.py`. Every tool has a data base in `senses/db` that only grows. A forecast is written down before the result is known and checked later.

## Lessons now

- Forecast from title, length and hour: right in 56 of 100 pairs of films it had never seen (coin 50, range 54 to 58). It may help to choose between two titles.
- Pushes a film up on Iraqi channels: politics x1.34, brother/sister/children x1.30, length under 12 s x1.17, school x1.16, food x1.16, money/prices x1.16, known cartoon or game x1.13, scary x1.12, husband/wife/bride x1.11, mother/father/grandma x1.11, somebody speaks in the title x1.10, length under 20 s x1.07
- Pulls it down: football x0.78, length over 60 s x0.85, length under 60 s x0.93, number in the title x0.93
- A film grows from one age to the next (middle): 6-12 h x2.0 (920 films), 12-24 h x1.6 (851 films), 24-48 h x1.27 (641 films), 48-72 h x1.09 (518 films), 72-168 h x1.15 (91 films)
- Hot words still hot after 2 days: all 47 of 100 (102), under 5 channels 41 of 100 (64), first day 54 of 100 (52), everyday 45 of 100 (75), politics 54 of 100 (24), 5 or more channels 57 of 100 (38), leave alone 40 of 100 (3), second day 40 of 100 (50)
- Our films, whowins (middle 2,431 at 48 h): x4.5 They Said Mexico Has No Real Food.; x3.25 India Took Back the ZERO. Now a Mi; x1.0 Everyone Wanted the MIDDLE of the  (forecast); x0.81 Iraq Stopped the New Year One Seco (forecast); x0.48 They Said Ethiopia Gave Us Nothing; x0.48 Don't fall in the hole! 12 countri
- Our films, abufarhan (middle 10 at 48 h): x1.0 أبو فرحان يبيع الطماطة بالمثقال 😂🍅
- Our films, altabiq (middle 1,738 at 48 h): x1.0 بالطابق الثامن، كل واحد فوگ راسه ر; x0.74 بالطابق التاسع، ممنوع تگول شبعت! 🍲
- Judge marks better than a coin (14 pairs; under 30 pairs this is a guess): drawing 0.68 of 14, surprise 0.64 of 14, laughs 0.61 of 14, funny 0.61 of 14, comments 0.57 of 14, tags 0.54 of 14
- Voices: 275 lines heard, middle 7.3 of 10; feelings that come out best: crying 8.8, louder 8.7, spoken 8.5, mocking 8.3, child 8.2, screams 8.2; worst: after 5.7, does 5.8, melody 6.0, explodes 6.1
- Followers: Who Wins?: 17 (+3 in 5 days, 0.21 for 1,000 views); أبو فرحان: 0 (+0 in 5 days, 0.0 for 1,000 views); الطابق الجاي: 14 (+0 in 5 days, 0.0 for 1,000 views)
- Drawings: 16 of 100 are used as they are (154 judged), 98 were corrected, 31 drawn again. One shot needs about 13 tries to be 90% sure.
- Faults that come back: wrong thing 8x, wrong moustache 5x, double part 4x, weak face 3x (0% with our sentence against 40% without), moustache lost 2x, missing hand 2x, broken body 1x
- Used at once: talk of hands 11% (100) against 26% (54), strong feeling 5% (22) against 18% (132), long text 12% (69) against 20% (85), something in the hand 13% (67) against 18% (87), close-up 22% (37) against 15% (117)
- Drawing time of one 576x1024 picture: klein4 with 0 model picture(s) 16 min (15), klein3 with 0 model picture(s) 24 min (2), klein4 with 1 model picture(s) 25 min (23)
- Moving: the free model gave 9 of 22 clips that were asked for (its minutes run out), our own code moved 164 of 164.
- Machine time goes to: draw 28.9 h (middle 39 min), race 9.7 h (middle 2 min), render 6.5 h (middle 3 min), farhan 5.2 h (middle 34 min), make 4.3 h (middle 3 min); fails most: remix 3 of 3, open-voice 3 of 7
- Views at 48 h by kind of picture (1.0 = middle of the channel): farhan 3D x1.0 (1), floor x0.87 (2)
- Try story-or-game: Does a story of countries beat a ball game? story 5, game 3 films; views 7,890.10 against 1,166.66 (3 and 1 films); watched 1.00 against 0.58 (3 and 3 films). TOO EARLY, decide nothing by it
- Try floor-or-fact: Does a floor story beat a fact? floor story 2, fact 1 films. TOO EARLY, decide nothing by it
- Try hamni-or-old: Does Hamni beat what the channel posted before? Hamni 0, facts and floors 3 films. TOO EARLY, decide nothing by it
- Try hit-at-start: Does a hard hit in the first half second hold people? with hit 0, without 1 films. TOO EARLY, decide nothing by it
- Try 2d-or-3d: Does the drawn 2D أبو فرحان beat the 3D one? 2D 0, 3D 0 films. TOO EARLY, decide nothing by it
- Staff: manager 47 of 70 🟡, forecaster 52 of 100 ⛔, viewers 5.5 of 14 ⛔, scout 19.9 of 39 ⛔, artist 62 of 80 🟡, picture-check 9 of 18 ⛔, voice 38 of 60 🟡, mover 164 of 164 ⭐, builder 52 of 60 🟡, publisher 10 of 14 🟡, writer 2 of 2 🟡, stranger 16 of 16 ⭐
- Decisions: opinion right 0 of 11, test right 5.5 of 8, numbers right 3 of 7, owner right 0 of 2; 1 to look at today, 27 running, 142 conclusions kept (senses/mind.md)

## School report

- film forecast: 3 forecasts, 3 checked, 67 of 100 right
- growth forecast: 9 forecasts, 7 checked, 57 of 100 right
- trend stays 2 days: 168 forecasts, 39 checked, 51 of 100 right
- picture eye: 306 forecasts, 73 checked, 88 of 100 right

## Data bases

- art: 503
- asks: 93
- board: 5
- decisions: 56
- dictionary: 169
- films: 7,595
- followers: 15
- forecasts: 180
- found: 41
- guesses: 70
- ideas: 88
- jokes: 32
- judge: 14
- knowledge: 142
- laugh: 510
- looks: 1
- moves: 571
- other-platforms: 123
- ours: 15
- pitches: 9
- profiles: 5
- speed: 1,096
- staff: 18
- stay: 10
- steps: 577
- tags: 15
- trends: 299
- voices: 275
- watched: 88

## Day by day

| day | films known | film forecast right | judge pairs | lines in all data bases |
|---|---|---|---|---|
| 2026-12-28 | 2906 | 0.517 | 14 | 5,257 |
| 2026-12-29 | 4065 | 0.563 | 14 | 6,721 |
| 2026-12-30 | 5029 | 0.555 | 14 | 8,049 |
| 2026-12-31 | 6149 | 0.568 | 14 | 9,923 |
| 2027-01-01 | 7595 | 0.56 | 14 | 12,615 |
