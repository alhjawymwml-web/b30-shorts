#!/bin/bash
MODE=$(head -n 1 run.txt | cut -d' ' -f1)
if [ "$EVENT" = "push" ] && [ -f "scripts/modes/$MODE.sh" ]; then
  bash "scripts/modes/$MODE.sh" > build.log 2>&1
else
  bash scripts/build.sh > build.log 2>&1
fi
code=$?
cat build.log
mkdir -p logs
{ echo "run $RUN_NO event $EVENT exit $code"; tail -c 9000 build.log; } > logs/last.txt
git config user.name "b30-bot"
git config user.email "b30-bot@users.noreply.github.com"
git add logs state.json
if [ -f preview.jpg ]; then git add preview.jpg; fi
if [ -d brand ]; then git add brand; fi
git commit -q -m "Run $RUN_NO exit $code"
git pull -q --rebase --autostash
git push -q
exit $code
