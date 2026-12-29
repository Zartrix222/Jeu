"""Voix du film « envoie » (« Envoie ! ») : le message que t'as jamais envoyé à cette fille. Voix 3, celle de voix_defaut.py.
Usage : python prise_higgs.py film <dossier Higgs> envoie <prises> 1 2 3   (puis on choisit les prises : CHOIX)
        ACCENT=<dossier wav2vec2 français> python envoie_voix.py <prises>"""
import sys
# « *mot » : dit, mais pas dans les sous-titres ; « _mot » : dans les sous-titres, avalé par la voix
DIRE = ["Salut ! Non. Coucou ! Non, non, non !", "Trois mois que t'écris à cette fille. Elle a jamais rien reçu !", "T'as tout prévu : la blague, le smiley, l'heure parfaite.", "Et ton pouce, il bloque. À un centimètre du bouton !",
        "T'as peur de quoi ? Qu'elle dise non ?", "Mais le non, tu l'as déjà ! C'est toi qui te l'es donné !", "On a demandé à des gens leur plus gros regret en amour.", "Trois fois plus d'occasions ratées que de râteaux !",
        "Un jour, tu vas tomber sur une photo d'elle. Avec un autre.", "Et lui, il lui avait juste écrit : salut.", "Alors prends ton téléphone !", "Pas un roman ! Pas un poème ! Deux lignes !",
        "Salut. J'aimerais bien te revoir.", "Elle dit oui ? Fonce ! Elle dit non ? Tu respectes, et t'avances !", "Trois ! Deux ! Un ! Envoie !", "Regarde. Elle est en train d'écrire."]
GROUPES = [(0, 0, "moqueur"), (1, 1, "posé"), (2, 2, "moqueur"), (3, 3, "posé"), (4, 4, "moqueur"), (5, 5, "cri"), (6, 6, "posé"), (7, 7, "colère"), (8, 8, "grave"), (9, 9, "grave"), (10, 10, "colère"), (11, 11, "cri"), (12, 12, "posé"), (13, 13, "élan"), (14, 14, "colère"), (15, 15, "grave")]
CHOIX = {0: 4, 1: 2, 2: 4, 3: 1, 4: 4, 5: 4, 6: 3, 7: 4, 8: 1, 9: 2, 10: 1, 11: 4, 12: 1, 13: 4, 14: 1, 15: 4}      # la meilleure prise de chaque passage
ECARTS = {0: .10, 1: .40, 2: .55, 3: .70, 4: .60, 5: .40, 6: .75, 7: .50, 8: 1.25, 9: 1.20, 10: 1.80, 11: .50, 12: 1.0, 13: .75, 14: .90, 15: 1.60}
PAUSES = {}
SERRE = {(0, j): .16 for j in range(1, 8)}      # l'intro file : pas de longs silences entre les essais
RESPIRE = {None: (.42, .10), 0: (.10, .04)}
if __name__ == "__main__": import voix_defaut; voix_defaut.monte(sys.argv[1], sys.modules["__main__"], "envoie")
