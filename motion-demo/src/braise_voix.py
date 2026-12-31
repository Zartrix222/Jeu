"""Voix du film « braise » (« Ouvre la main ! ») : la rancune est une braise qu'on garde pour la jeter à quelqu'un. En attendant, c'est notre main qui brûle. Voix 3, celle de voix_defaut.py.
Usage : python prise_higgs.py film <dossier Higgs> braise <prises> 1 2 3   (puis on choisit les prises : CHOIX)
        ACCENT=<dossier wav2vec2 français> python braise_voix.py <prises>"""
import sys
# « *mot » : dit, mais pas dans les sous-titres ; « _mot » : dans les sous-titres, avalé par la voix
DIRE = ["Rancunier, moi ? Jamais ! J'ai juste tout noté !",
        "Ouvre la main !",
        "Regarde. Tu tiens une braise. Tu la gardes pour la lui jeter.",
        "Et devine qui brûle ? Toi. L'autre, il est à la plage. Il a oublié.",
        "Tu refais la scène sous la douche. Dans ton lit. Au volant. Et à chaque fois, tu souffles dessus.",
        "Ça fait trois ans ! Et t'as toujours mal !",
        "Des chercheurs ont fait sauter des étudiants. Ceux qui pensaient à une rancune sautaient moins haut que ceux qui pensaient à un pardon.",
        "Elle te cloue au sol !",
        "Tu crois que tu le punis. Mais il sent rien.",
        "Y a que ta main qui brûle.",
        "Lâche-la !",
        "Pardonner, c'est pas oublier. C'est pas dire que c'était rien. C'est pas le laisser revenir.",
        "C'est juste ouvrir la main. Pour toi. Pas pour lui.",
        "Et ça prend du temps. Un doigt. Puis l'autre.",
        "Rancunier, moi ?",
        "J'ai plus la place ! J'ai les mains pleines !"]
GROUPES = [(0, 0, "doux"), (1, 1, "cri"), (2, 2, "grave"), (3, 3, "moqueur"), (4, 4, "posé"), (5, 5, "cri"), (6, 6, "posé"), (7, 7, "cri"), (8, 8, "grave"), (9, 9, "grave"), (10, 10, "cri"), (11, 11, "posé"), (12, 12, "élan"), (13, 13, "grave"), (14, 14, "doux"), (15, 15, "élan")]
CHOIX = {}      # la meilleure prise de chaque passage
if __name__ == "__main__": import voix_defaut; voix_defaut.monte(sys.argv[1], sys.modules["__main__"], "braise")
