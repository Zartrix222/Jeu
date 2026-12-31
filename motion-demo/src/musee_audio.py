"""Bande-son de « Remplis un cadre ! » : une petite musique de musée, puis la musique de l'utilisateur. Un vrai silence pour le seul visiteur. Outils : sons_film.py."""
from sons_film import *
f = Film("musee", 2749); X = f.X; f.bruitages(); D = lambda a, b, m, sinon: m if X[m] - X[a] < 5 else sinon
air_ = [(0, 72), (1, 76), (2, 79), (4, 81), (5, 79), (6, 77), (7, 76), (8, 74), (9, 77), (10, 79), (12, 84)]; main = [(0, 48), (1, 64), (2, 67), (4, 53), (5, 65), (6, 57), (8, 55), (9, 62), (10, 65), (12, 48)]
f.douce(piano, air_, main, .02, X["att"], .82, coupe=True, balance=.08, bas=vibra); f.douce(piano, air_, main, X["r2"] + .05, X["enc"] + .2, .82, balance=.08, bas=vibra)
f.musique(X["att"], X["ici"] + .10, "vides", .82, .01, .15); f.bat(X["vides"], X["vides"], X["ici"] - .05); f.musique(X["ici"], X["tas"] + .10, D("ici", "tas", "jam2", "jam1"), .70, .12, .12); f.retient(X["ici"], X["jam1"], .56)
f.musique(X["tas"], X["d0"] + .10, D("tas", "d0", "pret", "temps"), .76, .08, .15); f.bat(X["plus"], X["plus"], X["d0"] - .05, .75); f.musique(X["d0"], X["des"] + .10, D("d0", "des", "pas", "d0"), .84, .01, .15); f.bat(X["pas"], X["pas"], X["des"] - .05)
f.musique(X["des"], X["pasd"] + .10, D("des", "pasd", "trois", "gens"), .70, .12, .12); f.retient(X["des"], X["trois"], .55); f.musique(X["pasd"], X["ech"] + .10, D("pasd", "ech", "reve", "un6"), .74, .10, .15)
f.musique(X["ech"], X["soir"] + .10, D("ech", "soir", "cica", "ech"), .84, .01, .15); f.bat(X["cica"], X["cica"], X["soir"] - .05); f.musique(X["soir"], X["et9"], D("soir", "et9", "ferme", "etei"), .68, .15, .04); f.retient(X["soir"], X["etei"], .56)
f.musique(X["il"], X["choi"] + .10, D("il", "choi", "pinc", "ouv"), .84, .01, .20); f.bat(X["ouv"], X["ouv"], X["choi"] - .05); f.musique(X["choi"], X["moche0"] + .10, D("choi", "moche0", "trait", "seul2"), .74, .10, .15); f.retient(X["choi"], X["seul2"], .56)
f.musique(X["moche0"], X["dans"] + .10, D("moche0", "dans", "parf1", "moche"), .78, .08, .15); f.bat(X["parf1"], X["parf1"], X["dans"] - .05, .8); f.musique(X["dans"], X["r2"] + .05, D("dans", "r2", "tabl", "peur"), .72, .12, .12); f.retient(X["dans"], X["peur"], .56)
f.musique(X["enc"], f.DUR - .02, "frais", .84, .20, .12); f.bat(X["frais"], X["frais"], f.DUR - .9, .95)
f.devant(.36, "att", "vides", "pas", "date", "cica", "reste", "acc", "ouv", "pinc", "frais"); f.devant(.5, "voy", "jam1", "met", "jam2", "plus", "pret", "regr", "trois", "dev", "jam6", "ech", "vide7", "etei", "ferme", "seul", "seul2", "prem", "trait", "parf1", "parf2", "peur"); f.devant(.6, "vie", "admir", "temps", "qu", "etre", "cad", "moche", "rate", "vide12", "oub", "tabl", "sera", "r2", "vie2", "atte", "enc"); f.salle_(("et9", X["il"] - .1))
f.mixe()
