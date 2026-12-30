"""Voix du film « troupeau » (« Sors du troupeau ! ») : une berceuse de moutons, et le quatrième, c'est toi. Voix 3, celle de voix_defaut.py.
Usage : python prise_higgs.py film <dossier Higgs> troupeau <prises> 1 2 3   (puis on choisit les prises : CHOIX)
        ACCENT=<dossier wav2vec2 français> python troupeau_voix.py <prises>"""
import sys
# « *mot » : dit, mais pas dans les sous-titres ; « _mot » : dans les sous-titres, avalé par la voix
DIRE = ["Un mouton. Deux moutons. Trois moutons.", "Et le quatrième, c'est toi !", "C'est une histoire vraie. En Turquie, un mouton saute d'une falaise.", "Derrière lui, mille cinq cents moutons ont sauté aussi !",
        "Pourquoi ? Parce que celui de devant l'a fait.", "Ça te fait rire ? Mais toi aussi, tu suis !", "Tes études, tes fringues, tes rêves : c'est toi qui choisis ? Ou c'est les autres ?",
        "Un chercheur a montré des traits à des étudiants. La réponse était évidente.", "Mais tous les autres répondaient faux, exprès ! Et trois sur quatre ont répété la bêtise, au moins une fois !", "Beaucoup voyaient la vérité. Ils voulaient juste pas être tout seuls.",
        "Alors il a refait le test, avec une seule personne qui disait la vérité.", "Une seule ! Et presque plus personne a suivi !", "Alors arrête de suivre ! Arrête-toi !",
        "T'auras peur. Tu seras tout seul. Pendant trois secondes.", "Et après ? Retourne-toi.", "Un mouton. Deux moutons. Trois moutons.", "Et cette fois, le premier, c'est toi !"]
GROUPES = [(0, 0, "doux"), (1, 1, "cri"), (2, 2, "posé"), (3, 3, "élan"), (4, 4, "grave"), (5, 5, "moqueur"), (6, 6, "colère"), (7, 7, "posé"), (8, 8, "colère"), (9, 9, "grave"), (10, 10, "posé"), (11, 11, "élan"), (12, 12, "cri"), (13, 13, "grave"), (14, 14, "posé"), (15, 15, "doux"), (16, 16, "élan")]
if __name__ == "__main__": import voix_defaut; voix_defaut.monte(sys.argv[1], sys.modules["__main__"], "troupeau")
