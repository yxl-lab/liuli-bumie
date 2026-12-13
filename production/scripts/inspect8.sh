#!/bin/bash
# A separate 12 second look at the panels. No change to the edit or its sound.
set -eo pipefail
source env.sh
w=${INSPECT_W:-1600};h=$((w*9/16))
python3 scripts/inspection8.py
tmp/liuli tmp/study.bin "$w" "$h" 3240 3528 | "$FF" -nostdin -v warning -y -filter_complex_threads 2 -f rawvideo -pix_fmt bgra -s "${w}x${h}" -framerate 24 -i - -ss 137.5 -t 12 -i assets/foley.wav -filter_complex "[0:v]scale=out_color_matrix=bt709:out_range=tv,format=nv12[p];[1:a]afade=t=in:d=0.3,afade=t=out:st=11.3:d=0.7[a]" -map '[p]' -map '[a]' -frames:v 288 -c:v h264_videotoolbox -b:v 34M -g 48 -video_track_timescale 24000 -colorspace bt709 -color_primaries bt709 -color_trc bt709 -color_range tv -c:a aac -b:a 256k -movflags faststart 'deliverables/玻璃幕墙·独立机位.mp4'
"$FF" -nostdin -v error -xerror -threads 2 -i 'deliverables/玻璃幕墙·独立机位.mp4' -progress pipe:1 -f null - | tail -13
