#!/bin/bash
# Usage: build.sh <page.html> <cues.json> <work folder> <output.mp4> [python with numpy and soundfile [width height]]
set -euo pipefail
here="$(cd "$(dirname "$0")" && pwd)"
page="$(cd "$(dirname "$1")" && pwd)/$(basename "$1")"
cues=$2 work=$3 output=$4 python=${5:-python3} width=${6:-1080} height=${7:-1920}
mkdir -p "$work" "$(dirname "$output")"
read -r duration half < <("$python" -c 'import json,sys; d=json.load(open(sys.argv[1]))["duration"]; print(d, round(d*15)/30)' "$cues")

"$python" "$here/tune.py" "$cues" "$work/tune.wav"
swiftc -O "$here/render.swift" -o "$work/render"
"$work/render" "$page" 30 0 "$half" "$work/part-1.mov" "$width" "$height" &
first=$!
"$work/render" "$page" 30 "$half" "$duration" "$work/part-2.mov" "$width" "$height"
wait "$first"
printf "file 'part-1.mov'\nfile 'part-2.mov'\n" > "$work/parts.txt"
ffmpeg -y -loglevel error -f concat -safe 0 -i "$work/parts.txt" -i "$work/tune.wav" \
  -c:v copy -c:a aac -b:a 192k -ar 48000 -movflags +faststart -t "$duration" "$output"
"$here/check.sh" "$output" "$work/sheet.png"
