#!/bin/sh
set -eu
ffmpeg -hide_banner -v error -y -i "$1" -i "$2" -map 0:v:0 -map 1:a:0 \
  -c:v copy -bsf:v h264_metadata=colour_primaries=1:transfer_characteristics=1:matrix_coefficients=1 \
  -color_primaries bt709 -color_trc bt709 -colorspace bt709 -c:a aac -b:a 256k -ar 48000 \
  -af "volume=-0.65dB" -movflags +faststart+write_colr -map_metadata -1 \
  -metadata title="ZenTao CLI · 在 AI 助手里直接用禅道" \
  -metadata:s:v:0 language=zho -metadata:s:a:0 language=zxx "$3"
