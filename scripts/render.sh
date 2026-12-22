#!/usr/bin/env bash
set -euo pipefail
fps=$(node -p 'require("./build/timeline.json").fps')
node scripts/render.cjs | ffmpeg -y -nostdin -loglevel error -f rawvideo -pix_fmt rgba -s 1080x1920 -r "$fps" -i pipe:0 -i build/mix.wav -threads 4 -c:v libx264 -crf 17 -pix_fmt yuv420p -preset veryfast -c:a aac -b:a 192k -movflags +faststart build/Properti.mp4
