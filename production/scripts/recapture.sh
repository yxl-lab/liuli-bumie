#!/bin/bash
set -eo pipefail
source env.sh
mkdir -p tmp qa assets renders deliverables previews
"$B" -b --disable-autoexec --factory-startup -t 3 --python-exit-code 1 -P scripts/sky.py >qa/sky.log 2>&1
python3 scripts/captions.py --existing
if [ ! -f tmp/ripples.raw ] || [ "$(stat -f%z tmp/ripples.raw)" != 314572800 ]; then
 "$B" -b --disable-autoexec --factory-startup -t 2 --python-exit-code 1 -P scripts/ripple_pass.py -- 512 2 600 >qa/ripples.log 2>&1
fi
mkdir -p tmp renders qa
"$B" -b --disable-autoexec "${1:-blender/琉璃不灭.blend}" -t 2 --python-exit-code 1 -P scripts/export.py >qa/recapture.log 2>&1
python3 scripts/rail8.py >qa/rail8.log || echo "Camera differs from the locked edition"
python3 scripts/develop8.py
bash scripts/compile.sh
bash scripts/render.sh
