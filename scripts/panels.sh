#!/usr/bin/env bash
# Optional import of three full-height stills from a single 16:9 triptych.
set -euo pipefail
if [ "$#" -ne 4 ];then echo "Usage: bash scripts/panels.sh sheet.png left center right";exit 1;fi
src=$1
shift
mkdir -p assets/photos
n=0
for key in "$@"; do
  ffmpeg -nostdin -y -v error -i "$src" -frames:v 1 -vf "crop=trunc(ih*9/32)*2:ih:(iw*(2*$n+1)/6-ow/2):0" -q:v 1 -pix_fmt yuvj444p "assets/photos/$key.jpg"
  n=$((n+1))
done
