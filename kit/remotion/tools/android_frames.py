import subprocess, sys, os
import numpy as np
from PIL import Image
sys.path.insert(0, os.path.dirname(__file__))
from statusbar import clean_android
A='/mnt/user-data/uploads/Mercado Junto/Midia/02 Gravacoes brutas/Telas 2026-12-03/Android/Screen_Recording_20261203_{}.mp4'
OUT=os.path.join(os.path.dirname(__file__),'..','public','caps')
FR={'A_lista_meio':('183414',104),'A_lista_topo':('183414',1.0),'A_resultados':('181127',13.1),'A_quantidade':('181127',14.6),
    'A_pedido':('184452',37.5),'A_permissoes':('184712',9.1)}
for name,(f,t) in FR.items():
    subprocess.run(['ffmpeg','-v','error','-y','-ss',str(t),'-i',A.format(f),'-frames:v','1','/tmp/af.png'],check=True)
    a=np.array(Image.open('/tmp/af.png').convert('RGB'))
    Image.fromarray(clean_android(a)).save(os.path.join(OUT,f'clean_{name}.png'))
    print(name, a.shape)
