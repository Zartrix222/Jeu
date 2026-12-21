# COMMENCE — vidéo de motivation en motion design

Vidéo verticale 9:16, **2160 × 3840 (4K natif), 60 i/s, 83 s**, en français, sous-titres animés intégrés, sans filigrane visible.
Faite entièrement avec des outils gratuits et du code. Aucun service payant.

- Scénario, storyboard et direction artistique : [`video/docs/SCENARIO_STORYBOARD.md`](video/docs/SCENARIO_STORYBOARD.md)
- Vidéo finale 1080p 60 i/s (84 Mo) : [`livrables/COMMENCE_1080p_60fps.mp4`](livrables/COMMENCE_1080p_60fps.mp4). La version 4K (333 Mo) dépasse la limite de GitHub ; on la régénère avec `video/render_chunks.sh`.

## Chaîne de fabrication

| Étape | Outil (gratuit) | Fichiers |
|---|---|---|
| Voix off | **Chatterbox Multilingual** (Resemble AI, licence MIT), sur CPU | `video/audio/tts_gen.py` |
| Timbre de référence | voix française « gilles » de **Piper** (jeu de données CC0) | `video/audio/voice/*.wav` |
| Choix des prises | **faster-whisper large-v3-turbo** (MIT) : intelligibilité, hauteur, énergie | `tts_eval.py`, `select_takes.py` |
| Silences dramatiques | découpe au minimum d'énergie | `pauses.py` |
| Musique | composition originale en MIDI (Python + mido), rendue avec **FluidSynth** et la soundfont **MuseScore General** (MIT) | `music.py` |
| Sound design | impacts, montées, whooshes, braams, éclats de verre, battements de cœur : tous synthétisés en numpy/scipy | `sfx.py` |
| Mixage et mastering | **pedalboard** (Spotify), pyloudnorm, limiteur maison | `mix.py` |
| Animation | **Remotion 4** (React) : canvas 2D pour les particules et la lumière, CSS 3D pour la typographie | `video/src/` |
| Encodage | FFmpeg / x264 | — |

### Direction de la voix
Le modèle imite surtout le *style* de sa voix de référence. Monter seulement le réglage d'« exagération » ne suffisait pas : la voix ne criait pas vraiment.
On a donc construit une échelle de trois références, toutes avec le même timbre :
1. **Calme** : la voix d'origine (~105 Hz).
2. **Élevée** : transposée de +4 demi-tons avec les formants préservés (Rubber Band).
3. **Criée** : on a fait crier au modèle des phrases absentes du script, gardé les meilleures, puis fait un second tour avec les prises les plus énergiques du script (*bootstrapping*). Résultat : 165–185 Hz, avec des pointes au-delà de 220 Hz.

Chaque réplique a une intensité de 1 à 10 (`audio/script.json`). L'intensité choisit la référence, l'exagération émotionnelle, le guidage et la température.
130 prises au total. Pour chaque réplique, la meilleure est choisie automatiquement selon :
- le taux d'erreur Whisper, avec une comparaison par lettres qui tolère les homophones ;
- l'écart à la hauteur visée ;
- l'énergie ;
- un débit plausible.

### Mixage
- Voix : chaleur, présence, compression, et un grain rauque en parallèle (saturation de la bande 0,9–4,5 kHz, qui augmente avec l'intensité).
- Réverbération et écho court plus marqués quand la voix crie. Respirations synthétiques avant les répliques clés.
- La musique s'efface sous la voix (*ducking*). Un équilibrage automatique vise +12 dB de voix au-dessus du fond dans les passages calmes, et +9 dB dans les passages intenses.
- Silences coupés net avant « TU AS LE DROIT », « TU NE SAURAS JAMAIS », « FAIS CE PREMIER PAS » et « COMMENCE ».
- Master : −14 LUFS intégrés, crête vraie −1,2 dBTP (norme TikTok, Reels et Shorts).

## Refaire la vidéo

```bash
# Dépendances : ffmpeg, fluidsynth, musescore-general-soundfont-lossless, rubberband-cli, Node 22
# Python (système) : pedalboard mido soundfile scipy pyloudnorm librosa numpy
# Python (venv TTS) : chatterbox-tts faster-whisper piper-tts "setuptools<80"
cd video/audio
python tts_gen.py takes all 4            # génère les prises (≈ 40 min sur 4 cœurs)
EVAL_OUT=eval.json python tts_eval.py takes/*.wav
python select_takes.py eval.json && python pauses.py
python build_timeline.py                 # timeline.json (audio + Remotion)
python music.py && python mix.py         # musique, SFX, mixage, master
cd .. && npm i
npx remotion studio                      # aperçu interactif
./render_chunks.sh                       # rendu 4K par segments (≈ 1 h sur 4 cœurs)
ffmpeg -i out/video_4k_silent.mp4 -i audio/out/mix.wav -c:v copy -c:a aac -b:a 320k -shortest -movflags +faststart out/COMMENCE_4K_60fps.mp4
```

## Licences et droits
- Musique et effets sonores : composition et synthèse originales de ce projet. Instruments : soundfont MuseScore General (MIT). Utilisable sans restriction sur les réseaux sociaux.
- Voix : générée par Chatterbox (MIT) à partir d'un timbre synthétique Piper (données CC0). Elle ne clone aucune personne réelle.
  Chatterbox ajoute un tatouage numérique **inaudible** (Perth), qui signale que la voix est synthétique ; il n'a aucun effet visible ou audible.
- Polices : Anton et Playfair Display (SIL Open Font License).
- Remotion : gratuit pour les particuliers et les entreprises de 3 personnes ou moins (voir remotion.dev/license).
