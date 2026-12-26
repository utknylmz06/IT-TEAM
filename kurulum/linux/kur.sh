#!/bin/bash
cd "$(dirname "$(readlink -f "$0")")"
URL="https://github.com/utknylmz06/IT-TEAM/releases/download/v1.0.0/itteam-q4.gguf"
hata() { echo "$1"; echo "$(date) $1" >> hata.log; echo "Sorun surerse hata.log dosyasini gelistiriciye gonderin."; read -r -p "Enter..."; exit 1; }
command -v curl >/dev/null || sudo apt-get install -y curl || hata "curl kurulamadi."
if ! command -v ollama >/dev/null; then
  [ "$(df --output=avail -k / | tail -1)" -gt 5000000 ] || hata "En az 5 GB bos yer acin."
  curl -fsSL --retry 3 https://ollama.com/install.sh | sh || hata "Ollama kurulamadi. Interneti kontrol edin."
fi
if ! curl -s localhost:11434 >/dev/null; then
  nohup ollama serve >/dev/null 2>&1 &
  sleep 8
  curl -s localhost:11434 >/dev/null || hata "Ollama baslatilamadi."
fi
if ! ollama show itteam-q4 >/dev/null 2>&1; then
  if [ ! -f itteam-q4.gguf ]; then
    curl -fL --retry 3 -C - -o itteam-q4.part "$URL" || hata "Model indirilemedi."
    mv itteam-q4.part itteam-q4.gguf
  fi
  ollama create itteam-q4 -f Modelfile || hata "Model hazirlanamadi."
fi
chmod +x IT-TEAM-AI-x86_64.AppImage baslat.sh
echo "Kurulum tamam."
