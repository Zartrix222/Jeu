"""Voix du film « ex » (« Écris la tienne ! ») : « juste une story », et c’est une brûlure qu’on rallume tous les soirs. Voix 3, celle de voix_defaut.py.
Usage : python prise_higgs.py film <dossier Higgs> ex <prises> 1 2 3   (puis on choisit les prises : CHOIX)
        ACCENT=<dossier wav2vec2 français> python ex_voix.py <prises>"""
import sys
# « *mot » : dit, mais pas dans les sous-titres ; « _mot » : dans les sous-titres, avalé par la voix
DIRE = ["Juste une story. Une seule, et je dors.",
        "Tu parles ! T'en es à la douzième !",
        "Trois heures du matin. Ton ex sourit. Sans toi.",
        "Et ça te fait mal. Pour de vrai.",
        "Des chercheurs ont mis des gens largués dans un scanner, avec la photo de leur ex. Leur cerveau a réagi comme pour une brûlure.",
        "Et toi, tu remets la main dessus. Tous les soirs !",
        "Tu regardes avec qui. Tu regardes où. Tu zoomes sur un reflet !",
        "C'est pas de l'amour. C'est du manque.",
        "Chaque story, c'est une petite dose. Et le lendemain, tu repars au jour un.",
        "Pendant ce temps-là, ta vie à toi, elle est en pause !",
        "Et tu sais ce que t'es, pour cette story ? Une vue.",
        "Alors coupe ! Tu masques. Tu bloques. Maintenant !",
        "C'est pas de la haine. C'est un pansement.",
        "Ça va gratter. Tu vas vouloir l'arracher. Tiens bon.",
        "Et un matin, tu vas te réveiller, et t'y auras même pas pensé !",
        "Juste une story.",
        "Mais cette fois, c'est la tienne !"]
GROUPES = [(0, 0, "doux"), (1, 1, "cri"), (2, 2, "posé"), (3, 3, "grave"), (4, 4, "posé"), (5, 5, "colère"), (6, 6, "moqueur"), (7, 7, "grave"), (8, 8, "posé"), (9, 9, "colère"), (10, 10, "grave"), (11, 11, "cri"), (12, 12, "grave"), (13, 13, "posé"), (14, 14, "élan"), (15, 15, "doux"), (16, 16, "élan")]
CHOIX = {0: 2, 1: 1, 2: 4, 3: 4, 4: 1, 5: 2, 6: 1, 7: 1, 8: 2, 9: 1, 10: 1, 11: 3, 12: 1, 13: 2, 14: 2, 15: 1, 16: 3}      # la meilleure prise de chaque passage
ECARTS = {0: .05, 1: .22, 2: .80, 3: .55, 4: .85, 5: .65, 6: .60, 7: .95, 8: .80, 9: .60, 10: .90, 11: 1.45, 12: .85, 13: .80, 14: .80, 15: 1.05, 16: .50}
SERRE = {(0, 3): .22, (0, 5): .08}      # le faux début reste court
FORCES = {0: -1, 15: -1.5}      # doux, mais on doit l’entendre sur un téléphone
RESPIRE = {None: (.40, .10), 0: (.10, 0), 1: (.12, .04), 14: (.40, 0)}      # « et un matin, tu vas te réveiller » se dit d’un seul souffle
if __name__ == "__main__": import voix_defaut; voix_defaut.monte(sys.argv[1], sys.modules["__main__"], "ex")
