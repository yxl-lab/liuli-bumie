#!/bin/bash
# Run from the project directory. Numbered clips retain the full source frame rate.
set -eo pipefail
source env.sh
W=${W:-3840}; H=$((W*9/16)); R=${R:-renders}; RATE=${RATE:-90M}
mkdir -p "$R" deliverables
encoder=(-c:v h264_videotoolbox -b:v "$RATE" -profile:v high -pix_fmt nv12 -g 48 -color_range tv -colorspace bt709 -color_primaries bt709 -color_trc bt709 -video_track_timescale 24000)
ff=("$FF" -nostdin -v warning -y)
clip(){
 if [ "$3" -ge "$4" ]; then echo "无效帧区间 $3..$4" >&2; exit 2;fi
 echo "SHOT $1 (source $2) $3 -> $4"; date
 /usr/bin/time -l tmp/liuli tmp/shot$2.bin $W $H $3 $4 | "${ff[@]}" -f rawvideo -pix_fmt bgra -s ${W}x${H} -framerate 24 -i - -vf "scale=out_color_matrix=bt709:out_range=tv,format=nv12$5" "${encoder[@]}" "$R/$1.tmp.mp4"
 mv "$R/$1.tmp.mp4" "$R/$1.mp4"
 date
}
ending(){
 "${ff[@]}" -i "$R/a.mp4" -i "$R/b.mp4" -loop 1 -framerate 24 -i assets/title.png -filter_complex_threads 4 -filter_complex "
 [0:v]settb=AVTB,setpts=PTS-STARTPTS[old];
 [1:v]settb=AVTB,setpts=PTS-STARTPTS[new];
 [old][new]xfade=transition=fade:duration=4:offset=0,format=yuv420p[space];
 [2:v]scale=$W:$H,format=yuva420p,fade=in:st=10.06:d=1.13:alpha=1[type];
 [space][type]overlay=shortest=1,fade=out:st=13.75:d=1.20,format=nv12[out]" -map '[out]' -frames:v 360 -r 24 "${encoder[@]}" "$R/4.mp4"
}
finish(){ bash scripts/mux.sh; }
for task in "${@:-all}"; do
 case "$task" in
  1) clip 1 1 0 360 ',fade=in:st=0:d=1.15';;
  2) clip 2 2 360 840 '';;
  3) clip 3 3 840 3240 '';;
  4) clip a 3 3240 3336 '';clip b 5 3240 3600 '';ending;;
  title) ending;;
  mux) finish;;
  all) bash scripts/render.sh 1 2 3 4 mux;;
 esac
done
