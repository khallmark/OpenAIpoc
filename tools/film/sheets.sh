#!/bin/bash
# sheets.sh FILM: contact sheets with the time on each frame, 1 per second, 40 per sheet
FF=/Users/khallmark/.cache/uv/archive-v0/hP7M2VuzJ4puJQnWy_o7r/lib/python3.13/site-packages/imageio_ffmpeg/binaries/ffmpeg-macos-aarch64-v9.0
rm -rf /tmp/sheets; mkdir -p /tmp/sheets
$FF -loglevel error -i "$1" -an -vf "fps=1,scale=480:-1,drawtext=text='%{pts\:hms}':fontsize=30:fontcolor=yellow:box=1:boxcolor=black@.7:x=6:y=6,tile=5x6" -q:v 3 /tmp/sheets/s%d.jpg 2>/tmp/sheets/err || $FF -loglevel error -i "$1" -an -vf "fps=1,scale=480:-1,tile=5x6" -q:v 3 /tmp/sheets/s%d.jpg
ls /tmp/sheets; head -c 300 /tmp/sheets/err
