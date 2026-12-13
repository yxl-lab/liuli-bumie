#!/bin/bash
# Rebuild geometry in a separate working copy, leaving the delivered project untouched.
set -eo pipefail
source env.sh
mkdir -p tmp
D=$(mktemp -d "$PWD/tmp/rebuild.XXXXXX")
cp -R scripts assets dubbing env.sh "$D/"
cd "$D"
mkdir -p tmp qa blender previews deliverables renders
echo "$PWD"
stage(){
 "$B" -b --disable-autoexec "$1" -t 2 --python-exit-code 1 -P "scripts/$2.py" -- --reconstruction >"qa/$2.log" 2>&1 || { tail -15 "qa/$2.log";exit 1; }
}
stage --factory-startup build
for i in conform next5 next6 next7 next8 portable;do
  stage blender/琉璃不灭.blend "$i"
done
echo "$PWD/blender/琉璃不灭.blend"
