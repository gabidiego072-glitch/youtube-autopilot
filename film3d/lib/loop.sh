#!/bin/sh
# loop.sh FRAMES OUT FPS SECONDS (OUT has mix.wav) -> OUT/video.mp4: one turn of a Satisfy film, nothing on top.
# The frames are JPEG (BT.601, full range) and the video is BT.709: without the change of matrix the reds turn orange.
ffmpeg -v error -y -framerate "$3" -start_number 1 -i "$1/%04d.jpg" -i "$2/mix.wav" \
  -vf "scale=1080:1920:flags=lanczos:in_color_matrix=bt601:in_range=pc:out_color_matrix=bt709:out_range=tv,format=yuv420p,unsharp=5:5:0.25:5:5:0,vignette=PI/12" \
  -c:v libx264 -preset slow -crf 16 -profile:v high -g 60 -bf 2 -pix_fmt yuv420p -color_range tv -color_primaries bt709 -color_trc bt709 -colorspace bt709 \
  -c:a aac -b:a 320k -movflags +faststart -t "$4" "$2/video.mp4"
