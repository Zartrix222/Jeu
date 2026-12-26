"""Voix du film « memoire » : même outil que scroll_voix.py, autre texte.
Usage : python memoire_voix.py prise.wav   ou   python memoire_voix.py --noter a.wav b.wav"""
import json, os, sys
import numpy as np, rythme as ry, scroll_voix as sv
sv.SCRIPT = ["Retenez ces trois mots.", "Citron. Clé. Nuage.", "Dans cinquante secondes, je vous les redemande.", "Facile ? Pas si sûr.", "Votre cerveau a déjà commencé à faire le tri.",
             "En une heure, plus de la moitié de ce qu'on apprend s'efface.", "Le lendemain, il en reste un tiers.", "Le reste ? Il l'a jugé inutile.", "Alors, on va tricher. Avec quatre cartes.",
             "Un. L'image.", "Un citron, avec une clé, ouvre un nuage.", "C'est absurde. Donc ça reste.", "Deux. Les paquets.", "Dix chiffres d'un coup, c'est trop. Deux par deux, ça passe.",
             "Trois. Les rappels.", "Demain. Dans trois jours. Dans une semaine.", "À chaque fois, la courbe remonte.", "Quatre. Le test.", "Relire, ça rassure. Chercher, ça muscle.",
             "Alors. Ces trois mots ?", "Citron. Clé. Nuage.", "Vous les aviez ? C'est l'image qui a travaillé.", "Envoyez cette vidéo à quelqu'un qui oublie tout.", "Et demain, redemandez-lui."]
# une idée = une prise à part, avec sa consigne de jeu (première phrase, dernière phrase, intention)
GROUPES = [(0, 2, "elle lance un défi, complice, et détache bien les trois mots"), (3, 4, "taquine, un petit sourire en coin"), (5, 7, "elle raconte un fait étonnant, vivante, un peu grave"), (8, 11, "enjouée, elle s'amuse et partage une astuce"),
           (12, 13, "vive et claire, elle montre quelque chose de simple"), (14, 16, "posée, rassurante, elle explique"), (17, 18, "affirmée et complice"), (19, 21, "suspense, puis chaleureuse et contente"), (22, 23, "chaleureuse et malicieuse")]
IDEES = [g[0] for g in GROUPES]
sv.AVANT = [.35] + [.5] * 23                     # premier découpage, refait par rythme()
# silence avant chaque phrase, puis part du temps à ajouter pour que la question tombe exactement 50 s après l'annonce :
# il va là où l'image a besoin d'être regardée (citron qui arrive, porte qui s'ouvre, dix chiffres, courbes)
BASE = [.30, .45, .5, .45, .45, .45, .42, .45, .45, .45, 1.35, .8, .5, .5, .45, .42, .42, .5, .42, .6, 2.9, .55, .55, 1.2]
PART = [0, 0, 0, .3, .8, .8, .6, 1, .7, 1, .3, 1, 1, 1.2, .8, .7, .8, 1, .8, 1.2, 0, 0, 0, 0]
DEDANS = {1: .52, 7: .55, 11: .55, 13: .62, 15: .55, 20: .62}; ATTENTE = 50.0; AVANCE = .95                          # silences internes les plus longs admis (.45 ailleurs)
sv.INDICE = "Retenez ces trois mots. Citron. Clé. Nuage. L'image. Les paquets. Les rappels. Le test."
def rythme():
    """Resserre les silences au milieu des phrases, puis répartit les phrases pour tomber sur ATTENTE."""
    d = os.path.join(os.path.dirname(__file__), "..", "assets", "memoire"); L, a, sr = ry.ouvre(d); morceaux = ry.resserre(L, a, sr, DEDANS)
    duree = lambda i: len(morceaux[i][0]) / sr - .19; q = morceaux[19][1][1][1] - .08 - .05         # la question commence à « Ces »
    manque = ATTENTE - (sum(BASE[3:20]) + sum(duree(i) + .03 for i in range(3, 19)) + q + .03 - .0); av = [b + max(0, manque) * p / sum(PART) for b, p in zip(BASE, PART)]; lignes, piste, t = ry.place(L, morceaux, av, sr)
    ecart = ATTENTE - (lignes[19]["mots"][1][1] - .08 - lignes[2]["t"] - lignes[2]["dur"]); print(f"temps réparti : {manque:.2f} s, écart restant {ecart:.3f} s")
    for i in range(19, len(lignes)):                       # correction finale, sur le silence avant « Alors »
        l = lignes[i]; l["t"] = round(l["t"] + ecart, 3); l["mots"] = [[w, round(x + ecart, 3), round(y + ecart, 3)] for w, x, y in l["mots"]]; piste[i] = (piste[i][0] + ecart, piste[i][1])
    ry.ecrit(d, lignes, piste, t + abs(ecart), sr)
def chrono(images=None):
    """Instants de la scène 3D (secondes depuis son début), déduits des mots : lus par objets.py et par memoire.js."""
    d = os.path.join(os.path.dirname(__file__), "..", "assets", "memoire"); L = json.load(open(f"{d}/voix.json")); w = [x[1] for x in L[10]["mots"]]; t0 = L[10]["t"] - AVANCE
    ouvre = w[5] - t0 + .04; tourne = ouvre - .36; entre = tourne - .38; c = dict(arrive=round(min(entre - .02, w[1] - t0 + .45), 3), entre=round(entre, 3), tourne=round(tourne, 3), ouvre=round(ouvre, 3), fin=round(ouvre + 1.25, 3)); c["avance"] = AVANCE; c["images"] = int(np.ceil((c["fin"] + .05) * 60))
    json.dump(c, open(f"{d}/chrono.json", "w")); open(f"{d}/chrono.js", "w").write(f"window.CHRONO = {json.dumps(c)};\n"); print(c); q = L[19]["mots"][1][1] - .08; print(f"annonce finie à {L[2]['t'] + L[2]['dur']:.2f} s, question à {q:.2f} s : {q - L[2]['t'] - L[2]['dur']:.2f} s entre les deux")
if __name__ == "__main__":
    if sys.argv[1] == "--noter": sv.noter(sys.argv[2:])
    else: sv.caler(sys.argv[1], None, "memoire"); rythme(); chrono()
