#!/bin/bash
# record.sh <out-dir>: film display :98 at 2 frames a second in ten-minute files, for the recorded run.
mkdir -p "$1/video"
exec ffmpeg -loglevel error -f x11grab -framerate 2 -video_size 1280x720 -i :98 -c:v libx264 -preset veryfast -crf 30 -pix_fmt yuv420p -g 20 \
  -f segment -segment_time 600 -segment_format matroska -strftime 1 -reset_timestamps 1 "$1/video/%Y%m%d-%H%M%S.mkv"
