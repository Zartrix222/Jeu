"""Voix du film « argent » (« Ferme les robinets ! ») : un compte en banque plein de robinets que d’autres ont ouverts. Voix 3, celle de voix_defaut.py.
Usage : python prise_higgs.py film <dossier Higgs> argent <prises> 1 2 3   (puis on choisit les prises : CHOIX)
        ACCENT=<dossier wav2vec2 français> python argent_voix.py <prises>"""
import sys
# « *mot » : dit, mais pas dans les sous-titres ; « _mot » : dans les sous-titres, avalé par la voix
DIRE = ["Fais-toi plaisir. Tu le mérites.",
        "Ça, c'est la phrase qui te vide les poches !",
        "Le premier du mois, t'es riche. Le dix, t'es à sec.",
        "Et tu te dis que t'es nul avec l'argent.",
        "Faux ! Y a des robinets ouverts. Et c'est pas toi qui les as ouverts !",
        "Le premier : neuf euros quatre-vingt-dix-neuf. Tu lis neuf. Tu payes dix.",
        "Le deuxième : en quatre fois. Ça fait pas mal. Alors t'en prends quatre !",
        "Le troisième : l'abonnement que t'as oublié. Lui, il t'a pas oublié.",
        "Et le pire, c'est le bip. Tu poses ta carte, et tu sens rien.",
        "Des chercheurs ont mis des places de match aux enchères. Ceux qui payaient par carte ont proposé deux fois plus.",
        "Deux fois plus ! Pour le même match !",
        "Ton argent, c'est pas des chiffres. C'est tes heures. C'est ta vie.",
        "Alors ferme les robinets !",
        "Ce soir, t'ouvres ton compte. Tu coupes trois abonnements. Et avant d'acheter, t'attends un jour.",
        "Si demain t'en veux encore, prends-le. Sinon, t'as gagné.",
        "Fais-toi plaisir.",
        "Garde ton argent !"]
GROUPES = [(0, 0, "doux"), (1, 1, "cri"), (2, 2, "posé"), (3, 3, "grave"), (4, 4, "cri"), (5, 5, "posé"), (6, 6, "moqueur"), (7, 7, "moqueur"), (8, 8, "grave"), (9, 9, "posé"), (10, 10, "cri"), (11, 11, "grave"), (12, 12, "cri"), (13, 13, "élan"), (14, 14, "posé"), (15, 15, "doux"), (16, 16, "élan")]
CHOIX = {}      # la meilleure prise de chaque passage
if __name__ == "__main__": import voix_defaut; voix_defaut.monte(sys.argv[1], sys.modules["__main__"], "argent")
