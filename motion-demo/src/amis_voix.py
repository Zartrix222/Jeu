"""Voix du film « amis » (« Regarde leurs yeux ! ») : tout le monde t’applaudit, puis on passe derrière les sourires. Voix 3, celle de voix_defaut.py.
Usage : python prise_higgs.py film <dossier Higgs> amis <prises> 1 2 3   (puis on choisit les prises : CHOIX)
        ACCENT=<dossier wav2vec2 français> python amis_voix.py <prises>"""
import sys
# « *mot » : dit, mais pas dans les sous-titres ; « _mot » : dans les sous-titres, avalé par la voix
DIRE = ["T'as une bonne nouvelle ? Tout le monde applaudit.",
        "Regarde mieux leurs yeux !",
        "On t'a dit : les vrais amis, c'est ceux qui restent quand tu tombes.",
        "C'est pas si simple. Quand tu tombes, y en a qui viennent pour le spectacle.",
        "Le vrai test, c'est quand tu gagnes !",
        "Des chercheurs ont suivi des couples. Le meilleur signe, c'était pas les mauvais jours. C'était la réaction aux bonnes nouvelles.",
        "Alors fais le test ! Annonce un truc qui te rend fier. Et regarde.",
        "Y a celui qui souffle dessus : fais gaffe, ça va pas durer.",
        "Celui qui s'en fout : ah ouais, cool.",
        "Celui qui te la vole : moi, j'ai fait mieux !",
        "Et y a celui qui lâche son téléphone, et qui dit : raconte !",
        "Celui-là, tu le gardes.",
        "Et toi ? La dernière fois qu'un pote a réussi, t'as fait quelle tête ?",
        "Arrête de souffler sur les autres ! Une flamme qui en allume une autre, elle perd rien !",
        "T'as pas besoin de cent personnes qui applaudissent. T'as besoin d'une seule, contente pour de vrai.",
        "T'as une bonne nouvelle ?",
        "Vas-y, raconte !"]
GROUPES = [(0, 0, "doux"), (1, 1, "cri"), (2, 2, "posé"), (3, 3, "grave"), (4, 4, "cri"), (5, 5, "posé"), (6, 6, "élan"), (7, 7, "moqueur"), (8, 8, "moqueur"), (9, 9, "colère"), (10, 10, "posé"), (11, 11, "grave"), (12, 12, "grave"), (13, 13, "cri"), (14, 14, "posé"), (15, 15, "doux"), (16, 16, "élan")]
CHOIX = {0: 2, 1: 1, 2: 4, 3: 1, 4: 3, 5: 2, 6: 2, 7: 3, 8: 2, 9: 3, 10: 3, 11: 1, 12: 1, 13: 2, 14: 3, 15: 4, 16: 3}      # la meilleure prise de chaque passage
ECARTS = {0: .05, 1: .22, 2: .85, 3: .50, 4: .75, 5: .80, 6: .85, 7: .80, 8: .50, 9: .50, 10: .80, 11: .80, 12: 1.25, 13: 1.10, 14: .85, 15: .95, 16: .50}
SERRE = {(0, 4): .25}      # le faux début reste court
FORCES = {0: -1, 15: -1.5}      # doux, mais on doit l’entendre sur un téléphone
RESPIRE = {None: (.40, .10), 0: (.10, 0), 1: (.10, .04)}
if __name__ == "__main__": import voix_defaut; voix_defaut.monte(sys.argv[1], sys.modules["__main__"], "amis")
