"""Bande-son de « Garde ta part ! » : une petite musique de goûter toute douce, puis un disque qu'on raye, et la musique de l'utilisateur. Un vrai silence devant les miettes. Outils : sons_film.py."""
from sons_film import *
f = Film("gentil", 2311); X = f.X; f.bruitages(); D = lambda a, b, m, sinon: m if X[m] - X[a] < 5 else sinon
air_ = [(0, 72), (1, 76), (2, 79), (3, 81), (4, 79), (6, 77), (7, 76), (8, 74), (9, 77), (10, 79), (12, 76)]; main = [(0, 48), (1, 60), (2, 64), (4, 53), (5, 60), (6, 65), (8, 55), (9, 62), (10, 65), (12, 48)]
f.douce(piano, air_, main, .02, X["stop"], .82, coupe=True, balance=.10, bas=vibra); f.douce(piano, air_, main, X["a2"] + .05, X["dab"] + .2, .82, balance=.10, bas=vibra)
f.musique(X["stop"], X["ya"] + .10, "ass", .82, .01, .15); f.bat(X["ass"], X["ass"], X["ya"] - .05); f.musique(X["ya"], X["on"] + .10, D("ya", "on", "donne", "rien"), .72, .12, .12); f.retient(X["ya"], X["rien"], .58)
f.musique(X["on"], X["dem"] + .10, D("on", "dem", "vide", "gent"), .78, .06, .15); f.musique(X["dem"], X["cp"] + .10, D("dem", "cp", "pers", "toi2"), .80, .05, .15); f.bat(X["toi1"], X["toi1"], X["etj"] - .05, .8)
f.musique(X["cp"], X["ch"] + .10, D("cp", "ch", "non5", "peur"), .84, .01, .15); f.bat(X["peur"], X["peur"], X["ch"] - .05); f.musique(X["ch"], X["et7"] + .08, D("ch", "et7", "accep", "trois"), .72, .12, .10); f.retient(X["ch"], X["trois"], .56)
f.musique(X["et7"], X["ma"] + .10, D("et7", "ma", "moins", "lautre"), .80, .05, .15); f.bat(X["moins"], X["moins"], X["ma"] - .05, .85); f.musique(X["ma"], X["et9"], D("ma", "et9", "o3", "o2"), .76, .12, .04); f.retient(X["ma"], X["o1"], .58)
f.musique(X["dire"], X["com"] + .10, "part", .84, .01, .20); f.bat(X["mech"], X["mech"], X["com"] - .05); f.musique(X["com"], X["exc0"] + .08, D("com", "exc0", "n2", "n1"), .76, .10, .12); f.bat(X["n1"], X["n1"], X["exc0"] - .05, .75)
f.musique(X["exc0"], X["ceux"] + .10, D("exc0", "ceux", "n3", "rom"), .78, .06, .15); f.musique(X["ceux"], X["a2"] + .05, D("ceux", "a2", "gat", "rester"), .72, .18, .12); f.retient(X["ceux"], X["rester"], .58)
f.musique(X["dab"], f.DUR - .02, "part2", .84, .20, .12); f.bat(X["part2"], X["part2"], f.DUR - .9, .95)
f.devant(.36, "stop", "ass", "vide", "toi2", "non5", "moins", "o3", "part", "n3", "gat", "part2"); f.devant(.5, "rien", "donne", "gent", "toi1", "pers", "gen", "peur", "contre", "mech", "n1", "n2", "compl", "rester"); f.devant(.6, "besoin", "trois", "quatre", "lautre", "o1", "o2", "exc", "rom", "phr", "a2", "oui3"); f.salle_(("et9", X["dire"] - .1))
f.mixe()
