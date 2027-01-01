# Motion demo

Films en motion design (60 i/s) entièrement écrits en code : image, voix, musique, bruitages.

- **La démo** : 27 s, en horizontal (1920×1080) et en vertical pour TikTok (1080×1920).
- **« Pourquoi tu scrolles encore ? »** : 42 s, vertical.
- **« Citron. Clé. Nuage. »** : vidéo explicative sur la mémoire, horizontale, 1 min 14.
- **« Le premier domino »** : vidéo explicative sur la motivation, horizontale, 1 min 27. Une carte de dix cases se coche au fil de la vidéo ; la dernière reste au spectateur.
- **« Suivez la balle »** : un bonneteau piégé, vertical, un peu plus d'une minute. Pendant qu'on suit la balle, un canard traverse l'écran et le décor change ; la dernière image rejoint la première.
- **« Je vais lire dans vos pensées »** : un tour de cartes dont le spectateur est le cobaye, vertical, environ une minute. Le secret est expliqué ; un second tour s'est joué pendant ce temps, et la dernière image rejoint la première.
- **« Cette vidéo va vous garder jusqu'à la fin »** : quatre procédés qui retiennent le spectateur, chacun essayé sur lui, vertical, environ une minute et demie. Le cinquième est à l'écran depuis la première image : une boîte fermée. La dernière image rejoint la première.
- **« Ne pensez pas à un ours blanc »** : pourquoi une pensée revient dès qu'on essaie de la chasser, vertical, un peu plus d'une minute. Trente secondes au chronomètre, un ours caché dans chaque scène et un compteur qui les additionne ; puis une voiture rouge prend sa place. La dernière image rejoint la première.
- **« Vous allez abandonner cette vidéo »** : pourquoi la motivation s'effondre au milieu, horizontal, environ une minute et demie. L'abandon est annoncé pour dans quarante secondes ; ces quarante secondes finissent au milieu exact de la vidéo. La barre du bas a la forme d'une vallée et montre la vraie position de lecture.
- **« On est demain ! »** : engueulade pour ceux qui remettent tout à demain, horizontal et vertical, environ une minute et quart. Un réveil furieux, dont les aiguilles sont les sourcils, démonte les excuses une par une. Il donne « une minute » : le compte à rebours affiché dure exactement 60 secondes, puis il met le spectateur dehors.
- **« Décolle ! »** : motivation criée, horizontal ou vertical, environ une minute, en vraie 3D (WebGL). Une fusée brûle les trois quarts de son carburant rien que pour le départ ; un bonhomme orange, lui, recompte « trois, deux, un… » et trouve chaque fois une excuse pour ne pas appuyer. La fin (flammes) enchaîne sur la première image (allumage).
- **« Lâche rien ! »** : persévérance et business, horizontal ou vertical, environ une minute, même style que « Décolle ! ». Le film se fait d'abord passer pour une vidéo « vingt mille euros par mois sans rien faire » : tout est coupé net à « Étape une… ». Ensuite, un bonhomme creuse dix trous d'un mètre alors que l'or était à dix mètres ; la vraie « étape une » n'arrive qu'à la fin.
- **« Personne te regarde ! »** : la peur du regard des autres, horizontal ou vertical, environ une minute, même style. Le film commence comme un film d'horreur (des dizaines d'yeux géants, « Bouge pas. Tout le monde te regarde. ») et s'arrête net : les yeux étaient des ballons. Il raconte ensuite une vraie expérience de psychologie (Gilovich, Medvec et Savitsky, « The spotlight effect in social judgment », *Journal of Personality and Social Psychology*, 2000) : des étudiants portant un t-shirt gênant croyaient que presque la moitié des autres l'avaient remarqué ; en réalité, moins d'un quart.
- **« Recharge ! »** : le manque de sommeil, horizontal ou vertical, environ une minute, même style. Le film imite une alerte de téléphone (« Batterie faible. Il te reste trois pour cent. ») et s'arrête net : c'est toi qui es à trois pour cent. Le personnage est en verre et sa charge se voit dans son corps. Il raconte une vraie expérience (Van Dongen, Maislin, Mullington et Dinges, « The cumulative cost of additional wakefulness », *Sleep*, 2003) : deux semaines à six heures au lit par nuit ou moins, et des performances comparables à celles d'une ou deux nuits blanches, sans que les participants s'en rendent vraiment compte.
- **« Dépense tout ! »** : le temps, horizontal ou vertical, environ une minute, même style. Le film promet « 86 400 euros chaque matin », puis minuit reprend tout : ce ne sont pas des euros, mais les secondes d'une journée (24 × 60 × 60). On y voit une pièce qui devient une horloge, un milliardaire et toi avec le même sablier, des heures jetées à la poubelle, une balance des regrets, un homme installé sur le sable sans voir qu'il est dans le sablier. À la fin il le brise, et le sable devient une vague.
- **« Relève-toi ! »** : l'échec, horizontal ou vertical, environ une minute, même style. Le film promet « la méthode pour ne plus jamais échouer » : ne plus rien essayer. Puis il montre un bébé qui apprend à marcher, et qui tombe dix-sept fois par heure sans jamais se dire que la marche n'est pas pour lui. On y voit un homme sous une cloche de verre, un râteau qui se relève d'un coup, une étiquette « nul à vie » qu'on retourne, un mur qui bascule et devient une marche, un escalier fait de tout ce qu'on a raté. À la fin, les croix rouges du début deviennent les marches.
- **« Dépasse-toi ! »** : la comparaison avec les autres, horizontal ou vertical, 80 secondes, même style. Le film promet « une vie parfaite en dix secondes » : un sourire, un filtre, et tu postes. Puis la caméra passe derrière : la voiture, la villa et le palmier sont en carton. Un canard à lunettes montre la suite : tranquille au-dessus de l'eau, il pédale comme un fou en dessous, et les autres aussi. On y voit une voiture à rendre, des abdos dessinés au feutre, un brouillon face à une affiche, un poteau qu'on prend à force de regarder à côté. À la fin, une course contre un seul adversaire : soi-même, hier.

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
| `src/memoire_voix.py`, `src/memoire_audio.py` | Voix, silences (la question tombe 50 s après l'annonce) et bande-son. |
| `src/domino.html`, `src/domino.js` | « Le premier domino ». Scènes calées sur `assets/domino/voix.js`. |
| `src/domino3d.py`, `src/domino_images.py` | Chaîne de dominos, ampoule à manivelle, petit domino (Blender Cycles), puis rangement dans `assets/domino/`. |
| `src/domino_voix.py`, `src/domino_audio.py` | Voix et bande-son : chaque case cochée joue la note suivante de la gamme, la dernière manque. |
| `src/canard.html`, `src/canard.js` | « Suivez la balle ». Le jeu est une fonction du temps, `jeu(tj)` : la vidéo le rembobine, le ralentit et compare son début à sa fin. |
| `src/canard3d.py`, `src/canard_images.py` | Décor en quatre versions, gobelets, balle, canard, gorille (Blender Cycles), puis rangement dans `assets/canard/`. |
| `src/canard_voix.py`, `src/canard_audio.py` | Voix et bande-son : contrebasse en swing, aucun bruit pendant le passage du canard. |
| `src/lapin.html`, `src/lapin.js`, `src/cartes.js` | « Je vais lire dans vos pensées ». Les cartes sont dessinées en SVG ; le départ du lapin est réglé par `L0`. |
| `src/lapin3d.py`, `src/lapin_images.py` | Théâtre, avant du chapeau (le lapin passe entre les deux), lapin sous 13 angles et en plein bond (Blender Cycles). |
| `src/lapin_voix.py`, `src/lapin_audio.py` | Voix et bande-son : valse de magicien, aucun bruit pendant le départ du lapin. |
| `src/crochet.html`, `src/crochet.js` | « Cette vidéo va vous garder jusqu'à la fin ». La boîte est le seul élément commun à toutes les scènes (`poseBoite`) ; son anneau et les pourcentages affichent l'avancement réel. |
| `src/crochet3d.py`, `src/crochet_images.py`, `src/crochet_vignettes.js` | Boîte, hameçon, tétine (Blender Cycles), puis rangement dans `assets/crochet/` ; vignettes tirées du film lui-même. |
| `src/crochet_voix.py`, `src/crochet_audio.py` | Voix et bande-son : le motif de la boîte s'arrête une note trop tôt jusqu'à l'ouverture ; silence complet pendant l'arrêt sur image. |
| `src/ours.html`, `src/ours.js` | « Ne pensez pas à un ours blanc ». `OURS` liste les apparitions de l'ours : le compteur, les « +1 » et le total affiché en sortent, ils ne peuvent pas se contredire. |
| `src/ours3d.py`, `src/ours_images.py` | Ours en peluche sous toutes ses poses, gâteau, voiture, plage, route, lit (Blender Cycles), puis rangement dans `assets/ours/`. |
| `src/ours_voix.py`, `src/ours_audio.py` | Voix (« Stop » tombe exactement 30 s après la consigne) et bande-son : l'ours a sa signature de deux notes, la dernière du film appelle la première. |
| `src/milieu.html`, `src/milieu.js` | « Vous allez abandonner cette vidéo ». Un seul paysage 3D que la caméra parcourt ; `sol()` en donne la hauteur, avec la même formule que `milieu3d.py`. |
| `src/milieu3d.py`, `src/milieu_images.py` | Escargot sous toutes ses poses, vallée qui se creuse puis se découpe, objets (Blender Cycles), puis rangement dans `assets/milieu/`. |
| `src/milieu_voix.py`, `src/milieu_audio.py` | Voix (« Vous y êtes » au milieu exact, « dix » dix secondes avant la fin) et bande-son : vive au départ, presque vide au milieu, elle remonte ensuite. |
| `src/demain.html`, `src/demain.js`, `src/reveil.js` | « On est demain ! ». Un seul personnage traverse tout le film : `va()` pose ses étapes, `reveil.js` le dessine (corps en 3D, visage, bras souples). La fonction `L(horizontal, vertical)` donne la mise en page des deux formats. |
| `src/demain3d.py`, `src/demain_images.py` | Réveil sous 21 angles, jaune et rouge, gants, lit, abribus, bus, rideau (Blender Cycles), puis rangement dans `assets/demain/`. |
| `src/demain_voix.py`, `src/demain_bouche.py`, `src/demain_audio.py` | Voix (choix des prises, « Trois » 60 s après « une minute »), lèvres (lettre par lettre), bande-son qui monte d'un demi-ton à chaque excuse et s'arrête pour la phrase calme. |
| `src/decolle.html`, `src/decolle.js` | « Décolle ! ». Un décor 3D par plan ; `cam()` pose les étapes de la caméra, `PLANS` enchaîne les plans, tout est calé sur les mots de `voix.js`. En large, `CADRE` décale le sujet et `LV(large, debout)` donne la valeur de chaque format. |
| `src/neon.js`, `src/fusee.js`, `src/lib/three.js` | Petit moteur 3D des films « néon » : flou de mouvement et profondeur de champ (6 à 30 sous-images additionnées), halo, textes nets, bonhomme articulé, sol quadrillé ; fusée réaliste ou en néon, flammes, fumée, salle bleue. `three.js` (licence MIT) est regroupé en un seul fichier. |
| `src/decolle_voix.py`, `src/decolle_audio.py` | Voix (choix des prises, silences) et bande-son (moteur de fusée, bips, musique). |
| `src/creuse.html`, `src/creuse.js` | « Lâche rien ! », construit comme « Décolle ! ». |
| `src/terre.js` | Son décor : terrain coupé en tranche avec ses trous, or, pelle tenue à deux mains, transat, pièces, billets fantaisie, compteur en euros. |
| `src/creuse_voix.py`, `src/creuse_audio.py` | Voix et bande-son. |
| `src/regard.html`, `src/regard.js` | « Personne te regarde ! », construit comme les deux précédents. |
| `src/theatre.js` | Son décor : yeux réalistes ou en néon, théâtre et foule de 171 spectateurs (un seul modèle répété, qui passe d'une pose à l'autre), miroirs, micro, téléphone, plongeoir, t-shirt. |
| `src/film_neon.js` | Outils communs aux films « néon » parlés : instants des mots, caméra, légendes, gros mots, montage. |
| `src/regard_voix.py`, `src/regard_audio.py` | Voix et bande-son. |
| `src/batterie.html`, `src/batterie.js` | « Recharge ! », construit comme les trois précédents. |
| `src/chambre.js` | Son décor : bonhomme de verre avec son niveau de charge, téléphone, prise, lit qui devient une batterie, réveil, horloge, tasse, pompe, écrans, mur. |
| `src/batterie_voix.py`, `src/batterie_audio.py` | Voix et bande-son. |
| `src/temps.html`, `src/temps.js` | « Dépense tout ! », construit comme les quatre précédents. |
| `src/sablier.js` | Son décor : sablier dont le sable garde le même volume en coulant, pièce-horloge, balance, coffre, poubelle, banc, réverbère, téléphone, avion en papier, vague de sable. |
| `src/temps_voix.py`, `src/temps_audio.py` | Voix et bande-son. |
| `src/tombe.html`, `src/tombe.js` | « Relève-toi ! », construit comme les cinq précédents. |
| `src/chute.js` | Décor de « Relève-toi ! » : le bébé et ses gestes, la foule de bébés, fauteuil et cloche, râteau, copie, étiquette à deux faces, mur qui bascule, marches. |
| `src/tombe_voix.py`, `src/tombe_audio.py` | Voix et bande-son. |
| `src/depasse.html`, `src/depasse.js` | « Dépasse-toi ! », construit comme les six précédents. |
| `src/vitrine.js` | Décor de « Dépasse-toi ! » : le canard et ses pattes, l'eau vue en coupe, les décors en carton et leur vitrine, les sourires, le double « d'hier », brouillon et affiche, piste et arrivée. |
| `src/depasse_voix.py`, `src/depasse_audio.py` | Voix et bande-son. |
| `src/sons_neon.py` | Instruments communs aux bandes-son de « Décolle ! », « Lâche rien ! », « Personne te regarde ! », « Recharge ! », « Dépense tout ! », « Relève-toi ! » et « Dépasse-toi ! ». |
| `src/alignement.py` | Instant exact de chaque lettre dans un enregistrement (alignement forcé). |
| `src/prise_vox.py`, `src/montage_voix.py` | Voix plus vivante (VoxCPM2) : plusieurs prises dirigées, puis montage de la meilleure version de chaque phrase. Sert à « Citron. Clé. Nuage. », à « Ne pensez pas à un ours blanc » et à « Vous allez abandonner cette vidéo ». |
| `src/voix_vraie.py` | Montage d'une voix parlée qui sonne vraie : prises continues, respirations gardées, bruit de pièce, pauses ajoutées seulement là où l'image en a besoin. Sert à « Dépasse-toi ! » et à tous les films dits avec la voix 3. |
| `src/explic.js`, `src/prise.py`, `src/rythme.py`, `src/synthe.py`, `src/blend.py` | Ce que partagent les vidéos à voix horodatée : mise en scène, enregistrement de la voix, silences, instruments, outils 3D. |
| `src/partition.js`, `src/scroll_audio.py` | Relève les instants des bruitages dans le film, puis fabrique la bande-son. |

## Refaire le rendu

```bash
npm install                     # Playwright + Chromium doivent déjà être installés
pip install numpy scipy soundfile
./rendre.sh                     # horizontal ; TACHES=4 par défaut : une par cœur
./rendre.sh vertical            # 1080×1920 pour TikTok
./rendre.sh scroll              # « Pourquoi tu scrolles encore ? », environ 9 minutes
./rendre.sh memoire             # « Citron. Clé. Nuage. »
./rendre.sh domino              # « Le premier domino »
./rendre.sh canard              # « Suivez la balle », 1080×1920
./rendre.sh lapin               # « Je vais lire dans vos pensées », 1080×1920
./rendre.sh crochet             # « Cette vidéo va vous garder jusqu'à la fin », 1080×1920
./rendre.sh ours                # « Ne pensez pas à un ours blanc », 1080×1920
./rendre.sh milieu              # « Vous allez abandonner cette vidéo », 1920×1080
./rendre.sh demain              # « On est demain ! », 1920×1080
./rendre.sh demain vertical     # la même, 1080×1920
./rendre.sh decolle             # « Décolle ! », 1920×1080
./rendre.sh decolle vertical    # la même en 1080×1920
./rendre.sh creuse              # « Lâche rien ! », 1920×1080
./rendre.sh creuse vertical     # la même en 1080×1920
./rendre.sh regard              # « Personne te regarde ! », 1920×1080
./rendre.sh regard vertical     # la même en 1080×1920
./rendre.sh batterie            # « Recharge ! », 1920×1080
./rendre.sh batterie vertical   # la même en 1080×1920
./rendre.sh temps               # « Dépense tout ! », 1920×1080
./rendre.sh temps vertical      # la même en 1080×1920
./rendre.sh tombe               # « Relève-toi ! », 1920×1080
./rendre.sh tombe vertical      # la même en 1080×1920
./rendre.sh depasse             # « Dépasse-toi ! », 1920×1080
./rendre.sh depasse vertical    # la même en 1080×1920
./rendre.sh appelle             # « Appelle-la ! » (1920×1080)
./rendre.sh appelle vertical    # la même en 1080×1920
./rendre.sh action              # « Action ! » (1920×1080)
./rendre.sh action vertical     # la même en 1080×1920
./rendre.sh envoie              # « Envoie ! » (1920×1080)
./rendre.sh envoie vertical     # la même en 1080×1920
./rendre.sh parle               # « Parle-toi bien ! » (1920×1080)
./rendre.sh parle vertical      # la même en 1080×1920
./rendre.sh ficelle             # « Casse la ficelle ! » (1920×1080)
./rendre.sh ficelle vertical    # la même en 1080×1920
./rendre.sh troupeau            # « Sors du troupeau ! » (1920×1080)
./rendre.sh troupeau vertical   # la même en 1080×1920
./rendre.sh grenouille          # « Bouge avant que ça bouille ! » (1920×1080)
./rendre.sh grenouille vertical # la même en 1080×1920
./rendre.sh amis                # « Regarde leurs yeux ! » (1920×1080 ; « amis vertical » : 1080×1920)
./rendre.sh ex                  # « Écris la tienne ! » (1920×1080 ; « ex vertical » : 1080×1920)
./rendre.sh argent              # « Ferme les robinets ! » (1920×1080 ; « argent vertical » : 1080×1920)
./rendre.sh lampe               # « T'as pas rêvé ! » (1920×1080 ; « lampe vertical » : 1080×1920)
./rendre.sh cava                # « Lâche le décor ! » (1920×1080 ; « cava vertical » : 1080×1920)
./rendre.sh janvier             # « Je commence ! » (1920×1080 ; « janvier vertical » : 1080×1920)
./rendre.sh gentil              # « Garde ta part ! » (1920×1080 ; « gentil vertical » : 1080×1920)
./rendre.sh bulle               # « Casse la bulle ! » (1920×1080 ; « bulle vertical » : 1080×1920)
./rendre.sh jaloux              # « Arrête de le nourrir ! » (1920×1080 ; « jaloux vertical » : 1080×1920)
./rendre.sh braise              # « Ouvre la main ! » (1920×1080 ; « braise vertical » : 1080×1920)
./rendre.sh musee               # « Remplis un cadre ! » (1920×1080 ; « musee vertical » : 1080×1920)
./rendre.sh cinqmin             # « Lève les yeux ! » (1920×1080 ; « cinqmin vertical » : 1080×1920)
./rendre.sh neige               # « Lâche la boule ! » (1920×1080 ; « neige vertical » : 1080×1920)
./rendre.sh hamecon             # « Recrache l'hameçon ! » (1920×1080 ; « hamecon vertical » : 1080×1920)
```

Le rendu de la démo prend environ 6 minutes sur 4 cœurs. Les vidéos produites (`motion-demo.mp4`, `motion-demo-vertical.mp4`, `scroll-vertical.mp4`, `memoire.mp4`, `domino.mp4`, `canard-vertical.mp4`, `lapin-vertical.mp4`, `crochet-vertical.mp4`, `ours-vertical.mp4`, `milieu.mp4`, `demain.mp4`, `demain-vertical.mp4`, `decolle.mp4`, `decolle-vertical.mp4`, `creuse.mp4`, `creuse-vertical.mp4`, `regard.mp4`, `regard-vertical.mp4`, `batterie.mp4`, `batterie-vertical.mp4`, `temps.mp4`, `temps-vertical.mp4`, `tombe.mp4`, `tombe-vertical.mp4`, `depasse.mp4`, `depasse-vertical.mp4`) ne sont pas versionnées.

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

La voix vient de VoxCPM2 (48 kHz) et non plus de Qwen3-TTS. C'est une voix inventée, décrite par un texte ; `assets/voix/reference.wav` en garde le timbre, à réutiliser pour un autre film. Le texte est dit idée par idée, chacune avec sa consigne de jeu (`GROUPES`), en plusieurs prises. `montage_voix.py` note chaque phrase de chaque prise (prononciation, mélodie, débit) et garde la meilleure.

```bash
pip install voxcpm faster-whisper librosa torchaudio
python src/prise_vox.py film <dossier VoxCPM2> memoire assets/voix/reference.wav prises 1 2 3 4 5 6      # environ 4 minutes par prise
ACCENT=<dossier wav2vec2 français> python src/montage_voix.py memoire montee.wav prises/prise_*.wav      # montee.json : limites exactes des phrases
python src/memoire_voix.py montee.wav
for k in 0 1 2 3; do python src/objets.py scene build/s $k 4 1 10 assets/memoire/chrono.json & done; wait   # environ 15 minutes
python src/objets.py assemble build/s assets/memoire/scene.mp4
```

Pour « Le premier domino » : `SCRIPT`, les silences entre les phrases (`BASE`) et dans les phrases (`VIDES`) sont dans `domino_voix.py`.

```bash
python src/prise.py <dossier du modèle Qwen> domino prise.wav 4
python src/domino_voix.py prise.wav
for o in ampoule petit faces; do python src/domino3d.py $o build/obj3d 0 1; done
for k in 0 1 2 3; do python src/domino3d.py chaine build/chaine3d $k 4 & done; wait       # environ 30 minutes
python src/domino_images.py build/obj3d && python src/domino_images.py build/chaine3d
```

Pour « Suivez la balle » : mêmes fichiers, préfixe `canard`. La vitesse du mélange, l'ordre des échanges et les sept changements sont en haut de `canard.js` (`LENT`, `MELANGE`).

```bash
python src/prise.py <dossier du modèle Qwen> canard prise.wav 4
python src/canard_voix.py prise.wav
for d in "avant bleu" "avant vert" "apres bleu" "apres vert"; do python src/canard3d.py decor build/can3d $d; done
python src/canard3d.py objets build/can3d 0 1 && python src/canard_images.py build/can3d
```

Pour « Je vais lire dans vos pensées » : mêmes fichiers, préfixe `lapin`.

```bash
python src/prise.py <dossier du modèle Qwen> lapin prise.wav 4
python src/lapin_voix.py prise.wav
python src/lapin3d.py decor build/lapin3d && python src/lapin3d.py devant build/lapin3d
python src/lapin3d.py lapin build/lapin3d 0 1 && python src/lapin_images.py build/lapin3d
```

Pour « Cette vidéo va vous garder jusqu'à la fin » : mêmes fichiers, préfixe `crochet`.

```bash
python src/prise.py <dossier du modèle Qwen> crochet prise.wav 4
python src/crochet_voix.py prise.wav
python src/crochet3d.py boite build/crochet3d 0 21 && python src/crochet3d.py ouvre build/crochet3d 0 36
python src/crochet3d.py crochet build/crochet3d 0 13 && python src/crochet3d.py tetine build/crochet3d 0 21
python src/crochet_images.py build/crochet3d
```

Pour « Ne pensez pas à un ours blanc » : préfixe `ours`, même voix que « Citron. Clé. Nuage. ». Les silences sont dans `ours_voix.py` (`BASE`, `VIDES`) ; `ATTENTE` est la durée du défi. Toutes les images 3D sont fixes et vues sans perspective : c'est `ours.js` qui les déplace.

```bash
python src/prise_vox.py film <dossier VoxCPM2> ours assets/voix/reference.wav prises 1 -1 2 3
ACCENT=<dossier wav2vec2 français> python src/montage_voix.py ours montee.wav prises/prise_*.wav
python src/ours_voix.py montee.wav
for g in ours objets lieux; do for k in 0 1 2 3; do python src/ours3d.py $g build/ours3d $k 4 & done; wait; done      # environ 30 minutes
python src/ours_images.py build/ours3d
```

Pour « Vous allez abandonner cette vidéo » : préfixe `milieu`, même voix. `milieu_voix.py` répartit les silences pour que la phrase 11 (« Vous y êtes ») tombe 40 s après l'annonce ; la durée du film en découle : deux fois cet instant.

```bash
python src/prise_vox.py film <dossier VoxCPM2> milieu assets/voix/reference.wav prises 1 -1 2 3
ACCENT=<dossier wav2vec2 français> python src/montage_voix.py milieu montee.wav prises/prise_*.wav
python src/milieu_voix.py montee.wav
for g in escargot objets vallee; do for k in 0 1 2 3; do python src/milieu3d.py $g build/milieu3d $k 4 & done; wait; done
python src/milieu_images.py build/milieu3d
```

Pour « On est demain ! » : préfixe `demain`. La voix est la même, en colère : `assets/voix/colere.wav` est un enregistrement de synthèse fait à partir de `reference.wav` avec une consigne de cri, et sert de modèle aux prises ; seule la phrase calme repart de la voix douce (`REFS`). `demain_voix.py` découpe les prises retenues (`CHOIX`), puis répartit les silences pour que la minute soit exacte.

```bash
python src/prise_vox.py film <dossier VoxCPM2> demain assets/voix/colere.wav prises 1 2 3 4 6 7 8
ACCENT=<dossier wav2vec2 français> python src/demain_voix.py prises
python src/demain_bouche.py <dossier wav2vec2 français>
cd src && python demain3d.py ../build/demain3d 0 1 && python demain_images.py ../build/demain3d
```

Pour « Décolle ! » : préfixe `decolle`, mêmes étapes. La voix est celle d'un homme qui crie, très vite : `assets/voix/homme_crie.wav` a été inventée par VoxCPM2 à partir d'une simple description (aucun enregistrement en modèle), `homme_pose.wav` est la même voix sans cri, pour l'introduction et la phrase calme (`REFS`). `decolle_voix.py` découpe les prises (`CHOIX`, `AUTRES`) et règle les silences. La musique (`decolle_audio.py`) est originale : un synthé en doubles croches qui ne s'arrête qu'avant « Écoute-moi », une basse tenue, presque pas de batterie ; `PISTES=chemin` écrit musique, voix et fond séparément. Les images viennent du navigateur (WebGL), sans Blender. `src/lib/three.js` se refait avec `npx esbuild` (format `iife`, nom global `THREE`) à partir de `three` et de ses modules `LineSegments2`, `LineSegmentsGeometry`, `LineMaterial`, `RoundedBoxGeometry` et `mergeGeometries`. « Lâche rien ! » (préfixe `creuse`), « Personne te regarde ! » (préfixe `regard`), « Recharge ! » (préfixe `batterie`) et « Dépense tout ! » (préfixe `temps`) reprennent cette voix et ces étapes.

```bash
python src/prise_vox.py film <dossier VoxCPM2> decolle assets/voix/homme_crie.wav prises 1 2 3 4
ACCENT=<dossier wav2vec2 français> python src/decolle_voix.py prises
```

« Dépasse-toi ! » (préfixe `depasse`) a été refait avec la voix 3 et la musique de l'utilisateur, à la place de sa première voix (`homme_vif.wav`) et de sa musique composée. Les images n'ont pas changé, elles suivent seules les nouveaux mots. Le film est dit en seize passages (voir plus bas, « La voix de tous les prochains films »).

Sources des chiffres : L. A. Whitehead, *Domino « chain reaction »*, American Journal of Physics, 1983 (un domino en renverse un autre 1,5 fois plus grand ; 5 mm × 1,5²⁸ = 426 m). J. Nunes et X. Drèze, *The Endowed Progress Effect*, Journal of Consumer Research, 2006 (300 cartes, 19 % contre 34 %).

« Suivez la balle » cite D. J. Simons et C. F. Chabris, *Gorillas in our midst*, Perception, 1999 (environ la moitié des observateurs n'ont pas remarqué la personne déguisée en gorille).

Le tour de « Je vais lire dans vos pensées » reprend l'idée de la carte pensée qui disparaît, attribuée à Henry Hardin (*Princess Card Trick*, vers 1905) et imprimée par T. Nelson Downs dans *The Art of Magic*, 1909. La version où toutes les cartes changent est plus récente.

« Cette vidéo va vous garder jusqu'à la fin » s'appuie sur R. A. Abrams et S. E. Christ, *Motion onset captures attention*, Psychological Science, 2003 (un mouvement qui démarre attire l'attention) ; T. Farroni et coll., *Eye contact detection in humans from birth*, PNAS, 2002 (des nouveau-nés de 2 à 5 jours préfèrent un visage au regard direct) ; R. Kivetz et coll., *The Goal-Gradient Hypothesis Resurrected*, Journal of Marketing Research, 2006 (l'effort augmente à l'approche du but) ; G. Loewenstein, *The Psychology of Curiosity*, Psychological Bulletin, 1994 (la curiosité naît d'un manque d'information).

« Ne pensez pas à un ours blanc » s'appuie sur D. M. Wegner et coll., *Paradoxical effects of thought suppression*, Journal of Personality and Social Psychology, 1987 (cinq minutes, une cloche à chaque ours : plus d'une fois par minute en moyenne ; se rabattre sur une voiture rouge réduisait le retour de la pensée) et D. M. Wegner, *Ironic processes of mental control*, Psychological Review, 1994 (chasser une pensée oblige à la surveiller). La position des ours sur la frise des cinq minutes est une illustration.

« Vous allez abandonner cette vidéo » s'appuie sur A. Bonezzi, C. M. Brendl et M. De Angelis, *Stuck in the Middle: The Psychophysics of Goal Pursuit*, Psychological Science, 2011 (la motivation baisse au milieu d'un effort) ; M. Touré-Tillery et A. Fishbach, *The End Justifies the Means, but Only in the Middle*, Journal of Experimental Psychology: General, 2012 (cinq formes à découper : la première et la dernière sont plus soignées que celles du milieu) ; M. Koo et A. Fishbach, *The Small-Area Hypothesis*, Journal of Consumer Research, 2012 (regarder la plus petite part, faite ou restante, motive davantage). Les étoiles et leurs pointes coupées sont une illustration, pas les formes de l'étude.

Polices : Bricolage Grotesque, JetBrains Mono et Geist (licence OFL).

« On est demain ! » reprend deux idées : agir d'abord, l'envie suit souvent (principe de l'activation comportementale, étudiée surtout chez des personnes dépressives : [université du Michigan](https://medicine.umich.edu/sites/default/files/content/downloads/Behavioral-Activation-for-Depression.pdf)) ; et on imagine volontiers son « moi de demain » comme quelqu'un d'autre ([UCLA](https://newsroom.ucla.edu/stories/the-stranger-within-connecting-with-our-future-selves)). Les « quatre heures de téléphone » et l'heure affichée sont des exemples, pas des statistiques.

« Décolle ! » : le premier étage de la Saturn V emportait 2 077 t des 2 627 t d'ergols de la fusée ([S-IC](https://en.wikipedia.org/wiki/S-IC), [masses au sol, NASA](https://www.nasa.gov/wp-content/uploads/static/history/SP-4029/Apollo_18-19_Ground_Ignition_Weights.htm)), soit environ 79 %, brûlés en 168 secondes ([Saturn V](https://en.wikipedia.org/wiki/Saturn_V)) : « les trois quarts en moins de trois minutes ». Vingt minutes par jour pendant un an font 121,7 heures, arrondies à 120.

« Recharge ! » s'appuie sur H. P. A. Van Dongen et coll., *The cumulative cost of additional wakefulness*, Sleep, 2003, 26(2):117-126 ([résumé](https://pubmed.ncbi.nlm.nih.gov/12683469/)) : quatre, six ou huit heures au lit pendant quatorze jours ; à six heures ou moins, les déficits atteignaient ceux de une à deux nuits sans dormir, et les participants en avaient peu conscience. Seul le résumé a été lu, d'où la formule prudente « comme après une nuit blanche ». « Trois pour cent », les mois qui passent et la foule sont des images, pas des mesures.

« Dépense tout ! » s'appuie sur T. Gilovich et V. H. Medvec, *The temporal pattern to the experience of regret*, Journal of Personality and Social Psychology, 1994, 67(3):357-365 ([résumé](https://pubmed.ncbi.nlm.nih.gov/7965599/)) : sur le moment, on regrette davantage ce qu'on a fait ; avec le temps, davantage ce qu'on n'a pas fait. Une reproduction de 2023 sur environ 2 600 visiteurs de musée ([Richardson et Gilovich, Royal Society Open Science](https://www.ncbi.nlm.nih.gov/pmc/articles/PMC10282588/)) retrouve ce glissement, mais plus faible, et pas la large majorité d'inactions annoncée à l'origine. Le texte dit donc seulement « ce qui pèse de plus en plus ». Seuls des résumés ont été lus. La balance et ses années sont une image, pas des mesures. « Cinquante secondes » : la phrase tombe à 54 secondes.

« Relève-toi ! » s'appuie sur K. E. Adolph et coll., *How Do You Learn to Walk? Thousands of Steps and Dozens of Falls per Day*, Psychological Science, 2012, 23(11):1387-1394 ([article](https://pmc.ncbi.nlm.nih.gov/articles/PMC3591461)) : des enfants de 12 à 19 mois, filmés pendant qu'ils jouaient librement, faisaient en moyenne 2 368 pas et 17 chutes par heure. Ceux qui débutent tombent davantage. « Des milliers de fois » est un ordre de grandeur déduit de ce rythme, et « en dix minutes » aussi (17 par heure, soit deux ou trois chutes en dix minutes). Seuls des résumés ont été lus. Ce que le bébé se dit, ou ne se dit pas, est une image : l'étude compte des pas et des chutes, pas des pensées.

« Dépasse-toi ! » s'appuie sur A. H. Jordan, B. Monin, C. S. Dweck, B. J. Lovett, O. P. John et J. J. Gross, *Misery Has More Company Than People Think: Underestimating the Prevalence of Others' Negative Emotions*, Personality and Social Psychology Bulletin, 2011, 37(1):120-135 ([résumé](https://pubmed.ncbi.nlm.nih.gov/21177878/)) : des étudiants américains sous-estimaient la fréquence des mauvais moments chez les autres, y compris chez des gens qu'ils connaissaient bien, parce que ces moments se cachent davantage que les bons. « Tu vois pas les galères » résume ce résultat, et le film précise à l'écran qui a été étudié. Seuls des résumés ont été lus. Le canard qui pédale est une image connue (le « syndrome du canard » des étudiants de Stanford), pas une observation sur les canards. Les trois galères affichées (dettes, doutes, stress) sont des exemples, pas des mesures.

## La voix de tous les prochains films

« Voix 3 » : `assets/voix/coach_3.wav`, un jeune coach à la voix légèrement rauque, inventé à partir d'une description (il n'imite personne). Elle est dite par Higgs TTS 3 (`src/prise_higgs.py`), qui remplace `prise_vox.py`. Le reste de la méthode ne change pas : mêmes fichiers de prises, même montage, même calage des images, même mixage.

Tout est réglé dans `src/voix_defaut.py`. Un film n'a que son texte et ses jeux à donner, dans `src/<film>_voix.py` :

```python
DIRE = ["Tu veux changer de vie ?", "Alors lève-toi !"]
GROUPES = [(0, 0, "posé"), (1, 1, "cri")]      # première ligne, dernière ligne, jeu ; un passage = une émotion
CHOIX = {0: 2, 1: 1}                           # la meilleure prise de chaque passage
if __name__ == "__main__":
    import sys, voix_defaut; voix_defaut.monte(sys.argv[1], sys.modules[__name__], "<film>")      # écrit assets/<film>/voix.wav, .json et .js
```

Jeux : posé, grave, colère, cri, moqueur, ému, élan, vendeur (balises et volumes dans `JEUX`). Facultatifs : `ECARTS`, `PAUSES`, `FORCES`, `RESPIRE`.

Toujours contrôler les prises avant de choisir : mots compris, durée normale (une prise de 14 s n'est « pas terminée »), et surtout **la même voix que la référence**. Certaines émotions douces font glisser l'imitation vers une autre voix, parfois féminine : c'est arrivé avec « contemplation » seule, que le jeu « ému » n'emploie plus.

```
./installe_voix.sh ~/moteur                                                             # une fois par machine, une vingtaine de Go
~/moteur/py/bin/python src/prise_higgs.py film ~/moteur/higgs <film> prises 1 2 3       # huit prises à la fois
ACCENT=~/moteur/fr ~/moteur/py/bin/python src/<film>_voix.py prises
```

Licence de Higgs TTS 3 : gratuit pour les vidéos d'un créateur, même rémunérées, **à condition de le créditer dans la description** : « This audio was created with Boson AI's Higgs Audio — https://www.boson.ai/higgs-audio ». `coach_2.wav` (rauque, à fleur de peau) et `coach_1.wav` (éraillée, plus grave) restent en réserve : `VOIX=assets/voix/coach_2.wav python src/prise_higgs.py …`. Le `.txt` à côté d'une voix contient les mots de l'enregistrement.

## « Appelle-la ! » (préfixe `appelle`)

Premier film avec la voix 3. Il commence comme un jeu télé (« devine : cent douze ! »), puis les projecteurs sautent : 112, c'est le nombre de fois qu'il te reste à voir ta mère. Le calcul : une femme de 60 ans vit encore 27,9 ans en moyenne ([Insee, 2025](https://www.insee.fr/fr/statistiques/2416631)), et quatre visites par an.

- `src/maison.js` : le décor. Les 112 ampoules du nombre (`NOMBRE_`) deviennent un chemin de 28 rangées de quatre lampes (`CHEMIN`), qui mène à la maison de la mère ; aussi la mère, la table, le calendrier, les messages, le téléphone et son bouton vert (le seul vert du film).
- `src/appelle_audio.py` : la musique du moment sérieux est celle de l'utilisateur. Elle est calée sur les mots : sa basse entre sur « ta mère », elle s'arrête avec la dernière lampe, puis repart avec une batterie posée sur son tempo (un temps = 0,4697 s ; huit mesures peuvent être rejouées sans que ça s'entende).
- Cette musique est maintenant celle de **tous les prochains films** : réglages et fonctions dans `src/musique_defaut.py`.
- **`assets/musique/musique.mp3` n'est pas dans le dépôt** (il est public) : pour refaire la bande-son, y remettre le fichier envoyé par l'utilisateur.

## « Action ! » (préfixe `action`)

Arrête de te faire des films : les catastrophes qu'on s'invente à deux heures du matin. Le film commence comme une bande-annonce d'horreur (rideau rouge, monstre géant, « faut qu'on parle »), et « Coupez ! » allume la lumière : le monstre n'est que l'ombre d'une petite bestiole violette posée devant une lampe. Le réalisateur, le caméraman et l'acteur, c'est toi. Suivent trois scènes et leur clap (« Vu », le mal de ventre, la faute dans le mail), une étude, une salle de cinéma vide où tes rêves s'éteignent un par un, et une sortie par l'écran. À la fin, la peur n'a pas disparu : elle vient aussi, c'est elle qui tient le clap.

- `src/plateau.js` : le décor. `peur()` est la petite bestiole (seule chose violette du film), `ombre()` son ombre géante ; aussi le rideau, le clap, la caméra, le fauteuil « TOI », le testament, le mail, le pont, la loupe, la salle et son écran qu'on crève, les quatre rêves.
- `src/action_audio.py` : la fausse bande-annonce a sa propre musique, arrêtée comme un disque rayé. Ensuite, c'est la musique de l'utilisateur : la basse tombe sur « jamais arrivés », tout s'arrête sur « non plus », et elle repart sur « change de film ».

« Neuf sur dix sont jamais arrivées » s'appuie sur L. S. LaFreniere et M. G. Newman, *Exposing Worry's Deceit: Percentage of Untrue Worries in Generalized Anxiety Disorder Treatment*, Behavior Therapy, 2020, 51(3):413-423 ([notice](https://pure.psu.edu/en/publications/exposing-worrys-deceit-percentage-of-untrue-worries-in-generalize/), [article](https://pmc.ncbi.nlm.nih.gov/articles/PMC7233480)) : 29 personnes souffrant d'anxiété généralisée ont noté leurs inquiétudes pendant dix jours, et 91,4 % de celles qu'on a pu vérifier ne se sont pas réalisées. L'article n'a pas pu être ouvert d'ici : le chiffre vient de résumés qui concordent. C'est une petite étude, sur des personnes en traitement : le film l'écrit à l'écran, et ce n'est pas une règle pour tout le monde. « T'es encore là » répond à celui qui regarde, pas à l'étude.

## « Envoie ! » (préfixe `envoie`)

Le message que t'as jamais envoyé à cette fille. Le fil conducteur est un petit message rose, vivant, qui attend de partir : le rose est réservé à ce message et à son bouton. Trois secondes d'intro (il écrit, il efface, il recommence), une montagne de brouillons, un pouce géant bloqué à un centimètre du bouton, un « NON » en pierre qu'il s'offre lui-même et porte sur son dos, une étude, puis une photo d'elle avec un autre. La lumière revient, le message s'écrit en deux lignes, et il part comme une fusée. Le film se coupe pendant qu'elle est en train d'écrire.

- `src/messages.js` : le décor. `message()` est la bulle rose avec ses yeux, ses bras et ses jambes ; aussi le téléphone géant, le bouton, le pouce, le « NON », le plan de bataille, la photo, le roman, le poème, les panneaux, la montagne de brouillons.
- `raccords()` (`src/film_neon.js`) : entre deux plans, la caméra file dans une direction et le plan suivant commence dans le même élan. Un genre par coupure : gauche, droite, haut, bas, avant, arrière. Les autres coupures sont franches (chocs) ou douces (la photo).
- `src/voix_vraie.py`, réglage `net` : le début et la fin de chaque passage sont trouvés à l'énergie du son, plus seulement avec l'alignement des mots, qui rognait parfois une attaque ; une pause ne s'ajoute que dans un vrai silence, jamais au milieu d'un son.
- `src/envoie_audio.py` : la musique de l'utilisateur dure tout le film. Son début accompagne l'intro et sa basse tombe sur « Trois mois », puis sur « salut », sur « Alors », sur « Envoie ! », et enfin sur le titre.

« Trois fois plus d'occasions ratées que de râteaux » s'appuie sur S. Joel, J. E. Plaks et G. MacDonald, *Nothing ventured, nothing gained: People anticipate more regret from missed romantic opportunities than from rejection*, Journal of Social and Personal Relationships, 2019, 36(1):305-336 ([notice](https://osf.io/sqyza)) : invités à raconter un regret amoureux, les participants ont cité plus de trois fois plus souvent une occasion manquée qu'un refus. L'article n'a pas pu être ouvert d'ici : le chiffre vient de son résumé, sans l'effectif. C'est une étude sur des souvenirs de regrets, pas une promesse : le film montre aussi le « non », et il dit de le respecter.

## « Parle-toi bien ! » (préfixe `parle`)

La voix dans ta tête, celle qui t'insulte toute la journée. Le fil conducteur est un porte-voix : rouge quand il insulte, doré quand il encourage. Trois secondes d'intro (il te hurle dessus, et ses mots tombent en briques autour de toi), un alignement de suspects où le coupable est toi, un miroir, un pote qui te parle comme ça et qui vole cinq minutes plus tard, puis l'intérieur de ta tête. Vient une photo : l'enfant de six ans que t'étais en descend, et les mêmes briques tombent autour de lui. Un levier change la voix : le porte-voix devient doré, un petit coach monte sur ton épaule, tu tombes et tu te relèves. À la fin, l'enfant est sur tes épaules et c'est lui qui tient le porte-voix. Le bleu est réservé à cet enfant.

- `src/tete.js` : le décor. `porteVoix()` (`teinte` : du rouge au doré, `crie` : il tremble et des ronds en sortent), `brique()`, `teteGeante()`, `miroir()`, `enfant()`, `vieux()`, `polaroid()`, `levier()`, `pupitre()`, `thermometre()`, `etiquettePrenom()`, `haie()`.
- `src/parle_audio.py` : la musique de l'utilisateur dure tout le film. Sa basse tombe sur « Qui t'a dit ça ? », sur « lui », sur le claquement du levier et sur « de ton côté » ; la photo la coupe net.

« Se parler en s'appelant par son prénom : moins de stress, un meilleur discours » s'appuie sur E. Kross et coll., *Self-talk as a regulatory mechanism: How you do it matters*, Journal of Personality and Social Psychology, 2014, 106(2):304-324 ([notice](https://pubmed.ncbi.nlm.nih.gov/24467424/)). Avant un discours préparé en cinq minutes, des étudiants devaient réfléchir en se disant « je », ou en employant leur prénom et « tu ». Selon [ce compte rendu](https://www.weforum.org/stories/jobs-and-the-future-of-work/could-this-trick-help-you-perform-better-in-stressful-situations/), le groupe du prénom était moins inquiet, a été mieux noté par des juges et a moins ruminé ensuite. Les deux pages n'ont pas pu être ouvertes d'ici : ces résultats viennent de leurs résumés dans un moteur de recherche. Ce sont des expériences courtes, avec des étudiants : le film ne dit pas que ça marche pour tout le monde. Les étoiles et les thermomètres à l'écran sont des dessins, pas des mesures. Les cinq minutes du pote sont une image, pas un chiffre.

## « Casse la ficelle ! » (préfixe `ficelle`)

Un éléphant de cinq tonnes, arrêté net par une ficelle. L'intro est faite pour donner envie de rester : il fonce sur la caméra dès la première image, la ficelle le stoppe, et la voix demande pourquoi il ne la casse pas. La réponse arrive par morceaux, et la dernière phrase la donne. Petit, il a tiré pendant des jours sur la même ficelle, et un soir il a arrêté. Aujourd'hui il est énorme, mais dans sa tête elle est toujours plus forte que lui. Puis la même ficelle est nouée à ta cheville. À la fin, le plan du début revient : cette fois elle casse, et t'es sur son dos. Le rouge est réservé à la ficelle et à ce qui retient, le bleu au passé.

- `src/savane.js` : le décor. `elephant({ petit })` (`pose` : pattes, genoux, trompe, oreilles, paupières ; allures `ALLURE.marche` et `ALLURE.charge`), `corde()` (une ficelle à deux brins, refaite à chaque image), `noeud()`, `piquet()`, `bloc()`, `enceinte()`, `glissiere()`, `lune()`.
- `src/ficelle.js` : `charge()` ouvre le film et `libre()` le reprend à la fin, sans la ficelle.
- `src/ficelle_audio.py` : la musique de l'utilisateur. Sa basse tombe à la fin de l'intro, sur « énorme », sur « arrêté de tirer » et quand la ficelle casse ; elle se coupe net sur « il a arrêté ». Les barrissements, les pas et les craquements de corde sont calculés.

L'histoire de l'éléphant est une fable très répandue, sans source connue : le film la raconte, il ne la présente pas comme un fait.

« Un bruit horrible, impossible à couper » s'appuie sur D. S. Hiroto, *Locus of control and learned helplessness*, Journal of Experimental Psychology, 1974, 102(2):187-193. Des étudiants ont entendu un bruit fort. Certains pouvaient l'arrêter avec un bouton, d'autres non. Ensuite, il suffisait de déplacer la main d'un côté à l'autre d'une boîte pour le couper : ceux qui n'avaient rien pu faire la première fois ont bien plus souvent laissé le bruit continuer. L'article n'a pas pu être ouvert d'ici : ce résumé vient d'un moteur de recherche, sans les chiffres exacts, et le film dit donc « beaucoup », sans nombre. L'explication de ce résultat a été discutée et revue depuis. C'est une expérience courte, avec des étudiants : elle illustre l'idée du film, elle ne prouve pas qu'on est « nul en maths » à cause d'une seule note.

## « Sors du troupeau ! » (préfixe `troupeau`)

Trois secondes de berceuse en couleurs : un mouton, deux moutons, trois moutons sautent une barrière, avec une petite boîte à musique. Puis tout change d'un coup : les couleurs meurent, la musique de l'utilisateur entre, et le quatrième mouton, c'est toi. Derrière la jolie barrière, il y avait une falaise. Le fil conducteur est la couleur : le troupeau est pâle, tout le monde pareil ; ceux qui s'arrêtent de suivre retrouvent la leur. À la fin, le premier plan revient en couleurs, et cette fois le premier, c'est toi. L'or est réservé à la vérité, le rouge à la mauvaise réponse.

- `src/moutons.js` : le décor. `mouton({ reel, laine, cloche })` (`pose` : pattes, genoux, tête, oreilles, paupières, regard ; allures `ALM.marche`, `ALM.galop`, `ALM.saut`), `troupe(n)` (le même mouton dessiné des centaines de fois), `prairie()` (collines, fleurs, arc-en-ciel, soleil qui dort), `falaise()`, `barriere()`, `deguise()` (la laine sur le bonhomme), `traits()` et `reponse()` pour l'expérience.
- `src/troupeau.js` : `berceuse()` ouvre le film et `premier()` le reprend à la fin ; `quatre()` a exactement le même cadrage que `berceuse()`, pour que seule la couleur change.
- `src/troupeau_audio.py` : la berceuse est une mélodie écrite pour ce film, dans la tonalité de la musique de l'utilisateur. Elle ralentit et s'arrête comme un disque qu'on raye. La basse tombe ensuite sur « c'est toi ! », « tu suis ! », « une seule ! » et le « c'est toi ! » de la fin ; la musique se coupe net quand tu t'arrêtes au bord. À la fin, la berceuse et elle jouent ensemble.
- Voix : le jeu « doux » de `src/voix_defaut.py` ne sert qu'aux deux moments de berceuse.

« Une histoire vraie » : en juillet 2005, à Gevaş (est de la Turquie), un mouton est tombé d'une falaise et le reste d'un troupeau d'environ 1 500 bêtes a suivi. Environ 450 sont morts, les premiers tombés ayant amorti la chute des autres ; le film ne donne pas ce nombre. Source : dépêche AP reprise par Fox News, et Hürriyet.

« Un chercheur a montré des traits à des étudiants » s'appuie sur les expériences de Solomon Asch, 1951 et 1956. Environ trois participants sur quatre ont répété au moins une fois la mauvaise réponse du groupe (sur l'ensemble des essais, environ un tiers des réponses). Quand un seul autre participant donnait la bonne réponse, on tombait à environ 5 %. Interrogés après, beaucoup ont dit qu'ils avaient suivi pour ne pas se faire remarquer. Ces chiffres viennent de résumés (Simply Psychology, Wikipedia), pas des articles d'origine. Limite : les participants étaient des étudiants américains des années 1950, et une reprise britannique de 1980 n'a presque pas retrouvé cet effet.

## « Bouge avant que ça bouille ! » (préfixe `grenouille`)

Moins de trois secondes en couleurs : une grenouille se prélasse dans son bain, serviette sur la tête, avec une petite musique de marimba et des bulles. Puis les couleurs meurent, la musique de l'utilisateur entre, on recule : c'était une casserole sur le feu. Tout le monde connaît l'histoire de la grenouille qui se laisse cuire ; elle est fausse. Celle qui est restée n'avait plus de cerveau. Toi, t'en as un, et tu restes. Le fil conducteur est la température : un thermomètre accroché à l'image monte d'un plan à l'autre, si doucement qu'on s'y habitue. Le vert est réservé à la grenouille, le bleu au froid, le rouge à la chaleur, l'or à ce qui te sort de là. À la fin, le premier plan revient : la même eau, mais dehors, et c'est toi qui l'as choisie.

- `src/grenouilles.js` : la grenouille (deux versions, couleurs et néon ; `ALG.bain`, `ALG.saut`), la casserole, l'eau qui chauffe et qui bout (`eauC`), les flammes, le thermomètre, le bouton de gaz, le cerveau, les marches, la cuisine aux 420 casseroles, la salle de bains et la mare.
- `src/grenouille.js` : `bain()` ouvre le film et `finale()` le reprend à la fin ; `reveil()` part exactement du même cadrage que `bain()`, pour que seule la couleur change. `temp()` accroche le thermomètre à la caméra.
- `src/grenouille_audio.py` : la petite musique de bain est une mélodie écrite pour ce film, dans la tonalité de la musique de l'utilisateur. La basse tombe ensuite sur « casserole ! », « c'est faux ! », « tu restes ! », « bouge ! » et le « c'est toi » de la fin ; la musique se tait pour « le cerveau » et se coupe net après « qu'on cuit » : il ne reste que le bruit du feu.
- `src/grenouille_voix.py` : le texte, un jeu par passage, et les prises choisies.

« C'est faux ! » : en 1869, le physiologiste allemand Friedrich Goltz a chauffé doucement l'eau de grenouilles. L'animal intact s'agitait dès 25 °C et cherchait à sortir ; celui dont il avait retiré le cerveau restait. Des biologistes d'aujourd'hui (Victor Hutchison, université d'Oklahoma) disent la légende « entièrement fausse » : l'animal s'échappe quand la chaleur monte, si le bord le permet. Limites : d'autres essais du XIXᵉ siècle (Heinzmann, 1872) disaient qu'une grenouille intacte pouvait rester si l'on chauffait extrêmement lentement ; et la rangée de cinq casseroles est une mise en scène, pas le protocole de Goltz. Sources : article « Boiling frog » de Wikipédia et reprises (lus par extraits de recherche, les pages n'étant pas accessibles depuis l'atelier).

## Quatre films d'un coup : `amis`, `ex`, `argent`, `lampe`

Même construction pour les quatre : un faux début en couleurs de trois secondes au plus, avec sa petite musique douce, puis tout bascule d'un coup, la musique de l'utilisateur arrive et le film se retourne sur le spectateur ; le premier plan revient en couleurs à la fin, avec un autre sens. Ils partagent deux boîtes à outils :

- `src/vie.js` : des visages qui changent d'humeur (`visage`, `HUM`, `humeur`), le masque, la bougie, les confettis, le téléphone géant (`telEcran`), la pièce en couleurs (`piece_`), le monde néon (`monde`, `vide`, `place`, `eclair`), les gros mots (`GM_` en néon, `GD_` en couleurs) et la ligne de source (`source_`).
- `src/sons_film.py` : la classe `Film`, avec une cinquantaine de bruitages, la petite musique douce (`douce`), la musique de l'utilisateur (`musique`), la batterie (`bat`), et tout ce qui baisse sous la voix (`retient`, `devant`). La bande-son d'un film tient alors en une quinzaine de lignes.

Dans `legendes([[ligne, a, b, c]])`, `b` est exclu et `c` est le nombre de mots de la première ligne. Une légende ne répète pas le gros mot qui la suit.

**« Regarde leurs yeux ! » (`amis`)**, sur les faux amis. Tout le monde applaudit ta bonne nouvelle ; le monde s'éteint, les sourires étaient des masques. Le fil conducteur est une flamme : ta bonne nouvelle, que les autres soufflent, volent, ignorent, ou rallument. L'étude citée est celle de Shelly Gable, Gian Gonzaga et Amy Strachman (2006, [résumé](https://pubmed.ncbi.nlm.nih.gov/17059309/)) : chez 79 couples, la réaction aux bonnes nouvelles annonçait mieux que la réaction aux mauvaises le bien-être et les ruptures deux mois plus tard. Limites : des couples, pas des amis ; un lien, pas une preuve de cause.

**« Écris la tienne ! » (`ex`)**, sur la story de l'ex qu'on regarde la nuit. L'étude citée est celle d'Ethan Kross et ses collègues (2011, [résumé](https://pubmed.ncbi.nlm.nih.gov/21444827/)) : chez 40 personnes quittées depuis peu, regarder la photo de l'ex activait des zones du cerveau qui répondent aussi à une brûlure. Limites : petit groupe ; des zones communes ne veulent pas dire une douleur identique, et d'autres chercheurs discutent cette lecture.

**« Ferme les robinets ! » (`argent`)**, sur l'argent qui file. Ton compte est une cuve ; chaque piège est un robinet (le prix en 9,99, le paiement en quatre fois, l'abonnement oublié). L'étude citée est celle de Drazen Prelec et Duncan Simester (2001, [présentation du MIT](https://betterworld.mit.edu/spectrum/issues/winter-1999/the-psychology-of-spending)) : aux enchères pour des places de match, ceux qui devaient payer par carte ont proposé jusqu'à deux fois plus que ceux qui devaient payer en espèces. Limites : une seule expérience, et l'effet n'est pas toujours présent : il était le plus fort pour ces billets.

**« T'as pas rêvé ! » (`lampe`)**, sur les manipulateurs. La voix jure que la lampe ne bouge pas, et pendant ce temps la lampe baisse, le tableau et le coussin changent : c'est la voix qui ment. *Gas Light*, la pièce de Patrick Hamilton (1938, [article](https://en.wikipedia.org/wiki/Gas_Light)), a donné le mot « gaslighting » : un mari assure à sa femme qu'elle imagine la lumière qui baisse. Une seule phrase blessante n'en fait pas quelqu'un de manipulateur : le film parle de ce qui se répète. Il se termine sur le [3919](https://www.sante.fr/node/1873309), gratuit, 24 h/24, pour les femmes victimes de violences, leurs proches et les professionnels ; ce n'est pas un numéro d'urgence (en danger, c'est le 17).

## Huit films d'un coup : `cava`, `janvier`, `gentil`, `bulle`, `jaloux`, `braise`, `musee`, `cinqmin`

Même construction que les quatre précédents : faux début en couleurs de trois secondes au plus, bascule brutale avec la musique de l'utilisateur, retour au premier plan à la fin avec un autre sens. En plus de `src/vie.js` et de `src/sons_film.py`, les six derniers partagent `src/objets.js` : canapé, table, gâteau, cloche de verre, bulles, cartes illustrées, lueurs, poses assises et téléphone en main.

Avant chaque rendu : `FILM=<film> [VERTICAL=1] node src/verifie_film.js`. Il pose le film tous les cinq millièmes de seconde (un plantage arrêterait le rendu en route), puis revient sur le même instant depuis plusieurs autres et compare toute la scène : ce qui change est un reste d'un autre plan, à remettre à zéro (`k0` dans `src/vie.js` pour la brillance d'un personnage).

**« Lâche le décor ! » (`cava`)**, sur le « ça va » qu'on dit sans le penser. Le chiffre vient d'un [sondage pour la Mental Health Foundation](https://www.onepoll.com/mental-health-foundation-im-fine-survey/) : 2 000 adultes britanniques disaient « I'm fine » quatorze fois par semaine, et 19 % seulement le pensaient vraiment. Limites : un sondage déclaratif, au Royaume-Uni. « Demande deux fois » reprend la campagne [Ask Twice](https://www.mentalhealthtoday.co.uk/news/awareness/ask-twice-people-urged-as-new-research-shows-three-quarters-of-brits-would-say-they-are-fine-even-if-struggling-with-a-mental-health-problem). Le film donne le [3114](https://sante.gouv.fr/le-numero-national-de-prevention-du-suicide), gratuit, jour et nuit ; en danger immédiat, c'est le 15 ou le 112.

**« Je commence ! » (`janvier`)**, sur les bonnes résolutions : même phrase, même canapé, chaque année. L'étude est celle de Martin Oscarsson et ses collègues (2020, [article](https://pmc.ncbi.nlm.nih.gov/articles/PMC7725288)) : sur 1 066 personnes en Suède, 58,9 % de celles qui se fixaient un but à atteindre disaient avoir tenu au bout d'un an, contre 47,1 % de celles qui voulaient éviter quelque chose. Limites : la réussite est déclarée par les gens eux-mêmes, et chacun avait choisi son type de résolution.

**« Garde ta part ! » (`gentil`)**, sur ceux qui n'osent pas dire non : un gâteau que tout le monde coupe, sauf lui. L'étude est celle de Julian Givi et Colleen Kirk (2023, [résumé de l'APA](https://www.apa.org/news/press/releases/2023/12/say-no-invitation)) : 77 % des gens interrogés avaient déjà accepté une invitation à contrecœur, et on surestime à quel point l'autre nous en veut quand on refuse. Limites : surtout de petites invitations de tous les jours.

**« Casse la bulle ! » (`bulle`)**, sur la solitude au milieu des gens. L'[OMS](https://www.who.int/news/item/30-06-2025-social-connection-linked-to-improved-heath-and-reduced-risk-of-early-death) estime qu'environ une personne sur six se sent seule. L'étude du train est celle de Nicholas Epley et Juliana Schroeder (2014, [résumé](https://pubmed.ncbi.nlm.nih.gov/25019381/)), refaite ensuite [à Londres](https://pubmed.ncbi.nlm.nih.gov/34618536/) : ceux à qui on demandait de parler à un inconnu passaient un meilleur trajet, alors que les gens s'attendaient au contraire. Limites : des trajets courts ; parler à un voisin ne soigne pas une solitude profonde. Le film donne [SOS Amitié](https://www.sante.fr/sante-mentale-les-lignes-decoute), 09 72 39 40 50, jour et nuit.

**« Arrête de le nourrir ! » (`jaloux`)**, sur la jalousie, un petit monstre qui grossit à chaque téléphone fouillé. L'étude est celle d'Amy Muise, Emily Christofides et Serge Desmarais (2009, [présentation](https://www.eurekalert.org/news-releases/588514)) : chez 308 étudiants, plus on était sur Facebook, plus on y était jaloux, et surveiller en rajoutait. Limites : un lien, pas une preuve de cause. Le film donne le 3919 contre le contrôle et les violences.

**« Ouvre la main ! » (`braise`)**, sur la rancune : une braise qu'on garde pour la jeter à l'autre. L'étude est celle de Xue Zheng et ses collègues (2015, [résumé](https://ink.library.smu.edu.sg/lkcsb_research_smu/250/)) : sur 160 étudiants, ceux qui venaient de penser à une rancune sautaient moins haut que ceux qui venaient de penser à un pardon. Limites : un petit effet de laboratoire, et le groupe du pardon ne faisait pas nettement mieux que le groupe neutre. Pardonner n'oblige ni à oublier, ni à laisser revenir.

**« Remplis un cadre ! » (`musee`)**, sur les regrets : le musée de ta vie, et ses cadres vides. L'étude est celle de Shai Davidai et Thomas Gilovich (2018, [présentation de Cornell](https://news.cornell.edu/node/300686)) : 76 % des gens interrogés citaient, comme plus grand regret, de ne pas être devenus la personne qu'ils rêvaient d'être. Limites : des réponses à des questionnaires, aux États-Unis.

**« Lève les yeux ! » (`cinqmin`)**, sur le téléphone qui nous tient. L'étude est celle de Noah Castelo et ses collègues (2025, [article](https://academic.oup.com/pnasnexus/article/4/2/pgaf017/8016017)) : 467 volontaires, internet coupé sur le téléphone pendant deux semaines ; le temps d'écran passait de 314 à 161 minutes par jour, et 91 % allaient mieux sur au moins un des trois points mesurés (moral, bien-être, attention). Limites : des volontaires, dont une partie seulement a vraiment coupé.

## « Lâche la boule ! » (préfixe `neige`)

Sur ceux qui pensent trop, la nuit. Un « OK. » avec un point : le point rouge tombe du message, devient une boule de neige, grossit à chaque « donc » et à chaque « et si », dépasse la maison, et c'est toi qui la pousses. À la fin elle tient dans une main, et le « OK. » venait des toilettes. Même construction que les films précédents ; en plus de `src/objets.js`, le film a sa boule de neige (`boule_`), ses bonnets de nuit et sa petite maison.

L'étude est celle de Lucas LaFreniere et Michelle Newman (2020, *Behavior Therapy*, [fiche](https://pure.psu.edu/en/publications/exposing-worrys-deceit-percentage-of-untrue-worries-in-generalize/), [article](https://pmc.ncbi.nlm.nih.gov/articles/PMC7233480)) : 29 personnes souffrant d'anxiété généralisée ont noté leurs inquiétudes pendant une dizaine de jours, puis regardé ce qui arrivait ; 91,4 % ne se sont pas réalisées. Limites : un petit groupe, des réponses données par les gens eux-mêmes, et des pages lues par extraits seulement au moment d'écrire le film. « Écris-la » s'appuie aussi sur Michael Scullin et ses collègues (2018, [article](https://pmc.ncbi.nlm.nih.gov/articles/PMC5758411)) : sur 57 personnes, celles qui écrivaient cinq minutes leur liste de choses à faire avant de dormir s'endormaient environ neuf minutes plus vite que celles qui écrivaient ce qu'elles avaient fini. Le film renvoie à un proche ou à un médecin quand ça tourne toutes les nuits.

## « Recrache l'hameçon ! » (préfixe `hamecon`)

Sur les jeux d'argent. « Bravo ! Tu gagnes dix euros ! » : au dos de la pièce, il y a un hameçon. La ligne rouge sort de la bouche, tire, serre, et remonte jusqu'à celui qui pêche, assis sur le casino. Trois couleurs, trois rôles : l'or est l'appât, le rouge la ligne, le crème ce qui aide à sortir. Même construction que les films précédents ; en plus de `src/objets.js`, le film a sa pièce (`jetonH`), son hameçon (`hameH`), sa machine à sous (`machineH`), ses rouleaux (`rouleauH` : une bande d'images qui défile) et sa ligne de pêche (`filH` : des bouts droits posés le long d'une courbe).

« Il s'allume comme si t'avais gagné » vient de Luke Clark et ses collègues (2009, *Neuron*, [article](https://pmc.ncbi.nlm.nih.gov/articles/PMC2658737), [présentation](https://www.cam.ac.uk/research/news/the-psychology-of-gambling)) : 15 volontaires au scanner devant une machine à sous simplifiée ; perdre de justesse activait une partie des zones qui s'activent quand on gagne. Limites : un petit groupe de gens en bonne santé, une fausse machine, et seulement une partie des mêmes zones ; la phrase du film simplifie. Les pages ont été lues par extraits. L'aide citée existe en France : [Joueurs Info Service](https://www.joueurs-info-service.fr) (09 74 75 13 13, tous les jours de 8 h à 2 h, anonyme) et l'[interdiction volontaire de jeux](https://www.service-public.gouv.fr/particuliers/vosdroits/F15814) (trois ans au moins). Le chiffre « 60 % des revenus viennent des joueurs excessifs » n'est pas dans le film : sa base de calcul n'était pas claire.
