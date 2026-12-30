"""Voix du film « ficelle » (« Casse la ficelle ! ») : l'éléphant de cinq tonnes qu'une ficelle arrête. Voix 3, celle de voix_defaut.py.
Usage : python prise_higgs.py film <dossier Higgs> ficelle <prises> 1 2 3   (puis on choisit les prises : CHOIX)
        ACCENT=<dossier wav2vec2 français> python ficelle_voix.py <prises>"""
import sys
# « *mot » : dit, mais pas dans les sous-titres ; « _mot » : dans les sous-titres, avalé par la voix
DIRE = ["Cinq tonnes ! Arrêtées par une ficelle !", "Il pourrait la casser d'un coup de patte ! Mais il essaie même pas. Pourquoi ?", "Quand il était petit, on l'a attaché avec cette ficelle.",
        "Il a tiré ! Il a tiré ! Il a tiré !", "Mais il était trop petit. Et un soir, il a arrêté.", "Aujourd'hui, il est énorme. Mais dans sa tête, la ficelle est toujours plus forte que lui.",
        "Et toi ? C'est quoi, ta ficelle ?", "Une mauvaise note à dix ans ? Depuis, t'es nul en maths !", "On a rigolé de toi ? Depuis, tu prends plus la parole !",
        "Des chercheurs ont fait écouter à des étudiants un bruit horrible, impossible à couper.", "Après, un simple geste suffisait. Et beaucoup ont même pas essayé !", "T'es pas nul. T'as juste arrêté de tirer.",
        "Mais depuis, t'as grandi !", "Alors tire encore une fois ! Plus fort ! Encore !", "La ficelle, elle a pas changé. Toi, si."]
GROUPES = [(0, 0, "cri"), (1, 1, "moqueur"), (2, 2, "posé"), (3, 3, "élan"), (4, 4, "grave"), (5, 5, "grave"), (6, 6, "colère"), (7, 7, "moqueur"), (8, 8, "moqueur"), (9, 9, "posé"), (10, 10, "colère"), (11, 11, "grave"), (12, 12, "élan"), (13, 13, "cri"), (14, 14, "grave")]
CHOIX = {0: 2, 1: 3, 2: 3, 3: 5, 4: 7, 5: 1, 6: 2, 7: 1, 8: 3, 9: 1, 10: 3, 11: 4, 12: 5, 13: 7, 14: 8}      # la meilleure prise de chaque passage
ECARTS = {0: .10, 1: .35, 2: .55, 3: .40, 4: .60, 5: 1.45, 6: .85, 7: .50, 8: .45, 9: .75, 10: .55, 11: 1.10, 12: 1.20, 13: .35, 14: 1.80}
PAUSES = {}
FORCES = {1: 1.12, 5: 1.15}      # deux passages un peu bas sous la musique
RESPIRE = {None: (.40, .10), 0: (.12, .04), 6: (.40, 0), 13: (.30, .08)}      # « C’est quoi, ta ficelle ? » se dit d’un seul souffle
if __name__ == "__main__": import voix_defaut; voix_defaut.monte(sys.argv[1], sys.modules["__main__"], "ficelle")
