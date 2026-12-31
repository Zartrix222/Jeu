"""Voix du film « gentil » (« Garde ta part ! ») : trop gentil, c'est un gâteau dont tout le monde prend une part. À la fin, il reste des miettes. Voix 3, celle de voix_defaut.py.
Usage : python prise_higgs.py film <dossier Higgs> gentil <prises> 1 2 3   (puis on choisit les prises : CHOIX)
        ACCENT=<dossier wav2vec2 français> python gentil_voix.py <prises>"""
import sys
# « *mot » : dit, mais pas dans les sous-titres ; « _mot » : dans les sous-titres, avalé par la voix
DIRE = ["Tu m'aides ? Oui ! Tu restes ? Oui !",
        "Stop ! Regarde ton assiette !",
        "Y a plus rien. T'as tout donné.",
        "On te dit que t'es gentil. Mais toi, t'es vidé.",
        "Le déménagement, c'est toi. Les heures en plus, c'est toi. Et le jour où t'as besoin d'aide, y a plus personne.",
        "C'est pas de la gentillesse ! C'est la peur de dire non !",
        "Des chercheurs ont posé la question. Trois personnes sur quatre ont déjà accepté une invitation à contrecœur.",
        "Et tu sais quoi ? Quand tu refuses, l'autre t'en veut bien moins que tu crois.",
        "Mais toi, tu dis oui. Encore oui. Toujours oui.",
        "Et un matin, il reste des miettes.",
        "Dire non, c'est pas être méchant ! C'est garder une part !",
        "Commence petit. Non, pas ce soir. Non, pas cette fois.",
        "Pas d'excuse. Pas de roman. Non, c'est une phrase complète.",
        "Ceux qui t'aiment vont rester. Ceux qui partent aimaient juste le gâteau.",
        "Tu m'aides ?",
        "Oui. Mais d'abord, ma part !"]
GROUPES = [(0, 0, "doux"), (1, 1, "cri"), (2, 2, "grave"), (3, 3, "posé"), (4, 4, "moqueur"), (5, 5, "cri"), (6, 6, "posé"), (7, 7, "élan"), (8, 8, "grave"), (9, 9, "grave"), (10, 10, "cri"), (11, 11, "élan"), (12, 12, "posé"), (13, 13, "grave"), (14, 14, "doux"), (15, 15, "élan")]
CHOIX = {0: 4, 1: 2, 2: 4, 3: 3, 4: 3, 5: 1, 6: 2, 7: 2, 8: 4, 9: 4, 10: 2, 11: 1, 12: 1, 13: 1, 14: 4, 15: 4}
ECARTS = {0: .05, 1: .24, 2: .62, 3: .60, 4: .62, 5: .66, 6: .66, 7: .58, 8: .70, 9: .85, 10: 1.30, 11: .62, 12: .58, 13: .66, 14: .85, 15: .50}
FORCES = {0: -1, 14: -1.5}
SERRE = {(0, 2): .15, (0, 3): .28, (0, 5): .15}   # (ligne, mot)
RESPIRE = {None: (.40, .10), 0: (.10, 0), 1: (.12, .04), 10: (.40, 0), 14: (.30, .20)}   # (après une phrase, après une virgule)
if __name__ == "__main__": import voix_defaut; voix_defaut.monte(sys.argv[1], sys.modules["__main__"], "gentil")
