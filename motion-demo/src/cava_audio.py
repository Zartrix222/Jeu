"""Bande-son de « Lâche le décor ! » : une petite musique de fête foraine toute douce, puis un disque qu'on raye, et la musique de l'utilisateur. Un vrai silence quand les bras lâchent. Outils : sons_film.py."""
from sons_film import *
f = Film("cava", 2101); X = f.X; f.bruitages(); D = lambda a, b, m, sinon: m if X[m] - X[a] < 5 else sinon
air_ = [(0, 79), (1, 84), (2, 88), (3, 84), (4, 81), (5, 86), (6, 89), (7, 86), (8, 83), (9, 86), (10, 91), (12, 88)]; main = [(0, 48), (1, 64), (2, 67), (4, 53), (5, 65), (6, 69), (8, 55), (9, 65), (10, 71), (12, 48)]
f.douce(piano, air_, main, .02, X["arr"], .80, coupe=True, balance=.10, bas=vibra); f.douce(piano, air_, main, X["ca2"] + .05, X["mais"] + .2, .80, balance=.10, bas=vibra)
f.musique(X["arr"], X["et1"] + .10, "derr" if X["derr"] - X["arr"] < 5 else "arr", .82, .01, .15); f.bat(X["derr"] + .16, X["derr"] + .16, X["et1"] - .05)
f.musique(X["et1"], X["au"] + .10, "toi", .74, .15, .12); f.retient(X["et1"], X["toi"], .58); f.musique(X["au"], X["angl"] + .10, D("au", "angl", "v2", "v1"), .80, .05, .15); f.bat(X["v1"], X["v1"], X["soir0"] - .05, .8)
f.musique(X["angl"], X["joue"] + .10, D("angl", "joue", "sem", "qz"), .76, .10, .12); f.retient(X["angl"], X["qz"], .58); f.musique(X["joue"], X["alors"] + .10, D("joue", "alors", "derr2", "piece"), .84, .03, .15); f.bat(X["piece"], X["piece"], X["alors"] - .05)
f.musique(X["alors"], X["soir"], D("alors", "soir", "encore", "souris"), .80, .12, .04); f.retient(X["alors"], X["t1b"], .60)
f.musique(X["faib0"], X["al2"] + .10, D("faib0", "al2", "lourd", "faible"), .84, .01, .20); f.bat(X["faib0"], X["faib0"], X["al2"] - .1); f.musique(X["al2"], X["pasd"] + .10, D("al2", "pasd", "seule", "pers3"), .76, .15, .30); f.retient(X["al2"], X["pers3"], .60)
f.musique(X["pasd"], X["etsi"] + .10, D("pasd", "etsi", "non", "pasd"), .62, .20, .15); f.musique(X["etsi"], X["lache"] + .05, D("etsi", "lache", "fois", "cv"), .76, .12, .10); f.retient(X["etsi"], X["dem"], .60)
f.musique(X["lache"], X["ca2"] + .05, "decor2", .84, .03, .25); f.bat(X["decor2"] + .20, X["decor2"] + .20, X["ca2"] - .10)
f.musique(X["mais"], f.DUR - .02, "deux", .84, .20, .12); f.bat(X["deux"], X["deux"], f.DUR - .9, .95)
f.devant(.36, "arr", "derr", "decor", "piece", "encore", "faible", "lourd", "seule", "fois", "decor2", "deux"); f.devant(.5, "regarde", "toi", "bras", "qz", "cinq", "derr2", "t1b", "souris", "trop", "deuxb", "rep2", "df", "lache2", "non2"); f.devant(.6, "rep", "v1", "v2", "v3", "sem", "vrai", "pers", "pers3", "non", "moment", "cv", "ca2"); f.salle_(("soir", X["faib0"] - .1))
f.mixe()
