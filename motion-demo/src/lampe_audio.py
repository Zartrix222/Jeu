"""Bande-son de « T'as pas rêvé ! » : une musique de salon toute douce, puis un disque qu'on raye, et la musique de l'utilisateur. Un vrai silence pour « sans même savoir de quoi ». Outils : sons_film.py."""
from sons_film import *
f = Film("lampe", 2033); X = f.X; f.bruitages()
air_ = [(0, 83), (2, 87), (3, 85), (4, 80), (6, 83), (7, 85), (8, 78), (10, 80), (12, 83)]; main = [(0, 52), (1, 64), (2, 68), (3, 71), (4, 57), (5, 64), (6, 69), (8, 59), (9, 66), (10, 71), (12, 52)]
f.douce(piano, air_, main, .02, X["je"], .85, coupe=True, balance=.10, bas=vibra); f.douce(piano, air_, main, X["reg"] + .05, X["all"] + .3, .80, balance=.10, bas=vibra)
f.musique(X["je"], X["rien"] + .10, "baisse", .82, .01, .15); f.bat(X["baisse"], X["baisse"], X["rien"] - .05)
f.musique(X["rien"], X["cest"] + .05, "voix" if X["voix"] - X["rien"] < 5 else "vu", .74, .15, .10); f.retient(X["ou"], X["voix"], .58); f.musique(X["cest"], X["mille"] + .15, "manip", .82, .05, .20); f.bat(X["manip"], X["manip"], X["mille"] - .05)
f.musique(X["mille"], X["f1"] + .05, "piece" if X["piece"] - X["mille"] < 5 else "mille", .70, .20, .10); f.retient(X["mille"], X["bai2"], .52)
f.musique(X["f1"], X["une"] + .05, "f3b" if X["f3b"] - X["f1"] < 5 else "f2b", .84, .03, .10); f.bat(X["f1b"], X["f1b"], X["une"] - .05)
f.musique(X["une"], X["debut"] + .10, "meth" if X["meth"] - X["une"] < 5 else "tous", .80, .10, .15); f.retient(X["une"], X["meth"], .60); f.musique(X["debut"], X["jour"], "toi" if X["toi"] - X["debut"] < 5 else "autre", .76, .15, .04); f.retient(X["debut"], X["toi"], .56)
f.musique(X["stop"], X["et"] + .10, "dingue", .84, .01, .20); f.bat(X["stop"], X["stop"], X["alors"] - .1); f.retient(X["alors"], X["ecris"], .60); f.bat(X["date"], X["date"], X["et"] - .1, .7)
f.musique(X["et"], X["rep"] + .05, "lampe" if X["lampe"] - X["et"] < 5 else "dehors", .76, .20, .10); f.retient(X["et"], X["aussi"], .58); f.musique(X["rep"], X["reg"] + .10, "inter", .84, .03, .25); f.bat(X["inter"] + .32, X["inter"] + .32, X["reg"] - .15)
f.musique(X["etc"], f.DUR - .02, "vrai", .84, .15, .12); f.bat(X["vrai"], X["vrai"], f.DUR - .9, .95)
f.devant(.36, "mentir", "baisse", "manip", "f3b", "meth", "stop", "vu4", "inter", "vrai"); f.devant(.5, "voix", "bai2", "inv", "f1b", "f2b", "toi", "dingue", "ecris", "aussi", "yeux", "all"); f.devant(.6, "vu", "cru", "piece", "disp", "jours", "autre", "date", "mots", "blanc", "dehors", "lampe"); f.salle_(("jour", X["stop"] - .1))
f.mixe()
