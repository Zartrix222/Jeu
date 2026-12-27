"""Voix du film « demain » (« On est demain ! »).
Usage : IDEES=… python prise_vox.py film <VoxCPM2> demain ../assets/voix/colere.wav <prises> 1 2 3 4 6 7 8   (puis on choisit les prises : CHOIX)
        ACCENT=<dossier wav2vec2 français> python demain_voix.py <prises>"""
import json, os, sys
import numpy as np, soundfile as sf, rythme as ry, scroll_voix as sv
sv.SCRIPT = ["Toi. Oui, toi !", "T'as dit : je commence demain !", "On est demain !", "Je te donne une minute. Après, je te vire de cette vidéo !",
             "La fatigue ? T'as scrollé jusqu'à deux heures du matin !", "T'as pas le temps ? Quatre heures de téléphone, hier ! Quatre heures !",
             "Tu commences lundi ? Lequel ? Y en a cinquante-deux par an !", "Et t'attends quoi ? La motivation ? Elle passera pas te chercher !", "Elle arrive pas avant. Elle arrive pendant !",
             "Et demain, tu crois que ce sera quelqu'un d'autre ? Ce sera toi ! Avec un jour de moins !",
             "Tu sais ce qui m'énerve ? C'est que t'en es capable.", "Alors écoute. Deux minutes. C'est tout.", "Pas la vaisselle : une assiette. Pas la séance : les baskets.",
             "Je compte jusqu'à trois.", "Un !", "Deux !", "T'es encore là ? Pose ce téléphone !", "Trois ! Dehors !"]
# une idée = une prise à part, avec sa consigne de jeu (la consigne en anglais est la mieux suivie pour la colère)
R_ = "loud, harsh and tense voice"
GROUPES = [(0, 2, f"Furious woman confronting someone, shouting angrily, exploding with rage, {R_}"), (3, 3, f"Furious woman making a threat, shouting angrily, menacing, {R_}"), (4, 5, f"Furious woman shouting angrily, scolding, outraged and sarcastic, {R_}"),
           (6, 6, f"Furious woman shouting angrily, scolding, mocking, {R_}"), (7, 8, f"Furious woman shouting angrily, scolding, exasperated, {R_}"), (9, 9, f"Furious woman shouting angrily, scolding, losing patience, {R_}"),
           (10, 10, "Suddenly calm, tired and sincere, low quiet voice, touched, speaking slowly, close to the microphone"), (11, 12, "Firm and determined woman giving orders, direct, energetic, sharp voice"),
           (13, 15, f"Angry woman counting out loud as a warning, threatening, {R_}"), (16, 17, f"Furious woman screaming with rage, outraged, throwing someone out, {R_}")]
STYLE = ""; IDEES = [g[0] for g in GROUPES]; VX = os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "assets", "voix"); REFS = {10: VX + "/reference.wav"}      # la phrase calme repart de la voix douce
sv.AVANT = [.3] + [.4] * 17
sv.INDICE = "T'as dit : je commence demain ! T'as scrollé. Y en a cinquante-deux par an. Pose ce téléphone !"
# silence avant chaque phrase, puis part du temps à ajouter pour que « Trois ! » tombe exactement 60 s après « … une minute »
BASE = [.30, .45, .60, .85, .75, .85, .95, .85, .55, .80, 1.25, .95, .60, .75, .55, .85, 1.05, .60]
PART = [0, 0, 0, 0, .6, 1, 1, 1, .4, .8, 1.3, .9, .6, .8, .4, .6, 1.1, .5]; MINUTE = 60.0
VIDES = {(0, 1): .35, (3, 5): .45, (4, 2): .45, (5, 4): .40, (5, 9): .55, (6, 3): .35, (6, 4): .50, (8, 4): .40, (9, 9): .55, (9, 12): .50, (10, 5): .60, (12, 3): .32, (12, 5): .60, (12, 8): .32, (16, 3): .50}      # silence exact avant ce mot
SUSPEND = {(11, 4): .28, (11, 2): .28, (17, 1): .24}         # phrases enchaînées : petit silence ajouté à l'endroit le plus faible (dernier mot d'abord)
LENTEUR, DEDANS = {}, {i: .30 for i in range(18)}
CHOIX = {0: 2, 3: 4, 4: 2, 6: 8, 7: 7, 9: 4, 10: 4, 11: 2, 13: 6, 16: 4}                       # la meilleure prise de chaque idée : mots justes d'abord, colère ensuite
def monte(prises, sortie):                                # découpe les prises choisies au plus calme entre deux phrases, à force égale
    from alignement import Aligneur; al = Aligneur(os.environ["ACCENT"]); tout, bornes, t = [], [], 0
    for g0, g1, _ in GROUPES:
        x, sr = sf.read(f"{prises}/idee_{CHOIX[g0]}_{g0:02d}.wav"); M = [(i, m) for i in range(g0, g1 + 1) for m in sv.SCRIPT[i].split() if sv.nu(m)]; r = al.mots(x, sr, [m for _, m in M]); h = int(.02 * sr); env = np.sqrt(np.convolve(x ** 2, np.ones(h) / h, "same")); c = [0]
        for i in range(g0, g1): u = max(q[1] for q, (j, _) in zip(r, M) if j == i) - .02; v = min(q[0] for q, (j, _) in zip(r, M) if j == i + 1) + .03; a, b = int(u * sr), max(int(v * sr), int(u * sr) + h); c.append(a + int(np.argmin(env[a:b])))
        c.append(len(x)); morceaux = [x[a:b] for a, b in zip(c, c[1:])]
        for y in morceaux: tout.append(y); bornes.append((t, t + len(y) / sr)); t += len(y) / sr + .3
    f = [ry.force(y) for y in tout]; ref = np.median(f); tout = [np.concatenate([y * (ref / k) ** .85 * (.72 if i == 10 else 1), np.zeros(int(.3 * sr))]) for i, (y, k) in enumerate(zip(tout, f))]; y = np.concatenate(tout); sf.write(sortie, y / np.abs(y).max() * .9, sr); json.dump(bornes, open(sortie[:-4] + ".json", "w"))
def precise(L, a, sr):                                     # il crie vite : les instants des mots sont repris lettre par lettre
    from alignement import Aligneur; al = Aligneur(os.environ["ACCENT"])
    for l in L:
        g = max(0, l["t"] - .05); x = a[int(g * sr): int((l["t"] + l["dur"] + .14) * sr)]; r = al.mots(x, sr, [w[0] for w in l["mots"]]); l["mots"] = [[w[0], g + t0, g + t1] for w, (t0, t1) in zip(l["mots"], r)]
def rythme():
    d = os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "assets", "demain"); L, a, sr = ry.ouvre(d); vides = {}; precise(L, a, sr)
    for k, v in VIDES.items():                             # deux phrases enchaînées sans respirer : on n'invente pas de silence
        try: ry.resserre(L, a, sr, DEDANS, {k: v}); vides[k] = v
        except AssertionError as e: print(e)
    m = ry.ralentis(ry.resserre(L, a, sr, DEDANS, vides), LENTEUR, sr)
    for (i, k), v in SUSPEND.items(): m[i] = ry.suspend(m[i], k, v, sr)
    av = list(BASE); l, *_ = ry.place(L, m, av, sr); manque = l[3]["mots"][4][2] + MINUTE - l[17]["t"]; print(f"temps à répartir : {manque:.2f} s")
    for k, p in enumerate(PART): av[k] += manque * p / sum(PART)
    assert min(av) > .2, "phrases trop longues"; l, piste, t = ry.place(L, m, av, sr); ry.ecrit(d, l, piste, t, sr); print("silences", [round(x, 2) for x in av]); print(f"minute : {l[3]['mots'][4][2]:.3f} -> {l[17]['t']:.3f}")
if __name__ == "__main__":
    os.makedirs(os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "assets", "demain"), exist_ok=True)
    if sys.argv[1] == "--noter": sv.noter(sys.argv[2:])
    else: monte(sys.argv[1], sys.argv[1] + "/montee.wav"); sv.caler(sys.argv[1] + "/montee.wav", None, "demain"); print("-----"); rythme()
