#!/usr/bin/env bash
# Rendu complet : tranches d'une seconde en parallèle, puis assemblage avec la bande-son.
#   ./rendre.sh            1920×1080  ->  motion-demo.mp4
#   ./rendre.sh vertical   1080×1920  ->  motion-demo-vertical.mp4 (TikTok, Reels, Shorts)
set -euo pipefail
cd "$(dirname "$0")"; mkdir -p build
SORTIE=motion-demo; if [ "${1:-}" = vertical ]; then export VERTICAL=1; SORTIE=motion-demo-vertical; fi
IPS=60; DUREE=27; TACHES=${TACHES:-4}
rm -f build/seg_*.mp4
seq 0 $((DUREE - 1)) | xargs -P "$TACHES" -I{} bash -c 'n=$(printf %02d {}); node src/render.js segment $(({} * '$IPS')) $((({} + 1) * '$IPS')) build/seg_$n.mp4'
for i in $(seq -f %02g 0 $((DUREE - 1))); do echo "file 'seg_$i.mp4'"; done > build/liste.txt
[ -f build/mix.wav ] || python3 src/audio.py build/mix.wav
ffmpeg -v error -y -f concat -safe 0 -i build/liste.txt -i build/mix.wav \
  -vf "noise=alls=3:allf=t,format=yuv420p" -c:v libx264 -preset medium -crf 18 -colorspace bt709 -color_primaries bt709 -color_trc bt709 \
  -af "alimiter=limit=0.75:level=false" -c:a aac -b:a 192k -movflags +faststart -shortest "$SORTIE.mp4"
echo "$SORTIE.mp4 prêt"
