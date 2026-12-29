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
CHOIX = {}
ECARTS = {}
PAUSES = {}
if __name__ == "__main__": import voix_defaut; voix_defaut.monte(sys.argv[1], sys.modules["__main__"], "action")
