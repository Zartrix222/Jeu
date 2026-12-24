# Motion demo

Film de 27 s en motion design (1920×1080, 60 i/s) entièrement écrit en code : image, voix, musique, bruitages.

| Fichier | Rôle |
|---|---|
| `src/film.html`, `src/film.js` | Le film. `seek(t)` pose toute l'image pour l'instant `t` : aucune animation CSS, aucun minuteur. |
| `src/render.js` | Capture image par image. Le flou de mouvement est la moyenne de 2 à 24 sous-images, selon la vitesse mesurée. |
| `src/audio.py` | Musique et bruitages synthétisés, voix placée, mixage. |
| `src/voice.py` | Voix off (Kokoro, voix `ff_siwis`) et horodatage de chaque mot (Whisper). |
| `src/stills.py` | Les trois images 3D (Blender Cycles). |

## Refaire le rendu

```bash
npm install                     # Playwright + Chromium doivent déjà être installés
pip install numpy scipy soundfile
./rendre.sh                     # TACHES=4 par défaut : une par cœur
```

Le rendu prend environ 6 minutes sur 4 cœurs. Le résultat, `motion-demo.mp4`, n'est pas versionné (16 Mo).

Pour contrôler sans tout rendre, une planche contact à 2 images/s :

```bash
node src/render.js planche 0 27 2 build/planche.jpg
```

La voix et les images 3D sont déjà dans `assets/`. Pour les refaire :

```bash
pip install kokoro-onnx faster-whisper bpy    # Python 3.13 pour bpy
python src/voice.py <dossier des modèles Kokoro>
python src/stills.py arche 32                 # ou verre, chrome
```

## Changer le film

- Un texte : la ligne `texte(...)` de la scène, dans `film.js`.
- Une phrase de la voix : `LINES` dans `voice.py`, puis recaler `VOIX` dans `audio.py` et les instants des mots dans `film.js`.
- `COUPS` (les rebonds) existe dans `film.js` et dans `audio.py` : les deux listes doivent rester identiques.

Polices : Bricolage Grotesque et JetBrains Mono (licence OFL).
