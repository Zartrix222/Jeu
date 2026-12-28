"""Voix du film « temps » (« Dépense tout ! »).
Usage : python prise_vox.py film <VoxCPM2> temps ../assets/voix/homme_crie.wav <prises> 1 2 3 4   (puis on choisit les prises : CHOIX)
        ACCENT=<dossier wav2vec2 français> python temps_voix.py <prises>"""
import os, re, sys
import rythme as ry, scroll_voix as sv
from alignement import monte, precise
sv.SCRIPT = ["Félicitations. Chaque matin, tu vas recevoir quatre-vingt-six mille quatre cents euros.", "Mais à minuit, tout ce qui reste disparaît.", "Mais non, pas des euros ! Des secondes ! C'est ta journée !", "Et même un milliardaire, il en reçoit pas une de plus que toi !",
             "Ton argent, tu le comptes ! Tu perds dix euros, t'en parles pendant trois jours !", "Et ton temps ? Tu jettes des heures entières ! Et tu dis quoi ? J'ai pas vu l'heure !", "Des chercheurs ont demandé aux gens ce qu'ils regrettaient.",
             "Sur le coup, c'est surtout leurs erreurs. Mais avec les années, ce qui pèse de plus en plus, c'est ce qu'ils ont jamais osé faire !", "L'appel que t'as pas passé ! Le projet que t'as pas lancé ! Le je t'aime que t'as pas dit !",
             "Et toi, tu dis : j'ai le temps ! Mais non ! Le temps, tu l'as pas ! C'est lui qui t'a !", "Ça se garde pas ! Ça se rembourse pas ! Ça se dépense !", "Écoute-moi. Y a quelqu'un que tu devais appeler. Tu sais très bien qui.", "Tu vois ? T'as déjà un prénom en tête.",
             "Alors arrête d'attendre ! Appelle ! Lance-toi ! Ose !", "Cette vidéo vient de te prendre cinquante secondes ! Elles reviendront jamais !", "Mais les prochaines, elles sont à toi !", "Trois ! Deux ! Un !", "Vas-y ! Dépense tout !"]
R_ = "voix éraillée et puissante, débit rapide, chaque mot bien articulé"
GROUPES = [(0, 1, "Homme calme et chaleureux, voix de publicité de banque, posée, rassurante, très proche du micro, puis inquiétante à la fin"), (2, 3, f"Il explose d'un coup, il crie, moqueur et furieux, en face de quelqu'un, {R_}"), (4, 5, f"Il crie, moqueur, il se moque d'un ami qui exagère, scandalisé à la fin, {R_}"),
           (6, 8, f"Il raconte une histoire incroyable en criant, puis il énumère, de plus en plus ému, {R_}"), (9, 10, f"Il crie une évidence, exaspéré, à bout de patience, {R_}"), (11, 12, "Il ne crie plus : voix basse, sincère et intense, très proche du micro, touché"),
           (13, 15, "Il hurle des ordres, épique, la tension monte à chaque mot, il encourage quelqu'un de toutes ses forces, chaque mot bien articulé"), (16, 17, "Il hurle un compte à rebours avant un départ de course, puis il explose de joie, il hurle de toutes ses forces, voix éraillée et puissante, chaque mot bien détaché")]
VX = os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "assets", "voix"); STYLE = ""; IDEES = [g[0] for g in GROUPES]; REFS = {0: VX + "/homme_pose.wav", 11: VX + "/homme_pose.wav"}      # les phrases posées partent de la même voix, sans cri
sv.AVANT = [.3] + [.4] * 17; sv.CHIFFRES.update({"86": "quatrevingtsix", "400": "quatre", "86400": "quatrevingtsix"})
sv.INDICE = "Félicitations. Quatre-vingt-six mille quatre cents euros. À minuit, tout disparaît. Un milliardaire. Tu perds dix euros. Tu jettes des heures. Leurs erreurs. Le je t'aime que t'as pas dit. Ça se dépense ! Un prénom. Lance-toi ! Ose ! Trois ! Deux ! Un ! Vas-y !"
def en_mots(m, a, sr, _dits=sv.mots_dits):      # la transcription écrit parfois « 86 400 » : on remet les quatre mots
    r = []
    for o in _dits(m, a, sr):
        n = {"86400": "quatre-vingt-six mille quatre cents", "86": "quatre-vingt-six mille", "400": "quatre cents"}.get(re.sub(r"\D", "", o[0]))
        if n: l = n.split(); r += [(w, o[1] + (o[2] - o[1]) * k / len(l), o[1] + (o[2] - o[1]) * (k + 1) / len(l)) for k, w in enumerate(l)]
        else: r.append(o)
    return r
sv.mots_dits = en_mots
# silence avant chaque phrase ; silence exact avant certains mots ; petit silence ajouté là où deux phrases s'enchaînent
BASE = [.12, .34, .60, .36, .44, .40, .46, .38, .36, .42, .36, 1.30, .60, .95, .42, .34, .62, .34]
VIDES = {}
SUSPEND, LENTEUR, DEDANS = {}, {}, {i: {0: .34, 1: .30, 11: .50, 12: .40, 13: .30, 16: .36, 17: .26}.get(i, .24) for i in range(18)}; CHOIX, AUTRES = {0: 2, 2: 3, 4: 1, 6: 4, 9: 2, 11: 2, 13: 2, 16: 4}, {1: 1, 5: 3}      # la meilleure prise de chaque idée ; quelques phrases viennent d'une autre
def rythme():
    d = os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "assets", "temps"); L, a, sr = ry.ouvre(d); vides = {}; precise(L, a, sr)
    for k, v in VIDES.items():                             # deux phrases enchaînées sans respirer : on n'invente pas de silence
        try: ry.resserre(L, a, sr, DEDANS, {k: v}); vides[k] = v
        except AssertionError as e: print(e)
    m = ry.ralentis(ry.resserre(L, a, sr, DEDANS, vides), LENTEUR, sr)
    for (i, k), v in SUSPEND.items(): m[i] = ry.suspend(m[i], k, v, sr)
    l, piste, t = ry.place(L, m, BASE, sr); ry.ecrit(d, l, piste, t, sr)
if __name__ == "__main__":
    os.makedirs(os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "assets", "temps"), exist_ok=True)
    if sys.argv[1] == "--noter": sv.noter(sys.argv[2:])
    else: monte(sys.argv[1], sys.argv[1] + "/montee.wav", GROUPES, CHOIX, {0: .9, 1: .9, 11: .85, 12: .85}, AUTRES); sv.caler(sys.argv[1] + "/montee.wav", None, "temps"); print("-----"); rythme()
