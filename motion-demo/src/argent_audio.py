"""Bande-son de « Ferme les robinets ! » : une musique de magasin toute douce, puis un disque qu'on raye, et la musique de l'utilisateur. Un vrai silence pour « tes heures, ta vie ». Outils : sons_film.py."""
from sons_film import *
f = Film("argent", 2032); X = f.X; f.bruitages()
air_ = [(0, 87), (1, 90), (3, 88), (4, 87), (5, 83), (7, 85), (8, 87), (10, 80), (11, 83), (12, 85)]; main = [(0, 59), (1, 66), (2, 71), (3, 66), (4, 64), (5, 68), (6, 71), (7, 68), (8, 66), (9, 70), (10, 73), (11, 70), (12, 59)]
f.douce(vibra, air_, main, .02, X["ca"], .85, coupe=True, balance=.16); f.douce(vibra, air_, main, X["fais"] + .05, X["garde"] + .3, .75, balance=.16)
f.musique(X["ca"], X["dis"] + .10, "vide", .82, .01, .15); f.bat(X["vide"], X["vide"], X["prem"] - .05); f.retient(X["prem"], X["dix0"], .70)
f.musique(X["dis"], X["faux"] + .02, "nul" if X["nul"] - X["dis"] < 5 else "dis", .72, .20, .05); f.retient(X["dis"], X["faux"], .50)
f.musique(X["faux"], X["un"] + .05, "rob" if X["rob"] - X["faux"] < 5 else "ya", .84, .01, .10); f.bat(X["rob"], X["rob"], X["un"] - .05)
f.musique(X["un"], X["deux"] + .05, "dix2" if X["dix2"] - X["un"] < 5 else "neuf2", .80, .05, .10); f.retient(X["un"], X["dix2"], .62)
f.musique(X["deux"], X["trois"] + .05, "quatre2" if X["quatre2"] - X["deux"] < 5 else "fois", .80, .05, .10); f.retient(X["deux"], X["alors4"], .66); f.musique(X["trois"], X["pire"] + .10, "oub2" if X["oub2"] - X["trois"] < 5 else "oub", .80, .05, .15); f.retient(X["trois"], X["lui"], .62)
f.musique(X["pire"], X["cherch"] + .10, "bip" if X["bip"] - X["pire"] < 5 else "pire", .74, .15, .15); f.retient(X["pire"], X["cherch"], .55)
f.musique(X["cherch"], X["ton"], "enc", .84, .10, .04) if X["enc"] - X["cherch"] < 5 else (f.musique(X["cherch"], X["fp"] + .05, "ench", .76, .15, .10), f.musique(X["fp"], X["ton"], "enc", .84, .05, .04)); f.retient(X["cherch"], X["fp"], .52); f.bat(X["enc"], X["enc"], X["ton"] - .05)
f.musique(X["alors"], X["avant"] + .10, "ferme", .84, .02, .15); f.bat(X["ferme"], X["ferme"], X["avant"] - .05); f.retient(X["soir"], X["coupes"], .62)
f.musique(X["avant"], X["fais"] + .10, "gagne" if X["gagne"] - X["avant"] < 5 else "jour" if X["jour"] - X["avant"] < 5 else "ach", .80, .15, .25); f.retient(X["avant"], X["gagne"], .56)
f.musique(X["garde"] - .35, f.DUR - .02, "arg", .84, .10, .12); f.bat(X["arg"], X["arg"], f.DUR - .9, .95)
f.devant(.36, "vide", "faux", "dix2", "quatre2", "enc", "ferme", "garde"); f.devant(.5, "poches", "sec", "rob", "pastoi", "oub2", "bip", "rien", "fp2", "match2", "gagne", "rob2"); f.devant(.6, "riche", "nul", "neuf", "fois", "mal", "oub", "coupes", "jour", "prends"); f.salle_(("ton", X["alors"] - .1))
f.mixe()
