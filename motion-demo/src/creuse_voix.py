"""Voix du film « creuse » (« Lâche rien ! »).
Usage : python prise_vox.py film <VoxCPM2> creuse ../assets/voix/homme_crie.wav <prises> 1 2 3 4   (puis on choisit les prises : CHOIX)
        ACCENT=<dossier wav2vec2 français> python creuse_voix.py <prises>"""
import os, sys
import rythme as ry, scroll_voix as sv
from alignement import monte, precise
sv.SCRIPT = ["Voici comment passer de zéro à vingt mille euros par mois.", "En trente jours, et sans rien faire !", "Étape une…", "T'y as vraiment cru ?!", "C'est pas en faisant rien que tu vas gagner vingt mille euros !",
             "Monter un business, c'est comme chercher de l'or : faut creuser !", "Toi, tu creuses trois semaines. Rien. T'arrêtes !", "Nouvelle idée. Dix jours. Rien. T'arrêtes !", "Encore une autre. Deux jours. T'arrêtes !", "Regarde derrière toi ! Dix trous d'un mètre, et zéro euro !",
             "Et l'or, il était où ? À dix mètres. Juste en dessous !", "Dix fois un mètre ! T'avais déjà fait tout le travail, mais jamais au même endroit !", "C'est pas ton idée qui est nulle. C'est que t'arrêtes trop tôt !",
             "Le premier mois, tu verras rien. Le deuxième, rien. Le troisième, toujours rien !", "Et c'est là que tout le monde abandonne !",
             "Écoute-moi. Il te reste peut-être un mètre. Mais si tu poses la pelle, tu le sauras jamais.", "Je te promets pas vingt mille euros. Mais si t'arrêtes, je te promets zéro.",
             "Alors la voilà, ta méthode !", "Étape une : tu choisis un trou.", "Étape deux : tu creuses !", "Étape trois : tu lâches rien !"]
R_ = "voix éraillée et puissante, débit très rapide, sans pause"
GROUPES = [(0, 2, "Homme sûr de lui, vendeur souriant et enthousiaste, ton de publicité qui promet un secret, débit rapide, il ne crie pas"), (3, 4, f"Il explose d'un coup, il hurle, moqueur et furieux, en face de quelqu'un, {R_}"), (5, 5, f"Entraîneur de boxe, il crie une évidence, il secoue quelqu'un, {R_}"),
           (6, 8, f"Il hurle, furieux et moqueur, il se moque de quelqu'un qui abandonne toujours, {R_}"), (9, 9, f"Il hurle, scandalisé, à bout de patience, {R_}"), (10, 11, f"Il hurle de rage, exaspéré, il révèle une évidence, {R_}"), (12, 12, f"Entraîneur de boxe, il hurle avec passion, il secoue quelqu'un, {R_}"),
           (13, 14, f"Entraîneur de boxe, il hurle avec passion, la tension monte à chaque phrase, {R_}"), (15, 16, "Il ne crie plus : voix basse, sincère et intense, très proche du micro, touché"), (17, 20, "Il hurle un plan d'attaque, épique, la tension monte à chaque phrase, il hurle la dernière phrase de toutes ses forces")]
VX = os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "assets", "voix"); STYLE = ""; IDEES = [g[0] for g in GROUPES]; REFS = {0: VX + "/homme_pose.wav", 15: VX + "/homme_pose.wav"}      # les phrases posées partent de la même voix, sans cri
sv.AVANT = [.3] + [.4] * 20; sv.CHIFFRES.update({"20": "vingt", "000": "mille", "0": "zero", "3e": "troisieme", "2e": "deuxieme", "1er": "premier"})
sv.INDICE = "Voici comment passer de zéro à vingt mille euros par mois. Étape une. T'y as vraiment cru ? Tu creuses trois semaines. Rien. T'arrêtes ! Dix trous d'un mètre. Le deuxième, rien. Tu lâches rien !"
# silence avant chaque phrase ; silence exact avant certains mots ; petit silence ajouté là où deux phrases s'enchaînent
BASE = [.20, .20, .28, .42, .30, .34, .40, .42, .42, .46, .42, .34, .34, .36, .30, 1.25, .60, .70, .45, .40, .40]
VIDES = {(6, 5): .20, (7, 4): .20}
SUSPEND, LENTEUR, DEDANS = {(15, 1): .34, (15, 7): .30, (16, 7): .30}, {}, {i: .22 for i in range(21)}; CHOIX, AUTRES = {0: 3, 3: 3, 5: 3, 6: 1, 9: 4, 10: 4, 12: 1, 13: 2, 15: 1, 17: 4}, {}      # la meilleure prise de chaque idée ; quelques phrases viennent d'une autre
def rythme():
    d = os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "assets", "creuse"); L, a, sr = ry.ouvre(d); vides = {}; precise(L, a, sr)
    for k, v in VIDES.items():                             # deux phrases enchaînées sans respirer : on n'invente pas de silence
        try: ry.resserre(L, a, sr, DEDANS, {k: v}); vides[k] = v
        except AssertionError as e: print(e)
    m = ry.ralentis(ry.resserre(L, a, sr, DEDANS, vides), LENTEUR, sr)
    for (i, k), v in SUSPEND.items(): m[i] = ry.suspend(m[i], k, v, sr)
    l, piste, t = ry.place(L, m, BASE, sr); ry.ecrit(d, l, piste, t, sr)
if __name__ == "__main__":
    os.makedirs(os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "assets", "creuse"), exist_ok=True)
    if sys.argv[1] == "--noter": sv.noter(sys.argv[2:])
    else: monte(sys.argv[1], sys.argv[1] + "/montee.wav", GROUPES, CHOIX, {0: .9, 1: .9, 2: .9, 15: .85, 16: .85}, AUTRES); sv.caler(sys.argv[1] + "/montee.wav", None, "creuse"); print("-----"); rythme()
