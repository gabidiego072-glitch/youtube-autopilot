#!/bin/sh
# edit.sh FRAMES OUT (OUT has mix.wav from audio.py) -> OUT/video.mp4. No captions: only the book and its music.
ffmpeg -v error -y -framerate 24 -start_number 1 -i "$1/%04d.jpg" -i "$2/mix.wav" \
  -vf "scale=1080:1920:flags=lanczos,unsharp=5:5:0.3:5:5:0,vignette=PI/10,eq=saturation=1.06,format=yuv420p" \
  -c:v libx264 -preset slow -crf 19 -profile:v high -c:a aac -b:a 256k -movflags +faststart -shortest "$2/video.mp4"
