#!/bin/bash
# Renderiza peças do kit das redes e gera os arquivos para publicar em out/:
#   vídeos (remix-*, dica-*): out/<id>.mp4 — H.264, 30 fps, AAC, até ~10 MB (Buffer/Instagram/TikTok)
#   imagens (post-*, capa-facebook, banner-youtube): out/<id>.png e out/<id>.jpg
# Uso: ./render_kit.sh <id> [<id> ...]
# CRF=16 TAXA=8M ./render_kit.sh <id>   para peça de letra e cor chapada (conversa-*): sem isso, o último quadro sai diferente do primeiro
cd "$(dirname "$0")"
mkdir -p out
for id in "$@"; do
  node render_stills.mjs $id 2>&1 | grep -v -i memory | tail -1
  if [ -f out/$id.raw.mp4 ]; then
    ffmpeg -v error -y -i out/$id.raw.mp4 -c:v libx264 -profile:v high -level 4.1 -pix_fmt yuv420p -crf ${CRF:-23} -maxrate ${TAXA:-4M} -bufsize 8M \
      -preset veryfast -c:a aac -b:a 128k -ar 48000 -movflags +faststart out/$id.mp4 && rm -f out/$id.raw.mp4 && \
      echo "ok $id: $(du -h out/$id.mp4 | cut -f1)"
  elif [ -f out/$id.png ]; then
    python3 -c "from PIL import Image; Image.open('out/$id.png').convert('RGB').save('out/$id.jpg', quality=92)" && echo "ok $id"
  fi
done
