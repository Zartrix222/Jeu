"""La musique de toutes les vidéos : l'instrumentale envoyée par l'utilisateur, à employer dans chaque nouveau film (surtout au moment sérieux).
    import musique_defaut as md; md.joue(pose, "zik", t0, t1, md.depuis(X["mot"], t0), .74)      # la basse tombe sur « mot »
Le fichier n'est pas dans le dépôt, qui est public. S'il manque (nouvelle session), le demander à l'utilisateur et le mettre dans assets/musique/musique.mp3."""
import hashlib, os, subprocess
import numpy as np
from sons_neon import SR, bords, filt
FICHIER = os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "assets", "musique", "musique.mp3")
EMPREINTE = "59de813c3e0be55c3ec6386ea083b0a52e86983668efa2d77bad7b3d0f2a9d5f"      # sha256 : pour reconnaître le bon fichier
TPS, BASSE, TOUR, SAUT, DUREE = .46971, 5.07, 15.031, 21.55, 42.89      # un temps ; entrée de la basse ; huit mesures ; où l'on peut revenir huit mesures en arrière sans que ça s'entende ; durée. Sol dièse mineur
GAMME = (68, 71, 75, 76, 80, 83, 87, 88)                 # notes qui vont avec, pour les bruitages
_z = None


def son():
    global _z
    if _z is None:
        if not os.path.exists(FICHIER): raise SystemExit("il manque assets/musique/musique.mp3 : la musique de l'utilisateur n'est pas dans le dépôt, qui est public. La lui redemander.")
        if hashlib.sha256(open(FICHIER, "rb").read()).hexdigest() != EMPREINTE: print("attention : ce n'est pas exactement le même fichier qu'avant, vérifier TPS, BASSE et SAUT")
        _z = np.frombuffer(subprocess.run(["ffmpeg", "-v", "error", "-i", FICHIER, "-f", "f32le", "-ac", "2", "-ar", str(SR), "-"], check=True, capture_output=True).stdout, np.float32).reshape(-1, 2).astype(float)
    return _z


def depuis(mot, t0):
    """d'où partir dans la musique, à l'instant t0 du film, pour que la basse entre à l'instant « mot »"""
    a = BASSE - (mot - t0); assert a >= 0, f"la musique doit commencer au plus {BASSE} s avant le mot"; return a


def prolonge(a, dd):
    """dd secondes de musique à partir de la seconde a, en rejouant huit mesures autant de fois qu'il en faut"""
    z = son(); m = z[int(a * SR):]; j = int((SAUT - a) * SR); w = int(.05 * SR)
    while len(m) - int(1.2 * SR) < dd * SR and a < SAUT: q = z[int((SAUT - TOUR) * SR) - w:]; u = np.linspace(0, np.pi / 2, w)[:, None]; m = np.concatenate([m[:j - w], m[j - w:j] * np.cos(u) + q[:w] * np.sin(u), q[w:]]); j += int(TOUR * SR)
    assert len(m) >= dd * SR - 1, "musique trop courte"; return m[:int(dd * SR)].copy()


def joue(pose, bus, t0, t1, a, g, att=.25, rel=.05): pose(bus, t0, bords(prolonge(a, t1 - t0), att, rel), g)      # att, rel : durées d'entrée et de sortie


def sous_la_voix(zik, lent): zik = zik - .55 * lent * filt(zik, [700, 4200], "band", 1); return zik * (1 - .52 * lent)      # elle baisse en douceur sous la voix ; lent : 0 sans voix, 1 avec
