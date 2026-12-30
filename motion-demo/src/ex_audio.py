"""Bande-son de « Écris la tienne ! » : une boîte à musique du soir, puis un disque qu'on raye, et la musique de l'utilisateur. Un vrai silence pour « une vue ». Outils : sons_film.py."""
from sons_film import *
f = Film("ex", 2031); X = f.X; f.bruitages()
air_ = [(0, 90), (2, 87), (3, 85), (4, 83), (6, 87), (8, 85), (9, 83), (10, 80), (12, 83)]; main = [(0, 59), (1, 66), (2, 71), (4, 64), (5, 71), (8, 66), (9, 70), (12, 59)]
f.douce(boite, air_, main, .02, X["parles"], .85, coupe=True, balance=0, bas=vibra); f.douce(boite, air_, main, X["juste"] + .05, X["cest"] + .4, .75, balance=0, bas=vibra)
f.musique(X["parles"], X["mal0"] + .10, "douz" if X["douz"] - X["parles"] < 5 else "parl2", .82, .01, .15); f.bat(X["douz"], X["douz"], X["trois"] - .05); f.retient(X["trois"], X["mal0"], .58)
f.musique(X["mal0"], X["ettoi"] + .05, "mal", .80, .10, .10); f.retient(X["cherch"], X["brul"], .52)
f.musique(X["ettoi"], X["pas"] + .10, "dessus" if X["dessus"] - X["ettoi"] < 5 else "ettoi", .82, .05, .20); f.bat(X["dessus"], X["dessus"], X["avec"] - .05); f.retient(X["avec"], X["zoom0"], .68)
f.musique(X["pas"], X["chaque"] + .10, "manque", .80, .15, .20); f.retient(X["pas"], X["manque"], .52); f.musique(X["chaque"], X["pend"] + .05, "jour1" if X["jour1"] - X["chaque"] < 5 else "lend", .80, .10, .10); f.retient(X["chaque"], X["jour1"], .60)
f.musique(X["pend"], X["sais"], "pause" if X["pause"] - X["pend"] < 5 else "tavie", .82, .05, .04); f.bat(X["pend"] + .05, X["pend"] + .05, X["pause"] - .1, .6)
f.musique(X["alors"], X["grat0"] + .15, "coupe", .84, .02, .25); f.bat(X["coupe"], X["coupe"], X["haine0"] - .05); f.retient(X["haine0"], X["pans"], .54); f.musique(X["grat0"], X["unmat"] + .10, "tiens" if X["tiens"] - X["grat0"] < 5 else "arr0", .78, .25, .15); f.retient(X["grat0"], X["tiens"], .55)
f.musique(X["unmat"], X["juste"] + .10, "pense" if X["pense"] - X["unmat"] < 5 else "reveil", .82, .10, .25); f.retient(X["unmat"], X["pense"], .62); f.bat(X["pense"], X["pense"], X["juste"] - .1)
f.musique(X["mais"], f.DUR - .02, "cest", .84, .05, .12); f.bat(X["cest"], X["cest"], f.DUR - .9, .95)
f.devant(.36, "parl2", "douz", "mal", "brul", "pause", "coupe", "maint", "cest", "tienne"); f.devant(.5, "sans", "vrai", "dessus", "soirs", "reflet", "manque", "jour1", "masq", "bloq", "pans", "tiens", "pense"); f.devant(.6, "matin", "scan", "qui", "ou", "zoom", "amour", "dose", "haine", "grat", "arr", "reveil"); f.salle_(("sais", X["alors"] - .1))
f.mixe()
