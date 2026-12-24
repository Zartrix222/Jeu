"""Enregistre une prise de la voix du film « scroll ». Usage : python scroll_prise.py <dossier Qwen3-TTS-12Hz-1.7B-VoiceDesign> prise.wav [femme|homme]
La voix est décrite par un texte : elle n'imite personne. Environ 5 min sur 2 cœurs. Ensuite : python scroll_voix.py prise.wav
La phrase d'accroche a été refaite à part (graine 105, « scrolles » écrit « skrolles » pour une prononciation nette) : accroche en 4e argument."""
import sys
import soundfile as sf, torch
from qwen_tts import Qwen3TTSModel
from scroll_voix import SCRIPT
VOIX = {"femme": "Voix de femme française, la trentaine, très douce et chaleureuse, posée, proche du micro. Débit lent et naturel, avec de vraies pauses et de légères respirations, comme si elle parlait à un ami le soir. Sincère, jamais publicitaire.",
        "homme": "Homme français, la trentaine, voix grave, douce et rassurante, proche du micro, ton de confidence. Débit lent, naturel, pauses entre les phrases, comme un podcast du soir."}
torch.set_num_threads(2); m = Qwen3TTSModel.from_pretrained(sys.argv[1], device_map="cpu", dtype=torch.bfloat16); torch.manual_seed(11)
if len(sys.argv) > 4: torch.manual_seed(105); SCRIPT = [SCRIPT[0].replace("scrolles", "skrolles"), SCRIPT[1]]
w, sr = m.generate_voice_design(text="\n".join(SCRIPT), language="French", instruct=VOIX[sys.argv[3] if len(sys.argv) > 3 else "femme"], max_new_tokens=900); sf.write(sys.argv[2], w[0], sr)
