"""Voix du film « crochet » : même outil que scroll_voix.py, autre texte.
Usage : python crochet_voix.py prise.wav   ou   python crochet_voix.py --noter a.wav b.wav"""
import os, sys
import scroll_voix as sv, rythme as ry
sv.SCRIPT = ["Cette vidéo va vous garder jusqu'à la fin.", "Et elle va vous montrer comment.", "Dans cette boîte, il y a quelque chose qui vous appartient.", "Je l'ouvre à la fin.", "En attendant, voici mes quatre crochets.",
             "Numéro un : le mouvement.", "Fixez ce point. Ne regardez que lui.", "Raté.", "Quand quelque chose se met à bouger, votre œil y va. Souvent avant même que vous le décidiez.",
             "Numéro deux : le regard.", "Ces yeux vous fixent. Et vous les fixez aussi.", "Même un bébé de quelques jours fait ça.",
             "Numéro trois : le rythme.", "Depuis le début, l'image change sans arrêt.", "Et si j'arrêtais tout ?", "C'était long, non ?", "Votre pouce allait partir.",
             "Numéro quatre : la fin qui approche.", "Vous avez déjà fait le plus long. Partir maintenant, ce serait dommage.", "Mais il y a un cinquième crochet. Il est là depuis le début.", "La boîte.",
             "Votre cerveau déteste les phrases qui ne finissent pas.", "Alors il attend.", "Bon. On l'ouvre.", "C'est votre temps.", "Toutes les vidéos viennent chercher ça.", "Maintenant, vous savez comment elles font.", "Et celle-ci a tenu parole."]
sv.AVANT = [.35] + [.5] * 27                     # premier découpage, refait par rythme()
# silence avant chaque phrase : long après « Ne regardez que lui » (la balle surgit), après « Et si j'arrêtais tout ? » (tout s'arrête) et après « On l'ouvre »
BASE = [.25, .50, .60, .50, .85, .75, .85, 2.35, .60, .75, .85, .75, .75, .70, .55, 3.31, .60, .75, .75, .75, .70, .75, .75, 1.05, 1.65, .85, .70, .75]
VIDES = {(8, 11): .55, (10, 4): .60, (18, 7): .65, (19, 7): .60, (23, 1): .45}
LENTEUR = {1: .82, 14: .84, 15: .78, 24: .74}                                     # phrases dites trop vite dans la prise : débit rapporté (.85 = 15 % plus lent)
COUPE = (21, 8, .95)                             # « … les phrases qui ne finissent » [silence] « pas. »
sv.INDICE = "Cette vidéo va vous garder jusqu'à la fin. La boîte, quatre crochets, le mouvement, le regard, le rythme. Raté. Et celle-ci a tenu parole."
def rythme(): d = os.path.join(os.path.dirname(__file__), "..", "assets", "crochet"); L, a, sr = ry.ouvre(d); m = ry.egalise(ry.ralentis(ry.resserre(L, a, sr, {}, VIDES), LENTEUR, sr)); i, k, v = COUPE; m[i] = ry.suspend(m[i], k, v, sr); ry.ecrit(d, *ry.place(L, m, BASE, sr), sr)
if __name__ == "__main__":
    if sys.argv[1] == "--noter": sv.noter(sys.argv[2:])
    else: sv.caler(sys.argv[1], None, "crochet"); rythme()
