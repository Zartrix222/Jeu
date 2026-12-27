"""Voix du film « milieu » (« Vous allez abandonner cette vidéo »).
Usage : python milieu_voix.py montee.wav   (montee.wav : sortie de montage_voix.py)"""
import json, os, sys
import numpy as np, rythme as ry, scroll_voix as sv
sv.SCRIPT = ["Vous allez abandonner cette vidéo.", "Dans quarante secondes.", "Ce n'est pas de votre faute. Ce sera juste le milieu.", "Votre motivation a une forme. Regardez.",
             "Au début, tout est neuf. Les baskets. Le carnet. Vous.", "À la fin, on voit l'arrivée. Alors, on accélère.", "Mais entre les deux, il y a ça.", "Ici, personne n'applaudit. Personne ne prend de photo.",
             "Des chercheurs ont donné des ciseaux à des gens. Cinq formes à découper, toutes pareilles.", "La première, soignée. La dernière, soignée.", "Et au milieu, ils coupaient les coins.",
             "Vous y êtes. Pile au milieu.", "Et vous êtes encore là. Alors, j'avais tort.", "Première astuce : rétrécissez le milieu.", "Un mois, c'est un gouffre. Une semaine, ça s'enjambe.",
             "Pas tout le livre : un chapitre. Pas le marathon : le prochain lampadaire.", "Deuxième astuce : changez de côté.", "Avant la moitié, regardez ce qui est déjà fait.", "Après, regardez ce qui reste.",
             "Toujours le plus petit des deux. C'est là que chaque pas se voit.", "La preuve : il reste dix secondes. Et plus personne ne part.", "Un jour, vous voudrez tout lâcher. Ce sera peut-être juste le milieu."]
# une idée = une prise à part, avec sa consigne de jeu
GROUPES = [(0, 1, "elle lance un défi avec malice, calme et sûre d'elle"), (2, 3, "complice et rassurante, elle va montrer quelque chose"), (4, 5, "enjouée, pleine d'énergie"), (6, 7, "elle baisse d'un ton, pince-sans-rire"),
           (8, 10, "elle raconte une expérience étonnante, amusée"), (11, 12, "posée, puis agréablement surprise"), (13, 15, "décidée, concrète, entraînante"), (16, 19, "claire et chaleureuse, elle explique une astuce"), (20, 21, "vive et amusée, puis douce et sincère")]
IDEES = [g[0] for g in GROUPES]
sv.AVANT = [.3] + [.5] * 21
sv.INDICE = "Vous allez abandonner cette vidéo. Un gouffre. Ça s'enjambe. Le prochain lampadaire. Pile au milieu."
# silence avant chaque phrase, puis part du temps à ajouter pour que deux instants tombent juste :
# « Vous y êtes » 40 s après « … quarante secondes », au milieu exact du film ; « dix » 10 s avant la fin
BASE = [.30, .30, .60, .55, .50, .45, .60, .55, .60, .45, .45, .70, .75, .75, .60, .65, .70, .50, .45, .50, .70, .60]
PART = [0, 0, .3, .5, .6, .6, .8, .9, .7, .7, .5, .9] + [.8, .7, .6, .6, .7, .7, .6, .6, .7] + [0]; ATTENTE, RESTE = 40.0, 10.0
VIDES = {(2, 6): .45, (3, 5): .45, (4, 5): .55, (4, 7): .45, (4, 9): .50, (5, 6): .45, (7, 3): .60, (8, 9): .45, (9, 3): .50, (11, 3): .55, (12, 5): .50, (14, 5): .60, (15, 6): .60, (19, 6): .45, (20, 6): .45, (21, 6): .55}      # silence exact avant ce mot
LENTEUR, DEDANS = {}, {5: .25, 6: .25, 13: .30, 14: .30, 15: .30, 17: .25, 18: .25, 21: .28}
def rythme():
    d = os.path.join(os.path.dirname(__file__), "..", "assets", "milieu"); L, a, sr = ry.ouvre(d); vides = {}
    for k, v in VIDES.items():                             # deux phrases enchaînées sans respirer : on n'invente pas de silence
        try: ry.resserre(L, a, sr, DEDANS, {k: v}); vides[k] = v
        except AssertionError as e: print(e)
    m = ry.ralentis(ry.resserre(L, a, sr, DEDANS, vides), LENTEUR, sr); av = list(BASE); pose = lambda: ry.place(L, m, av, sr)
    l, *_ = pose(); fin = lambda i: l[i]["t"] + l[i]["dur"]; dep = np.ceil(2 * fin(1)) / 2 if "DEP" not in os.environ else float(os.environ["DEP"]); av[0] += dep - fin(1)      # départ du compte à rebours sur une demi-seconde : la durée totale est un nombre entier de secondes
    def complete(i, j, manque): print(f"temps à répartir avant la phrase {j} : {manque:.2f} s"); s = sum(PART[i:j + 1]); [av.__setitem__(k, av[k] + manque * PART[k] / s) for k in range(i, j + 1)]
    l, *_ = pose(); complete(2, 11, dep + ATTENTE - l[11]["t"]); l, *_ = pose(); duree = 2 * l[11]["t"]; complete(12, 20, duree - RESTE - l[20]["mots"][4][1]); assert min(av) > .2, "phrases trop longues"
    l, piste, t = pose(); ry.ecrit(d, l, piste, t, sr); print("silences", [round(x, 2) for x in av]); print(f"départ {fin(1):.3f}, milieu {l[11]['t']:.3f}, « dix » {l[20]['mots'][4][1]:.3f}, fin de la voix {fin(21):.2f}, durée {duree:.3f}")
if __name__ == "__main__":
    os.makedirs(os.path.join(os.path.dirname(__file__), "..", "assets", "milieu"), exist_ok=True)
    if sys.argv[1] == "--noter": sv.noter(sys.argv[2:])
    else: sv.caler(sys.argv[1], None, "milieu"); rythme()
