# Tiras dos dois celulares (busca direta: no Android pode mostrar um quadro um pouco à frente; para instantes exatos use when.py)
import sys,subprocess,numpy as np
from PIL import Image,ImageDraw
from pairs import info
n=int(sys.argv[1]); t0=float(sys.argv[2]); t1=float(sys.argv[3]); st=float(sys.argv[4]); side=sys.argv[5] if len(sys.argv)>5 else 'both'
extra=float(sys.argv[6]) if len(sys.argv)>6 else 0
ip,an,off=info(n); off+=extra
W=300;H=650
def fr(f,t):
    p=subprocess.run(['ffmpeg','-v','error','-ss',f'{max(0,t):.3f}','-i',f,'-frames:v','1','-vf',f'scale={W}:{H}','-f','rawvideo','-pix_fmt','rgb24','-'],capture_output=True)
    if len(p.stdout)<W*H*3: return Image.new('RGB',(W,H),'gray')
    return Image.frombytes('RGB',(W,H),p.stdout)
ts=list(np.arange(t0,t1+1e-6,st))
k=2 if side=='both' else 1
cols=min(len(ts), 6 if k==2 else 10)
rows=(len(ts)+cols-1)//cols
S=Image.new('RGB',(cols*(k*W+14),rows*(H+16)),'white'); d=ImageDraw.Draw(S)
for i,t in enumerate(ts):
    x=(i%cols)*(k*W+14); y=(i//cols)*(H+16)
    if side in('both','ip'): S.paste(fr(ip,t),(x,y+16))
    if side in('both','an'): S.paste(fr(an,t+off),(x+(W+4 if side=='both' else 0),y+16))
    d.text((x+2,y+2),f'ip t={t:.2f}  an={t+off:.2f}',fill='black')
S.save(f'/tmp/strip_{n}.jpg',quality=80); print(f'/tmp/strip_{n}.jpg', 'off',off)
