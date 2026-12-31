"""Voix du film « neige » (« Lâche la boule ! ») : tu penses trop ; un simple « OK. » devient, à trois heures du matin, une boule plus grosse que ta maison. Voix 3, celle de voix_defaut.py.
Usage : python prise_higgs.py film <dossier Higgs> neige <prises> 1 2 3   (puis on choisit les prises : CHOIX)
        ACCENT=<dossier wav2vec2 français> python neige_voix.py <prises>"""
import sys
# « *mot » : dit, mais pas dans les sous-titres ; « _mot » : dans les sous-titres, avalé par la voix
DIRE = ["Bonne nuit ! Tout va bien.",
        "Attends ! Elle a répondu OK ! Avec un point !",
        "Donc elle est fâchée. Donc c'est fini. Donc tu vas finir tout seul !",
        "Trois heures du matin. Ta petite pensée est plus grosse que ta maison.",
        "Et devine qui la pousse ? C'est toi !",
        "Et si j'avais dit ça ? Et si je rate tout ? Et si tout le monde se moque ?",
        "Tu crois que tu réfléchis. Non. Tu tournes en rond.",
        "Des chercheurs ont demandé à des gens très anxieux de noter toutes leurs peurs. Et ils ont attendu.",
        "Neuf sur dix ! Elles sont jamais arrivées !",
        "Le drame, il a pas eu lieu. Mais ta nuit, elle, elle est perdue.",
        "Alors lâche cette boule !",
        "Prends un papier. Écris-la. Regarde : elle tient dans ta main.",
        "Tu peux agir ? Fais-le demain. Tu peux rien faire ? Laisse-la fondre.",
        "Et si ça tourne toutes les nuits, parles-en. À deux, c'est moins lourd.",
        "Et son OK, avec un point ? Elle était aux toilettes !",
        "Bonne nuit. Pour de vrai."]
GROUPES = [(0, 0, "doux"), (1, 1, "cri"), (2, 2, "moqueur"), (3, 3, "grave"), (4, 4, "cri"), (5, 5, "moqueur"), (6, 6, "grave"), (7, 7, "posé"), (8, 8, "élan"), (9, 9, "grave"), (10, 10, "cri"), (11, 11, "élan"), (12, 12, "posé"), (13, 13, "grave"), (14, 14, "moqueur"), (15, 15, "doux")]
CHOIX = {0: 2, 1: 4, 2: 4, 3: 2, 4: 3, 5: 1, 6: 9, 7: 2, 8: 2, 9: 4, 10: 1, 11: 4, 12: 1, 13: 1, 14: 3, 15: 7}
ECARTS = {0: .05, 1: .16, 2: .50, 3: .62, 4: .56, 5: .60, 6: .64, 7: .64, 8: .85, 9: .66, 10: 1.30, 11: .64, 12: .62, 13: .70, 14: .80, 15: .55}
RESPIRE = {None: (.40, .10), 0: (.12, .04)}   # (après une phrase, après une virgule)
if __name__ == "__main__": import voix_defaut; voix_defaut.monte(sys.argv[1], sys.modules["__main__"], "neige")
