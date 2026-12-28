"""Voix du film « batterie » (« Recharge ! »).
Usage : python prise_vox.py film <VoxCPM2> batterie ../assets/voix/homme_crie.wav <prises> 1 2 3 4   (puis on choisit les prises : CHOIX)
        ACCENT=<dossier wav2vec2 français> python batterie_voix.py <prises>"""
import os, re, sys
import rythme as ry, scroll_voix as sv
from alignement import monte, precise
sv.SCRIPT = ["Attention. Batterie faible. Il te reste trois pour cent.", "Dans cinq secondes, tout va s'éteindre.", "Mais non, pas ton téléphone ! Toi ! C'est toi qui es à trois pour cent !", "Ton téléphone, dès qu'il clignote, tu paniques, tu cours, tu le branches direct !",
             "Et toi ? Ça fait des mois que tu clignotes ! Et tu fais quoi ? Un café !", "Des chercheurs ont fait le test. Six heures au lit par nuit, pas plus, pendant deux semaines.", "À la fin, leur cerveau tournait comme après une nuit blanche !", "Et le pire ? Ils s'en rendaient même pas compte !",
             "T'arrives plus à te lever, t'arrives plus à te concentrer, tu t'énerves pour rien !", "Mais t'es pas nul ! T'es pas fainéant ! T'es vide !", "Même une fusée, sans carburant, elle décolle pas !", "Dormir, c'est pas perdre du temps ! C'est faire le plein !",
             "Écoute-moi. C'était quand, la dernière fois que tu t'es réveillé en pleine forme ?", "Tu cherches, hein ? Voilà. T'as ta réponse.",
             "Alors ce soir, lâche ce téléphone !", "Éteins tout ! Couche-toi ! Recharge !", "Dix ! Cinquante ! Cent pour cent !", "Et demain, tu te lèves, et tu vas tout casser !"]
R_ = "voix éraillée et puissante, débit rapide, chaque mot bien articulé"
GROUPES = [(0, 1, "Homme calme et grave, voix d'alerte officielle, posée, très proche du micro, inquiétante"), (2, 3, f"Il explose d'un coup, il crie, moqueur et furieux, en face de quelqu'un, {R_}"), (4, 4, f"Il crie, moqueur, il se moque d'un ami qui exagère, scandalisé à la fin, {R_}"),
           (5, 7, f"Il raconte une histoire incroyable en criant, scandalisé à la fin, {R_}"), (8, 9, f"Entraîneur de boxe, il crie une évidence, il secoue quelqu'un qu'il aime bien, {R_}"), (10, 11, f"Il crie une évidence, exaspéré, à bout de patience, {R_}"),
           (12, 13, "Il ne crie plus : voix basse, sincère et intense, très proche du micro, touché"), (14, 16, "Il hurle des ordres, épique, la tension monte à chaque mot, il encourage quelqu'un de toutes ses forces, chaque mot bien articulé"), (17, 17, "Il crie de joie, épique et ému, victoire, voix éraillée et puissante, chaque mot bien articulé et bien détaché")]
VX = os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "assets", "voix"); STYLE = ""; IDEES = [g[0] for g in GROUPES]; REFS = {0: VX + "/homme_pose.wav", 12: VX + "/homme_pose.wav"}      # les phrases posées partent de la même voix, sans cri
sv.AVANT = [.3] + [.4] * 17; sv.CHIFFRES.update({"100": "cent"})
sv.INDICE = "Batterie faible. Il te reste trois pour cent. Dans cinq secondes. Dès qu'il clignote. Un café ! Six heures au lit par nuit, pas plus. Une nuit blanche. Fainéant. Dix ! Cinquante ! Cent pour cent !"
def en_mots(m, a, sr, _dits=sv.mots_dits):      # la transcription écrit parfois « 100 % » : on remet les trois mots
    r = []
    for o in _dits(m, a, sr):
        g = re.match(r"\W*(\d+)\s*%", o[0])
        if g: r += [(w, o[1] + (o[2] - o[1]) * k / 3, o[1] + (o[2] - o[1]) * (k + 1) / 3) for k, w in enumerate((g[1], "pour", "cent"))]
        else: r.append(o)
    return r
sv.mots_dits = en_mots
# silence avant chaque phrase ; silence exact avant certains mots ; petit silence ajouté là où deux phrases s'enchaînent
BASE = [.12, .30, .56, .40, .42, .46, .36, .40, .42, .36, .44, .36, 1.25, .70, .95, .36, .60, .50]
VIDES = {}
SUSPEND, LENTEUR, DEDANS = {}, {}, {i: {0: .36, 1: .30, 12: .46, 13: .42, 15: .32, 16: .34}.get(i, .24) for i in range(18)}; CHOIX, AUTRES = {0: 4, 2: 2, 4: 3, 5: 2, 8: 3, 10: 3, 12: 2, 14: 3, 17: 3}, {7: 1, 11: 1}      # la meilleure prise de chaque idée ; quelques phrases viennent d'une autre
def rythme():
    d = os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "assets", "batterie"); L, a, sr = ry.ouvre(d); vides = {}; precise(L, a, sr)
    for k, v in VIDES.items():                             # deux phrases enchaînées sans respirer : on n'invente pas de silence
        try: ry.resserre(L, a, sr, DEDANS, {k: v}); vides[k] = v
        except AssertionError as e: print(e)
    m = ry.ralentis(ry.resserre(L, a, sr, DEDANS, vides), LENTEUR, sr)
    for (i, k), v in SUSPEND.items(): m[i] = ry.suspend(m[i], k, v, sr)
    l, piste, t = ry.place(L, m, BASE, sr); ry.ecrit(d, l, piste, t, sr)
if __name__ == "__main__":
    os.makedirs(os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "assets", "batterie"), exist_ok=True)
    if sys.argv[1] == "--noter": sv.noter(sys.argv[2:])
    else: monte(sys.argv[1], sys.argv[1] + "/montee.wav", GROUPES, CHOIX, {0: .9, 1: .9, 12: .85, 13: .85}, AUTRES); sv.caler(sys.argv[1] + "/montee.wav", None, "batterie"); print("-----"); rythme()
