#!/bin/bash
# GitHub starts our timers 5 to 11 hours late (measured 28 to 31-12). So the timers are set hours early and this script waits for the real time.
# bash .github/wait.sh 14:47   (UTC)   writes go=yes or go=no. NOW and DRY are for tests.
now=${NOW:-$(date -u +%s)}; day=$(( now - now % 86400 )); h=${1%:*}; m=${1#*:}
at=$(( day + 10#$h * 3600 + 10#$m * 60 )); left=$(( at - now )); go=yes
if [ $left -gt 19800 ]; then go=no; echo "More than 5.5 hours early: a later timer does it."
elif [ $left -gt 0 ]; then echo "Waiting $left seconds"; [ -n "$DRY" ] || sleep $left
else echo "The time has come, no waiting"; fi
echo "go=$go" | tee -a "${GITHUB_OUTPUT:-/dev/null}"
