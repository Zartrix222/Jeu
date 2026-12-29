"""Voix du film « action » (« Action ! ») : ça commence comme une bande-annonce d'horreur, puis « Coupez ! ». Voix 3, celle de voix_defaut.py.
Usage : python prise_higgs.py film <dossier Higgs> action <prises> 1 2 3   (puis on choisit les prises : CHOIX)
        ACCENT=<dossier wav2vec2 français> python action_voix.py <prises>"""
import sys
# « *mot » : dit, mais pas dans les sous-titres ; « _mot » : dans les sous-titres, avalé par la voix
DIRE = ["Bientôt au cinéma : le film le plus flippant de l'année !", "Ton patron t'écrit : faut qu'on parle.", "Coupez ! Non, mais coupez !",
        "Ce film, c'est toi qui le tournes. Dans ta tête, à deux heures du matin !", "On te répond pas ? C'est fini !", "T'as mal au ventre ? Tu fais ton testament !", "Une faute dans un mail ? Tu vis sous un pont !",
        "Des gens ont noté leurs peurs, pendant dix jours. Et des chercheurs ont vérifié.", "Neuf sur dix sont jamais arrivées !", "Et la dixième ? Bah, t'es encore là !",
        "Assieds-toi deux secondes.", "T'as eu mal. T'as pas dormi. T'as pleuré.", "Pour des trucs qui sont jamais arrivés.", "Et pendant ce temps-là, tes rêves, non plus.",
        "Alors change de film !", "Sors de cette salle !", "T'as peur ? Emmène-la ! Elle tiendra le clap.", "Silence ! Moteur ! Action !"]
GROUPES = [(0, 0, "vendeur"), (1, 1, "grave"), (2, 2, "cri"), (3, 3, "moqueur"), (4, 4, "moqueur"), (5, 5, "élan"), (6, 6, "colère"), (7, 7, "posé"), (8, 8, "cri"), (9, 9, "moqueur"), (10, 11, "posé"), (12, 13, "grave"), (14, 15, "cri"), (16, 16, "élan"), (17, 17, "cri")]
CHOIX = {0: 3, 1: 4, 2: 6, 3: 3, 4: 2, 5: 2, 6: 4, 7: 2, 8: 4, 9: 2, 10: 2, 12: 1, 14: 4, 16: 1, 17: 6}      # la meilleure prise de chaque passage ; 2 et 17 redits en « colère », moins aigus
ECARTS = {1: .55, 2: .55, 3: 1.05, 4: .80, 5: .75, 6: .75, 7: .95, 8: .80, 9: .75, 10: 1.35, 12: 1.15, 14: 1.70, 16: 1.25, 17: 1.10}
PAUSES = {(1, 3): .20, (2, 2): .25, (3, 3): .10, (3, 7): .20, (4, 4): .25, (5, 4): .25, (6, 5): .25, (11, 0): .45, (11, 3): .45, (11, 6): .50, (12, 5): .40, (13, 0): .85, (13, 4): .25, (13, 6): .90, (14, 1): .40, (15, 0): .35, (16, 2): .35, (16, 3): .30, (17, 1): .35, (17, 2): .75}
def nettoie():      # « Alors… change » : la pause tombe au milieu du « ch » ; on efface le bout resté collé à « Alors »
    import json, os, numpy as np, soundfile as sf
    d = os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "assets", "action"); x, sr = sf.read(d + "/voix.wav"); t = json.load(open(d + "/voix.json"))[14]["mots"][1][1]; a, b = int((t - .475) * sr), int((t - .20) * sr); k = int(.02 * sr); x[a:a + k] *= np.linspace(1, 0, k); x[a + k:b] *= .0; sf.write(d + "/voix.wav", x, sr)
if __name__ == "__main__": import voix_defaut; voix_defaut.monte(sys.argv[1], sys.modules["__main__"], "action"); nettoie()
