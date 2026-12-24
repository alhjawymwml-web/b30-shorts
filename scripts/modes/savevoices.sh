#!/bin/bash
# "savevoices N": downloads the files of voices/urls.txt and saves them as mp3 in a pre-release. Nothing is posted.
set -e
sudo apt-get update -qq
sudo apt-get install -y -qq ffmpeg > /dev/null 2>&1
mkdir -p out /tmp/v
while read -r n url; do
  [ -n "$url" ] || continue
  curl -sSfL "$url" -o "/tmp/v/$n"
  file "/tmp/v/$n" | cut -c1-120
  ffmpeg -v error -y -i "/tmp/v/$n" -af loudnorm=I=-15:TP=-1.5 -ar 44100 -b:a 160k "out/voice-$n.mp3"
  echo "voice $n $(ffprobe -v error -show_entries format=duration -of csv=p=0 "out/voice-$n.mp3")s"
done < voices/urls.txt
gh release create "voices-$RUN_NO" out/voice-*.mp3 --prerelease --title "Voice samples $RUN_NO" --notes "Test only. Not for posting." > /dev/null
echo "SAVED voices-$RUN_NO"
