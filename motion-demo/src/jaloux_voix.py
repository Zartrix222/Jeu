"""Voix du film « jaloux » (« Arrête de le nourrir ! ») : la jalousie est un petit monstre vert, tout mignon au début. Chaque fois qu'on fouille, on le nourrit. Voix 3, celle de voix_defaut.py.
Usage : python prise_higgs.py film <dossier Higgs> jaloux <prises> 1 2 3   (puis on choisit les prises : CHOIX)
        ACCENT=<dossier wav2vec2 français> python jaloux_voix.py <prises>"""
import sys
# « *mot » : dit, mais pas dans les sous-titres ; « _mot » : dans les sous-titres, avalé par la voix
DIRE = ["Un peu jaloux ? Oh, c'est mignon ! C'est de l'amour !",
        "Non ! Regarde ce qu'il mange !",
        "Au début, il est tout petit. Il demande juste : c'était qui ?",
        "Alors tu regardes ses photos. Puis ses likes. Puis son téléphone, pendant sa douche.",
        "Et plus tu cherches, plus il grossit !",
        "Des chercheurs ont interrogé trois cents étudiants. La jalousie pousse à surveiller. Et surveiller rend encore plus jaloux.",
        "T'as rien trouvé ? Tu cherches encore. T'as trouvé un cœur ? T'en dors plus.",
        "C'est pas de l'amour ! C'est de la peur !",
        "La peur d'être remplacé. La peur de pas être assez.",
        "Et un jour, y a plus de place pour l'autre.",
        "Arrête de le nourrir !",
        "Pose le téléphone. Respire. Et dis la vraie phrase.",
        "Pas : t'étais avec qui ? Juste : j'ai peur de te perdre.",
        "Et si c'est l'autre qui te surveille, c'est pas mignon non plus. T'as le droit de partir.",
        "Un peu jaloux ?",
        "Ouais. Mais maintenant, c'est moi qui tiens la laisse !"]
GROUPES = [(0, 0, "doux"), (1, 1, "cri"), (2, 2, "posé"), (3, 3, "moqueur"), (4, 4, "cri"), (5, 5, "posé"), (6, 6, "grave"), (7, 7, "cri"), (8, 8, "grave"), (9, 9, "grave"), (10, 10, "cri"), (11, 11, "élan"), (12, 12, "grave"), (13, 13, "posé"), (14, 14, "doux"), (15, 15, "élan")]
CHOIX = {0: 4, 1: 4, 2: 3, 3: 3, 4: 3, 5: 4, 6: 2, 7: 1, 8: 2, 9: 2, 10: 5, 11: 4, 12: 1, 13: 4, 14: 4, 15: 2}
ECARTS = {0: .05, 1: .20, 2: .62, 3: .60, 4: .50, 5: .66, 6: .66, 7: .58, 8: .62, 9: .85, 10: 1.30, 11: .62, 12: .60, 13: .70, 14: .85, 15: .50}
FORCES = {0: -1, 14: -1.5}
SERRE = {(0, 3): .10, (0, 6): .10}   # (ligne, mot)
RESPIRE = {None: (.40, .10), 0: (.10, 0), 1: (.12, .04), 14: (.30, .20)}   # (après une phrase, après une virgule)
if __name__ == "__main__": import voix_defaut; voix_defaut.monte(sys.argv[1], sys.modules["__main__"], "jaloux")
