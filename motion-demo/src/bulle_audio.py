"""Bande-son de « Casse la bulle ! » : une petite musique de fête toute douce, puis un disque qu'on raye, et la musique de l'utilisateur. Un vrai silence quand la bulle devient du verre. Outils : sons_film.py."""
from sons_film import *
f = Film("bulle", 2417); X = f.X; f.bruitages(); D = lambda a, b, m, sinon: m if X[m] - X[a] < 5 else sinon
air_ = [(0, 79), (1, 81), (2, 83), (3, 86), (4, 84), (6, 79), (7, 76), (8, 81), (9, 84), (10, 83), (12, 79)]; main = [(0, 48), (1, 60), (2, 64), (3, 67), (4, 57), (5, 64), (6, 69), (8, 53), (9, 65), (10, 69), (12, 55)]
f.douce(piano, air_, main, .02, X["et1"], .82, coupe=True, balance=.10, bas=vibra); f.douce(piano, air_, main, X["t2"] + .05, X["non"] + .2, .82, balance=.10, bas=vibra)
f.musique(X["et1"], X["pers"] + .10, "qui", .82, .01, .15); f.musique(X["pers"], X["sol0"] + .10, D("pers", "sol0", "pers2", "trois2"), .72, .12, .12); f.retient(X["pers"], X["trois2"], .58)
f.musique(X["sol0"], X["metro"] + .10, D("sol0", "metro", "bul", "sans"), .76, .08, .15); f.musique(X["metro"], X["monde"] + .10, D("metro", "monde", "b2", "b1"), .80, .05, .15); f.bat(X["b1"], X["b1"], X["monde"] - .05, .8)
f.musique(X["monde"], X["vous"] + .10, D("monde", "vous", "chac", "six"), .72, .12, .12); f.retient(X["monde"], X["six"], .56); f.musique(X["vous"], X["cherch"] + .10, D("vous", "cherch", "metre", "ens"), .84, .01, .15); f.bat(X["ens"], X["ens"], X["cherch"] - .05)
f.musique(X["cherch"], X["mais"] + .10, D("cherch", "mais", "pire", "parler"), .70, .12, .15); f.bat(X["meill"], X["meill"], X["mais"] - .05, .8); f.musique(X["mais"], X["et9"], D("mais", "et9", "son", "yeux"), .76, .10, .04); f.retient(X["mais"], X["tais"], .58)
f.musique(X["casse"], X["bonj"] + .10, "mot", .84, .01, .20); f.bat(X["mot"], X["mot"], X["bonj"] - .05); f.musique(X["bonj"], X["cent"] + .10, D("bonj", "cent", "sour", "quest"), .80, .05, .15); f.bat(X["quest"], X["quest"], X["cent"] - .05, .85)
f.musique(X["cent"], X["etsi"] + .10, D("cent", "etsi", "une", "une"), .74, .08, .15); f.musique(X["etsi"], X["t2"] + .05, D("etsi", "t2", "honte", "dis"), .66, .20, .12); f.retient(X["etsi"], X["dis"], .55)
f.musique(X["non"], f.DUR - .02, "deux", .84, .20, .12); f.bat(X["deux"], X["deux"], f.DUR - .9, .95)
f.devant(.36, "et1", "qui", "pers2", "bul", "ens", "metre", "pire", "mot", "sour", "une", "porte", "deux"); f.devant(.5, "pers", "b1", "b2", "b3", "six", "parler", "meill", "son", "casse", "bonj", "quest", "marche", "meme", "dis", "vrais"); f.devant(.6, "trois2", "sans", "laseule", "tais", "yeux", "suff", "honte", "t2", "non"); f.salle_(("et9", X["casse"] - .1))
f.mixe()
