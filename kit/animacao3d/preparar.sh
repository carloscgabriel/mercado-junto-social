#!/bin/bash
# Instala o que a animação 3D usa num ambiente Linux novo. Leva de 1 a 3 minutos. Pode rodar de novo sem problema.
set -e
cd "$(dirname "$0")"
P="python3 -m pip install -q --break-system-packages"
python3 -c "import bpy" 2>/dev/null || $P bpy==5.3.1
python3 -c "import cv2" 2>/dev/null || $P opencv-python-headless
python3 -c "import PIL, numpy" 2>/dev/null || $P pillow numpy
if [ ! -x ferramentas/rhubarb/rhubarb ]; then
  mkdir -p ferramentas && cd ferramentas
  curl -sL -o r.zip https://github.com/DanielSWolf/rhubarb-lip-sync/releases/download/v1.14.0/Rhubarb-Lip-Sync-1.14.0-Linux.zip
  python3 -c "import zipfile; zipfile.ZipFile('r.zip').extractall('.')" && mv Rhubarb-Lip-Sync-1.14.0-Linux rhubarb && rm r.zip && chmod +x rhubarb/rhubarb
  cd ..
fi
python3 -c "import bpy, cv2; print('Blender', bpy.app.version_string, '| OpenCV', cv2.__version__)"
ferramentas/rhubarb/rhubarb --version | head -2
command -v ffmpeg >/dev/null && echo "ffmpeg ok"
