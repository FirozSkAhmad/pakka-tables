#!/usr/bin/env bash
# Builds the Pakka Tables ad: 1080x1920, 60 fps, 24 s.
#   out/PakkaTables_Ad.mp4                    with the built-in beat (WhatsApp Status, YouTube, anywhere)
#   out/PakkaTables_Ad_for-trending-audio.mp4 sound effects only (add trending music in Instagram / Shorts)
#   out/PakkaTables_Ad_cover.png              cover image for Reels
set -euo pipefail
cd "$(dirname "$0")"
FF="$(ls -d ../.tools/ffmpeg/ffmpeg-*/bin | head -1)/ffmpeg.exe"

node capture.mjs
python audio.py
for pair in "audio_music.wav:PakkaTables_Ad.mp4" "audio_sfx.wav:PakkaTables_Ad_for-trending-audio.mp4"; do
  "$FF" -y -loglevel error -i out/video.mp4 -i "out/${pair%%:*}" \
    -map 0:v -map 1:a -c:v copy -c:a aac -b:a 192k -ar 44100 -shortest -movflags +faststart "out/${pair##*:}"
done
rm -f out/still-*.png
node capture.mjs --stills 2.9
mv out/still-2.9.png out/PakkaTables_Ad_cover.png
ls -la out/*.mp4 out/*.png
