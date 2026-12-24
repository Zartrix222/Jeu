"""Voix du film « domino » : même outil que scroll_voix.py, autre texte.
Usage : python domino_voix.py prise.wav   ou   python domino_voix.py --noter a.wav b.wav"""
import os, subprocess, sys, tempfile
import rythme as ry, scroll_voix as sv
sv.SCRIPT = ["Pensez à une chose que vous repoussez.", "Vous l'avez ? Gardez-la en tête.", "Pour vous y mettre, vous attendez la motivation.", "Comme une batterie, qui se rechargerait toute seule.",
             "En fait, c'est une dynamo.", "Elle s'allume quand vous tournez.", "D'abord le geste. Ensuite l'envie.", "Reste à trouver le premier geste. Trois règles.",
             "Un. Tout petit.", "Un domino peut en renverser un autre, une fois et demie plus grand.", "Partez de cinq millimètres. Le vingt-neuvième dépasse la tour Eiffel.", "Alors, ne rangez pas la maison. Ouvrez un tiroir.",
             "Deux. Déjà commencé.", "Deux cartes de fidélité. Huit cases vides. Ou dix, dont deux déjà cochées.", "Même effort. Mais la seconde, on la finit presque deux fois plus souvent.",
             "Regardez en haut à droite.", "Deux cases étaient cochées avant le début. Et vous êtes encore là.",
             "Trois. Une heure, un endroit.", "Un jour, ça n'arrive jamais. Après le café, dans la cuisine, ça arrive.", "Alors. Votre chose ? Quel est son plus petit geste ?", "Il reste une case. Celle-là, je ne peux pas la cocher.", "À vous."]
sv.AVANT = [.35] + [.5] * 21                     # premier découpage, refait par rythme()
# silence avant chaque phrase : plus long quand l'image a quelque chose à montrer (chaîne qui finit de tomber, tour Eiffel, carte à regarder, geste à trouver)
BASE = [.30, .75, .50, .40, .55, .40, .50, .55, .50, .50, 1.65, 1.05, .50, .50, .50, .55, 1.05, .60, .45, .60, 2.40, .90]
VIDES = {(1, 2): .75, (6, 3): .55, (7, 6): .50, (10, 4): 1.45, (11, 6): .80, (14, 2): .50, (16, 7): .80, (18, 5): .75, (19, 1): .45, (19, 3): .95, (20, 4): .60}
TEMPO = 1.12                                     # la prise est un peu lente : accélérée sans changer la hauteur
sv.INDICE = "Une batterie, une dynamo. Un domino. Partez de cinq millimètres. Le vingt-neuvième dépasse la tour Eiffel. Déjà commencé."
def rythme(): d = os.path.join(os.path.dirname(__file__), "..", "assets", "domino"); L, a, sr = ry.ouvre(d); m = ry.resserre(L, a, sr, {8: .5, 12: .5, 13: .5, 17: .5}, VIDES); ry.ecrit(d, *ry.place(L, m, BASE, sr), sr)
if __name__ == "__main__":
    if sys.argv[1] == "--noter": sv.noter(sys.argv[2:])
    else:
        with tempfile.TemporaryDirectory() as d: p = d + "/prise.wav"; subprocess.run(["ffmpeg", "-nostdin", "-v", "error", "-i", sys.argv[1], "-af", f"atempo={TEMPO}", p], check=True); sv.caler(p, None, "domino")
        rythme()
