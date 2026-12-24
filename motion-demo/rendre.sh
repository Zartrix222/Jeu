#!/usr/bin/env bash
# Rendu complet : tranches d'une seconde en parallèle, puis assemblage avec la bande-son.
#   ./rendre.sh            1920×1080  ->  motion-demo.mp4
#   ./rendre.sh vertical   1080×1920  ->  motion-demo-vertical.mp4 (TikTok, Reels, Shorts)
#   ./rendre.sh scroll     1080×1920  ->  scroll-vertical.mp4 (« Pourquoi tu scrolles encore ? »)
#   ./rendre.sh memoire    1920×1080  ->  memoire.mp4 (« Citron. Clé. Nuage. »)
set -euo pipefail
cd "$(dirname "$0")"; mkdir -p build
SORTIE=motion-demo; if [ "${1:-}" = vertical ]; then export VERTICAL=1; SORTIE=motion-demo-vertical; fi
IPS=60; DUREE=27; TACHES=${TACHES:-4}; SON=build/mix.wav
if [ "${1:-}" = scroll ]; then                      # durée et bruitages viennent du film lui-même
  export VERTICAL=1 FILM=scroll; SORTIE=scroll-vertical; SON=build/scroll.wav
  node src/partition.js build/scroll.json; DUREE=$(node -p "require('./build/scroll.json').duree"); python3 src/scroll_audio.py build/scroll.json $SON
fi
if [ "${1:-}" = memoire ]; then
  export FILM=memoire; SORTIE=memoire; SON=build/memoire.wav
  rm -rf build/scene; mkdir -p build/scene; ffmpeg -v error -i assets/memoire/scene.mp4 -start_number 0 -vf "scale=in_color_matrix=bt709:in_range=tv:out_color_matrix=bt601:out_range=pc" -q:v 1 -qmin 1 build/scene/%03d.jpg   # plan 3D précalculé
  node src/partition.js build/memoire.json; DUREE=$(node -p "require('./build/memoire.json').duree"); python3 src/memoire_audio.py build/memoire.json $SON
fi
rm -f build/seg_*.mp4
seq 0 $((DUREE - 1)) | xargs -P "$TACHES" -I{} bash -c 'n=$(printf %02d {}); node src/render.js segment $(({} * '$IPS')) $((({} + 1) * '$IPS')) build/seg_$n.mp4'
for i in $(seq -f %02g 0 $((DUREE - 1))); do echo "file 'seg_$i.mp4'"; done > build/liste.txt
[ -f $SON ] || python3 src/audio.py $SON
ffmpeg -v error -y -f concat -safe 0 -i build/liste.txt -i $SON \
  -vf "noise=alls=3:allf=t,format=yuv420p" -c:v libx264 -preset medium -crf 18 -colorspace bt709 -color_primaries bt709 -color_trc bt709 \
  -af "alimiter=limit=0.75:level=false" -c:a aac -b:a 192k -movflags +faststart -shortest "$SORTIE.mp4"
echo "$SORTIE.mp4 prêt"
