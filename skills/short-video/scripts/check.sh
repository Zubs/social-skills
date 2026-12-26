#!/bin/bash
# Usage: check.sh <video.mp4> <sheet.png>. Prints the facts to verify and makes a sheet of 40 frames to look at.
set -euo pipefail
ffprobe -v error -show_entries stream=codec_name,width,height,nb_frames,color_space:format=duration,size -of compact "$1"
ffmpeg -hide_banner -i "$1" -vf blackdetect=d=0.05:pix_th=0.02 -af ebur128=peak=true -f null - 2>&1 \
  | grep -E 'black_start|^ +(I|Peak):' || true
rate=$(ffprobe -v error -show_entries format=duration -of csv=p=0 "$1" | awk '{ print 40 / $1 }')
ffmpeg -y -v error -i "$1" -vf "fps=$rate,scale=300:-1,tile=8x5" -frames:v 1 "$2"
echo "Sheet: $2"
