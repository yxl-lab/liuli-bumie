# Sample the evaluated mesh streams at 3fps, hard cut at the middle of the dissolve.
set -eo pipefail
source env.sh
mkdir -p previews
for j in 1 2 3 5;do
  ln -sf shot$j.bin tmp/gray$j.bin
  if test -f tmp/shot$j.bin.skin; then ln -sf shot$j.bin.skin tmp/gray$j.bin.skin;fi
done
{
 tmp/liuli tmp/gray1.bin 640 360 0 360 8
 tmp/liuli tmp/gray2.bin 640 360 360 840 8
 tmp/liuli tmp/gray3.bin 640 360 840 3288 8
 tmp/liuli tmp/gray5.bin 640 360 3288 3600 8
} | "$FF" -v error -y -f rawvideo -pix_fmt bgra -s 640x360 -framerate 3 -i - -vf "drawtext=fontfile='/System/Library/Fonts/Supplemental/Courier New.ttf':text='%{pts\\:hms}':fontsize=15:x=20:y=322:fontcolor=white:box=1:boxcolor=black@0.65:boxborderw=5" -c:v libx264 -threads 2 -crf 18 -pix_fmt yuv420p previews/animatic.mp4
