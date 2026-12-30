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

## Musique : toujours celle de l'utilisateur

Il veut la même musique (l'instrumentale qu'il a envoyée pour « Appelle-la ! ») dans **toutes** les prochaines vidéos. Ne pas redemander, ne pas en composer une autre, sauf s'il le demande.

- Réglage : `motion-demo/src/musique_defaut.py` (tempo, entrée de la basse, reprise sans raccord audible, baisse sous la voix). Exemple d'emploi : `src/appelle_audio.py`.
- Elle porte surtout le moment sérieux : sa basse tombe sur le mot le plus fort, elle se coupe net sur le silence le plus lourd, puis repart (avec une batterie si le film repart). Un faux début peut avoir son propre petit jingle.
- Le fichier `motion-demo/assets/musique/musique.mp3` n'est **pas** dans le dépôt, qui est public. S'il manque (nouvelle session), demander à l'utilisateur de le renvoyer ; le module vérifie que c'est bien le même.

## Montage : ce qu'il a demandé

- Intro courte : trois secondes au plus avant d'entrer dans le sujet.
- Une intro qui donne envie de rester : une image forte et le gros mot dès la toute première image, quelque chose d'étrange, puis une question à voix haute. La réponse n'arrive qu'à la fin, et le premier plan y revient (exemple : `src/ficelle.js`).
- Il aime aussi le faux début tout doux : trois secondes en couleurs avec une petite musique calme, puis tout change d'un coup, sa musique arrive et le film se retourne sur le spectateur (exemple : `src/troupeau.js`).
- Coupures soignées : `raccords()` (`src/film_neon.js`) fait filer la caméra d'un plan à l'autre dans le même élan. Coupe franche seulement pour un choc, coupe douce pour le moment sérieux.
- Pas de petits défauts dans la voix : une pause ne s'ajoute que dans un vrai silence de la prise (réglage `net` de `src/voix_vraie.py`). Si le montage écrit « pause ignorée », choisir une autre prise, ne pas forcer.

## À chaque vidéo envoyée

Rappeler que la description doit contenir, bien visible : « This audio was created with Boson AI's Higgs Audio — https://www.boson.ai/higgs-audio » (condition de la licence gratuite).

Donner aussi, sans attendre qu'il le demande, une description courte et des hashtags prêts à copier, cette ligne comprise.
