"""Voix du film « depasse » (« Dépasse-toi ! ») : une vie parfaite vantée comme dans une publicité, puis un coach qui secoue, se moque et finit par relever. Voix 3, celle de voix_defaut.py.
Usage : python prise_higgs.py film <dossier Higgs> depasse <prises> 1 2 3 4   (puis on choisit les prises : CHOIX)
        ACCENT=<dossier wav2vec2 français> python depasse_voix.py <prises>"""
import sys
# « *mot » : dit, mais pas dans les sous-titres ; « _mot » : dans les sous-titres, avalé par la voix
DIRE = ["Voici comment avoir une vie parfaite. Et ça prend dix secondes.", "Tu souris, tu mets un filtre, et tu postes.", "Mais non ! C'est pas une vie, *ça. C'est une vitrine !", "Et toi, tu regardes ça dans ton lit, à minuit, et tu te trouves nul.",
        "*Attends, regarde ce canard. Tranquille, il glisse.", "Maintenant, regarde en dessous : il pédale comme un fou !", "*Et les autres, c'est pareil !", "Des chercheurs ont vérifié. Même chez tes amis, tu vois pas les galères.",
        "Sa voiture ? Louée. Ses abdos ? Dessinés ! Leur couple ? Ils font la tête !", "Et toi, tu compares ton brouillon à leur affiche.", "En plus, à force de regarder à côté, boum !", "Regarde devant ! C'est ta route. C'est ta course !",
        "Écoute-moi. _Il y a un an, t'étais où ?", "Des trucs qui te faisaient peur, aujourd'hui, tu les fais. Et ça, tu l'as même pas vu.", "Voilà ton seul adversaire. Toi. Hier.", "Alors pose ce téléphone, lève la tête, et cours !", "Trois ! Deux ! Un !", "Vas-y ! Dépasse-toi !"]
GROUPES = [(0, 1, "vendeur"), (2, 2, "cri"), (3, 3, "grave"), (4, 4, "moqueur"), (5, 5, "élan"), (6, 6, "moqueur"), (7, 7, "posé"), (8, 8, "moqueur"), (9, 9, "colère"), (10, 10, "moqueur"), (11, 11, "cri"), (12, 12, "posé"), (13, 13, "ému"), (14, 14, "posé"), (15, 15, "colère"), (16, 17, "cri")]
CHOIX = {0: 3, 2: 4, 3: 4, 4: 4, 5: 2, 6: 6, 7: 4, 8: 2, 9: 4, 10: 2, 11: 7, 12: 5, 13: 4, 14: 6, 15: 2, 16: 4}      # la meilleure prise de chaque passage
ECARTS = {0: .30, 2: .55, 3: .75, 4: .85, 5: .70, 6: .65, 7: .75, 8: .75, 9: .80, 10: .75, 11: 1.10, 12: 1.30, 13: .85, 14: 1.10, 15: .95, 16: .80}      # silence avant chaque passage : les étoiles après le poteau (11), tout qui se calme (12)
# le temps de voir : (ligne, mot) -> secondes ajoutées avant ce mot
PAUSES = {(10, 8): .20, (12, 1): .85, (13, 6): .25, (13, 10): .75, (14, 4): .80, (14, 5): .90, (16, 1): .30, (16, 2): .30, (17, 0): .35, (17, 1): 1.15}
if __name__ == "__main__": import voix_defaut; voix_defaut.monte(sys.argv[1], sys.modules["__main__"], "depasse")
