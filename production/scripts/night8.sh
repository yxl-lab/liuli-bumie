#!/bin/bash
set -eo pipefail
source env.sh
w=960
h=540
part(){
  tmp/liuli tmp/shot$2.bin $w $h $3 $4 | "$FF" -v error -nostdin -y -filter_threads 2 -f rawvideo -pix_fmt bgra -s 960x540 -framerate 24 -i - -vf "scale=out_color_matrix=bt709:out_range=tv,format=nv12" -c:v h264_videotoolbox -b:v 13M -g 48 -video_track_timescale 24000 "tmp/small$1.mp4"
}
part 1 3 1920 3336
part 2 5 3240 3600
"$FF" -nostdin -v warning -y -threads 2 -i tmp/small1.mp4 -threads 2 -i tmp/small2.mp4 -loop 1 -framerate 24 -i assets/title.png -ss 80 -i assets/mix.wav -filter_complex_threads 2 -filter_complex "
 [0:v]settb=AVTB,setpts=PTS-STARTPTS[old];
 [1:v]settb=AVTB,setpts=PTS-STARTPTS[new];
 [old][new]xfade=transition=fade:duration=4:offset=55,format=yuv420p[space];
 [2:v]scale=960:540,format=yuva420p,fade=in:st=65.06:d=1.13:alpha=1[type];
 [space][type]overlay=shortest=1,fade=out:st=68.75:d=1.20,format=nv12[out]" -map '[out]' -map 3:a:0 -t 70 -r 24 -c:v h264_videotoolbox -b:v 10M -c:a aac -b:a 192k -video_track_timescale 24000 -movflags faststart previews/檐下至片尾·剪辑预演.mp4
"$FF" -v error -threads 2 -xerror -i previews/檐下至片尾·剪辑预演.mp4 -progress pipe:1 -f null - | tail -13
