"""Voix du film « canard » : même outil que scroll_voix.py, autre texte.
Usage : python canard_voix.py prise.wav   ou   python canard_voix.py --noter a.wav b.wav"""
import os, subprocess, sys, tempfile
import numpy as np
import rythme as ry, scroll_voix as sv
sv.SCRIPT = ["Suivez la balle.", "Une seule règle : ne la quittez pas des yeux.", "C'est parti.", "Facile, pour l'instant.", "Vous l'avez toujours ?", "On accélère.", "Surtout, ne regardez rien d'autre.", "Stop.",
             "Gauche ? Milieu ? Droite ?", "À gauche. Bien joué.", "Mais ce n'était pas le vrai test.", "Et le canard, vous l'avez vu ?", "Il a traversé tout l'écran.", "Les gobelets étaient rouges.", "Le mur était bleu.",
             "La nappe n'avait pas de carreaux.", "Le cactus a doublé. Le soleil est devenu une lune.", "Tout a changé devant vous. Mais vous regardiez la balle.", "Votre cerveau ne filme pas tout. Il choisit.",
             "En mille neuf cent quatre-vingt-dix-neuf, dans une expérience, la moitié des gens n'a pas vu passer un gorille.", "Ici, il y avait sept pièges. Je vous en ai montré six.", "Le septième est encore là.", "Retournez au début."]
sv.AVANT = [.35] + [.5] * 22                     # premier découpage, refait par rythme()
# silence avant chaque phrase : long pendant le jeu (le canard passe avant « Stop »), pendant le compte à rebours et pendant le ralenti sur le canard
BASE = [.25, .35, .45, 1.30, 1.80, .90, .80, 4.30, .45, 3.30, .80, .70, .50, 1.60, .55, .55, .55, .70, .60, .55, .60, .50, .70]
VIDES = {(16, 4): .60, (17, 5): .50, (18, 6): .45, (20, 6): .45}
TEMPO = 1.0                      # la prise est déjà vive
sv.CHIFFRES["1999"] = "annee"
def mots_dits(m, a, sr, base=sv.mots_dits):       # Whisper écrit « 1999 » : on rend ses quatre mots
    out = []
    for w, x, y in base(m, a, sr):
        if sv.nu(w) != "annee": out.append([w, x, y]); continue
        l = ["mille", "neuf", "cent", "quatre-vingt-dix-neuf,"]; c = np.cumsum([0] + [len(z) for z in l]) / sum(map(len, l)); out += [[z, x + (y - x) * c[k], x + (y - x) * c[k + 1]] for k, z in enumerate(l)]
    return out
sv.mots_dits = mots_dits
sv.INDICE = "Suivez la balle. Les gobelets, la nappe, le cactus, le canard, un gorille. Gauche ? Milieu ? Droite ?"
LENTEUR = {0: .92, 2: .84, 4: .76, 7: .80, 10: .80, 11: .90, 13: .84, 15: .84, 19: .94, 21: .88, 22: .86}      # phrases dites trop vite dans la prise : débit rapporté
def rythme():
    d = os.path.join(os.path.dirname(__file__), "..", "assets", "canard"); L, a, sr = ry.ouvre(d); m = ry.resserre(L, a, sr, {8: .45, 9: .5}, VIDES)
    m = ry.egalise(ry.ralentis(m, LENTEUR, sr))
    ry.ecrit(d, *ry.place(L, m, BASE, sr), sr)
if __name__ == "__main__":
    if sys.argv[1] == "--noter": sv.noter(sys.argv[2:])
    else:
        with tempfile.TemporaryDirectory() as d: p = d + "/prise.wav"; subprocess.run(["ffmpeg", "-nostdin", "-v", "error", "-i", sys.argv[1], "-af", f"atempo={TEMPO}", p], check=True); sv.caler(p, None, "canard")
        rythme()
