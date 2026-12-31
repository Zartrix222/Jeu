"""Voix du film « bulle » (« Casse la bulle ! ») : la solitude, ce n'est pas être sans personne, c'est être chacun dans sa bulle de verre. Voix 3, celle de voix_defaut.py.
Usage : python prise_higgs.py film <dossier Higgs> bulle <prises> 1 2 3   (puis on choisit les prises : CHOIX)
        ACCENT=<dossier wav2vec2 français> python bulle_voix.py <prises>"""
import sys
# « *mot » : dit, mais pas dans les sous-titres ; « _mot » : dans les sous-titres, avalé par la voix
DIRE = ["Trois cents amis ! Waouh ! Trop populaire !",
        "Et ce soir, t'es avec qui ?",
        "Personne. Trois cents amis, et personne.",
        "La solitude, c'est pas être sans personne. C'est être dans une bulle.",
        "Dans le métro, une bulle. En cours, une bulle. Même à table, une bulle.",
        "Dans le monde, une personne sur six se sent seule. Et chacune croit qu'elle est la seule.",
        "Vous êtes seuls ensemble ! À un mètre les uns des autres !",
        "Des chercheurs ont demandé à des gens de parler à un inconnu, dans le train. Tout le monde imaginait le pire. Ils ont passé un meilleur trajet que les autres.",
        "Mais toi, tu te tais. Tu baisses les yeux. Tu montes le son.",
        "Et la bulle devient du verre.",
        "Casse-la ! Il suffit d'un mot !",
        "Bonjour. Une question. Un sourire. C'est tout bête, et ça marche.",
        "Pas cent personnes. Une. Et demain, la même.",
        "Et si c'est trop dur tout seul, dis-le à quelqu'un. C'est pas une honte. C'est une porte.",
        "Trois cents amis ?",
        "Non. Deux ! Mais des vrais !"]
GROUPES = [(0, 0, "doux"), (1, 1, "cri"), (2, 2, "grave"), (3, 3, "posé"), (4, 4, "moqueur"), (5, 5, "posé"), (6, 6, "cri"), (7, 7, "posé"), (8, 8, "grave"), (9, 9, "grave"), (10, 10, "cri"), (11, 11, "élan"), (12, 12, "posé"), (13, 13, "grave"), (14, 14, "doux"), (15, 15, "élan")]
CHOIX = {0: 2, 1: 2, 2: 2, 3: 1, 4: 1, 5: 4, 6: 4, 7: 4, 8: 1, 9: 2, 10: 1, 11: 4, 12: 4, 13: 3, 14: 1, 15: 4}
ECARTS = {0: .05, 1: .18, 2: .62, 3: .60, 4: .60, 5: .66, 6: .60, 7: .66, 8: .70, 9: .85, 10: 1.30, 11: .62, 12: .58, 13: .72, 14: .85, 15: .50}
FORCES = {0: -1, 14: -1.5}
SERRE = {(0, 3): .08, (0, 4): .06}   # (ligne, mot)
RESPIRE = {None: (.40, .10), 0: (.10, 0), 1: (.12, .04), 14: (.30, .20)}   # (après une phrase, après une virgule)
if __name__ == "__main__": import voix_defaut; voix_defaut.monte(sys.argv[1], sys.modules["__main__"], "bulle")
