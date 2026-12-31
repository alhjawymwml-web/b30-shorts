# Work here starts from what we already know

This repository runs three video channels (الطابق الجاي, Who Wins?, أبو فرحان). The manager is Claude; the owner reads and decides from a phone, in Iraqi Arabic, briefly.

0. **What the owner asked for is loaded right here, every session:** @senses/asks.md
   He must never have to remind. A new ask: `python3 senses/asks.py add '{...}'` in the same turn, before the work. Before saying "done": `asks.py done ID "proof"`. A film or promise that loses its day: `asks.py move` and tell him in the same hour. Before the end of every turn: `python3 senses/asks.py` (late asks, and messages nobody wrote down).
1. **Before anything else:** `git pull origin main`, then read `senses/start.md`: one page with the channels, how a film is made, and the state now. Do not read the long files whole (`senses/mind.md`, `senses/brain.md`, `HANDOFF-publish.md`): search them when a question needs it. Then `python3 senses/board.py | head -20`: what is late (rules: `senses/system.md`). Red first, then today, then new things. When a state on the start page changes, change its line in the same hour.
2. **Before every decision, and before a number goes to the owner:** `python3 senses/mind.py about WORD` (Arabic or English). Do not find out again what is already there, and do not repeat a choice that failed.
3. **Write it down the same hour:**
   - a decision, before its result is known: `python3 senses/mind.py new '{...}'` (with something to measure and a day to look)
   - its result: `python3 senses/mind.py result ID yes|no|partly "what happened" "lesson"`
   - a conclusion: `python3 senses/mind.py know '{...}'` (with its proof and how sure it is)
4. Questions of taste (look, voice, name) are answered by making both small and looking, not by opinion.
5. Save with `bash .github/save.sh "message"` (merges with the bot, pushes to both branches). Nothing is ever deleted from `senses/db/`. A conclusion that turns out wrong is replaced; its old text stays in `was`.
6. This repository is public: no keys, no private data of the owner, no names of commenters.
