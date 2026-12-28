"""Voix du film « decolle » (« Décolle ! »).
Usage : python prise_vox.py film <VoxCPM2> decolle ../assets/voix/homme_crie.wav <prises> 1 2 3 4   (puis on choisit les prises : CHOIX)
        ACCENT=<dossier wav2vec2 français> python decolle_voix.py <prises>"""
import os, sys
import rythme as ry, scroll_voix as sv
from alignement import monte, precise
sv.SCRIPT = ["En moins de trois minutes, cette fusée brûle les trois quarts de son carburant.", "Rien que pour le départ !", "Parce que le plus dur, c'est pas de voler. C'est de décoller !", "Et toi ? T'as jamais décollé ! T'as les idées, t'as les plans, mais t'es toujours au sol !",
             "Trois, deux, un… Je commence lundi !", "Trois, deux, un… En janvier !", "Trois, deux, un… Quand j'aurai le temps !", "Ça fait combien d'années que tu comptes ? Deux ans ? Cinq ans ? Dix ans ?",
             "Et pendant ce temps-là, les autres décollent !", "Ils sont pas meilleurs que toi. Ils sont pas plus forts que toi. Ils ont juste appuyé sur le bouton !", "T'as peur ? Et alors ? Toutes les fusées tremblent au décollage !",
             "Les premiers jours vont te coûter cher. Tu vas douter, tu vas galérer, t'auras envie d'arrêter. C'est normal ! C'est là que tu brûles tout !", "Mais vingt minutes par jour, pendant un an, ça fait cent vingt heures !", "Imagine jusqu'où ça t'emmène !",
             "Écoute-moi. T'as déjà tout à bord. L'envie, la force, le temps. Il manque juste quelqu'un pour allumer le moteur.", "Et ce quelqu'un, c'est toi.", "Alors on recompte. Une dernière fois !", "Trois !", "Deux !", "Un !", "Décolle !"]
R_ = "voix éraillée et puissante, débit très rapide, sans pause"
GROUPES = [(0, 1, "Homme qui raconte un fait incroyable, ton grave, sérieux et intrigant, tendu, débit rapide"), (2, 2, f"Il commence tout bas, grave et menaçant, puis il explose et hurle la dernière phrase, {R_}"), (3, 3, f"Entraîneur de boxe furieux, il hurle de rage en face de quelqu'un, {R_}"),
           (4, 6, f"Il hurle, furieux et moqueur, il se moque de quelqu'un qui remet toujours à plus tard, {R_}"), (7, 7, f"Il hurle, scandalisé, à bout de patience, {R_}"), (8, 9, f"Il hurle de rage, exaspéré, il secoue quelqu'un, {R_}"),
           (10, 10, f"Entraîneur de boxe, il provoque et il hurle, {R_}"), (11, 11, f"Entraîneur de boxe, il hurle avec passion, il encourage, {R_}"), (12, 13, f"Il hurle d'enthousiasme, emporté, ébloui, {R_}"),
           (14, 15, "Il ne crie plus : voix basse, sincère et intense, très proche du micro, touché"), (16, 20, "Il hurle un compte à rebours de fusée, épique, la tension monte, il hurle le dernier mot de toutes ses forces")]
VX = os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "assets", "voix"); STYLE = ""; IDEES = [g[0] for g in GROUPES]; REFS = {0: VX + "/homme_pose.wav", 14: VX + "/homme_pose.wav"}      # les phrases posées partent de la même voix, sans cri
sv.AVANT = [.3] + [.4] * 20; sv.CHIFFRES.update({"20": "vingt", "120": "centvingt"})
sv.INDICE = "Trois, deux, un. Je commence lundi ! T'as jamais décollé. Quand j'aurai le temps. T'as déjà tout à bord. Décolle !"
# silence avant chaque phrase ; silence exact avant certains mots ; petit silence ajouté là où deux phrases s'enchaînent
BASE = [.30, .18, .32, .30, .30, .34, .34, .28, .24, .22, .28, .30, .26, .20, 1.15, .45, .50, .55, .55, .55, .62]
VIDES = {(2, 9): .30, (3, 2): .22, (14, 1): .50, (14, 6): .40, (14, 11): .45, (15, 3): .35, (16, 3): .25}
SUSPEND, LENTEUR, DEDANS = {(14, 11): .38, (15, 3): .28}, {}, {i: .22 for i in range(21)}; CHOIX, AUTRES = {0: 2, 2: 2, 3: 3, 4: 4, 7: 3, 8: 2, 10: 3, 11: 4, 12: 6, 14: 2, 16: 7}, {1: 1, 9: 3, 20: 5}      # la meilleure prise de chaque idée ; quelques phrases viennent d'une autre
def rythme():
    d = os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "assets", "decolle"); L, a, sr = ry.ouvre(d); vides = {}; precise(L, a, sr)
    for k, v in VIDES.items():                             # deux phrases enchaînées sans respirer : on n'invente pas de silence
        try: ry.resserre(L, a, sr, DEDANS, {k: v}); vides[k] = v
        except AssertionError as e: print(e)
    m = ry.ralentis(ry.resserre(L, a, sr, DEDANS, vides), LENTEUR, sr)
    for (i, k), v in SUSPEND.items(): m[i] = ry.suspend(m[i], k, v, sr)
    l, piste, t = ry.place(L, m, BASE, sr); ry.ecrit(d, l, piste, t, sr)
if __name__ == "__main__":
    os.makedirs(os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "assets", "decolle"), exist_ok=True)
    if sys.argv[1] == "--noter": sv.noter(sys.argv[2:])
    else: monte(sys.argv[1], sys.argv[1] + "/montee.wav", GROUPES, CHOIX, {14: .85, 15: .85}, AUTRES); sv.caler(sys.argv[1] + "/montee.wav", None, "decolle"); print("-----"); rythme()
