#!/bin/bash
# Renderiza os vídeos de tela dividida e gera os arquivos finais (H.264, 30 fps, narração em AAC)
cd "$(dirname "$0")"
for id in "$@"; do
  node render_stills.mjs $id 2>&1 | grep -v -i memory | tail -1
  ffmpeg -v error -y -i out/$id.raw.mp4 -c:v libx264 -profile:v high -level 4.1 -pix_fmt yuv420p -crf 18 -preset veryfast -c:a aac -b:a 160k -ar 48000 -movflags +faststart out/MercadoJunto-$id.mp4 && echo "ok $id"
done
