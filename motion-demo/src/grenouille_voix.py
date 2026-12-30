"""Voix du film « grenouille » (« Bouge avant que ça bouille ! ») : un bain bien chaud qui est une casserole. Voix 3, celle de voix_defaut.py.
Usage : python prise_higgs.py film <dossier Higgs> grenouille <prises> 1 2 3   (puis on choisit les prises : CHOIX)
        ACCENT=<dossier wav2vec2 français> python grenouille_voix.py <prises>"""
import sys
# « *mot » : dit, mais pas dans les sous-titres ; « _mot » : dans les sous-titres, avalé par la voix
DIRE = ["Elle est bonne, l'eau. On est bien.", "Sauf que t'es dans une casserole !", "Tu connais l'histoire de la grenouille ? On la met dans l'eau froide. On chauffe, tout doucement.", "Elle bouge pas. Et elle cuit.",
        "Eh ben c'est faux ! Une vraie grenouille, quand ça chauffe, elle se barre !", "En mille huit cent soixante-neuf, un chercheur a essayé. Une seule est restée dans l'eau.", "Celle à qui il avait enlevé le cerveau.",
        "Toi, t'en as un, de cerveau. Et tu restes !", "Ce boulot qui te vide. Ces potes qui te rabaissent. Ce canapé, tous les soirs !", "Chaque jour, un degré de plus. Et chaque jour, tu dis : ça va, c'est supportable.",
        "C'est exactement comme ça qu'on cuit.", "Personne viendra éteindre le feu.", "Alors attends pas que ça bouille ! Bouge !", "Un message. Un CV. Un non ! Un seul pas, et t'es dehors !",
        "Dehors, t'auras froid. Tu vas douter. C'est normal.", "T'avais juste oublié l'air frais.", "Elle est bonne, l'eau.", "Parce que celle-là, c'est toi qui l'as choisie !"]
GROUPES = [(0, 0, "doux"), (1, 1, "cri"), (2, 2, "posé"), (3, 3, "grave"), (4, 4, "cri"), (5, 5, "posé"), (6, 6, "grave"), (7, 7, "moqueur"), (8, 8, "colère"), (9, 9, "posé"), (10, 10, "grave"), (11, 11, "grave"), (12, 12, "cri"), (13, 13, "élan"), (14, 14, "grave"), (15, 15, "posé"), (16, 16, "doux"), (17, 17, "élan")]
CHOIX = {0: 5, 1: 6, 2: 1, 3: 2, 4: 5, 5: 4, 6: 2, 7: 3, 8: 6, 9: 5, 10: 2, 11: 2, 12: 2, 13: 2, 14: 2, 15: 1, 16: 3, 17: 4}      # la meilleure prise de chaque passage
ECARTS = {0: .05, 1: .22, 2: .85, 3: .50, 4: .55, 5: .70, 6: .95, 7: .85, 8: .50, 9: .80, 10: .75, 11: 1.60, 12: 1.00, 13: .55, 14: .90, 15: 1.00, 16: .90, 17: .55}
SERRE = {(0, 3): .12, (0, 4): .30}      # le faux début reste court
FORCES = {0: -1, 16: -1.5}      # le bain reste doux, mais on doit l’entendre sur un téléphone
RESPIRE = {None: (.40, .10), 0: (.10, 0), 1: (.10, .04), 9: (.40, 0)}      # « et chaque jour, tu dis » se dit d’un seul souffle
if __name__ == "__main__": import voix_defaut; voix_defaut.monte(sys.argv[1], sys.modules["__main__"], "grenouille")
