#!/bin/bash
# run.txt: "hook N flash-03-32 flash-04-33". Gives finished videos a stronger first half second (fast zoom, light, low hit)
# and saves each one as a new pre-release with an h at the end: flash-03-32h. Posts nothing. The old release stays.
set -e
sudo apt-get update -qq; sudo apt-get install -y -qq ffmpeg > /dev/null 2>&1
one() {
  t=$1; D=/tmp/hook/$t; mkdir -p $D; gh release download $t -D $D -p '*.mp4'; f=$(ls $D/*.mp4 | head -n 1)
  ffmpeg -v error -y -i "$f" -f lavfi -i "aevalsrc='0.5*sin(2*PI*(58*t+4*(1-exp(-t*18))))*exp(-t*9)+0.10*(random(0)-0.5)*exp(-t*14)':s=44100:d=0.6" -filter_complex "[0:v]scale=w='2*trunc(1080*(1+0.17*exp(-t*7))/2)':h='2*trunc(1920*(1+0.17*exp(-t*7))/2)':eval=frame:flags=bicubic,crop=1080:1920:(iw-1080)/2:(ih-1920)*0.12,eq=brightness='0.16*exp(-t*22)':eval=frame,setsar=1[v];[0:a][1:a]amix=inputs=2:duration=first:normalize=0,alimiter=limit=0.8:level=0:latency=1[a]" -map "[v]" -map "[a]" -c:v libx264 -preset fast -crf 18 -pix_fmt yuv420p -c:a aac -b:a 192k -movflags +faststart $D/${t}h.mp4
  A=$(ffprobe -v error -show_entries format=duration -of csv=p=0 "$f"); B=$(ffprobe -v error -show_entries format=duration -of csv=p=0 $D/${t}h.mp4)
  python3 -c "import sys; sys.exit(abs($A-$B) > 0.1)" || { echo "HOOK_FAILED $t: $A and $B seconds"; return 1; }
  gh release view $t --json body --jq .body > $D/body.txt
  gh release create ${t}h $D/${t}h.mp4 --prerelease --title "$(gh release view $t --json name --jq .name)" --notes-file $D/body.txt > /dev/null
  echo "HOOK_OK ${t}h $B s"
}
P=(); for t in $(head -n 1 run.txt | cut -d' ' -f3-); do one $t & P+=($!); done; for p in "${P[@]}"; do wait $p; done
