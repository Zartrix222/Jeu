"""Voix du film « lapin » : même outil que scroll_voix.py, autre texte.
Usage : python lapin_voix.py prise.wav   ou   python lapin_voix.py --noter a.wav b.wav"""
import os, subprocess, sys, tempfile
import scroll_voix as sv, rythme as ry
sv.SCRIPT = ["Je vais lire dans vos pensées.", "Choisissez une carte. Une seule.", "Regardez-la bien.", "Retenez-la.", "Je mélange.", "Et je retire la vôtre.", "Regardez.", "Votre carte a disparu.", "Je ne me trompe jamais.", "Vous voulez le secret ?",
             "Voici les cartes du début. Et celles de la fin.", "Aucune n'est la même.", "Je les ai toutes changées.", "Vous avez regardé la vôtre.", "Des autres, vous avez juste retenu : un roi noir, une dame rouge.",
             "L'idée a plus de cent ans. Et on tombe encore dedans.", "Mais ce n'était pas le seul tour.", "Au début, il y avait un lapin.", "Il est parti devant vous.", "À quelle seconde ?", "Retournez au début."]
sv.AVANT = [.35] + [.5] * 20                     # premier découpage, refait par rythme()
# silence avant chaque phrase : long pour choisir sa carte, pendant le mélange (le lapin s'en va) et pour chercher sa carte
BASE = [.25, .55, .85, .55, 2.60, 3.70, .95, 2.60, .60, .70, .65, .55, .45, .60, .50, .65, .65, .60, .60, .55, .95]
VIDES = {(1, 3): .55, (10, 5): .60, (15, 6): .50}
LENTEUR = {0: .78, 2: .86, 5: .83, 8: .84, 9: .78, 13: .86, 16: .84, 18: .84, 19: .82}                                     # phrases dites trop vite dans la prise : débit rapporté (.85 = 15 % plus lent)
sv.INDICE = "Je vais lire dans vos pensées. Une carte, un roi noir, une dame rouge, un lapin. À quelle seconde ?"
def rythme(): d = os.path.join(os.path.dirname(__file__), "..", "assets", "lapin"); L, a, sr = ry.ouvre(d); m = ry.egalise(ry.ralentis(ry.resserre(L, a, sr, {}, VIDES), LENTEUR, sr)); ry.ecrit(d, *ry.place(L, m, BASE, sr), sr)
if __name__ == "__main__":
    if sys.argv[1] == "--noter": sv.noter(sys.argv[2:])
    else: sv.caler(sys.argv[1], None, "lapin"); rythme()
