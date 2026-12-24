"""Voix du film « memoire » : même outil que scroll_voix.py, autre texte.
Usage : python memoire_voix.py prise.wav   ou   python memoire_voix.py --noter a.wav b.wav"""
import json, os, sys
import numpy as np, soundfile as sf, scroll_voix as sv
sv.SCRIPT = ["Retenez ces trois mots.", "Citron. Clé. Nuage.", "Dans cinquante secondes, je vous les redemande.", "Facile ? Pas si sûr.", "Votre cerveau a déjà commencé à faire le tri.",
             "En une heure, plus de la moitié de ce qu'on apprend s'efface.", "Le lendemain, il en reste un tiers.", "Le reste ? Il l'a jugé inutile.", "Alors, on va tricher. Avec quatre cartes.",
             "Un. L'image.", "Un citron, avec une clé, ouvre un nuage.", "C'est absurde. Donc ça reste.", "Deux. Les paquets.", "Dix chiffres d'un coup, c'est trop. Deux par deux, ça passe.",
             "Trois. Les rappels.", "Demain. Dans trois jours. Dans une semaine.", "À chaque fois, la courbe remonte.", "Quatre. Le test.", "Relire, ça rassure. Chercher, ça muscle.",
             "Alors. Ces trois mots ?", "Citron. Clé. Nuage.", "Vous les aviez ? C'est l'image qui a travaillé.", "Envoyez cette vidéo à quelqu'un qui oublie tout.", "Et demain, redemandez-lui."]
sv.AVANT = [.35] + [.5] * 23                     # premier découpage, refait par rythme()
# silence avant chaque phrase, puis part du temps à ajouter pour que la question tombe exactement 50 s après l'annonce :
# il va là où l'image a besoin d'être regardée (citron qui arrive, porte qui s'ouvre, dix chiffres, courbes)
BASE = [.30, .45, .5, .45, .45, .45, .42, .45, .45, .45, 1.35, .8, .5, .5, .45, .42, .42, .5, .42, .6, 2.9, .55, .55, 1.4]
PART = [0, 0, 0, .3, .8, .8, .6, 1, .7, 1, .3, 1, 1, 1.2, .8, .7, .8, 1, .8, 1.2, 0, 0, 0, 0]
DEDANS = {1: .52, 7: .55, 11: .55, 13: .62, 15: .55, 20: .62}; ATTENTE = 50.0; AVANCE = .95                          # silences internes les plus longs admis (.45 ailleurs)
sv.INDICE = "Retenez ces trois mots. Citron. Clé. Nuage. L'image. Les paquets. Les rappels. Le test."
def rythme():
    """Resserre les silences au milieu des phrases, recale les mots sur le son réel, puis répartit les phrases."""
    d = os.path.join(os.path.dirname(__file__), "..", "assets", "memoire"); L = json.load(open(f"{d}/voix.json")); a, sr = sf.read(f"{d}/voix.wav"); h = sr // 100
    env = np.array([np.sqrt((a[k:k + h] ** 2).mean()) for k in range(0, len(a) - h, h)]); fort = env > np.percentile(env, 95) * 10 ** (-32 / 20); morceaux = []
    for i, l in enumerate(L):
        g, dr = l["t"] - .05, l["t"] + l["dur"] + .14; v = fort[int(g * 100): int(dr * 100)]; ks = np.where(v)[0]; sil = [[g + (x + 1) / 100, g + y / 100] for x, y in zip(ks, ks[1:]) if y - x > 16]
        if sil and sil[0][0] - l["t"] < .12: g = sil[0][1] - .05; sil = sil[1:]          # souffle isolé avant la phrase
        maxi = DEDANS.get(i, .45); coupes = [((x + y - (y - x - maxi)) / 2, (x + y + (y - x - maxi)) / 2) for x, y in sil if y - x > maxi]
        n = int(.02 * sr); bords = [g] + [z for c in coupes for z in c] + [dr]; seg = np.zeros(0)
        for x, y in zip(bords[::2], bords[1::2]):
            q = a[int(x * sr): int(y * sr)].copy(); q[:n] *= np.linspace(0, 1, n); q[-n:] *= np.linspace(1, 0, n); seg = np.concatenate([seg, q])
        nouveau = lambda x: x - g - sum(min(max(x - c, 0), e - c) for c, e in coupes); mots, avant = [], -1
        for w, x, y in l["mots"]:
            x = next((e for c, e in sil if c - .15 < x < e), max(x, g + .05)); x = nouveau(x); x = avant + .16 if x <= avant + .02 else x; avant = x; mots.append([w, x, max(nouveau(y), x + .08)])
        morceaux.append((seg, mots))
    duree = lambda i: len(morceaux[i][0]) / sr - .19; q = morceaux[19][1][1][1] - .08 - .05         # la question commence à « Ces »
    manque = ATTENTE - (sum(BASE[3:20]) + sum(duree(i) + .03 for i in range(3, 19)) + q + .03 - .0); av = [b + max(0, manque) * p / sum(PART) for b, p in zip(BASE, PART)]; t, lignes, piste = 0.0, [], []
    for i, (seg, mots) in enumerate(morceaux):
        t += av[i]; piste.append((t, seg)); lignes.append(dict(texte=L[i]["texte"], t=round(t + .05, 3), dur=round(duree(i), 3), mots=[[w, round(t + x, 3), round(t + y, 3)] for w, x, y in mots])); t += len(seg) / sr - .16
    ecart = ATTENTE - (lignes[19]["mots"][1][1] - .08 - lignes[2]["t"] - lignes[2]["dur"]); print(f"temps réparti : {manque:.2f} s, écart restant {ecart:.3f} s")
    for i in range(19, len(lignes)):                       # correction finale, sur le silence avant « Alors »
        l = lignes[i]; l["t"] = round(l["t"] + ecart, 3); l["mots"] = [[w, round(x + ecart, 3), round(y + ecart, 3)] for w, x, y in l["mots"]]; piste[i] = (piste[i][0] + ecart, piste[i][1])
    tout = np.zeros(int((t + 1 + abs(ecart)) * sr))
    for t0, seg in piste: j = int(t0 * sr); tout[j:j + len(seg)] += seg
    sf.write(f"{d}/voix.wav", tout / np.abs(tout).max() * .9, sr); json.dump(lignes, open(f"{d}/voix.json", "w"), ensure_ascii=False, indent=1); open(f"{d}/voix.js", "w").write("window.VOIX = " + json.dumps(lignes, ensure_ascii=False) + ";\n")
    for l in lignes: print(f"{l['t']:6.2f} {l['dur']:5.2f}  " + " ".join(f"{w}@{x:.2f}" for w, x, _ in l["mots"]))
def chrono(images=None):
    """Instants de la scène 3D (secondes depuis son début), déduits des mots : lus par objets.py et par memoire.js."""
    d = os.path.join(os.path.dirname(__file__), "..", "assets", "memoire"); L = json.load(open(f"{d}/voix.json")); w = [x[1] for x in L[10]["mots"]]; t0 = L[10]["t"] - AVANCE
    ouvre = w[5] - t0 + .04; tourne = ouvre - .36; entre = tourne - .38; c = dict(arrive=round(min(entre - .02, w[1] - t0 + .45), 3), entre=round(entre, 3), tourne=round(tourne, 3), ouvre=round(ouvre, 3), fin=round(ouvre + 1.25, 3)); c["avance"] = AVANCE; c["images"] = int(np.ceil((c["fin"] + .05) * 60))
    json.dump(c, open(f"{d}/chrono.json", "w")); open(f"{d}/chrono.js", "w").write(f"window.CHRONO = {json.dumps(c)};\n"); print(c); q = L[19]["mots"][1][1] - .08; print(f"annonce finie à {L[2]['t'] + L[2]['dur']:.2f} s, question à {q:.2f} s : {q - L[2]['t'] - L[2]['dur']:.2f} s entre les deux")
if __name__ == "__main__":
    if sys.argv[1] == "--noter": sv.noter(sys.argv[2:])
    else: sv.caler(sys.argv[1], None, "memoire"); rythme(); chrono()
