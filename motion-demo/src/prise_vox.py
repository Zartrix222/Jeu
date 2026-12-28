"""Prises de voix avec VoxCPM2 (Apache 2.0, 48 kHz). La voix est décrite par un texte : elle n'imite personne.
Usage : python prise_vox.py essai  <dossier VoxCPM2> sortie.wav "description" graine          (invente une voix sur une phrase d'essai)
        python prise_vox.py film   <dossier VoxCPM2> memoire reference.wav dossier graine...    (dit le film idée par idée avec cette voix, une prise par graine)
Ensuite : python montage_voix.py memoire prise.wav dossier/*.wav, puis python memoire_voix.py prise.wav"""
import importlib, os, sys, time
import numpy as np, soundfile as sf, torch
if not hasattr(torch.jit, "script"): torch.jit.script = lambda f: f      # absent des torch récents ; VoxCPM ne s'en sert que pour aller plus vite
from voxcpm import VoxCPM
ESSAI = "Retenez ces trois mots. Citron. Clé. Nuage. Dans cinquante secondes, je vous les redemande. Facile ? Pas si sûr. Votre cerveau a déjà commencé à faire le tri."
STYLE = "Elle parle à un ami, voix chaude et naturelle, proche du micro"
def dit(m, texte, sortie, graine, **k):
    torch.manual_seed(graine); np.random.seed(graine); t = time.time(); w = m.generate(text=texte, cfg_value=float(os.environ.get("CFG", 2)), inference_timesteps=k.pop("pas", 10), **k); sr = m.tts_model.sample_rate; sf.write(sortie, w, sr); print(f"{sortie} : {len(w) / sr:.1f} s en {time.time() - t:.0f} s", flush=True)
if __name__ == "__main__":
    torch.set_num_threads(int(os.environ.get("FILS", 4))); mode, modele = sys.argv[1:3]; m = VoxCPM(voxcpm_model_path=modele, enable_denoiser=False, optimize=False, device="cpu")
    if mode == "essai": dit(m, f"({sys.argv[4]}){ESSAI}", sys.argv[3], int(sys.argv[5]))
    else:
        film = importlib.import_module(sys.argv[3] + "_voix"); import scroll_voix as sv, voix_vraie as vv; ref, d = sys.argv[4:6]; os.makedirs(d, exist_ok=True); style, refs = getattr(film, "STYLE", STYLE + ", "), getattr(film, "REFS", {})      # un film peut avoir sa consigne et changer de voix de référence selon l'idée
        for g in map(int, sys.argv[6:]):                      # graine négative : la voix de référence continue sur sa lancée (plus fidèle, moins dirigée)
            fidele = dict(prompt_wav_path=ref, prompt_text=ESSAI) if g < 0 else {}; tout = []
            for a, b, jeu in film.GROUPES:
                if os.environ.get("IDEES") and str(a) not in os.environ["IDEES"].split(","): continue      # IDEES=6,13 : ne redit que ces idées
                f = f"{d}/idee_{g}_{a:02d}.wav"; dit(m, ("" if g < 0 else f"({style}{jeu})") + " ".join([vv.dit(l) for l in film.DIRE[a:b + 1]] if hasattr(film, "DIRE") else sv.SCRIPT[a:b + 1]), f, abs(g) * 100 + a, reference_wav_path=refs.get(a, ref), pas=int(os.environ.get("PAS", 14)), **fidele)
                x, sr = sf.read(f); x = np.trim_zeros(x); tout += [x, np.zeros(int(.6 * sr))]
            sf.write(f"{d}/prise_{g}.wav", np.concatenate(tout), sr)
