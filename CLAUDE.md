# Vidéos en motion design

Le dossier `motion-demo/` contient les films (image, voix, musique, bruitages : tout est du code). La méthode est décrite dans `motion-demo/README.md`. Parler français, avec des mots simples.

## Voix off : toujours la « voix 3 »

L'utilisateur l'a choisie pour **toutes** les prochaines vidéos. Ne pas redemander, ne pas en changer, sauf s'il le demande.

- Réglage : `motion-demo/src/voix_defaut.py` (référence `assets/voix/coach_3.wav`, jeux, volumes, silences). Moteur : Higgs TTS 3, `src/prise_higgs.py`. `prise_vox.py` ne sert plus que pour les anciens films.
- Moteur absent (nouvelle session) : `motion-demo/installe_voix.sh <dossier hors du dépôt>`.
- Ton voulu : homme jeune, puissant, légèrement rauque, coach motivant et provocateur, presque criard sur les mots importants, pauses dramatiques, de l'émotion, du temps entre les phrases, rien de robotique.
- Un passage = une émotion et quelques secondes. Varier les jeux : un film tout en « cri » fatigue, le cri marque quand ce qui précède est posé.
- Faire au moins trois prises par passage, puis contrôler : mots compris, même voix que la référence, voix d'homme (certains cris montent trop haut), pas de prise « non terminée ». Les passages doux sont les plus risqués : ils glissent vite vers une autre voix.
- « Voix 2 » (`coach_2.wav`) lui plaît aussi : en réserve, sur demande seulement.
- Ne jamais prendre l'enregistrement d'une vraie personne comme référence.

## À chaque vidéo envoyée

Rappeler que la description doit contenir, bien visible : « This audio was created with Boson AI's Higgs Audio — https://www.boson.ai/higgs-audio » (condition de la licence gratuite).
