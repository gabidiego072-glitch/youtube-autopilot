#!/usr/bin/env bash
# Build an episode end to end. usage: cartoon2d/lib/make.sh cartoon2d/episodes/<folder> [voices|picture|all]
# voices: lines.json -> vo/ + amp.json   picture: frames + score + mix + video.mp4 + sheet.jpg
set -euo pipefail
L="$(cd "$(dirname "$0")" && pwd)"; cd "$1"; WHAT="${2:-all}"
PY="${PYTHON:-python3}"
if [ "$WHAT" != "picture" ]; then "$PY" "$L/voices.py"; fi
if [ "$WHAT" != "voices" ]; then
  "$PY" audio.py            # the episode's own score + sound effects -> music.wav, sfx.wav (first: if it fails, it fails soon)
  rm -rf frames; node "$L/render.js" all
  "$PY" "$L/mix.py"
  ffmpeg -v error -y -framerate 30 -i frames/%05d.jpg -i audio.wav -c:v libx264 -crf 18 -preset slow -pix_fmt yuv420p \
    -c:a aac -b:a 192k -shortest -movflags +faststart video.mp4
  ffmpeg -v error -y -i video.mp4 -vf "fps=1,scale=180:320,tile=8x4" -frames:v 1 sheet.jpg
  ffmpeg -i video.mp4 -af ebur128 -f null - 2>&1 | grep -A1 "Integrated loudness" | tail -1
  rm -rf frames
fi
