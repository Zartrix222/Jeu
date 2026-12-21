#!/bin/bash
# Rendu 4K par segments (reprise automatique), puis concaténation sans réencodage.
cd "$(dirname "$0")"
TOTAL=$(node -e "const t=require('./src/timeline.json');console.log(Math.ceil(t.total*60))")
SEG=${SEG:-640}
mkdir -p out/chunks
: > out/chunks/list.txt
for ((a=0; a<TOTAL; a+=SEG)); do
  b=$((a+SEG-1)); [ $b -ge $TOTAL ] && b=$((TOTAL-1))
  f=out/chunks/c_$(printf %05d $a).mp4
  echo "file '$(basename $f)'" >> out/chunks/list.txt
  for try in 1 2 3; do
    [ -s "$f" ] && break
    echo "segment $a-$b (essai $try)"
    npx remotion render Main "$f.tmp.mp4" --frames=$a-$b --scale=${SCALE:-2} --codec=h264 --crf=15 --muted --concurrency=${CONC:-3} --log=error && mv "$f.tmp.mp4" "$f"
  done
  [ -s "$f" ] || { echo "ÉCHEC segment $a"; exit 1; }
done
ffmpeg -loglevel error -y -f concat -safe 0 -i out/chunks/list.txt -c copy out/video_4k_silent.mp4 && echo RENDU_OK
