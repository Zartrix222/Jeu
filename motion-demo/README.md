# Motion demo

Films en motion design (60 i/s) entièrement écrits en code : image, voix, musique, bruitages.

- **La démo** : 27 s, en horizontal (1920×1080) et en vertical pour TikTok (1080×1920).
- **« Pourquoi tu scrolles encore ? »** : 42 s, vertical.
- **« Citron. Clé. Nuage. »** : vidéo explicative sur la mémoire, horizontale, environ 1 min 20.

| Fichier | Rôle |
|---|---|
| `src/outils.js` | Ce que les films partagent : courbes, textes mot à mot, flou de mouvement. |
| `src/film.html`, `src/film.js` | La démo. `seek(t)` pose toute l'image pour l'instant `t` : aucune animation CSS, aucun minuteur. |
| `src/render.js` | Capture image par image. Le flou de mouvement est la moyenne de 2 à 24 sous-images, selon la vitesse mesurée. |
| `src/audio.py` | Musique et bruitages synthétisés, voix placée, mixage. |
| `src/voice.py` | Voix off (Kokoro, voix `ff_siwis`) et horodatage de chaque mot (Whisper). |
| `src/stills.py` | Les trois images 3D (Blender Cycles). |
| `src/scroll.html`, `src/scroll.js` | « Pourquoi tu scrolles encore ? ». Les scènes se calent sur `assets/scroll/voix.js`. |
| `src/scroll_prise.py`, `src/scroll_voix.py` | Voix douce (Qwen3-TTS VoiceDesign), puis découpe, horodatage des mots et placement des silences. |
| `src/memoire.html`, `src/memoire.js` | « Citron. Clé. Nuage. ». Même principe, scènes calées sur `assets/memoire/voix.js`. |
| `src/objets.py` | Citron, clé, nuage et la scène du nuage qui s'ouvre (Blender Cycles). |
| `src/memoire_prise.py`, `src/memoire_voix.py`, `src/memoire_audio.py`, `src/synthe.py` | Voix, silences (la question tombe 50 s après l'annonce), bande-son, et les instruments partagés entre les films. |
| `src/partition.js`, `src/scroll_audio.py` | Relève les instants des bruitages dans le film, puis fabrique la bande-son. |

## Refaire le rendu

```bash
npm install                     # Playwright + Chromium doivent déjà être installés
pip install numpy scipy soundfile
./rendre.sh                     # horizontal ; TACHES=4 par défaut : une par cœur
./rendre.sh vertical            # 1080×1920 pour TikTok
./rendre.sh scroll              # « Pourquoi tu scrolles encore ? », environ 9 minutes
./rendre.sh memoire             # « Citron. Clé. Nuage. »
```

Le rendu de la démo prend environ 6 minutes sur 4 cœurs. Les vidéos produites (`motion-demo.mp4`, `motion-demo-vertical.mp4`, `scroll-vertical.mp4`, `memoire.mp4`) ne sont pas versionnées.

Pour contrôler sans tout rendre, une planche contact à 2 images/s :

```bash
node src/render.js planche 0 27 2 build/planche.jpg
VERTICAL=1 CW=270 COLS=7 node src/render.js planche 0 27 2 build/planche-v.jpg
```

La voix et les images 3D sont déjà dans `assets/`. Pour les refaire :

```bash
pip install kokoro-onnx faster-whisper bpy    # Python 3.13 pour bpy
python src/voice.py <dossier des modèles Kokoro>
python src/stills.py arche 32                 # ou verre, chrome
```

## Changer le film

- Une position ou une taille : `L(horizontal, vertical)` donne la valeur de chaque format. En vertical, garder les textes dans `x < 960` et `180 < y < 1450` : l'interface de TikTok couvre le reste.
- Un texte : la ligne `texte(...)` de la scène, dans `film.js`.
- Une phrase de la voix : `LINES` dans `voice.py`, puis recaler `VOIX` dans `audio.py` et les instants des mots dans `film.js`.
- `COUPS` (les rebonds) existe dans `film.js` et dans `audio.py` : les deux listes doivent rester identiques.

Pour « Pourquoi tu scrolles encore ? », rien à recaler à la main : changer `SCRIPT` ou les silences (`AVANT`) dans `scroll_voix.py`, refaire la prise, relancer `./rendre.sh scroll`. Si une phrase change de nombre de mots, adapter aussi les textes `parle(...)` et les `M(ligne, mot)` de `scroll.js`.

```bash
pip install qwen-tts faster-whisper
python src/scroll_prise.py <dossier du modèle Qwen> prise.wav        # ajouter « homme » pour l'autre voix
python src/scroll_prise.py <dossier du modèle Qwen> accroche.wav femme accroche   # 1re phrase, « scrolles » plus net
python src/scroll_voix.py prise.wav accroche.wav                    # --noter a.wav b.wav compare des prises
```

Pour « Citron. Clé. Nuage. », même principe : `SCRIPT` et les silences sont dans `memoire_voix.py`, qui écrit aussi `chrono.json`, le minutage de la scène 3D. Si la voix change, refaire la scène :

```bash
python src/memoire_prise.py <dossier du modèle Qwen> prise.wav
python src/memoire_voix.py prise.wav
for k in 0 1 2 3; do python src/objets.py scene build/s $k 4 1 10 assets/memoire/chrono.json & done; wait   # environ 15 minutes
python src/objets.py assemble build/s assets/memoire/scene.mp4
```

Polices : Bricolage Grotesque, JetBrains Mono et Geist (licence OFL).
