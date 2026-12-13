#!/bin/bash
# Reuse locked picture without the renderer or burned-in captions.
set -eo pipefail
source env.sh
take_dir=${1:?Pass the directory of numbered WAV recordings}
movie=${2:-deliverables/琉璃不灭·可选字幕.mp4}
[ -f "$movie" ] && [ -d "$take_dir" ] || { echo '请检查录音文件夹和无字影片路径。'; exit 1; }
shopt -s nullglob
matched=("$take_dir"/0[1-9].wav "$take_dir"/10.wav)
if [ ${#matched[@]} -lt 1 ];then echo "录音文件名应为 01.wav 至 10.wav";exit 1;fi
mkdir -p tmp
work=$(mktemp -d "$PWD/tmp/voice-cut.XXXXXX")
mkdir -p "$work/assets" "$work/scripts" "$work/qa"
cp scripts/mix.py "$work/scripts/"
ln -s "$PWD/assets/foley.wav" "$work/assets/foley.wav"
python3 dubbing/edit.py --live "$take_dir" --output "$work/dubbing"
python3 "$work/scripts/mix.py" >"$work/qa/mix.log"
"$FF" -nostdin -v warning -i "$movie" -i "$work/assets/mix.wav" -i assets/foley.wav -i "$work/dubbing/narration.srt" -map 0:v:0 -map 1:a -map 2:a -map 3:s -c:v copy -c:a aac -b:a 320k -ar 48000 -c:s mov_text -metadata:s:s:0 language=zho -disposition:s:0 default -metadata:s:a:0 language=zho -metadata:s:a:0 handler_name="新旁白" -metadata:s:a:1 language=zxx -metadata:s:a:1 handler_name="环境声" -disposition:a:0 default -disposition:a:1 0 -metadata title="琉璃不灭 / 复配" -movflags +faststart "$work/复配.mp4"
echo "$work/复配.mp4"
