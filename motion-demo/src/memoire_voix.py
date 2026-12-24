"""Voix du film « memoire » : même outil que scroll_voix.py, autre texte.
Usage : python memoire_voix.py prise.wav   ou   python memoire_voix.py --noter a.wav b.wav"""
import json, os, sys
import numpy as np, scroll_voix as sv
sv.SCRIPT = ["Retenez ces trois mots.", "Citron. Clé. Nuage.", "Dans cinquante secondes, je vous les redemande.", "Facile ? Pas si sûr.", "Votre cerveau a déjà commencé à faire le tri.",
             "En une heure, plus de la moitié de ce qu'on apprend s'efface.", "Le lendemain, il en reste un tiers.", "Le reste ? Il l'a jugé inutile.", "Alors, on va tricher. Avec quatre cartes.",
             "Un. L'image.", "Un citron, avec une clé, ouvre un nuage.", "C'est absurde. Donc ça reste.", "Deux. Les paquets.", "Dix chiffres d'un coup, c'est trop. Deux par deux, ça passe.",
             "Trois. Les rappels.", "Demain. Dans trois jours. Dans une semaine.", "À chaque fois, la courbe remonte.", "Quatre. Le test.", "Relire, ça rassure. Chercher, ça muscle.",
             "Alors. Ces trois mots ?", "Citron. Clé. Nuage.", "Vous les aviez ? C'est l'image qui a travaillé.", "Envoyez cette vidéo à quelqu'un qui oublie tout.", "Et demain, redemandez-lui."]
# silence avant chaque phrase ; réglés pour que la question arrive exactement 50 s après l'annonce
sv.AVANT = [.35, .45, .5, .5, .45, .5, .45, .45, .5, .5, .4, .4, .5, .45, .5, .4, .4, .5, .45, .6, 2.9, .6, .6, .5]
sv.INDICE = "Retenez ces trois mots. Citron. Clé. Nuage. L'image. Les paquets. Les rappels. Le test."
def chrono(images=None):
    """Instants de la scène 3D (secondes depuis son début), déduits des mots : lus par objets.py et par memoire.js."""
    d = os.path.join(os.path.dirname(__file__), "..", "assets", "memoire"); L = json.load(open(f"{d}/voix.json")); w = [x[1] for x in L[10]["mots"]]; t0 = L[10]["t"] - .35
    ouvre = w[5] - t0 + .04; tourne = ouvre - .36; entre = tourne - .38; c = dict(arrive=round(min(entre - .02, w[1] - t0 + .45), 3), entre=round(entre, 3), tourne=round(tourne, 3), ouvre=round(ouvre, 3), fin=round(ouvre + 1.25, 3)); c["images"] = int(np.ceil((c["fin"] + .05) * 60))
    json.dump(c, open(f"{d}/chrono.json", "w")); open(f"{d}/chrono.js", "w").write(f"window.CHRONO = {json.dumps(c)};\n"); print(c); q = L[19]["mots"][1][1] - .08; print(f"annonce finie à {L[2]['t'] + L[2]['dur']:.2f} s, question à {q:.2f} s : {q - L[2]['t'] - L[2]['dur']:.2f} s entre les deux")
if __name__ == "__main__":
    if sys.argv[1] == "--noter": sv.noter(sys.argv[2:])
    else: sv.caler(sys.argv[1], None, "memoire"); chrono()
