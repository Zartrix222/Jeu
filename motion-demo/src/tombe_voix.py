"""Voix du film « tombe » (« Relève-toi ! »).
Usage : python prise_vox.py film <VoxCPM2> tombe ../assets/voix/homme_crie.wav <prises> 1 2 3 4   (puis on choisit les prises : CHOIX)
        ACCENT=<dossier wav2vec2 français> python tombe_voix.py <prises>"""
import os, re, sys
import rythme as ry, scroll_voix as sv
from alignement import monte, precise
sv.SCRIPT = ["Voici la méthode pour ne plus jamais échouer. Elle marche à cent pour cent.", "Tu t'assois, et tu essaies plus rien. Zéro essai, zéro échec.", "Mais non ! Zéro essai, zéro vie !", "T'as peur de tomber ? Mais t'es déjà tombé des milliers de fois !",
             "Regarde un bébé qui apprend à marcher ! Des chercheurs ont compté !", "Dix-sept chutes par heure ! Dix-sept !", "Et tu crois qu'il se dit quoi ? La marche, c'est pas pour moi ?", "Non ! Il se relève ! La couche de travers, mais il se relève !",
             "Et toi ? Un refus, tu pleures ! Un râteau, tu disparais ! Une mauvaise note, t'es nul à vie !", "Mais t'es pas nul ! T'es en train d'apprendre !", "Un échec, c'est pas un mur ! C'est une marche !", "Rate ! Monte dessus ! Rate encore ! Monte plus haut !",
             "Écoute-moi. Ce truc que t'as abandonné, tu l'as raté combien de fois ?", "Deux fois ? Trois fois ? Le bébé, il fait ça en dix minutes.", "Alors debout ! Retourne-y ! Tombe ! Relève-toi !", "Cette fois, tu pars pas de zéro ! Tu pars de tout ce que t'as raté !", "Trois ! Deux ! Un !", "Vas-y ! Relève-toi !"]
R_ = "voix éraillée et puissante, débit rapide, chaque mot bien articulé"
GROUPES = [(0, 1, "Homme calme et chaleureux, voix de publicité, posée, rassurante, très proche du micro, sourire dans la voix"), (2, 3, f"Il explose d'un coup, il crie, moqueur et furieux, en face de quelqu'un, {R_}"), (4, 5, f"Il raconte une histoire incroyable en criant, stupéfait par le chiffre, {R_}"),
           (6, 7, f"Il crie, moqueur, puis fier et enthousiaste, {R_}"), (8, 9, f"Il crie, moqueur, il énumère, exaspéré, puis il encourage de toutes ses forces, {R_}"), (10, 11, f"Il hurle des ordres, épique, l'énergie monte à chaque phrase, chaque mot bien détaché, {R_}"),
           (12, 13, "Il ne crie plus : voix basse, sincère et intense, très proche du micro, touché"), (14, 15, "Il hurle des ordres, épique, la tension monte à chaque mot, il encourage quelqu'un de toutes ses forces, chaque mot bien articulé"),
           (16, 17, "Il hurle un compte à rebours avant un départ de course, puis il explose de joie, il hurle de toutes ses forces, voix éraillée et puissante, chaque mot bien détaché")]
VX = os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "assets", "voix"); STYLE = ""; IDEES = [g[0] for g in GROUPES]; REFS = {0: VX + "/homme_pose.wav", 12: VX + "/homme_pose.wav"}      # les phrases posées partent de la même voix, sans cri
sv.AVANT = [.3] + [.4] * 17; sv.CHIFFRES.update({"17": "dixsept", "100": "cent", "0": "zero"})
sv.INDICE = "Voici la méthode pour ne plus jamais échouer. Elle marche à cent pour cent. Zéro essai, zéro échec. Un bébé. Dix-sept chutes par heure ! La couche de travers. Un refus. Un râteau. Une mauvaise note. C'est une marche ! Rate ! Monte dessus ! Retourne-y ! Relève-toi ! Trois ! Deux ! Un ! Vas-y !"
def en_mots(m, a, sr, _dits=sv.mots_dits):      # la transcription écrit parfois « 100 % » : on remet les trois mots
    r = []
    for o in _dits(m, a, sr):
        if re.sub(r"\W", "", o[0]) == "100" and "%" in o[0]: l = ["cent", "pour", "cent"]; r += [(w, o[1] + (o[2] - o[1]) * k / 3, o[1] + (o[2] - o[1]) * (k + 1) / 3) for k, w in enumerate(l)]
        else: r.append(o)
    return r
sv.mots_dits = en_mots
# silence avant chaque phrase ; silence exact avant certains mots ; petit silence ajouté là où deux phrases s'enchaînent
BASE = [.12, .34, .60, .36, .44, .30, .40, .30, .42, .36, .42, .34, 1.30, .55, .95, .40, .60, .34]
VIDES = {(7, 4): .34, (8, 6): .44, (8, 10): .44}      # le temps de voir la chute, et de se relever
SUSPEND, LENTEUR, DEDANS = {(10, 6): .22, (14, 4): .45, (17, 1): 1.55}, {}, {i: {0: .34, 1: .30, 12: .50, 13: .40, 14: .30, 16: .36, 17: .30}.get(i, .24) for i in range(18)}; CHOIX, AUTRES = {0: 1, 2: 2, 4: 1, 6: 2, 8: 3, 10: 2, 12: 1, 14: 1, 16: 2}, {9: 1, 11: 4}      # la meilleure prise de chaque idée ; quelques phrases viennent d'une autre
def rythme():
    d = os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "assets", "tombe"); L, a, sr = ry.ouvre(d); vides = {}; precise(L, a, sr)
    for k, v in VIDES.items():                             # deux phrases enchaînées sans respirer : on n'invente pas de silence
        try: ry.resserre(L, a, sr, DEDANS, {k: v}); vides[k] = v
        except AssertionError as e: print(e)
    m = ry.ralentis(ry.resserre(L, a, sr, DEDANS, vides), LENTEUR, sr)
    for (i, k), v in SUSPEND.items(): m[i] = ry.suspend(m[i], k, v, sr)
    l, piste, t = ry.place(L, m, BASE, sr); ry.ecrit(d, l, piste, t, sr)
if __name__ == "__main__":
    os.makedirs(os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "assets", "tombe"), exist_ok=True)
    if sys.argv[1] == "--noter": sv.noter(sys.argv[2:])
    else: monte(sys.argv[1], sys.argv[1] + "/montee.wav", GROUPES, CHOIX, {0: .9, 1: .9, 12: .85, 13: .85}, AUTRES); sv.caler(sys.argv[1] + "/montee.wav", None, "tombe"); print("-----"); rythme()
