"""Enregistre une prise de la voix du film « memoire ». Usage : python memoire_prise.py <dossier Qwen3-TTS-12Hz-1.7B-VoiceDesign> prise.wav
La voix est décrite par un texte : elle n'imite personne. Environ 7 min sur 2 cœurs. Ensuite : python memoire_voix.py prise.wav"""
import sys
import soundfile as sf, torch
from qwen_tts import Qwen3TTSModel
import memoire_voix, scroll_voix
VOIX = ("Voix off de femme française adulte, timbre médium légèrement grave, moderne et élégant, proche du micro. Phrases courtes, finales affirmées et descendantes, "
        "rythme soutenu, calme et sûre d'elle, une pointe de malice. Très naturelle.")
torch.set_num_threads(2); m = Qwen3TTSModel.from_pretrained(sys.argv[1], device_map="cpu", dtype=torch.bfloat16); torch.manual_seed(1)
w, sr = m.generate_voice_design(text="\n".join(scroll_voix.SCRIPT), language="French", instruct=VOIX, max_new_tokens=1300); sf.write(sys.argv[2], w[0], sr)
