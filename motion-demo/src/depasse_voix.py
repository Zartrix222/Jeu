"""Voix du film « depasse » (« Dépasse-toi ! ») : quelqu'un qui parle à un ami, pas un comédien qui crie.
Usage : CFG=1.8 PAS=24 python prise_vox.py film <VoxCPM2> depasse ../assets/voix/homme_vrai.wav <prises> 1 2 3   (puis on choisit les prises : CHOIX)
        ACCENT=<dossier wav2vec2 français> python depasse_voix.py <prises>"""
import json, os, sys
import soundfile as sf
# « *mot » : dit, mais pas dans les sous-titres ; « _mot » : dans les sous-titres, avalé par la voix
DIRE = ["Voici comment avoir une vie parfaite. Et ça prend dix secondes.", "Tu souris, tu mets un filtre, et tu postes.", "Mais non ! C'est pas une vie, *ça. C'est une vitrine !", "Et toi, tu regardes ça dans ton lit, à minuit, et tu te trouves nul.",
        "*Attends, regarde ce canard. Tranquille, il glisse.", "Maintenant, regarde en dessous : il pédale comme un fou !", "*Et les autres, c'est pareil !", "Des chercheurs ont vérifié. Même chez tes amis, tu vois pas les galères.",
        "Sa voiture ? Louée. Ses abdos ? Dessinés ! Leur couple ? Ils font la tête !", "Et toi, tu compares ton brouillon à leur affiche.", "En plus, à force de regarder à côté, boum !", "Regarde devant ! C'est ta route. C'est ta course !",
        "Écoute-moi. _Il y a un an, t'étais où ?", "Des trucs qui te faisaient peur, aujourd'hui, tu les fais. Et ça, tu l'as même pas vu.", "Voilà ton seul adversaire. Toi. Hier.", "Alors pose ce téléphone, lève la tête, et cours !", "Trois ! Deux ! Un !", "Vas-y ! Dépasse-toi !"]
GROUPES = [(0, 1, "Homme détendu, il parle à la caméra comme à un ami, sourire en coin, ton posé et naturel"),
           (2, 5, "Il s'emballe d'un coup, il secoue un ami, moqueur, spontané, puis amusé en racontant, puis stupéfait, comme dans une vraie conversation, on l'entend respirer"),
           (6, 9, "Il s'indigne avec le sourire, il démonte les mensonges un par un, il ralentit et il accélère, naturel, comme entre amis, on l'entend respirer"),
           (10, 11, "Moqueur, puis motivant, il parle à un ami, il prend son temps, il articule bien, il appuie sur les mots importants, voix pleine, naturel"),
           (12, 13, "Voix basse et douce, tout près du micro, sincère, touché, débit lent, il laisse des silences, il articule bien, il respire entre les phrases"),
           (14, 17, "Intense, il encourage un ami de tout son coeur, essoufflé, la voix monte peu à peu, il finit par crier de joie, éraillé, vrai")]
STYLE = ""; CHOIX = {0: 2, 2: 1, 6: 1, 10: 5, 12: 7, 14: 1}      # la meilleure prise de chaque passage
ECARTS = {0: .30, 2: .62, 6: .50, 10: .55, 12: 1.30, 14: .95}      # silence avant chaque passage
# le temps de voir : (ligne, mot) -> secondes ajoutées avant ce mot, le reste du rythme est celui de la prise
PAUSES = {(3, 0): .30, (4, 0): .30, (5, 0): .30, (7, 0): .10, (8, 0): .35, (8, 2): .08, (8, 3): .28, (8, 6): .30, (9, 0): .30, (11, 0): .15, (13, 0): .40, (13, 10): .85, (15, 0): .25, (16, 0): .45, (16, 1): .30, (16, 2): .33, (17, 0): .28, (17, 1): 1.35}
SERRE, GAINS = {}, {0: .9, 12: .72}
if __name__ == "__main__":
    import voix_vraie as vv; d = os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "assets", "depasse"); L, x, sr = vv.assemble(sys.argv[1], DIRE, GROUPES, CHOIX, ECARTS, PAUSES, SERRE, GAINS)
    sf.write(d + "/voix.wav", x, sr); json.dump(L, open(d + "/voix.json", "w"), ensure_ascii=False, indent=1); open(d + "/voix.js", "w").write("window.VOIX = " + json.dumps(L, ensure_ascii=False) + ";\n")
    for l in L: print(f"{l['t']:6.2f} {l['dur']:5.2f}  " + " ".join(f"{w}@{a:.2f}" for w, a, _ in l["mots"]))
