"""Voix du film « ex » (« Écris la tienne ! ») : « juste une story », et c’est une brûlure qu’on rallume tous les soirs. Voix 3, celle de voix_defaut.py.
Usage : python prise_higgs.py film <dossier Higgs> ex <prises> 1 2 3   (puis on choisit les prises : CHOIX)
        ACCENT=<dossier wav2vec2 français> python ex_voix.py <prises>"""
import sys
# « *mot » : dit, mais pas dans les sous-titres ; « _mot » : dans les sous-titres, avalé par la voix
DIRE = ["Juste une story. Une seule, et je dors.",
        "Tu parles ! T'en es à la douzième !",
        "Trois heures du matin. Ton ex sourit. Sans toi.",
        "Et ça te fait mal. Pour de vrai.",
        "Des chercheurs ont mis des gens largués dans un scanner, avec la photo de leur ex. Leur cerveau a réagi comme pour une brûlure.",
        "Et toi, tu remets la main dessus. Tous les soirs !",
        "Tu regardes avec qui. Tu regardes où. Tu zoomes sur un reflet !",
        "C'est pas de l'amour. C'est du manque.",
        "Chaque story, c'est une petite dose. Et le lendemain, tu repars au jour un.",
        "Pendant ce temps-là, ta vie à toi, elle est en pause !",
        "Et tu sais ce que t'es, pour cette story ? Une vue.",
        "Alors coupe ! Tu masques. Tu bloques. Maintenant !",
        "C'est pas de la haine. C'est un pansement.",
        "Ça va gratter. Tu vas vouloir l'arracher. Tiens bon.",
        "Et un matin, tu vas te réveiller, et t'y auras même pas pensé !",
        "Juste une story.",
        "Mais cette fois, c'est la tienne !"]
GROUPES = [(0, 0, "doux"), (1, 1, "cri"), (2, 2, "posé"), (3, 3, "grave"), (4, 4, "posé"), (5, 5, "colère"), (6, 6, "moqueur"), (7, 7, "grave"), (8, 8, "posé"), (9, 9, "colère"), (10, 10, "grave"), (11, 11, "cri"), (12, 12, "grave"), (13, 13, "posé"), (14, 14, "élan"), (15, 15, "doux"), (16, 16, "élan")]
CHOIX = {}      # la meilleure prise de chaque passage
if __name__ == "__main__": import voix_defaut; voix_defaut.monte(sys.argv[1], sys.modules["__main__"], "ex")
