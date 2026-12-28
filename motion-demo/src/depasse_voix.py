"""Voix du film « depasse » (« Dépasse-toi ! »).
Usage : python prise_vox.py film <VoxCPM2> depasse ../assets/voix/homme_crie.wav <prises> 1 2 3 4   (puis on choisit les prises : CHOIX)
        ACCENT=<dossier wav2vec2 français> python depasse_voix.py <prises>"""
import os, re, sys
import rythme as ry, scroll_voix as sv
from alignement import monte, precise
sv.SCRIPT = ["Voici comment avoir une vie parfaite. Et ça prend dix secondes.", "Tu souris, tu mets un filtre, et tu postes.", "Mais non ! C'est pas une vie ! C'est une vitrine !", "Et toi, tu regardes ça dans ton lit, à minuit, et tu te trouves nul !",
             "Regarde ce canard ! Tranquille ! Il glisse !", "Maintenant, regarde en dessous ! Il pédale comme un fou !", "Les autres, c'est pareil !", "Des chercheurs ont vérifié ! Même chez tes amis, tu vois pas les galères !",
             "Sa voiture ? Louée ! Ses abdos ? Dessinés ! Leur couple ? Ils font la tête !", "Et toi, tu compares ton brouillon à leur affiche !", "En plus, à force de regarder à côté, boum !", "Regarde devant ! C'est ta route ! C'est ta course !",
             "Écoute-moi. Il y a un an, t'étais où ?", "Des trucs qui te faisaient peur, aujourd'hui, tu les fais. Et ça, tu l'as même pas vu.", "Voilà ton seul adversaire ! Toi ! Hier !", "Alors pose ce téléphone ! Lève la tête ! Et cours !", "Trois ! Deux ! Un !", "Vas-y ! Dépasse-toi !"]
R_ = "voix éraillée et puissante, débit rapide, chaque mot bien articulé"
GROUPES = [(0, 1, "Homme calme et chaleureux, voix de publicité, posée, rassurante, très proche du micro, sourire dans la voix"), (2, 3, f"Il explose d'un coup, il crie, moqueur et furieux, en face de quelqu'un, {R_}"), (4, 5, f"Il commente une course en criant, d'abord admiratif, puis stupéfait par ce qu'il découvre, {R_}"),
           (6, 7, f"Il crie, révolté et enthousiaste, il révèle un secret à tout le monde, {R_}"), (8, 9, f"Il crie, moqueur, il démasque des tricheurs un par un, puis il s'énerve, chaque phrase bien détachée, {R_}"), (10, 11, f"Il crie, moqueur, puis il hurle des ordres, épique, l'énergie monte à chaque phrase, {R_}"),
           (12, 13, "Il ne crie plus : voix basse, sincère et intense, très proche du micro, touché"), (14, 15, "Il hurle des ordres, épique, la tension monte à chaque mot, il encourage quelqu'un de toutes ses forces, chaque mot bien articulé"),
           (16, 17, "Il hurle un compte à rebours avant un départ de course, puis il explose de joie, il hurle de toutes ses forces, voix éraillée et puissante, chaque mot bien détaché")]
VX = os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "assets", "voix"); STYLE = ""; IDEES = [g[0] for g in GROUPES]; REFS = {0: VX + "/homme_pose.wav", 12: VX + "/homme_pose.wav"}      # les phrases posées partent de la même voix, sans cri
sv.AVANT = [.3] + [.4] * 17; sv.CHIFFRES.update({"10": "dix", "1": "un"})
sv.INDICE = "Voici comment avoir une vie parfaite. Et ça prend dix secondes. Tu mets un filtre et tu postes. C'est une vitrine ! Regarde ce canard ! Il pédale comme un fou ! Les galères. Louée ! Ses abdos ? Dessinés ! Ton brouillon, leur affiche. Boum ! Il y a un an. Ton seul adversaire ! Trois ! Deux ! Un ! Vas-y ! Dépasse-toi !"
# silence avant chaque phrase ; silence exact avant certains mots ; petit silence ajouté là où deux phrases s'enchaînent
BASE = [.12, .34, .90, .40, .44, .34, .42, .36, .44, .42, .40, .42, 1.30, .60, .95, .44, .60, .36]
VIDES = {(0, 6): .34, (2, 2): .30, (8, 2): .24}      # le temps de voir chaque gag, et le plongeon
SUSPEND, LENTEUR, DEDANS = {(5, 4): .16, (8, 3): .34, (8, 6): .36, (10, 8): .14, (11, 2): .24, (11, 5): .20, (12, 1): .20, (13, 10): 1.05, (17, 1): 1.40}, {}, {i: {0: .30, 1: .28, 12: .45, 13: .34, 16: .36, 17: .30}.get(i, .24) for i in range(18)}; CHOIX, AUTRES = {0: 2, 2: 1, 4: 2, 6: 3, 8: 2, 10: 2, 12: 3, 14: 3, 16: 2}, {3: 2, 13: 2}      # la meilleure prise de chaque idée ; quelques phrases viennent d'une autre
def rythme():
    d = os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "assets", "depasse"); L, a, sr = ry.ouvre(d); vides = {}; precise(L, a, sr)
    for k, v in VIDES.items():                             # deux phrases enchaînées sans respirer : on n'invente pas de silence
        try: ry.resserre(L, a, sr, DEDANS, {k: v}); vides[k] = v
        except AssertionError as e: print(e)
    m = ry.ralentis(ry.resserre(L, a, sr, DEDANS, vides), LENTEUR, sr)
    for (i, k), v in SUSPEND.items(): m[i] = ry.suspend(m[i], k, v, sr)
    l, piste, t = ry.place(L, m, BASE, sr); ry.ecrit(d, l, piste, t, sr)
if __name__ == "__main__":
    os.makedirs(os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "assets", "depasse"), exist_ok=True)
    if sys.argv[1] == "--noter": sv.noter(sys.argv[2:])
    else: monte(sys.argv[1], sys.argv[1] + "/montee.wav", GROUPES, CHOIX, {0: .9, 1: .9, 12: .85, 13: .85}, AUTRES); sv.caler(sys.argv[1] + "/montee.wav", None, "depasse"); print("-----"); rythme()
