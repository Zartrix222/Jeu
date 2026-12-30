"""Voix du film « parle » (« Parle-toi bien ! ») : la voix dans ta tête. Voix 3, celle de voix_defaut.py.
Usage : python prise_higgs.py film <dossier Higgs> parle <prises> 1 2 3   (puis on choisit les prises : CHOIX)
        ACCENT=<dossier wav2vec2 français> python parle_voix.py <prises>"""
import sys
# « *mot » : dit, mais pas dans les sous-titres ; « _mot » : dans les sous-titres, avalé par la voix
DIRE = ["T'es nul ! T'es moche ! T'y arriveras jamais !", "Qui t'a dit ça ? Un ennemi ? Un jaloux ?", "Non. C'est toi. Ce matin, devant la glace.", "Imagine : un pote te parle comme ça. Tu le gardes combien de temps ?",
        "Cinq minutes ! Et cette voix-là, tu l'écoutes toute la journée !", "Un verre cassé ? Quel idiot ! Un examen raté ? Comme d'habitude !", "Maintenant, regarde cette photo. C'est toi. T'as six ans.", "Vas-y. Dis-lui qu'il est nul.",
        "Tu peux pas ? Pourtant, c'est à lui que tu parles. Tous les jours.", "Alors change de voix !", "Des chercheurs ont testé ça avant un discours : se parler en s'appelant par son prénom.", "Résultat ? Moins de stress ! Et un meilleur discours !",
        "Donc tu prends ton prénom, et tu te parles comme un coach !", "T'es tombé ? Debout ! T'as raté ? Recommence ! Allez !", "Cette voix, tu vas l'entendre toute ta vie.", "Alors autant qu'elle soit de ton côté."]
GROUPES = [(0, 0, "cri"), (1, 1, "moqueur"), (2, 2, "posé"), (3, 3, "moqueur"), (4, 4, "colère"), (5, 5, "moqueur"), (6, 6, "grave"), (7, 7, "grave"), (8, 8, "grave"), (9, 9, "colère"), (10, 10, "posé"), (11, 11, "élan"), (12, 12, "colère"), (13, 13, "cri"), (14, 14, "posé"), (15, 15, "grave")]
CHOIX = {}
if __name__ == "__main__": import voix_defaut; voix_defaut.monte(sys.argv[1], sys.modules["__main__"], "parle")
