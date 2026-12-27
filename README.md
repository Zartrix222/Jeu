# Jeu

## Promenons-nous dans les bois

Court dessin animé (35 s) : le Petit Chaperon rouge, le loup, et un léger malentendu sur qui est en danger.
Tout est dessiné, animé et mis en musique par du code (Canvas 2D et Web Audio), sans image ni son importés.

- `index.html` : le lecteur. À ouvrir dans un navigateur.
- `src/draw.js` : encre, aplats, fourrure, dents, lettrages.
- `src/forest.js` : décors.
- `src/cast.js` : personnages.
- `src/film.js` : montage et caméra, un bloc par plan.
- `src/score.js` : musique et bruitages.
- `src/player.js` : lecture calée sur l'horloge audio.
- `tools/render.js` : export vidéo, `node tools/render.js [sortie.mp4] [hauteur]` (Playwright et ffmpeg requis).

Polices : Alfa Slab One et Anton, licence SIL OFL 1.1.
