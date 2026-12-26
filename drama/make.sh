#!/bin/bash
# One ball drama: drama/make.sh d01 OUTDIR   -> OUTDIR/film.mp4, t.json, audio.wav
# Needs python3 with numpy and pocketsphinx (PY=...), node with @napi-rs/canvas, flag-icons and @lobehub/fluent-emoji-flat in NODE_PATH, FONT=bold.ttf, ffmpeg.
set -eo pipefail
H=$(cd "$(dirname "$0")" && pwd); O=$2; mkdir -p "$O"; N=${CORES:-$(nproc)}; [ "$N" -gt 4 ] && N=4
[ -n "$NOSOUND" ] || ${PY:-python3} "$H/build.py" "$H/$1.json" "$O" 2> >(grep -v fsg_search >&2)
P=(); for ((i = 0; i < N; i++)); do PART=$i/$N node "$H/$1.js" "$H/$1.json" "$O/t.json" "$O/audio.wav" "$O/part$i.mp4" & P+=($!); done
for p in "${P[@]}"; do wait "$p"; done
for ((i = 0; i < N; i++)); do echo "file 'part$i.mp4'"; done > "$O/parts.txt"
ffmpeg -v error -y -f concat -safe 0 -i "$O/parts.txt" -i "$O/audio.wav" -c:v copy -c:a aac -b:a 192k -movflags +faststart -shortest "$O/film.mp4"; rm -f "$O"/part*.mp4 "$O/parts.txt"; echo FILM_OK
