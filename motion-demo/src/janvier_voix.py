"""Voix du film « janvier » (« Je commence ! ») : les bonnes résolutions. « Cette année, je change » : la même phrase, le même canapé, chaque année. On change un seul mot. Voix 3, celle de voix_defaut.py.
Usage : python prise_higgs.py film <dossier Higgs> janvier <prises> 1 2 3   (puis on choisit les prises : CHOIX)
        ACCENT=<dossier wav2vec2 français> python janvier_voix.py <prises>"""
import sys
# « *mot » : dit, mais pas dans les sous-titres ; « _mot » : dans les sous-titres, avalé par la voix
DIRE = ["Trois, deux, un. Cette année, je change !",
        "T'as dit pareil l'an dernier !",
        "Le premier janvier, tu cours. Le dix, tu marches. Le vingt, t'es au fond du canapé.",
        "C'est pas toi, le problème ! C'est ta phrase !",
        "J'arrête le sucre. J'arrête le téléphone. J'arrête de remettre à demain.",
        "Que des interdits. T'as construit ta propre prison.",
        "Des chercheurs ont suivi mille personnes pendant un an. Celles qui disaient je commence ont mieux tenu que celles qui disaient j'arrête.",
        "Alors change un mot ! Je commence !",
        "Parce que sinon, tu sais où tu seras, l'an prochain ?",
        "Ici. Même canapé. Même phrase. Un an de moins.",
        "Non ! Pas cette fois !",
        "Une seule chose. Minuscule. Et tu commences ce soir, pas lundi !",
        "Dix minutes. Une page. Un tour du quartier.",
        "Et le jour où tu rates, t'as pas perdu l'année. T'as perdu un jour.",
        "Trois, deux, un.",
        "Cette année, je commence !"]
GROUPES = [(0, 0, "doux"), (1, 1, "cri"), (2, 2, "moqueur"), (3, 3, "cri"), (4, 4, "moqueur"), (5, 5, "grave"), (6, 6, "posé"), (7, 7, "cri"), (8, 8, "grave"), (9, 9, "grave"), (10, 10, "cri"), (11, 11, "élan"), (12, 12, "posé"), (13, 13, "grave"), (14, 14, "doux"), (15, 15, "élan")]
CHOIX = {0: 4, 1: 3, 2: 1, 3: 1, 4: 4, 5: 1, 6: 3, 7: 2, 8: 2, 9: 2, 10: 1, 11: 3, 12: 4, 13: 3, 14: 4, 15: 2}      # la meilleure prise de chaque passage
ECARTS = {0: .05, 1: .24, 2: .62, 3: .60, 4: .62, 5: .66, 6: .66, 7: .58, 8: .70, 9: .80, 10: 1.30, 11: .60, 12: .55, 13: .66, 14: .85, 15: .55}      # silence avant chaque passage ; le plus long : après « un an de moins »
FORCES = {0: -1, 14: -1.5}
SERRE = {(0, 1): .10, (0, 2): .10, (0, 3): .12, (0, 5): .06}                            # faux début serré
RESPIRE = {None: (.40, .10), 0: (.10, 0), 1: (.12, .04), 3: (.40, 0), 14: (.30, .20)}
if __name__ == "__main__": import voix_defaut; voix_defaut.monte(sys.argv[1], sys.modules["__main__"], "janvier")
