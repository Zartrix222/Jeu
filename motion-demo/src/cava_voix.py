"""Voix du film « cava » (« Lâche le décor ! ») : « ça va », c'est un grand panneau en couleurs. La caméra passe derrière : quelqu'un le tient à bout de bras. Voix 3, celle de voix_defaut.py.
Usage : python prise_higgs.py film <dossier Higgs> cava <prises> 1 2 3   (puis on choisit les prises : CHOIX)
        ACCENT=<dossier wav2vec2 français> python cava_voix.py <prises>"""
import sys
# « *mot » : dit, mais pas dans les sous-titres ; « _mot » : dans les sous-titres, avalé par la voix
DIRE = ["Ça va ? Ouais, ça va ! Et toi ?",
        "Arrête ! Regarde derrière !",
        "Ça va, c'est pas une réponse. C'est un décor.",
        "Et derrière, y a toi. Qui tiens tout, à bout de bras.",
        "Au boulot, ça va. À ta mère, ça va. Et le soir, devant le miroir, ça va.",
        "Des Anglais ont compté. Quatorze ça va par semaine. Et moins d'une personne sur cinq le pense vraiment.",
        "On joue tous la même pièce ! Et personne regarde derrière !",
        "Alors tu tiens. Tu souris. Tu tiens encore.",
        "Et un soir, tes bras lâchent.",
        "C'est pas toi qui es faible ! C'est trop lourd pour deux bras !",
        "Alors choisis une personne. Une seule. Et change la réponse.",
        "Pas un discours. Juste : non. Pas trop, en ce moment.",
        "Et si c'est l'autre qui te dit ça va, demande-lui deux fois.",
        "Lâche le décor !",
        "Ça va ?",
        "Non. Mais maintenant, on est deux !"]
GROUPES = [(0, 0, "doux"), (1, 1, "cri"), (2, 2, "posé"), (3, 3, "grave"), (4, 4, "moqueur"), (5, 5, "posé"), (6, 6, "cri"), (7, 7, "grave"), (8, 8, "grave"), (9, 9, "cri"), (10, 10, "élan"), (11, 11, "posé"), (12, 12, "posé"), (13, 13, "cri"), (14, 14, "doux"), (15, 15, "élan")]
CHOIX = {0: 1, 1: 1, 2: 2, 3: 1, 4: 1, 5: 4, 6: 2, 7: 4, 8: 4, 9: 2, 10: 1, 11: 2, 12: 4, 13: 3, 14: 4, 15: 2}      # la meilleure prise de chaque passage
ECARTS = {0: .05, 1: .24, 2: .62, 3: .60, 4: .62, 5: .66, 6: .55, 7: .70, 8: .80, 9: 1.30, 10: .62, 11: .60, 12: .58, 13: .62, 14: .85, 15: .60}      # silence avant chaque passage ; le plus long : après « tes bras lâchent »
FORCES = {0: -1, 14: -1.5}
SERRE = {(0, 1): .12, (0, 2): .04, (0, 4): .12}                            # faux début serré
RESPIRE = {None: (.40, .10), 0: (.10, 0), 1: (.14, .04)}
if __name__ == "__main__": import voix_defaut; voix_defaut.monte(sys.argv[1], sys.modules["__main__"], "cava")
