import sys,subprocess
from PIL import Image,ImageDraw
from pairs import info
# python3 grid.py saida.jpg par:lado:t [par:lado:t ...]  -> quadros com grade (frações 0.1) para achar coordenadas
out=sys.argv[1]; specs=sys.argv[2:]
W,H=360,780
ims=[]
for s in specs:
    n,side,t=s.split(':'); n=int(n); t=float(t)
    ip,an,off=info(n); f=ip if side=='ip' else an
    p=subprocess.run(['ffmpeg','-v','error','-ss',str(t),'-i',f,'-frames:v','1','-vf',f'scale={W}:{H}','-f','rawvideo','-pix_fmt','rgb24','-'],capture_output=True)
    im=Image.frombytes('RGB',(W,H),p.stdout); d=ImageDraw.Draw(im)
    for k in range(1,20):
        x=k*W/20; y=k*H/20
        c=(255,0,0) if k%2==0 else (255,170,170)
        d.line([(x,0),(x,H)],fill=c,width=1); d.line([(0,y),(W,y)],fill=c,width=1)
        if k%2==0: d.text((x+2,2),f'{k/20:.1f}',fill=(200,0,0)); d.text((2,y+2),f'{k/20:.1f}',fill=(200,0,0))
    d.text((150,H-14),s,fill=(0,0,255)); ims.append(im)
cols=min(5,len(ims)); rows=(len(ims)+cols-1)//cols
S=Image.new('RGB',(cols*(W+6),rows*(H+6)),'white')
for i,im in enumerate(ims): S.paste(im,((i%cols)*(W+6),(i//cols)*(H+6)))
S.save(out,quality=85)
