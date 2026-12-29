#!/usr/bin/env bash
# Installe le moteur de voix (Higgs TTS 3) dans un dossier hors du dépôt : une vingtaine de Go, quelques minutes. Ce qui est déjà là et intact n'est pas retéléchargé.
#   ./installe_voix.sh /chemin/moteur     ->  moteur/py (Python), moteur/higgs (modèle), moteur/fr (calage des mots en français)
set -euo pipefail
D=$(mkdir -p "${1:?dossier où installer}" && cd "$1" && pwd); HF=https://huggingface.co; mkdir -p "$D/higgs" "$D/fr"
prend() { # adresse fichier empreinte
  if [ -f "$2" ] && echo "$3  $2" | sha256sum -c --status; then echo "déjà là : $2"; return; fi
  echo "télécharge : $2"; curl -fsSL --retry 6 --retry-delay 10 --retry-all-errors -C - -o "$2.part" "$1"; echo "$3  $2.part" | sha256sum -c --status || { echo "empreinte différente : $2" >&2; rm -f "$2.part"; exit 1; }; mv "$2.part" "$2"
}
B=$HF/bosonai/higgs-tts-3-4b/resolve/main; F=$HF/jonatasgrosman/wav2vec2-large-xlsr-53-french/resolve/main
prend $B/model.safetensors "$D/higgs/model.safetensors" 2f7965264c360b38180885006944aa16bd1de20f4e6cff79f6473bfcf8ae3d5a & A=$!
prend $F/pytorch_model.bin "$D/fr/pytorch_model.bin" 2fc4760bab7bf7d0d6c06e9b7f829a27a3e66eefee3733f53c88dbedf6607f2e & C=$!
prend $B/config.json "$D/higgs/config.json" 2ead4442c079ee35c2123a5b197e126e18eccfc0bdb65d31c94767e75d7864d4
prend $B/tokenizer.json "$D/higgs/tokenizer.json" eb883de2de5adc5113f1f02b54830a0ea7cd6ef191cde65c41aceb3737d4d1c1
prend $B/LICENSE "$D/higgs/LICENSE" 0382189330b87c38517530e4e5bf0c9dfeb6c7bfbe62812577ddcb73e09a60c5
prend $F/config.json "$D/fr/config.json" ee87cfb5a4ad72d24b79eb26ab4b7c26ecc2adc1c0e0e6bc6c91e551d884ef43
prend $F/vocab.json "$D/fr/vocab.json" e83a3c849e480757fabd9fe927b870581e926407bcc7e1b6dcc8bda1e78a8d78
# réglages du codec audio : un petit fichier du paquet sglang-omni (Apache 2.0)
prend https://files.pythonhosted.org/packages/78/b7/4cdf7e49768796cd489ea0fb7c8cf6cdc2e05b7e3fa2f25e4797296b8f38/sglang_omni-0.3.0.tar.gz "$D/higgs/sglang_omni-0.3.0.tar.gz" 214392bade5dccdfbd2a3e83c11686a08978a0defcd3656db5793e81debe90bd
tar -xzOf "$D/higgs/sglang_omni-0.3.0.tar.gz" sglang_omni-0.3.0/sglang_omni/models/higgs_tts/configs/higgs_audio_v2_tokenizer.json > "$D/higgs/higgs_audio_v2_tokenizer.json"
if ! "$D/py/bin/python" -c "import torch, torchaudio, transformers, soundfile, scipy" 2>/dev/null; then
  python3 -m venv "$D/py"; "$D/py/bin/pip" install -q --upgrade pip; "$D/py/bin/pip" install -q --no-cache-dir torch==2.16.0 torchaudio==2.11.1 transformers==5.27.1 soundfile==0.14.0 scipy==1.18.1
fi
wait $A; wait $C
echo "prêt. Prises : $D/py/bin/python src/prise_higgs.py film $D/higgs <film> prises 1 2 3   puis   ACCENT=$D/fr $D/py/bin/python src/<film>_voix.py prises"
