"""La voix de toutes les vidéos : « voix 3 », choisie par l'utilisateur. Jeune homme, puissante, légèrement rauque, coach provocateur.
Tout nouveau film s'en sert sans rien préciser : prise_higgs.py prend la référence et les jeux ici, puis <film>_voix.py appelle monte()."""
import os
ICI = os.path.dirname(os.path.abspath(__file__)); VOIX = os.path.join(ICI, "..", "assets", "voix")
REFERENCE = os.path.join(VOIX, "coach_3.wav")            # inventée à partir d'une description, elle n'imite personne
RESERVE = os.path.join(VOIX, "coach_2.wav")              # « voix 2 », rauque, à fleur de peau : aussi appréciée, à n'employer que si on la demande
CREDIT = "This audio was created with Boson AI's Higgs Audio — https://www.boson.ai/higgs-audio"      # obligatoire et bien visible dans la description de chaque vidéo publiée

X = "<|prosody:expressive_high|>"
# jeu d'un passage : balises, volume en dB. Le nom se met en troisième place dans GROUPES : (première ligne, dernière ligne, "cri")
JEUX = {"posé": ("<|emotion:determination|>" + X, -1.5), "grave": ("<|emotion:determination|><|prosody:pitch_low|>" + X, -1), "colère": ("<|emotion:anger|>" + X, .5), "cri": ("<|emotion:anger|><|style:shouting|>" + X, 1.8),
        "moqueur": ("<|emotion:amusement|>" + X, 0), "ému": ("<|emotion:determination|><|prosody:pitch_low|><|prosody:speed_slow|>", -3), "élan": ("<|emotion:enthusiasm|><|style:shouting|>" + X, 1.8), "vendeur": ("<|emotion:enthusiasm|>" + X, 0),
        "doux": ("<|emotion:contentment|><|prosody:pitch_low|><|prosody:speed_slow|>", -3)}      # « doux » : une berceuse, pour un faux début
# « ému » : pas d'émotion triste (contemplation, sadness, longing). Sur une phrase courte, la voix devient celle d'une autre personne, souvent une femme.
RESPIRE = (.50, .10)                                     # silence minimum après une phrase, après une virgule
ECART = .70                                              # silence entre deux passages, sauf avis contraire du film


def jeu(nom):
    if nom not in JEUX: raise SystemExit(f"jeu inconnu : « {nom} ». Au choix : {', '.join(JEUX)}")
    return JEUX[nom]


def monte(prises, film, nom=None):
    """montage d'un film avec les réglages de la voix ; le film peut fixer CHOIX, ECARTS, PAUSES, SERRE, FORCES, RESPIRE. Rend (lignes, son, fréquence) ; avec nom, écrit aussi assets/<nom>/voix.wav, .json et .js"""
    import voix_vraie as vv
    G = film.GROUPES; ecarts = {a: (.30 if n == 0 else ECART) for n, (a, *_) in enumerate(G)} | getattr(film, "ECARTS", {}); forces = {a: jeu(j)[1] for a, _, j in G} | getattr(film, "FORCES", {})
    choix = {a: 1 for a, *_ in G} | getattr(film, "CHOIX", {})
    L, x, sr = vv.assemble(prises, film.DIRE, G, choix, ecarts, getattr(film, "PAUSES", {}), getattr(film, "SERRE", {}), respire=getattr(film, "RESPIRE", RESPIRE), forces=forces, maxi=1.1, coupe=90, air=os.path.join(VOIX, "souffles.wav"))
    if nom:
        import json, soundfile as sf
        d = os.path.join(ICI, "..", "assets", nom); os.makedirs(d, exist_ok=True); sf.write(d + "/voix.wav", x, sr); json.dump(L, open(d + "/voix.json", "w"), ensure_ascii=False, indent=1); open(d + "/voix.js", "w").write("window.VOIX = " + json.dumps(L, ensure_ascii=False) + ";\n")
        for l in L: print(f"{l['t']:6.2f} {l['dur']:5.2f}  " + " ".join(f"{w}@{a:.2f}" for w, a, _ in l["mots"]))
    return L, x, sr
