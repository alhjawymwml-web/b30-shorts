#!/bin/bash
# "voices N" reads one text with several voices and saves the result as a pre-release. Nothing is posted.
set -e
sudo apt-get update -qq
sudo apt-get install -y -qq ffmpeg fonts-dejavu-core > /dev/null 2>&1
python3 -m venv .venv
.venv/bin/pip install -q edge-tts==7.4.2 numpy pillow
.venv/bin/python voices/audition.py
ffprobe -v error -show_entries format=duration,size -of default=nw=1 out/voices.mp4
gh release create "voices-test$RUN_NO" out/voices.mp4 out/voice-*.mp3 --prerelease --title "Voice audition $RUN_NO" --notes "Test only. Not for posting."
echo VOICES_OK
