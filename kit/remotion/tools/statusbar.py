"""Barra de status limpa (9:41, sinal, Wi-Fi e bateria cheia) no lugar da barra
gravada no iPhone (ícone de gravação, Dynamic Island, "◀ WhatsApp", bateria fraca).

Geometria medida nas capturas do iPhone (1179 px de largura): hora em x 149–281,
y 69–106; ícones em x 845–1080, y 67–108; a barra ocupa y 0–150.
"""
from PIL import Image, ImageDraw, ImageFont
import numpy as np

BASE_W = 1179
BAR_H = 150
SS = 4  # supersampling
FONT = '/usr/share/fonts/opentype/inter/Inter-SemiBold.otf'


def _overlay(color):
    W, H = BASE_W * SS, BAR_H * SS
    im = Image.new('RGBA', (W, H), (0, 0, 0, 0))
    d = ImageDraw.Draw(im)
    s = SS
    # hora
    f = ImageFont.truetype(FONT, 53 * s)
    d.text((149 * s, 87 * s), '9:41', font=f, fill=color, anchor='lm')
    # sinal: 4 barras (x 845–905)
    bw, gap = 11 * s, 5 * s
    x = 845 * s
    for i, h in enumerate([14, 21, 28, 35]):
        d.rounded_rectangle([x, (105 - h) * s, x + bw, 105 * s], radius=3 * s, fill=color)
        x += bw + gap
    # Wi-Fi: três arcos (centro em x 953, y 104)
    cx, cy = 953 * s, 106 * s
    for r, wdt in [(38, 8), (25, 8)]:
        d.arc([cx - r * s, cy - r * s, cx + r * s, cy + r * s], start=225, end=315, fill=color, width=wdt * s)
    d.pieslice([cx - 12 * s, cy - 12 * s, cx + 12 * s, cy + 12 * s], start=225, end=315, fill=color)
    # bateria (x 1003–1080)
    x0, y0, x1, y1 = 1003 * s, 70 * s, 1069 * s, 104 * s
    d.rounded_rectangle([x0, y0, x1, y1], radius=10 * s, outline=color, width=3 * s)
    d.rounded_rectangle([x0 + 6 * s, y0 + 6 * s, x1 - 6 * s, y1 - 6 * s], radius=6 * s, fill=color)
    d.rounded_rectangle([x1 + 4 * s, 81 * s, x1 + 9 * s, 93 * s], radius=2 * s, fill=color)
    return im.resize((BASE_W, BAR_H), Image.LANCZOS)


_cache = {}


def overlay_for(width, dark_text):
    key = (width, dark_text)
    if key not in _cache:
        col = (0, 0, 0, 255) if dark_text else (255, 255, 255, 255)
        ov = _overlay(col)
        h = round(BAR_H * width / BASE_W)
        _cache[key] = np.array(ov.resize((width, h), Image.LANCZOS)).astype(np.float32) / 255.0
    return _cache[key]


def clean(frame):
    """frame: numpy uint8 HxWx3 (tela inteira do iPhone). Devolve uma cópia limpa."""
    h_img, w_img, _ = frame.shape
    ov = overlay_for(w_img, False)
    bar_h = ov.shape[0]
    # cor de fundo: média de uma faixa logo acima do conteúdo, nas bordas
    probe = np.concatenate([frame[2:bar_h // 3, 2:w_img // 12], frame[2:bar_h // 3, -w_img // 12:-2]], axis=1)
    bg = np.median(probe.reshape(-1, 3), axis=0)
    lum = 0.299 * bg[0] + 0.587 * bg[1] + 0.114 * bg[2]
    ov = overlay_for(w_img, lum > 150)
    out = frame.copy()
    region = np.empty((bar_h, w_img, 3), np.float32)
    region[:] = bg
    a = ov[..., 3:4]
    region = region * (1 - a) + ov[..., :3] * 255.0 * a
    out[:bar_h] = np.clip(region, 0, 255).astype(np.uint8)
    return out


if __name__ == '__main__':
    import sys
    src, dst = sys.argv[1], sys.argv[2]
    im = np.array(Image.open(src).convert('RGB'))
    Image.fromarray(clean(im)).save(dst)


# ---------------------------------------------------------------- Android
# Geometria medida nas gravações do Android (1080 px de largura): hora em
# x 32–130, y 34–68; ícones em x 830–1042; a barra ocupa y 0–100.
A_BASE_W = 1080
A_BAR_H = 100


def _overlay_android(color):
    s = SS
    W, H = A_BASE_W * s, A_BAR_H * s
    im = Image.new('RGBA', (W, H), (0, 0, 0, 0))
    d = ImageDraw.Draw(im)
    f = ImageFont.truetype('/usr/share/fonts/opentype/inter/Inter-Medium.otf', 44 * s)
    d.text((32 * s, 52 * s), '9:41', font=f, fill=color, anchor='lm')
    # Wi-Fi (centro x 880)
    cx, cy = 880 * s, 70 * s
    for r, wdt in [(32, 7), (21, 7)]:
        d.arc([cx - r * s, cy - r * s, cx + r * s, cy + r * s], start=225, end=315, fill=color, width=wdt * s)
    d.pieslice([cx - 10 * s, cy - 10 * s, cx + 10 * s, cy + 10 * s], start=225, end=315, fill=color)
    # sinal (triângulo cheio, estilo Android) x 925–965
    d.polygon([(925 * s, 68 * s), (965 * s, 68 * s), (965 * s, 34 * s)], fill=color)
    # bateria horizontal x 985–1040
    x0, y0, x1, y1 = 985 * s, 37 * s, 1036 * s, 65 * s
    d.rounded_rectangle([x0, y0, x1, y1], radius=9 * s, fill=color)
    d.rounded_rectangle([x1 + 3 * s, 46 * s, x1 + 7 * s, 56 * s], radius=2 * s, fill=color)
    return im.resize((A_BASE_W, A_BAR_H), Image.LANCZOS)


_acache = {}


def clean_android(frame):
    h_img, w_img, _ = frame.shape
    bar_h = round(A_BAR_H * w_img / A_BASE_W)
    probe = np.concatenate([frame[2:bar_h // 4, 2:w_img // 30], frame[2:bar_h // 4, w_img // 2 - 20:w_img // 2 + 20]], axis=1)
    bg = np.median(probe.reshape(-1, 3), axis=0)
    lum = 0.299 * bg[0] + 0.587 * bg[1] + 0.114 * bg[2]
    key = (w_img, lum > 150)
    if key not in _acache:
        col = (0, 0, 0, 255) if lum > 150 else (255, 255, 255, 255)
        ov = _overlay_android(col).resize((w_img, bar_h), Image.LANCZOS)
        _acache[key] = np.array(ov).astype(np.float32) / 255.0
    ov = _acache[key]
    out = frame.copy()
    region = np.empty((bar_h, w_img, 3), np.float32); region[:] = bg
    a = ov[..., 3:4]
    region = region * (1 - a) + ov[..., :3] * 255.0 * a
    out[:bar_h] = np.clip(region, 0, 255).astype(np.uint8)
    return out
