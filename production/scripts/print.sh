#!/bin/bash
# 24 fps and a 140 px safe margin. Start and end refer to absolute indices.
set -eo pipefail
source env.sh
start=$1
end=$2
src=$3
dst=$4
"$FF" -nostdin -v warning -y -hwaccel videotoolbox -threads 2 -i "$src" -framerate 24 -start_number "$start" -threads 2 -i "tmp/subframes/%04d.png" -filter_complex_threads 3 -filter_complex "[0:v]setpts=PTS-STARTPTS,format=yuv420p[clean];[1:v]setpts=PTS-STARTPTS,format=yuva420p[type];[clean][type]overlay=960:1836:shortest=1,format=nv12[p]" -map '[p]' -an -frames:v $((end-start)) -c:v h264_videotoolbox -b:v 100M -profile:v high -g 48 -color_range tv -colorspace bt709 -color_primaries bt709 -color_trc bt709 -video_track_timescale 24000 "$dst"
