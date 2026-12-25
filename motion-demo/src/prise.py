"""Enregistre une prise de voix pour un film. Usage : python prise.py <dossier Qwen3-TTS-12Hz-1.7B-VoiceDesign> memoire|domino|canard|lapin|crochet prise.wav [graine]
La voix est décrite par un texte : elle n'imite personne. Environ 7 min sur 2 cœurs. Ensuite : python <film>_voix.py prise.wav"""
import importlib, sys
import soundfile as sf, torch
from qwen_tts import Qwen3TTSModel
importlib.import_module(sys.argv[2] + "_voix"); import scroll_voix
VOIX = ("Voix off de femme française adulte, timbre médium légèrement grave, moderne et élégant, proche du micro. Phrases courtes, finales affirmées et descendantes, "
        "rythme soutenu, calme et sûre d'elle, une pointe de malice. Très naturelle.")
torch.set_num_threads(2); m = Qwen3TTSModel.from_pretrained(sys.argv[1], device_map="cpu", dtype=torch.bfloat16); torch.manual_seed(int(sys.argv[4]) if len(sys.argv) > 4 else 1)
w, sr = m.generate_voice_design(text="\n".join(scroll_voix.SCRIPT), language="French", instruct=VOIX, max_new_tokens=1300); sf.write(sys.argv[3], w[0], sr)
