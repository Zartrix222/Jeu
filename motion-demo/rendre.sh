#!/usr/bin/env bash
# Rendu complet : tranches d'une seconde en parallèle, puis assemblage avec la bande-son.
#   ./rendre.sh            1920×1080  ->  motion-demo.mp4
#   ./rendre.sh vertical   1080×1920  ->  motion-demo-vertical.mp4 (TikTok, Reels, Shorts)
#   ./rendre.sh scroll     1080×1920  ->  scroll-vertical.mp4 (« Pourquoi tu scrolles encore ? »)
#   ./rendre.sh memoire    1920×1080  ->  memoire.mp4 (« Citron. Clé. Nuage. »)
#   ./rendre.sh domino     1920×1080  ->  domino.mp4 (« Le premier domino »)
#   ./rendre.sh milieu     1920×1080  ->  milieu.mp4 (« Vous allez abandonner cette vidéo »)
#   ./rendre.sh demain     1920×1080  ->  demain.mp4 (« On est demain ! ») ; ./rendre.sh demain vertical  ->  demain-vertical.mp4
#   ./rendre.sh canard     1080×1920  ->  canard-vertical.mp4 (« Suivez la balle »)
#   ./rendre.sh lapin      1080×1920  ->  lapin-vertical.mp4 (« Je vais lire dans vos pensées »)
#   ./rendre.sh crochet    1080×1920  ->  crochet-vertical.mp4 (« Cette vidéo va vous garder jusqu'à la fin »)
#   ./rendre.sh ours       1080×1920  ->  ours-vertical.mp4 (« Ne pensez pas à un ours blanc »)
#   ./rendre.sh decolle    1920×1080  ->  decolle.mp4 (« Décolle ! ») ; « decolle vertical » : 1080×1920
#   ./rendre.sh creuse     1920×1080  ->  creuse.mp4 (« Lâche rien ! ») ; « creuse vertical » : 1080×1920
#   ./rendre.sh regard     1920×1080  ->  regard.mp4 (« Personne te regarde ! ») ; « regard vertical » : 1080×1920
#   ./rendre.sh batterie   1920×1080  ->  batterie.mp4 (« Recharge ! ») ; « batterie vertical » : 1080×1920
#   ./rendre.sh temps      1920×1080  ->  temps.mp4 (« Dépense tout ! ») ; « temps vertical » : 1080×1920
#   ./rendre.sh tombe      1920×1080  ->  tombe.mp4 (« Relève-toi ! ») ; « tombe vertical » : 1080×1920
#   ./rendre.sh depasse    1920×1080  ->  depasse.mp4 (« Dépasse-toi ! ») ; « depasse vertical » : 1080×1920
#   ./rendre.sh appelle    1920×1080  ->  appelle.mp4 (« Appelle-la ! ») ; « appelle vertical » : 1080×1920
#   ./rendre.sh action     1920×1080  ->  action.mp4 (« Action ! ») ; « action vertical » : 1080×1920
#   ./rendre.sh envoie     1920×1080  ->  envoie.mp4 (« Envoie ! ») ; « envoie vertical » : 1080×1920
#   ./rendre.sh parle      1920×1080  ->  parle.mp4 (« Parle-toi bien ! ») ; « parle vertical » : 1080×1920
#   ./rendre.sh ficelle    1920×1080  ->  ficelle.mp4 (« Casse la ficelle ! ») ; « ficelle vertical » : 1080×1920
#   ./rendre.sh troupeau   1920×1080  ->  troupeau.mp4 (« Sors du troupeau ! ») ; « troupeau vertical » : 1080×1920
#   ./rendre.sh grenouille 1920×1080  ->  grenouille.mp4 (« Bouge avant que ça bouille ! ») ; « grenouille vertical » : 1080×1920
#   ./rendre.sh amis       1920×1080  ->  amis.mp4 (« Regarde leurs yeux ! ») ; « amis vertical » : 1080×1920
#   ./rendre.sh ex         1920×1080  ->  ex.mp4 (« Écris la tienne ! ») ; « ex vertical » : 1080×1920
#   ./rendre.sh argent     1920×1080  ->  argent.mp4 (« Ferme les robinets ! ») ; « argent vertical » : 1080×1920
#   ./rendre.sh lampe      1920×1080  ->  lampe.mp4 (« T'as pas rêvé ! ») ; « lampe vertical » : 1080×1920
#   ./rendre.sh cava       1920×1080  ->  cava.mp4 (« Lâche le décor ! ») ; « cava vertical » : 1080×1920
#   ./rendre.sh janvier    1920×1080  ->  janvier.mp4 (« Je commence ! ») ; « janvier vertical » : 1080×1920
#   ./rendre.sh gentil     1920×1080  ->  gentil.mp4 (« Garde ta part ! ») ; « gentil vertical » : 1080×1920
#   ./rendre.sh bulle      1920×1080  ->  bulle.mp4 (« Casse la bulle ! ») ; « bulle vertical » : 1080×1920
#   ./rendre.sh jaloux     1920×1080  ->  jaloux.mp4 (« Arrête de le nourrir ! ») ; « jaloux vertical » : 1080×1920
#   ./rendre.sh braise     1920×1080  ->  braise.mp4 (« Ouvre la main ! ») ; « braise vertical » : 1080×1920
#   ./rendre.sh musee      1920×1080  ->  musee.mp4 (« Remplis le cadre ! ») ; « musee vertical » : 1080×1920
#   ./rendre.sh cinqmin    1920×1080  ->  cinqmin.mp4 (« Lève les yeux ! ») ; « cinqmin vertical » : 1080×1920
#   ./rendre.sh neige      1920×1080  ->  neige.mp4 (« Lâche la boule ! ») ; « neige vertical » : 1080×1920
#   ./rendre.sh hamecon    1920×1080  ->  hamecon.mp4 (« Recrache l'hameçon ! ») ; « hamecon vertical » : 1080×1920
set -euo pipefail
cd "$(dirname "$0")"; mkdir -p build
SORTIE=motion-demo; if [ "${1:-}" = vertical ]; then export VERTICAL=1; SORTIE=motion-demo-vertical; fi
AAC=(-c:a aac -b:a 320k -aac_tns 0 -aac_is 0 -aac_pns 0)      # sans ces outils : l'encodeur d'ffmpeg fabriquait un claquement
IPS=60; DUREE=27; TACHES=${TACHES:-4}; SON=build/mix.wav
if [ "${1:-}" = scroll ]; then                      # durée et bruitages viennent du film lui-même
  export VERTICAL=1 FILM=scroll; SORTIE=scroll-vertical; SON=build/scroll.wav
  node src/partition.js build/scroll.json; DUREE=$(node -p "require('./build/scroll.json').duree"); python3 src/scroll_audio.py build/scroll.json $SON
fi
images() { rm -rf "build/$2"; mkdir -p "build/$2"; ffmpeg -nostdin -v error -i "$1" -start_number 0 -vf "scale=in_color_matrix=bt709:in_range=tv:out_color_matrix=bt601:out_range=pc" -q:v 1 -qmin 1 "build/$2/%03d.jpg"; }   # plan 3D précalculé
case "${1:-}" in memoire|domino|milieu|demain|decolle|creuse|regard|batterie|temps|tombe|depasse|appelle|action|envoie|parle|ficelle|troupeau|grenouille|amis|ex|argent|lampe|cava|janvier|gentil|bulle|jaloux|braise|musee|cinqmin|neige|hamecon)
  export FILM=$1; SORTIE=$1; SON=build/$1.wav; if [ "${2:-}" = vertical ]; then export VERTICAL=1; SORTIE=$1-vertical; fi
  if [ "$1" = memoire ]; then images assets/memoire/scene.mp4 scene; elif [ "$1" = domino ]; then images assets/domino/chaine.mp4 chaine; fi
  node src/partition.js "build/$1.json"; DUREE=$(node -p "require('./build/$1.json').duree"); python3 "src/$1_audio.py" "build/$1.json" $SON
esac
case "${1:-}" in canard|lapin|crochet|ours)
  export VERTICAL=1 FILM=$1; SORTIE=$1-vertical; SON=build/$1.wav
  if [ "$1" = crochet ]; then node src/crochet_vignettes.js; fi      # le film montre ses propres images
  node src/partition.js "build/$1.json"; DUREE=$(node -p "require('./build/$1.json').duree"); python3 "src/$1_audio.py" "build/$1.json" $SON
esac
rm -f build/seg_*.mp4
seq 0 $((DUREE - 1)) | xargs -P "$TACHES" -I{} bash -c 'n=$(printf %02d {}); node src/render.js segment $(({} * '$IPS')) $((({} + 1) * '$IPS')) build/seg_$n.mp4'
for i in $(seq -f %02g 0 $((DUREE - 1))); do echo "file 'seg_$i.mp4'"; done > build/liste.txt
[ -f $SON ] || python3 src/audio.py $SON
ffmpeg -v error -y -f concat -safe 0 -i build/liste.txt -i $SON \
  -vf "noise=alls=3:allf=t,format=yuv420p" -c:v libx264 -preset medium -crf 18 -colorspace bt709 -color_primaries bt709 -color_trc bt709 \
  -af "alimiter=limit=0.75:level=false" "${AAC[@]}" -movflags +faststart -shortest "$SORTIE.mp4"
echo "$SORTIE.mp4 prêt"
