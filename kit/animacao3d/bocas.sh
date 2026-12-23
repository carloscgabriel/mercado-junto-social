#!/bin/bash
# Gera as bocas (Rhubarb, reconhecedor fonético, serve para português) de todas as falas de uma peça.
# Uso: ./bocas.sh cenas/<peça>     lê voz/*.mp3 e grava voz/*.json
set -e
cd "$(dirname "$0")"
for f in "$1"/voz/*.mp3; do
  b="${f%.mp3}"; ffmpeg -v error -y -i "$f" -ac 1 -ar 44100 /tmp/fala.wav
  ferramentas/rhubarb/rhubarb -q -r phonetic -f json -o "$b.json" /tmp/fala.wav && echo "$b.json"
done
