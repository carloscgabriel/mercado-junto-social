"""Conferência automática dos trechos (public/cenas): lê o texto de um a cada N quadros (OCR)
e acusa códigos de acesso, e-mails pessoais, telefones e nomes de contatos.
Uso: python3 tools/check_privacy.py [passo]   (passo padrão: 3 quadros)
Os padrões ficam num arquivo à parte (MJ_PATTERNS, padrão /tmp/privacy_patterns.txt), nunca nesta pasta:
os códigos de acesso das contas de revisão não podem ficar gravados em arquivos do projeto."""
import glob, os, re, subprocess, sys
import numpy as np
from PIL import Image

HERE = os.path.dirname(os.path.abspath(__file__))
step = int(sys.argv[1]) if len(sys.argv) > 1 else 3
pats = [l.strip() for l in open(os.environ.get('MJ_PATTERNS', '/tmp/privacy_patterns.txt')) if l.strip() and not l.startswith('#')]
rx = re.compile('|'.join(pats), re.I)
W, H = 720, 1560
hits = 0
for f in sorted(glob.glob(os.path.join(HERE, '..', 'public', 'cenas', '*.mp4'))):
    p = subprocess.run(['ffmpeg', '-v', 'error', '-i', f, '-vf', f"select='not(mod(n\\,{step}))',scale=1440:3120",
                        '-vsync', '0', '-f', 'rawvideo', '-pix_fmt', 'gray', '-'], capture_output=True)
    a = np.frombuffer(p.stdout, np.uint8).reshape(-1, 3120, 1440)
    for i, fr in enumerate(a):
        Image.fromarray(fr).save('/tmp/ocr.png')
        txt = subprocess.run(['tesseract', '/tmp/ocr.png', '-', '--psm', '11'], capture_output=True, text=True).stdout
        m = rx.findall(txt)
        if m:
            hits += 1
            print(os.path.basename(f), 'quadro', i * step, sorted(set(m)))
print('fim:', hits, 'quadros com ocorrência')
