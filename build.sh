#!/bin/sh
# Render new files in a fresh directory. Existing exports are preserved.
set -eu
mode=${1:-both}
case "$mode" in
  both|landscape|portrait) ;;
  *) echo "Usage: sh build.sh [both|landscape|portrait]" >&2; exit 2 ;;
esac
cd "$(dirname "$0")"
mkdir -p build
out=$(mktemp -d "$PWD/build/render.XXXXXXXX")
export PYTHONDONTWRITEBYTECODE=1
echo "Output directory: $out"
python3 src/music.py "$out/soundtrack.wav" "$out/instrumental.wav"
ffmpeg -hide_banner -v error -y -i "$out/instrumental.wav" -c:a aac -b:a 256k -ar 48000 \
    -af "volume=-0.65dB" -movflags +faststart -metadata title="湖畔起风了" \
    -metadata album="ZenTao CLI" -metadata genre="Chiptune" "$out/ZenTao-CLI-8bit.m4a"
if [ "$mode" != portrait ]; then
    python3 src/render.py "$out/landscape.mp4"
    sh scripts/mux.sh "$out/landscape.mp4" "$out/soundtrack.wav" "$out/ZenTao-CLI.mp4"
fi
if [ "$mode" != landscape ]; then
    python3 src/render.py "$out/portrait.mp4" --portrait
    sh scripts/mux.sh "$out/portrait.mp4" "$out/soundtrack.wav" "$out/ZenTao-CLI-vertical.mp4"
fi
