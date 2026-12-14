import sys,subprocess,numpy as np
from pairs import info
# Instantes de mudança na tela (30 fps) de um lado, numa janela: python3 when.py par lado t0 t1 [y0 y1]
n=int(sys.argv[1]); side=sys.argv[2]; t0=float(sys.argv[3]); t1=float(sys.argv[4])
y0=float(sys.argv[5]) if len(sys.argv)>5 else 0.08; y1=float(sys.argv[6]) if len(sys.argv)>6 else 0.92
ip,an,off=info(n); f=ip if side=='ip' else an
W,H=90,195
p=subprocess.run(['ffmpeg','-v','error','-i',f,'-to',str(t1),'-vf',f'fps=30:start_time=0,scale={W}:{H},format=gray','-f','rawvideo','-'],capture_output=True)  # sem busca: o Android grava com quadros variáveis
a=np.frombuffer(p.stdout,np.uint8).reshape(-1,H,W).astype(np.float32)[int(t0*30):,int(y0*H):int(y1*H)]
d=np.abs(np.diff(a,axis=0)).mean(axis=(1,2))
for i,v in enumerate(d):
    if v>float(__import__('os').environ.get('TH','0.4')): print(f'{t0+(i+1)/30:.2f} {v:.1f}', end=' | ')
print()
