"""Bande-son de « Je commence ! » : un petit air de réveillon tout doux, puis un disque qu'on raye, et la musique de l'utilisateur. Un vrai silence pour « un an de moins ». Outils : sons_film.py."""
from sons_film import *
f = Film("janvier", 2207); X = f.X; f.bruitages(); D = lambda a, b, m, sinon: m if X[m] - X[a] < 5 else sinon
air_ = [(0, 76), (2, 79), (3, 84), (4, 83), (6, 79), (7, 76), (8, 77), (10, 81), (11, 84), (12, 79)]; main = [(0, 48), (1, 60), (2, 64), (3, 67), (4, 52), (5, 64), (6, 67), (8, 53), (9, 65), (10, 69), (12, 48)]
f.douce(piano, air_, main, .02, X["pareil"], .82, coupe=True, balance=.10, bas=vibra); f.douce(piano, air_, main, X["t3"] + .05, X["cette2"] + .2, .82, balance=.10, bas=vibra)
f.musique(X["pareil"], X["p1"] + .10, D("pareil", "p1", "dern", "pareil"), .82, .01, .15); f.bat(X["dern"], X["dern"], X["p1"] - .05); f.musique(X["p1"], X["pas"] + .05, D("p1", "pas", "canap", "marches"), .74, .10, .08); f.retient(X["p1"], X["cours"], .60)
f.musique(X["pas"], X["a1"] + .10, "phrase", .84, .01, .15); f.bat(X["phrase"], X["phrase"], X["a1"] - .05); f.musique(X["a1"], X["que"] + .10, D("a1", "que", "demain", "tel"), .80, .06, .15); f.bat(X["sucre"], X["sucre"], X["que"] - .05, .8)
f.musique(X["que"], X["cherch"] + .10, D("que", "cherch", "prison", "interd"), .76, .10, .15); f.musique(X["cherch"], X["alors"] + .05, D("cherch", "alors", "mieux", "mille"), .68, .20, .08); f.retient(X["cherch"], X["mille"], .55)
f.musique(X["alors"], X["parce"] + .10, "commence2", .84, .02, .20); f.bat(X["mot"], X["mot"], X["parce"] - .05); f.musique(X["parce"], X["ici"], D("parce", "ici", "lan2", "sais"), .74, .15, .04); f.retient(X["parce"], X["ou"], .58)
f.musique(X["non"], X["une"] + .10, "fois", .84, .01, .20); f.bat(X["non"], X["non"], X["une"] - .05); f.musique(X["une"], X["pasl"] + .08, D("une", "pasl", "soir", "chose"), .70, .18, .10); f.retient(X["une"], X["minus"], .56)
f.musique(X["pasl"], X["etl"] + .10, D("pasl", "etl", "dix", "lundi"), .80, .05, .15); f.bat(X["lundi"] + .06, X["lundi"] + .06, X["etl"] - .05, .85); f.musique(X["etl"], X["t3"] + .05, D("etl", "t3", "annee", "rates"), .74, .15, .12); f.retient(X["etl"], X["rates"], .58)
f.musique(X["cette2"], f.DUR - .02, "com3", .84, .20, .12); f.bat(X["com3"], X["com3"], f.DUR - .9, .95)
f.devant(.36, "pareil", "dern", "canap", "phrase", "demain", "prison", "commence2", "fois", "lundi", "annee", "com3"); f.devant(.5, "lan", "cours", "marches", "toi", "sucre", "tel", "mieux", "mot", "lan2", "pasc", "soir", "rates", "jour", "jec2"); f.devant(.6, "interd", "mille", "commence", "arrete", "chose", "minus", "dix", "page2", "quart", "t3", "t2", "t1"); f.salle_(("ici", X["non"] - .1))
f.mixe()
