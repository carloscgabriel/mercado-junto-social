# Limpa as capturas de tela do Android (barra de status, barra de navegação e selo da Pasta Segura no canto).
import sys, os
import numpy as np
from PIL import Image
sys.path.insert(0, os.path.dirname(__file__))
from statusbar import clean_android
SRC = '/mnt/user-data/uploads/Mercado Junto/Midia/02 Gravacoes brutas/Telas 2026-12-03/Android/Capturas/Screenshot_20261203_{}.jpg'
OUT = os.path.join(os.path.dirname(__file__), '..', 'public', 'caps')
NAV_Y = 2205  # início da barra de navegação (1080 x 2340)
ref = np.array(Image.open(os.path.join(OUT, 'clean_A_lista_meio.png')).convert('RGB'))
CAPS = {'A_desfazer': '214635', 'A_foto': '214754'}
for name, f in CAPS.items():
    a = np.array(Image.open(SRC.format(f)).convert('RGB'))
    if name == 'A_foto':      # resto de texto rolado aparecendo logo abaixo da barra do app
        a[245:275, 140:164] = a[245:275, 300:301]
    a = clean_android(a)
    a[NAV_Y:] = ref[NAV_Y:]   # barra de navegação clara, igual às outras capturas
    for y in range(2136, NAV_Y):                       # triângulo branco com o selo azul: espelha o lado esquerdo
        x0 = 1080 - (y - 2136) - 6
        a[y, x0:] = a[y, :1080 - x0][::-1]
    Image.fromarray(a).save(os.path.join(OUT, f'clean_{name}.png'))
    print(name, a.shape)
