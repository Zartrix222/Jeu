"""Voix du film « cinqmin » (« Lève les yeux ! ») : ton téléphone : ce n'est pas toi qui le tiens, c'est lui qui te tient. Voix 3, celle de voix_defaut.py.
Usage : python prise_higgs.py film <dossier Higgs> cinqmin <prises> 1 2 3   (puis on choisit les prises : CHOIX)
        ACCENT=<dossier wav2vec2 français> python cinqmin_voix.py <prises>"""
import sys
# « *mot » : dit, mais pas dans les sous-titres ; « _mot » : dans les sous-titres, avalé par la voix
DIRE = ["Juste cinq minutes ! Promis, juste cinq !",
        "Lève la tête ! Il est deux heures du matin !",
        "C'est pas toi qui tiens ton téléphone. C'est lui qui te tient.",
        "Il vibre, tu sautes. Il brille, tu regardes. Il se tait, tu vérifies.",
        "Dans une étude, les gens y passaient cinq heures par jour. Sur un an, ça fait deux mois et demi.",
        "Deux mois et demi ! À regarder la vie des autres !",
        "Alors des chercheurs ont coupé internet sur leur téléphone. Deux semaines. Neuf personnes sur dix allaient mieux, ou se concentraient mieux.",
        "Ils ont pas souffert. Ils ont bougé. Ils sont sortis. Ils ont vu des gens.",
        "Et toi, pendant ce temps, t'as raté un rire. Un coucher de soleil. Un : papa, regarde.",
        "Et un jour, il a arrêté de demander.",
        "Pose-le ! Maintenant !",
        "Pas pour la vie. Dix minutes. Dans une autre pièce.",
        "Le soir, il dort dans la cuisine. Et toi, dans ta chambre.",
        "Et oui, tu me regardes sur ton téléphone. Alors finis la vidéo. Et lève les yeux.",
        "Juste cinq minutes ?",
        "Ouais. Mais dehors !"]
GROUPES = [(0, 0, "doux"), (1, 1, "cri"), (2, 2, "grave"), (3, 3, "moqueur"), (4, 4, "posé"), (5, 5, "cri"), (6, 6, "posé"), (7, 7, "élan"), (8, 8, "grave"), (9, 9, "grave"), (10, 10, "cri"), (11, 11, "élan"), (12, 12, "posé"), (13, 13, "grave"), (14, 14, "doux"), (15, 15, "élan")]
CHOIX = {}      # la meilleure prise de chaque passage
if __name__ == "__main__": import voix_defaut; voix_defaut.monte(sys.argv[1], sys.modules["__main__"], "cinqmin")
