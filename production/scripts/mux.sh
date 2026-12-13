#!/bin/bash
set -eo pipefail
source env.sh
R=${R:-renders}
mkdir -p deliverables
python3 scripts/captions.py --existing
for i in 1 2 3 4;do
  case $i in
   1) a=0;b=360;;
   2) a=360;b=840;;
   3) a=840;b=3240;;
   4) a=3240;b=3600;;
  esac
  if [ "${1:-}" != --ready ] || ! [ -f "$R/sub$i.mp4" ];then
    /usr/bin/time -l bash scripts/print.sh $a $b "$R/$i.mp4" "$R/partial$i.mp4"
    mv "$R/partial$i.mp4" "$R/sub$i.mp4"
  fi
done
printf "file '%s.mp4'\n" 1 2 3 4 > "$R/timeline.txt"
printf "file 'sub%s.mp4'\n" 1 2 3 4 > "$R/typeset.txt"
for edit in timeline typeset;do
 if [ "$edit" = timeline ]; then
    out="deliverables/琉璃不灭·可选字幕.mp4"
    extra=(-i dubbing/narration.srt -map 3:s -c:s mov_text -metadata:s:s:0 language=zho -metadata:s:s:0 handler_name="简体中文" -disposition:s:0 0)
 else
    out="deliverables/琉璃不灭.mp4"
    extra=()
 fi
 "$FF" -nostdin -v warning -y -f concat -safe 0 -i "$R/$edit.txt" -i assets/mix.wav -i assets/foley.wav "${extra[@]:0:2}" -map 0:v -map 1:a -map 2:a "${extra[@]:2}" -c:v copy -video_track_timescale 24000 -bsf:v h264_metadata=colour_primaries=1:transfer_characteristics=1:matrix_coefficients=1 -color_primaries bt709 -color_trc bt709 -colorspace bt709 -c:a aac -b:a 320k -ar 48000 -metadata:s:a:0 language=zho -metadata:s:a:0 handler_name="普通话旁白与环境声" -metadata:s:a:1 language=zxx -metadata:s:a:1 handler_name="仅环境声与音效" -disposition:a:0 default -disposition:a:1 0 -movflags +faststart -metadata title='琉璃不灭 / The Light That Never Died' -metadata comment='南京大报恩寺琉璃塔 | 第八版 · 历史空间艺术推演' "$out"
done
