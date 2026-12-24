#!/usr/bin/env bash
# Rendu complet : tranches d'une seconde en parallèle, puis assemblage avec la bande-son.
set -euo pipefail
cd "$(dirname "$0")"; mkdir -p build
IPS=60; DUREE=27; TACHES=${TACHES:-4}
rm -f build/seg_*.mp4
seq 0 $((DUREE - 1)) | xargs -P "$TACHES" -I{} bash -c 'n=$(printf %02d {}); node src/render.js segment $(({} * '$IPS')) $((({} + 1) * '$IPS')) build/seg_$n.mp4'
for i in $(seq -f %02g 0 $((DUREE - 1))); do echo "file 'seg_$i.mp4'"; done > build/liste.txt
[ -f build/mix.wav ] || python3 src/audio.py build/mix.wav
ffmpeg -v error -y -f concat -safe 0 -i build/liste.txt -i build/mix.wav \
  -vf "noise=alls=3:allf=t,format=yuv420p" -c:v libx264 -preset medium -crf 18 -colorspace bt709 -color_primaries bt709 -color_trc bt709 \
  -af "volume=1dB,alimiter=limit=0.89:level=false" -c:a aac -b:a 192k -movflags +faststart -shortest motion-demo.mp4
echo "motion-demo.mp4 prêt"
