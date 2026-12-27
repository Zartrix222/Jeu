"""Voix du film « ours » (« Ne pensez pas à un ours blanc »).
Usage : python ours_voix.py montee.wav   (montee.wav : sortie de montage_voix.py)"""
import json, os, sys
import numpy as np, rythme as ry, scroll_voix as sv
sv.SCRIPT = ["Ne pensez pas à un ours blanc.", "Raté.", "On recommence. Trente secondes, sans penser à l'ours.", "S'il revient, comptez un point.",
             "Allez, pensez à autre chose.", "Une plage. Un gâteau. Votre lundi matin.", "Il est revenu ? C'est normal.",
             "Pour ne pas penser à lui, votre cerveau doit vérifier qu'il n'est pas là.", "Et pour vérifier, il doit y penser.", "Plus vous le chassez, plus il revient.",
             "C'est pareil avec le chocolat. Avec votre ex. Avec ce message sans réponse.", "Stop. Combien de points ?",
             "Des chercheurs ont fait le test, pendant cinq minutes.", "L'ours revenait plus d'une fois par minute.", "Alors, ne le chassez plus. Remplacez-le.",
             "Imaginez une voiture rouge.", "Elle démarre. Elle accélère. Le vent. La route. La mer, au bout.", "Et l'ours ? Avouez. Vous l'aviez oublié.",
             "On ne chasse pas une pensée. On lui prend sa place.", "Envoyez ça à quelqu'un qui pense trop.", "Et ce soir, dans votre lit, surtout..."]
# une idée = une prise à part, avec sa consigne de jeu
GROUPES = [(0, 1, "elle donne un ordre avec malice, puis se moque gentiment"), (2, 3, "elle explique la règle du jeu, vive et complice"), (4, 6, "légère, rêveuse, puis taquine"),
           (7, 8, "elle confie un secret étonnant, posée"), (9, 11, "amusée, elle comprend très bien le problème"), (12, 13, "elle raconte un fait surprenant"),
           (14, 14, "rassurante et décidée"), (15, 16, "lente, douce, elle fait rêver"), (17, 18, "malicieuse, puis chaleureuse et convaincue"), (19, 20, "complice, elle chuchote presque la fin")]
IDEES = [g[0] for g in GROUPES]
sv.AVANT = [.3] + [.5] * 20
sv.INDICE = "Ne pensez pas à un ours blanc. Raté. Votre ex. Remplacez-le. Une voiture rouge. Avouez."
# silence avant chaque phrase, puis part du temps à ajouter pour que « Stop » tombe exactement 30 s après « … sans penser à l'ours » :
# il va là où il y a quelque chose à regarder (le nuage, le gâteau, le ciel étoilé, les glissades)
BASE = [.22, 1.05, .75, .50, .45, .55, .75, .50, .50, .55, .60, .55, 1.30, .45, .80, .85, .70, .95, .85, .65, .55]
PART = [0, 0, 0, .5, .7, .7, 1.0, .7, .8, .6, 1.0, .9] + [0] * 9; ATTENTE = 30.0
VIDES = {(2, 2): .55, (5, 2): .90, (5, 4): .90, (6, 3): .50, (10, 5): .55, (10, 8): .55, (11, 1): .85, (14, 5): .60, (16, 2): .80, (16, 4): .80, (16, 6): .70, (16, 8): .70, (17, 2): .70, (17, 3): .55, (18, 6): .60, (20, 6): .60}      # silence exact avant ce mot
LENTEUR = {7: .94, 13: .92, 19: .93}                      # phrases dites un peu vite
DEDANS = {0: .20, 2: .30, 7: .30, 10: .30, 12: .30}
def rythme():
    d = os.path.join(os.path.dirname(__file__), "..", "assets", "ours"); L, a, sr = ry.ouvre(d); vides = {}
    for k, v in VIDES.items():                             # deux phrases enchaînées sans respirer : on n'invente pas de silence
        try: ry.resserre(L, a, sr, DEDANS, {k: v}); vides[k] = v
        except AssertionError as e: print(e)
    m = ry.ralentis(ry.resserre(L, a, sr, DEDANS, vides), LENTEUR, sr); duree = lambda i: len(m[i][0]) / sr - .19
    manque = ATTENTE - sum(b + .03 for b in BASE[3:12]) - sum(duree(i) for i in range(3, 11)); print(f"temps à répartir : {manque:.2f} s"); av = [b + manque * p / sum(PART) for b, p in zip(BASE, PART)]; assert min(av[3:12]) > .25, "phrases trop longues pour tenir en 30 s"
    lignes, piste, t = ry.place(L, m, av, sr); ry.ecrit(d, lignes, piste, t, sr); print("silences", [round(x, 2) for x in av]); print(f"{lignes[11]['t'] - lignes[2]['t'] - lignes[2]['dur']:.3f} s entre la consigne et « Stop », fin de la voix à {lignes[-1]['t'] + lignes[-1]['dur']:.2f} s")
if __name__ == "__main__":
    os.makedirs(os.path.join(os.path.dirname(__file__), "..", "assets", "ours"), exist_ok=True)
    if sys.argv[1] == "--noter": sv.noter(sys.argv[2:])
    else: sv.caler(sys.argv[1], None, "ours"); rythme()
