# Run from the project root. B and FF may be set to custom executables.
export B="${B:-/Applications/Blender.app/Contents/MacOS/Blender}"
export PYTHONPATH="$PWD/tmp/local${PYTHONPATH:+:$PYTHONPATH}"
if test -z "${FF:-}"; then
  FF="$(command -v ffmpeg || python3 -c 'import imageio_ffmpeg as i; print(i.get_ffmpeg_exe())')"
fi
export FF
