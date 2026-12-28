"""Voix du film « regard » (« Personne te regarde ! »).
Usage : python prise_vox.py film <VoxCPM2> regard ../assets/voix/homme_crie.wav <prises> 1 2 3 4   (puis on choisit les prises : CHOIX)
        ACCENT=<dossier wav2vec2 français> python regard_voix.py <prises>"""
import os, sys
import rythme as ry, scroll_voix as sv
from alignement import monte, precise
sv.SCRIPT = ["Bouge pas. Tout le monde te regarde.", "Ta tête, ta voix, tes habits. Ils voient tout. Ils jugent tout.", "Mais arrête ton cinéma ! Personne te regarde !", "Et à cause de ça, tu parles pas, tu postes pas, tu te lances pas !",
             "Des chercheurs ont fait le test. Un étudiant, un t-shirt bien ridicule, et ils l'envoient devant les autres !", "Lui, il croyait que presque la moitié l'avait remarqué.", "En vrai ? Même pas un sur quatre !",
             "Allez, rallume la salle ! Regarde-les !", "Ils pensent à leur tête, à leur boulot, à leur loyer ! Ils pensent à eux !", "Et le pire ? C'est qu'ils ont tous peur que toi, tu les regardes !", "Tu gâches ta vie pour un public qui te regarde même pas !",
             "Écoute-moi. La dernière fois que quelqu'un s'est ridiculisé devant toi, c'était qui ?", "Tu t'en souviens même pas. Eux non plus, ils se souviendront pas de toi.",
             "Alors prends ce micro !", "Parle ! Poste ! Lance-toi ! Plante-toi !", "Et recommence, devant tout le monde !", "Et le jour où ils te regarderont tous pour de vrai, c'est que t'auras réussi !"]
R_ = "voix éraillée et puissante, débit très rapide, sans pause"
GROUPES = [(0, 1, "Homme inquiétant, film d'horreur, voix grave, basse et lente, très proche du micro, il murmure presque, menaçant"), (2, 3, f"Il explose d'un coup, il hurle, moqueur et furieux, en face de quelqu'un, {R_}"), (4, 6, f"Il raconte une histoire incroyable en criant, moqueur, scandalisé à la fin, {R_}"),
           (7, 8, "Entraîneur de boxe, il crie une évidence, il secoue quelqu'un, voix éraillée et puissante, chaque mot bien articulé"), (9, 9, f"Il hurle une révélation incroyable, stupéfait, {R_}"), (10, 10, f"Il hurle de rage, exaspéré, à bout de patience, {R_}"),
           (11, 12, "Il ne crie plus : voix basse, sincère et intense, très proche du micro, touché"), (13, 15, "Il hurle des ordres, épique, la tension monte à chaque mot, il encourage quelqu'un de toutes ses forces"), (16, 16, "Il crie de joie, épique et ému, victoire, voix éraillée et puissante, chaque mot bien articulé et bien détaché")]
VX = os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "assets", "voix"); STYLE = ""; IDEES = [g[0] for g in GROUPES]; REFS = {0: VX + "/homme_pose.wav", 11: VX + "/homme_pose.wav"}      # les phrases posées partent de la même voix, sans cri
sv.AVANT = [.3] + [.4] * 16; sv.CHIFFRES.update({"tshirt": "tshirt", "teeshirt": "tshirt", "14": "unsurquatre"})
sv.INDICE = "Bouge pas. Tout le monde te regarde. Mais arrête ton cinéma ! Tu postes pas. Un étudiant, un t-shirt bien ridicule. Même pas un sur quatre ! À leur loyer. Parle ! Poste ! Lance-toi ! Plante-toi !"
# silence avant chaque phrase ; silence exact avant certains mots ; petit silence ajouté là où deux phrases s'enchaînent
BASE = [.12, .30, .52, .42, .46, .40, .36, .42, .34, .42, .36, 1.25, .70, .95, .36, .36, .46]
VIDES = {}
SUSPEND, LENTEUR, DEDANS = {}, {}, {i: {0: .42, 1: .36, 11: .46, 12: .42, 14: .30}.get(i, .24) for i in range(17)}; CHOIX, AUTRES = {0: 3, 2: 1, 4: 2, 7: 7, 9: 1, 10: 3, 11: 3, 13: 2, 16: 7}, {}      # la meilleure prise de chaque idée ; quelques phrases viennent d'une autre
def rythme():
    d = os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "assets", "regard"); L, a, sr = ry.ouvre(d); vides = {}; precise(L, a, sr)
    for k, v in VIDES.items():                             # deux phrases enchaînées sans respirer : on n'invente pas de silence
        try: ry.resserre(L, a, sr, DEDANS, {k: v}); vides[k] = v
        except AssertionError as e: print(e)
    m = ry.ralentis(ry.resserre(L, a, sr, DEDANS, vides), LENTEUR, sr)
    for (i, k), v in SUSPEND.items(): m[i] = ry.suspend(m[i], k, v, sr)
    l, piste, t = ry.place(L, m, BASE, sr); ry.ecrit(d, l, piste, t, sr)
if __name__ == "__main__":
    os.makedirs(os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "assets", "regard"), exist_ok=True)
    if sys.argv[1] == "--noter": sv.noter(sys.argv[2:])
    else: monte(sys.argv[1], sys.argv[1] + "/montee.wav", GROUPES, CHOIX, {0: .9, 1: .9, 11: .85, 12: .85}, AUTRES); sv.caler(sys.argv[1] + "/montee.wav", None, "regard"); print("-----"); rythme()
