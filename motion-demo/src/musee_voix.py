"""Voix du film « musee » (« Remplis le cadre ! ») : les regrets : le musée de ta vie, où les cadres des choses jamais tentées restent vides. Voix 3, celle de voix_defaut.py.
Usage : python prise_higgs.py film <dossier Higgs> musee <prises> 1 2 3   (puis on choisit les prises : CHOIX)
        ACCENT=<dossier wav2vec2 français> python musee_voix.py <prises>"""
import sys
# « *mot » : dit, mais pas dans les sous-titres ; « _mot » : dans les sous-titres, avalé par la voix
DIRE = ["Bienvenue au musée de ta vie ! Admirez !",
        "Attends ! Pourquoi les cadres sont vides ?",
        "Ici, le voyage que t'as jamais fait. Là, le métier que t'as jamais tenté.",
        "T'as dit : plus tard. Quand j'aurai le temps. Quand je serai prêt.",
        "Plus tard, c'est pas une date !",
        "Des chercheurs ont demandé aux gens leur plus grand regret. Trois sur quatre ont parlé de la personne qu'ils rêvaient d'être.",
        "Pas un devoir oublié. Un rêve jamais tenté.",
        "Un échec, ça cicatrise ! Un cadre vide, ça reste accroché !",
        "Et un soir, les lumières s'éteignent. Le musée ferme.",
        "Et t'étais le seul visiteur.",
        "Il est encore ouvert ! Prends un pinceau !",
        "Choisis un cadre. Un seul. Et fais le premier trait.",
        "C'est moche ? Parfait. C'est raté ? Parfait. Il est plus vide.",
        "Dans dix ans, t'auras oublié ta peur. Mais le tableau, il sera là.",
        "Bienvenue au musée de ta vie.",
        "Attention, c'est encore frais !"]
GROUPES = [(0, 0, "doux"), (1, 1, "cri"), (2, 2, "grave"), (3, 3, "moqueur"), (4, 4, "cri"), (5, 5, "posé"), (6, 6, "grave"), (7, 7, "cri"), (8, 8, "grave"), (9, 9, "grave"), (10, 10, "cri"), (11, 11, "élan"), (12, 12, "posé"), (13, 13, "grave"), (14, 14, "doux"), (15, 15, "élan")]
CHOIX = {}      # la meilleure prise de chaque passage
if __name__ == "__main__": import voix_defaut; voix_defaut.monte(sys.argv[1], sys.modules["__main__"], "musee")
