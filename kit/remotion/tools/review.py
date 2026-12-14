"""Folhas de conferência de um vídeo de tela dividida: quadros por momento (seção).
python3 tools/review.py V1_30 out/MercadoJunto-V1-30.mp4 /tmp/rev  [por_secao]"""
import json, subprocess, sys
from PIL import Image, ImageDraw
vid, mp4, pref = sys.argv[1:4]; k = int(sys.argv[4]) if len(sys.argv) > 4 else 4
g = json.load(open('src/videos.gen.json'))[vid]
ts = []; at = 0
for s in g['sections']:
    d = sum(p['frames'] for p in s['parts'])
    for j in range(k):
        ts.append(((at + d * (j + 0.5) / k) / 30, s['caption'].split('\n')[0]))
    at += d
ts.append(((at + 40) / 30, 'fim'))
ims = []
for t, c in ts:
    p = subprocess.run(['ffmpeg', '-v', 'error', '-ss', f'{t:.3f}', '-i', mp4, '-frames:v', '1', '-vf', 'crop=1080:1580:0:120,scale=432:632',
                        '-f', 'rawvideo', '-pix_fmt', 'rgb24', '-'], capture_output=True)
    im = Image.frombytes('RGB', (432, 632), p.stdout); ImageDraw.Draw(im).text((4, 4), f'{t:.1f}s', fill='yellow'); ims.append(im)
per = 12
for n in range(0, len(ims), per):
    ch = ims[n:n + per]; cols = 6; rows = (len(ch) + cols - 1) // cols
    S = Image.new('RGB', (cols * 436, rows * 636), 'black')
    for i, im in enumerate(ch): S.paste(im, ((i % cols) * 436, (i // cols) * 636))
    S.save(f'{pref}_{n // per + 1}.jpg', quality=85); print(f'{pref}_{n // per + 1}.jpg')
