"""Voix du film « lampe » (« T'as pas rêvé ! ») : la voix ment au spectateur sur une lampe, puis montre comment on manipule. Voix 3, celle de voix_defaut.py.
Usage : python prise_higgs.py film <dossier Higgs> lampe <prises> 1 2 3   (puis on choisit les prises : CHOIX)
        ACCENT=<dossier wav2vec2 français> python lampe_voix.py <prises>"""
import sys
# « *mot » : dit, mais pas dans les sous-titres ; « _mot » : dans les sous-titres, avalé par la voix
DIRE = ["Regarde cette lampe. Elle bouge pas. Crois-moi.",
        "Je viens de te mentir ! Elle a baissé !",
        "T'as rien vu ? Ou t'as vu, et t'as cru ma voix ?",
        "C'est exactement comme ça qu'on te manipule.",
        "En mille neuf cent trente-huit, une pièce de théâtre raconte ça. La lumière baisse. Et le mari jure à sa femme qu'elle invente.",
        "J'ai jamais dit ça. T'es trop sensible. Tu te fais des films !",
        "Une fois, c'est une dispute. Tous les jours, c'est une méthode.",
        "Au début, tu doutes de l'autre. Après, tu doutes de toi.",
        "Et un jour, tu t'excuses. Sans même savoir de quoi.",
        "Stop ! T'es pas dingue ! T'as vu ce que t'as vu !",
        "Alors écris tout ! La date. Les mots. Noir sur blanc.",
        "Et montre-le à quelqu'un de dehors. Quelqu'un qui voit la lampe, lui aussi.",
        "Quelqu'un qui t'aime, il te fait pas douter de tes yeux.",
        "Reprends l'interrupteur !",
        "Regarde cette lampe.",
        "Elle est allumée. Et cette fois, c'est vrai !"]
GROUPES = [(0, 0, "doux"), (1, 1, "cri"), (2, 2, "posé"), (3, 3, "grave"), (4, 4, "posé"), (5, 5, "moqueur"), (6, 6, "grave"), (7, 7, "posé"), (8, 8, "grave"), (9, 9, "cri"), (10, 10, "élan"), (11, 11, "posé"), (12, 12, "grave"), (13, 13, "cri"), (14, 14, "doux"), (15, 15, "élan")]
CHOIX = {0: 4, 1: 2, 2: 3, 3: 2, 4: 4, 5: 3, 6: 1, 7: 3, 8: 2, 9: 3, 10: 2, 11: 4, 12: 3, 13: 1, 14: 3, 15: 4}      # la meilleure prise de chaque passage
ECARTS = {0: .05, 1: .25, 2: .75, 3: .85, 4: .85, 5: .85, 6: .80, 7: .75, 8: .80, 9: 1.45, 10: .75, 11: .75, 12: .85, 13: .80, 14: 1.00, 15: .55}
SERRE = {(0, 3): .16, (0, 6): .20}      # le faux début reste court
FORCES = {0: -1, 14: -1.5}      # doux, mais on doit l’entendre sur un téléphone
RESPIRE = {None: (.40, .10), 0: (.10, 0), 1: (.14, .04), 11: (.40, 0), 15: (.40, 0)}
if __name__ == "__main__": import voix_defaut; voix_defaut.monte(sys.argv[1], sys.modules["__main__"], "lampe")
