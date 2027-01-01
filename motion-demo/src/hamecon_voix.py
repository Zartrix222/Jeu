"""Voix du film « hamecon » (« Recrache l'hameçon ! ») : les jeux d'argent ; la pièce qu'on t'offre a un hameçon au dos. Voix 3, celle de voix_defaut.py.
Usage : python prise_higgs.py film <dossier Higgs> hamecon <prises> 1 2 3   (puis on choisit les prises : CHOIX)
        ACCENT=<dossier wav2vec2 français> python hamecon_voix.py <prises>"""
import sys
# « *mot » : dit, mais pas dans les sous-titres ; « _mot » : dans les sous-titres, avalé par la voix
DIRE = ["Bravo ! Tu gagnes dix euros !",
        "Non ! T'as rien gagné ! T'as mordu !",
        "Retourne la pièce. Tu vois ? C'est un hameçon.",
        "Alors tu rejoues. Dix euros. Cinquante. Et puis le loyer.",
        "Allez ! La prochaine, c'est la bonne !",
        "Deux cerises ! Presque gagné ! Presque ? Non. T'as perdu.",
        "Des chercheurs ont regardé le cerveau des joueurs. Quand tu perds de justesse, il s'allume comme si t'avais gagné.",
        "Tu perds, et ton cerveau fait la fête !",
        "Alors tu veux te refaire. Et le fil te serre encore un peu plus.",
        "Et au bout du fil, regarde ! La maison, elle a pas besoin de chance. Elle a besoin de toi.",
        "Un soir, tu rentres. On te demande si ça va. Et tu mens.",
        "Recrache cet hameçon !",
        "Ferme l'appli. Fais-toi interdire de jeu. Oui, ça existe vraiment.",
        "Et appelle. T'es pas faible. T'étais accroché.",
        "Bravo ! Tu gagnes dix euros !",
        "Non merci. J'ai plus faim."]
GROUPES = [(0, 0, "vendeur"), (1, 1, "cri"), (2, 2, "moqueur"), (3, 3, "grave"), (4, 4, "élan"), (5, 5, "moqueur"), (6, 6, "posé"), (7, 7, "cri"), (8, 8, "grave"), (9, 9, "colère"), (10, 10, "ému"), (11, 11, "cri"), (12, 12, "élan"), (13, 13, "grave"), (14, 14, "vendeur"), (15, 15, "moqueur")]
CHOIX = {0: 1, 1: 4, 2: 4, 3: 3, 4: 3, 5: 4, 6: 4, 7: 1, 8: 2, 9: 1, 10: 3, 11: 4, 12: 4, 13: 3, 14: 4, 15: 4}
ECARTS = {0: .05, 1: .16, 2: .50, 3: .60, 4: .55, 5: .60, 6: .70, 7: .50, 8: .64, 9: .64, 10: .85, 11: 1.30, 12: .66, 13: .70, 14: .75, 15: .60}
RESPIRE = {None: (.40, .10), 0: (.12, .04), 4: (.40, -.10), 9: (.40, -.10), 14: (.12, .04)}   # (après une phrase, après une virgule)
if __name__ == "__main__": import voix_defaut; voix_defaut.monte(sys.argv[1], sys.modules["__main__"], "hamecon")
