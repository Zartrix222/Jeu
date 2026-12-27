"""Voix du film « decolle » (« Décolle ! »).
Usage : python prise_vox.py film <VoxCPM2> decolle ../assets/voix/colere.wav <prises> 1 2 3 4   (puis on choisit les prises : CHOIX)
        ACCENT=<dossier wav2vec2 français> python decolle_voix.py <prises>"""
import os, sys
import rythme as ry, scroll_voix as sv
from alignement import monte, precise
sv.SCRIPT = ["En moins de trois minutes, cette fusée brûle les trois quarts de son carburant.", "Rien que pour le départ !", "Parce que le plus dur, c'est pas de voler. C'est de décoller !", "Et toi ? T'as jamais décollé !",
             "Trois, deux, un… Je commence lundi !", "Trois, deux, un… En janvier !", "Trois, deux, un… Quand j'aurai le temps !", "Ça fait combien d'années que tu comptes ?",
             "Et pendant ce temps-là, les autres décollent !", "Pas parce qu'ils sont meilleurs. Parce qu'ils ont appuyé sur le bouton !", "T'as peur ? Et alors ? Toutes les fusées tremblent au décollage !",
             "Les premiers jours vont te coûter cher. C'est normal ! C'est là que tu brûles tout !", "Mais vingt minutes par jour, pendant un an, ça fait cent vingt heures !", "Imagine jusqu'où ça t'emmène !",
             "Écoute-moi. T'as déjà tout à bord. Il manque juste quelqu'un pour allumer le moteur.", "Et ce quelqu'un, c'est toi.", "Alors on recompte. Une dernière fois !", "Trois !", "Deux !", "Un !", "Décolle !"]
R_ = "loud, harsh and tense voice"
GROUPES = [(0, 1, "Intense woman announcing a shocking fact, loud, urgent, powerful and dramatic voice"), (2, 2, f"Angry motivational coach, shouting, forceful, hammering every word, {R_}"), (3, 3, f"Furious woman confronting someone, shouting angrily, exploding with rage, {R_}"),
           (4, 6, f"Furious woman mocking someone who keeps postponing, shouting, sarcastic, {R_}"), (7, 7, f"Furious woman shouting angrily, outraged, losing patience, {R_}"), (8, 9, f"Furious woman shouting angrily, scolding, exasperated, {R_}"),
           (10, 10, f"Angry motivational coach shouting to shake someone up, provocative, {R_}"), (11, 11, f"Angry motivational coach, shouting, passionate, forceful, {R_}"), (12, 13, "Passionate motivational coach shouting with excitement, energetic, powerful voice, amazed"),
           (14, 15, "Suddenly calm and sincere, low quiet voice, touched, speaking slowly, close to the microphone"), (16, 20, "Woman shouting a rocket launch countdown, epic, powerful, rising intensity, screaming the last word")]
STYLE = ""; IDEES = [g[0] for g in GROUPES]; VX = os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "assets", "voix"); REFS = {14: VX + "/reference.wav"}      # la phrase calme repart de la voix douce
sv.AVANT = [.3] + [.4] * 20; sv.CHIFFRES.update({"20": "vingt", "120": "centvingt"})
sv.INDICE = "Trois, deux, un. Je commence lundi ! T'as jamais décollé. Quand j'aurai le temps. T'as déjà tout à bord. Décolle !"
# silence avant chaque phrase ; silence exact avant certains mots ; petit silence ajouté là où deux phrases s'enchaînent
BASE = [.30, .22, .50, .60, .50, .45, .45, .50, .45, .40, .55, .55, .55, .40, 1.20, .70, .75, .65, .62, .62, .72]
VIDES = {(2, 9): .40, (3, 2): .40, (4, 3): .30, (5, 3): .30, (6, 3): .30, (9, 5): .35, (10, 2): .40, (10, 4): .40, (11, 7): .32, (11, 9): .32, (14, 1): .75, (14, 6): .65, (15, 3): .40, (16, 3): .40}
SUSPEND, LENTEUR, DEDANS = {}, {}, {i: .30 for i in range(21)}; CHOIX, AUTRES = {0: 5, 2: 1, 3: 2, 4: 4, 7: 3, 8: 1, 10: 3, 11: 1, 12: 4, 14: 5, 16: 2}, {20: 1}      # la meilleure prise de chaque idée ; le dernier cri vient de la prise 1
def rythme():
    d = os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "assets", "decolle"); L, a, sr = ry.ouvre(d); vides = {}; precise(L, a, sr)
    for k, v in VIDES.items():                             # deux phrases enchaînées sans respirer : on n'invente pas de silence
        try: ry.resserre(L, a, sr, DEDANS, {k: v}); vides[k] = v
        except AssertionError as e: print(e)
    m = ry.ralentis(ry.resserre(L, a, sr, DEDANS, vides), LENTEUR, sr)
    for (i, k), v in SUSPEND.items(): m[i] = ry.suspend(m[i], k, v, sr)
    l, piste, t = ry.place(L, m, BASE, sr); ry.ecrit(d, l, piste, t, sr)
if __name__ == "__main__":
    os.makedirs(os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "assets", "decolle"), exist_ok=True)
    if sys.argv[1] == "--noter": sv.noter(sys.argv[2:])
    else: monte(sys.argv[1], sys.argv[1] + "/montee.wav", GROUPES, CHOIX, {14: .72, 15: .72}, AUTRES); sv.caler(sys.argv[1] + "/montee.wav", None, "decolle"); print("-----"); rythme()
