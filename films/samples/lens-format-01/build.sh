#!/bin/bash
# the whole sample: frames in parallel, sound, loudness (-15 LUFS), mp4
set -e; cd "$(dirname "$0")"; O=${1:-/tmp/lens}; J=${2:-$(nproc)}; mkdir -p "$O"
python3 audio.py "$O/raw.wav" & A=$!
for k in $(seq 0 $((J-1))); do python3 render.py part $k $J "$O/p$k.mp4" & done; wait $A; wait
for k in $(seq 0 $((J-1))); do echo "file '$O/p$k.mp4'"; done > "$O/list.txt"
for v in "" _nobed; do
M=$(ffmpeg -hide_banner -i "$O/raw$v.wav" -af loudnorm=I=-15:TP=-2:LRA=11:print_format=json -f null - 2>&1 | python3 -c "import sys,re,json; j=json.loads(re.findall(r'\{[^{}]*\}',sys.stdin.read())[-1]); print(f\"measured_I={j['input_i']}:measured_TP={j['input_tp']}:measured_LRA={j['input_lra']}:measured_thresh={j['input_thresh']}:offset={j['target_offset']}\")")
ffmpeg -y -v error -f concat -safe 0 -i "$O/list.txt" -i "$O/raw$v.wav" -map 0:v -map 1:a -c:v copy -af "loudnorm=I=-15:TP=-2:LRA=11:$M:linear=true" -ar 48000 -c:a aac -b:a 256k -movflags +faststart "$O/film$v.mp4"
done
