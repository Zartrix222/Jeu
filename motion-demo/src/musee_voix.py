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
CHOIX = {0: 4, 1: 3, 2: 2, 3: 2, 4: 1, 5: 4, 6: 2, 7: 4, 8: 2, 9: 3, 10: 5, 11: 3, 12: 2, 13: 3, 14: 4, 15: 3}
ECARTS = {0: .05, 1: .18, 2: .62, 3: .60, 4: .56, 5: .66, 6: .62, 7: .62, 8: .70, 9: .85, 10: 1.30, 11: .62, 12: .62, 13: .70, 14: .85, 15: .50}
FORCES = {0: -1, 14: -1.5}
SERRE = {(0, 1): .08, (0, 6): .08}   # (ligne, mot)
RESPIRE = {None: (.40, .10), 0: (.10, 0), 1: (.12, .04), 4: (.40, -.10), 7: (.40, 0), 14: (.30, .20)}   # (après une phrase, après une virgule)
if __name__ == "__main__": import voix_defaut; voix_defaut.monte(sys.argv[1], sys.modules["__main__"], "musee")
