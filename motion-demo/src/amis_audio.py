"""Bande-son de « Regarde leurs yeux ! » : une petite musique de fête, puis un disque qu'on raye, et la musique de l'utilisateur. Un vrai silence pour « Et toi ? ». Outils : sons_film.py."""
from sons_film import *
f = Film("amis", 2030); X = f.X; f.bruitages()
f.douce(vibra, [(0, 83), (1, 87), (2, 90), (3, 87), (4, 88), (5, 92), (6, 90), (8, 87), (9, 83), (10, 85), (12, 83)], [(0, 59), (2, 66), (4, 64), (6, 68), (8, 66), (10, 70), (12, 59)], .02, X["reg"], .85, coupe=True)
f.douce(vibra, [(0, 83), (1, 87), (2, 90), (3, 87), (4, 88)], [(0, 59), (2, 66), (4, 64)], X["nouv"] + .05, X["rac2"] + .5, .75)
f.musique(X["reg"], X["pas"] + .20, "yeux", .82, .01, .20); f.bat(X["yeux"], X["yeux"], X["on"] - .05); f.retient(X["on"], X["tombes"], .66)
f.musique(X["quand"], X["cherch"] + .05, "gag2" if X["gag2"] - X["quand"] < 5 else "spect", .80, .30, .12); f.retient(X["quand"], X["spect"], .60); f.bat(X["gag2"], X["gag2"], X["cherch"] - .05)
f.musique(X["cherch"], X["alors"] + .05, "bonnes" if X["bonnes"] - X["cherch"] < 5 else "mauvais", .78, .20, .12); f.retient(X["cherch"], X["reac"], .55)
f.musique(X["alors"], X["lache"] + .05, "test", .82, .03, .15); f.bat(X["test"], X["test"], X["annonce"] - .05); f.retient(X["annonce"], X["souf"], .62); f.retient(X["souf"], X["vole"], .72); f.bat(X["test"], X["mieux"], X["lache"] - .05, .9)
f.musique(X["lache"], X["ettoi"], "rac" if X["rac"] - X["lache"] < 5 else "lache2", .80, .20, .05); f.retient(X["lache"], X["rac"], .55); f.bat(X["rac"], X["rac"], X["garde"] - .05, .8)
f.musique(X["arr"], X["nouv"] + .10, "autres", .84, .02, .20); f.bat(X["autres"], X["autres"], X["cent"] - .05); f.retient(X["cent"], X["seule2"], .60)
f.musique(X["vasy"], f.DUR - .02, "rac2", .84, .05, .12); f.bat(X["rac2"], X["rac2"], f.DUR - .9, .95)
f.devant(.36, "yeux", "gag2", "mieux", "rac", "autres", "perd", "rac2"); f.devant(.5, "tombes", "spect", "bonnes", "fier", "durer", "gardes", "allume", "seule2", "vrai2"); f.devant(.6, "vrai", "mauvais", "test", "vole2", "cent2"); f.salle_(("ettoi", X["arr"] - .1))
f.mixe()
