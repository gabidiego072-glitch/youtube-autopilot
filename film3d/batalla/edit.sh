#!/bin/sh
# edit.sh FRAMES OUT (OUT has mix.wav from audio.py) -> OUT/video.mp4: colour of film, a little grain, wide bars
ffmpeg -v error -y -framerate 24 -start_number 1 -i "$1/%04d.jpg" -i "$2/mix.wav" \
  -vf "scale=1920:1080:flags=lanczos,unsharp=5:5:0.35:5:5:0,curves=r='0/0 0.25/0.235 0.75/0.77 1/1':b='0/0.02 0.25/0.262 0.75/0.735 1/0.97',eq=contrast=1.07:saturation=1.04,vignette=PI/7,noise=alls=7:allf=t+u,drawbox=0:0:iw:70:black:fill,drawbox=0:ih-70:iw:70:black:fill,format=yuv420p" \
  -c:v libx264 -preset slow -crf 17 -profile:v high -c:a aac -b:a 256k -movflags +faststart -shortest "$2/video.mp4"
