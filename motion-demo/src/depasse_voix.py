"""Voix du film « depasse » (« Dépasse-toi ! ») : une voix vive qui change d'émotion à chaque passage, avec un vrai silence après chaque phrase.
Usage : CFG=2 PAS=20 python prise_vox.py film <VoxCPM2> depasse ../assets/voix/homme_vif.wav <prises> 1 2 3   (puis on choisit les prises : CHOIX)
        ACCENT=<dossier wav2vec2 français> python depasse_voix.py <prises>"""
import json, os, sys
import soundfile as sf
# « *mot » : dit, mais pas dans les sous-titres ; « _mot » : dans les sous-titres, avalé par la voix
DIRE = ["Voici comment avoir une vie parfaite. Et ça prend dix secondes.", "Tu souris, tu mets un filtre, et tu postes.", "Mais non ! C'est pas une vie, *ça. C'est une vitrine !", "Et toi, tu regardes ça dans ton lit, à minuit, et tu te trouves nul.",
        "*Attends, regarde ce canard. Tranquille, il glisse.", "Maintenant, regarde en dessous : il pédale comme un fou !", "*Et les autres, c'est pareil !", "Des chercheurs ont vérifié. Même chez tes amis, tu vois pas les galères.",
        "Sa voiture ? Louée. Ses abdos ? Dessinés ! Leur couple ? Ils font la tête !", "Et toi, tu compares ton brouillon à leur affiche.", "En plus, à force de regarder à côté, boum !", "Regarde devant ! C'est ta route. C'est ta course !",
        "Écoute-moi. _Il y a un an, t'étais où ?", "Des trucs qui te faisaient peur, aujourd'hui, tu les fais. Et ça, tu l'as même pas vu.", "Voilà ton seul adversaire. Toi. Hier.", "Alors pose ce téléphone, lève la tête, et cours !", "Trois ! Deux ! Un !", "Vas-y ! Dépasse-toi !"]
GROUPES = [(0, 1, "Vendeur de rêve tout sourire, il s'émerveille, voix légère et chantante, débit tranquille"),
           (2, 2, "Il explose, scandalisé, il crie de colère, il détache chaque phrase"),
           (3, 3, "Il baisse la voix, touché, il comprend son ami, un peu triste, il prend son temps"),
           (4, 5, "Amusé, complice, il raconte, puis il s'exclame, stupéfait, il articule bien"),
           (6, 7, "Sidéré, il vient de comprendre, puis sérieux, il insiste sur chaque mot"),
           (8, 8, "Moqueur, sourire en coin, il pose la question, il laisse attendre, et il balance la réponse, amusé"),
           (9, 9, "En colère et déçu, la voix qui tremble, il insiste"),
           (10, 11, "Il se moque, il prend son temps, puis il secoue son ami, plein d'espoir et de force, il articule bien"),
           (12, 13, "Ému, sincère, il baisse la voix, il parle lentement, il laisse un silence après chaque phrase"),
           (14, 14, "Grave, lent, solennel, il marque un silence avant chaque mot"),
           (15, 15, "Il supplie avec rage, la voix monte à chaque ordre, il finit par crier"),
           (16, 17, "Il compte fort et clair, comme un entraîneur au départ d'une course, puis il crie de joie, plein d'espoir")]
STYLE = ""; CHOIX = {0: 2, 2: 2, 3: 7, 4: 4, 6: 2, 8: 5, 9: 2, 10: 4, 12: 7, 14: 1, 15: 2, 16: 9}      # la meilleure prise de chaque passage
ECARTS = {0: .30, 2: .55, 3: .75, 4: .80, 6: .75, 8: .80, 9: .85, 10: .75, 12: 1.35, 14: 1.05, 15: .95, 16: .85}      # silence avant chaque passage
RESPIRE = (.50, .10)      # silence minimum après une phrase, après une virgule
FORCES = {0: 0, 2: 1.5, 3: -3, 4: 0, 6: 0, 8: 1.5, 9: .5, 10: .8, 12: -3.5, 14: -1, 15: 1, 16: 2}      # volume de chaque passage, en dB : il baisse la voix quand il est touché, il la monte quand il s'emporte
# le temps de voir : (ligne, mot) -> secondes ajoutées avant ce mot
PAUSES = {(13, 10): .75, (16, 1): .30, (16, 2): .30, (17, 0): .30, (17, 1): 1.20}
if __name__ == "__main__":
    import voix_vraie as vv; d = os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "assets", "depasse"); L, x, sr = vv.assemble(sys.argv[1], DIRE, GROUPES, CHOIX, ECARTS, PAUSES, respire=RESPIRE, forces=FORCES, maxi=1.1, coupe=110, air=os.path.join(d, "..", "voix", "souffles.wav"))
    sf.write(d + "/voix.wav", x, sr); json.dump(L, open(d + "/voix.json", "w"), ensure_ascii=False, indent=1); open(d + "/voix.js", "w").write("window.VOIX = " + json.dumps(L, ensure_ascii=False) + ";\n")
    for l in L: print(f"{l['t']:6.2f} {l['dur']:5.2f}  " + " ".join(f"{w}@{a:.2f}" for w, a, _ in l["mots"]))
