"""Voix du film « appelle » (« Appelle-la ! ») : ça commence comme un jeu télé, puis la lumière tombe. Voix 3, celle de voix_defaut.py.
Usage : python prise_higgs.py film <dossier Higgs> appelle <prises> 1 2 3   (puis on choisit les prises : CHOIX)
        ACCENT=<dossier wav2vec2 français> python appelle_voix.py <prises>"""
import sys
# « *mot » : dit, mais pas dans les sous-titres ; « _mot » : dans les sous-titres, avalé par la voix
DIRE = ["Devine ce que c'est : cent douze !", "Des euros ? Non ! Des abonnés ? Raté !", "Cent douze, c'est le nombre de fois qu'il te reste à voir ta mère.",
        "Elle a soixante ans. Tu passes la voir quatre fois par an. Fais le calcul.", "Quatre repas. Quatre au revoir. Et c'est tout.",
        "Quand t'étais petit, elle te portait dans ses bras. Un jour, c'était la dernière fois. Et personne te l'a dit.",
        "Elle, elle t'écrit : tu manges bien ? Et toi, tu réponds même pas !", "T'as le temps pour cent vidéos, mais t'as pas deux minutes pour elle ?",
        "Plus tard ? Cent onze. Plus tard ? Cent dix.", "Et un jour, plus tard, c'est trop tard.", "Ton téléphone, il est déjà dans ta main ! Alors appelle-la !", "Ta mère, ton père, ton frère, ton pote !",
        "Tu sais pas quoi dire ? On s'en fout !", "Dis juste : je pensais à toi.", "Cette vidéo s'arrête là. Elle, elle attend."]
GROUPES = [(0, 0, "vendeur"), (1, 1, "moqueur"), (2, 2, "grave"), (3, 3, "posé"), (4, 4, "ému"), (5, 5, "ému"), (6, 6, "colère"), (7, 7, "colère"), (8, 8, "grave"), (9, 9, "ému"), (10, 10, "cri"), (11, 11, "élan"), (12, 12, "colère"), (13, 13, "ému"), (14, 14, "grave")]
CHOIX = {0: 1, 1: 3, 2: 3, 3: 1, 4: 5, 5: 1, 6: 1, 7: 1, 8: 1, 9: 5, 10: 3, 11: 1, 12: 1, 13: 5, 14: 1}      # la meilleure prise de chaque passage
ECARTS = {0: .30, 1: .45, 2: 1.60, 3: 1.05, 4: 1.45, 5: 1.05, 6: .95, 7: .60, 8: 1.00, 9: .80, 10: 1.55, 11: .50, 12: .75, 13: .55, 14: 2.00}      # silence avant chaque passage : la lumière qui tombe (2), le temps de lire le calcul (4), le noir (10), le fil qui court jusqu'à elle (14)
# le temps de voir : (ligne, mot) -> secondes ajoutées avant ce mot
PAUSES = {(2, 2): .45, (2, 12): .35, (5, 15): .70, (6, 3): .30, (8, 2): .55, (8, 6): .55, (9, 5): .60, (10, 8): .40, (14, 4): .90}
if __name__ == "__main__": import voix_defaut; voix_defaut.monte(sys.argv[1], sys.modules["__main__"], "appelle")
