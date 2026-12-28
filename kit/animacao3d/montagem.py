"""Montagem da animação 3D: câmera 2D, quadros intermediários, legendas por palavra e trilha. No fim, confere o som sozinha.

Uso: python3 montagem.py cenas/<peça> <pasta dos quadros> <saida.mp4> [fps dos quadros, padrão 24]
     python3 montagem.py cenas/<peça> <pasta dos quadros> - <fps> quadros t1,t2,...     -> <peça>/conf_XX.XX.jpg, para olhar antes de montar
     PASSO=2 python3 montagem.py ...  quando a pasta é um rascunho gravado com o mesmo PASSO
Lê <peça>/roteiro.json (formato no README). Os quadros gravados podem ter menos de 30 por segundo: os intermediários são
calculados por fluxo óptico. Funciona bem em cena de fala; em movimento rápido, grave o trecho a 24 e ponha os extras em <pasta>_24/.
"""
import bisect, cv2, glob, json, math, os, subprocess, sys
import numpy as np
from PIL import Image, ImageDraw, ImageFont

KIT = os.path.dirname(os.path.abspath(__file__))
PECA = os.path.abspath(sys.argv[1]); PASTA = os.path.join(PECA, sys.argv[2]) if not os.path.isabs(sys.argv[2]) else sys.argv[2]; SAIDA = sys.argv[3]
FPS_IN = int(sys.argv[4]) if len(sys.argv) > 4 else 24
R = json.load(open(f'{PECA}/roteiro.json')); T = json.load(open(f'{PECA}/voz/tempos.json'))
FIM, TOM = R['fim'], R['tomadas']
W, H, FPS_OUT = 1080, 1920, 30
ease = lambda x: (lambda y: y * y * (3 - 2 * y))(max(0., min(1., x)))

# ---------------------------------------------------------------- legendas (palavra por palavra, com os tempos do alinhamento da voz)
blocos = []; pos = {}
marca = lambda w: w['text'].startswith('[') or w['text'].endswith(']')
for fala, quem, pal in R.get('legendas', []):
    f = R['falas'][fala]; ini = f['inicio']; ws = [w for w in T[f['arquivo']]['words'] if not marca(w)]; k = pos.get(fala, 0); it = []
    for p in pal:
        w = ws[k]; k += 1
        assert w['text'] == p, f'legenda diferente da fala {fala}: {p} / {w["text"]}'
        it.append((p, ini + w['start'], ini + w['end']))
    pos[fala] = k; blocos.append([it, tuple(R['cores'][quem]), it[0][1] - .05, it[-1][2] + .18, R.get('legenda_y', {}).get(fala, 262)])
for i in range(len(blocos) - 1):
    blocos[i][3] = min(blocos[i][3] + .25, blocos[i + 1][2])
for b in blocos:                                                                 # a legenda não passa para a tomada seguinte
    b[3] = min([b[3]] + [c for _, _, c in TOM if b[0][-1][2] - .03 <= c < b[3]])
F = {s: ImageFont.truetype(f'{KIT}/fontes/lilita.ttf', s) for s in range(60, 140, 2)}


def legenda(img, t):
    for it, cor, a, b, y0 in blocos:
        if not (a <= t < b): continue
        tam = 104 if len(it) <= 2 else 92
        f = F[tam]; esp = f.getlength(' ') * 1.35 + 4; linhas = [[]]; lar = 0
        for p in it:
            w = f.getlength(p[0])
            if linhas[-1] and lar + esp + w > 860: linhas.append([]); lar = 0
            linhas[-1].append((p, w)); lar += w + (esp if len(linhas[-1]) > 1 else 0)
        cam = Image.new('RGBA', (W, 420), (0, 0, 0, 0)); d = ImageDraw.Draw(cam); y = 70
        for ln in linhas:
            x = (W - sum(w for _, w in ln) - esp * (len(ln) - 1)) / 2
            for (p, a0, b0), w in ln:
                if t >= a0 - .02:
                    k = min(1, (t - a0 + .02) / .12); s = int(round((tam * (1 + .22 * math.sin(k * math.pi) * (1 - k * .3))) / 2) * 2); s = max(60, min(138, s)); g = F[s]
                    dx = (g.getlength(p) - w) / 2; c = cor if a0 <= t < b0 + .1 else (255, 255, 255)
                    d.text((x - dx, y - (s - tam) / 2), p, font=g, fill=c + (255,), stroke_width=9, stroke_fill=(14, 12, 24, 255))
                x += w + esp
            y += tam * 1.08
        c = np.asarray(cam).astype(np.float32); al = c[..., 3:] / 255
        reg = img[y0:y0 + 420].astype(np.float32); img[y0:y0 + 420] = (reg * (1 - al) + c[..., 2::-1] * al).astype(np.uint8)
    return img


# ---------------------------------------------------------------- etiqueta e carimbo na tela
def cartela(tipo, linhas, tam, giro, serie=''):
    """papel: etiqueta clara com faixa vermelha; carimbo: letras e moldura vermelhas, falhadas."""
    f = ImageFont.truetype(f'{KIT}/fontes/baloo.ttf', tam)
    lw = max(f.getlength(x) for x in linhas); w, h = int(lw + tam * 1.1), int(tam * 1.06 * len(linhas) + tam * (.78 if serie else .62)); c = Image.new('RGBA', (w + 60, h + 60), (0, 0, 0, 0)); d = ImageDraw.Draw(c)
    if tipo == 'papel':
        d.rounded_rectangle((36, 40, w + 36, h + 40), 16, fill=(10, 20, 30, 90)); d.rounded_rectangle((28, 28, w + 28, h + 28), 16, fill=(250, 245, 232, 255)); fx = tam * (.48 if serie else .30); d.rounded_rectangle((28, 28, w + 28, 28 + fx), 16, fill=(205, 58, 50, 255)); d.rectangle((28, 28 + fx / 2, w + 28, 28 + fx), fill=(205, 58, 50, 255)); cor, y0 = (38, 36, 46, 255), 28 + tam * .30 + (tam * .16 if serie else 0)
    else:
        cor, y0 = (214, 36, 34, 255), 28 + tam * .12
        d.rounded_rectangle((32, 32, w + 24, h + 24), 20, outline=cor, width=max(6, tam // 11)); d.rounded_rectangle((32 + tam // 5, 32 + tam // 5, w + 24 - tam // 5, h + 24 - tam // 5), 12, outline=cor, width=max(3, tam // 28))
    if serie:                                                                    # nome da série, pequeno, dentro da faixa
        g = ImageFont.truetype(f'{KIT}/fontes/baloo.ttf', int(tam * .36)); d.text((28 + w / 2, 28 + fx * .52), serie, font=g, fill=(255, 250, 238, 255), anchor='mm')
    for i, x in enumerate(linhas): d.text((28 + (w - f.getlength(x)) / 2, y0 + i * tam * 1.06 - (tam * .08 if tipo == 'papel' else -tam * .02)), x, font=f, fill=cor)
    if tipo != 'papel':                                                          # falhas da tinta
        a = np.asarray(c).copy(); r = np.random.default_rng(4); g = cv2.GaussianBlur(r.random(a.shape[:2]).astype(np.float32), (0, 0), 1.6); g2 = cv2.GaussianBlur(r.random(a.shape[:2]).astype(np.float32), (0, 0), 22)
        k = np.clip((g - g.mean()) / g.std() * .5 + (g2 - g2.mean()) / g2.std() * .35 + 1.45, 0, 1); a[..., 3] = (a[..., 3] * k * .96).astype(np.uint8); fundo = Image.new('RGBA', c.size, (0, 0, 0, 0)); ImageDraw.Draw(fundo).rounded_rectangle((30, 30, w + 26, h + 26), 20, fill=(250, 245, 232, 232)); c = Image.alpha_composite(fundo, Image.fromarray(a))
    return np.asarray(c.rotate(giro, Image.BICUBIC, expand=True))


CART = [(e, cartela(e['tipo'], e['linhas'], e.get('tam', 96), e.get('giro', 0), e.get('serie', ''))) for e in R.get('cartelas', [])]


def cartelas(img, t):
    for e, c in CART:
        a, b = e['de'], e['ate']
        if not a <= t < b: continue
        x = min(1, (t - a) / .11); s = (1 + .9 * (1 - x) ** 2) if e['tipo'] == 'carimbo' else 1 + .18 * math.sin(math.pi * x) * (1 - x * .5); op = min(1, x * 1.6) * min(1, (b - t) / .10 if e.get('some') else 1)
        h, w = c.shape[:2]; r = cv2.resize(c, (int(w * s), int(h * s)), interpolation=cv2.INTER_LINEAR) if abs(s - 1) > .003 else c; h, w = r.shape[:2]
        x0, y0 = int(e['x'] - w / 2), int(e['y'] - h / 2); xa, ya, xb, yb = max(0, x0), max(0, y0), min(W, x0 + w), min(H, y0 + h); q = r[ya - y0:yb - y0, xa - x0:xb - x0].astype(np.float32); al = q[..., 3:] / 255 * op
        img[ya:yb, xa:xb] = (img[ya:yb, xa:xb].astype(np.float32) * (1 - al) + q[..., 2::-1] * al).astype(np.uint8)
    return img


# ---------------------------------------------------------------- quadros gravados e intermediários
LINHA = sorted([(q / FPS_IN, f'{PASTA}/f_{q:04d}.png') for q in range(0, int(FIM * FPS_IN + 1e-6), int(os.environ.get('PASSO', 1)))] +
               [(int(f[-8:-4]) / 24, f) for f in glob.glob(f'{PASTA}_24/f_*.png')])
TEMPOS = [x[0] for x in LINHA]
DIS = cv2.DISOpticalFlow_create(cv2.DISOPTICAL_FLOW_PRESET_MEDIUM); pares, cache, vig = {}, {}, None


def fonte(q):
    if q not in cache:
        for k in [k for k in cache if k < q - 1]: del cache[k]
        cache[q] = cv2.imread(LINHA[q][1]); assert cache[q] is not None, f'quadro faltando: {LINHA[q][1]}'
    return cache[q]


def entre(q, a, mesma_tomada):
    """Quadro entre q e q+1 (0 <= a < 1), por fluxo óptico nos dois sentidos; onde as duas previsões discordam, usa o vizinho mais próximo."""
    A = fonte(q)
    if a < .02 or not mesma_tomada: return A
    B = fonte(q + 1)
    if q not in pares:
        pares.clear(); ga, gb = cv2.cvtColor(A, cv2.COLOR_BGR2GRAY), cv2.cvtColor(B, cv2.COLOR_BGR2GRAY)
        pares[q] = (DIS.calc(ga, gb, None), DIS.calc(gb, ga, None))
    f01, f10 = pares[q]; h, w = A.shape[:2]
    gx, gy = np.meshgrid(np.arange(w, dtype=np.float32), np.arange(h, dtype=np.float32))
    t0 = -(1 - a) * a * f01 + a * a * f10; t1 = (1 - a) ** 2 * f01 - a * (1 - a) * f10
    wa = cv2.remap(A, gx + t0[..., 0], gy + t0[..., 1], cv2.INTER_CUBIC, borderMode=cv2.BORDER_REPLICATE)
    wb = cv2.remap(B, gx + t1[..., 0], gy + t1[..., 1], cv2.INTER_CUBIC, borderMode=cv2.BORDER_REPLICATE)
    dif = cv2.GaussianBlur(cv2.absdiff(wa, wb).max(axis=2).astype(np.float32), (0, 0), 3)
    conf = np.clip(1 - (dif - 10) / 22, 0, 1)[..., None]
    mist = wa.astype(np.float32) * (1 - a) + wb.astype(np.float32) * a; perto = wa if a < .5 else wb
    return np.clip(mist * conf + perto.astype(np.float32) * (1 - conf), 0, 255).astype(np.uint8)


def ruido(t, s):
    return math.sin(t * 1.7 + s) * .6 + math.sin(t * 3.1 + s * 2.3) * .3 + math.sin(t * 5.3 + s * .7) * .1


def quadro(i):
    global vig
    t = i / FPS_OUT; q = max(0, bisect.bisect_right(TEMPOS, t + 1e-6) - 1)
    nome, t0, t1 = next((x for x in TOM if x[1] <= TEMPOS[q] + 1e-4 < x[2]), TOM[-1])
    pr = TEMPOS[q + 1] if q + 1 < len(TEMPOS) else 99
    im = entre(q, (t - TEMPOS[q]) / (pr - TEMPOS[q]), pr + 1e-4 < t1 and q + 1 < len(TEMPOS)); h, w = im.shape[:2]
    k = (t - t0) / (t1 - t0); c = R.get('camera2d', {}).get(nome, {})
    z0, z1 = c.get('zoom', [1, 1]); amp, dur = c.get('entrada', [0, 1])
    s = z0 + (z1 - z0) * ease(k) + amp * (1 - ease((t - t0) / dur))
    cw, ch = h * 9 / 16 / s, h / s; cx, cy = c.get('centro', [.5, .5])
    if 'passeio' in c: cx = c['passeio'][0] + (c['passeio'][1] - c['passeio'][0]) * ease(k)      # quadro mais largo que a tela
    x = (w - cw) * cx + ruido(t, 1) * 1.6; y = (h - ch) * cy + ruido(t, 7) * 1.6
    for bat, f in R.get('tremidas', []):
        if t > bat: y += f * math.exp(-(t - bat) * 9) * math.sin((t - bat) * 55)
    x = max(0, min(w - cw, x)); y = max(0, min(h - ch, y))
    o = cv2.warpAffine(im, np.float32([[W / cw, 0, -x * W / cw], [0, H / ch, -y * H / ch]]), (W, H), flags=cv2.INTER_LANCZOS4, borderMode=cv2.BORDER_REPLICATE)
    o = cv2.addWeighted(o, 1.55, cv2.GaussianBlur(o, (0, 0), 2.2), -.55, 0)
    if vig is None:
        yy, xx = np.mgrid[0:H, 0:W]; r = np.sqrt(((xx - W / 2) / (W * .72)) ** 2 + ((yy - H / 2) / (H * .66)) ** 2)
        vig = cv2.merge([(255 * np.clip(1.06 - .34 * r ** 2.4, .55, 1)).astype(np.uint8)] * 3)
    return legenda(cartelas(cv2.multiply(o, vig, scale=1 / 255), t), t)


# ---------------------------------------------------------------- trilha
def audio(saida):
    ent, fl = [], []

    def add(arq, t, ganho, extra=''):
        n = len(ent); ent.append(arq)
        fl.append(f'[{n}:a]aresample=48000,aformat=channel_layouts=stereo{extra},volume={ganho}dB,adelay={int(round(t * 1000))}:all=1[a{n}]'); return f'[a{n}]'
    voz = [add(f"{PECA}/voz/{f['arquivo']}.mp3", f['inicio'], 0, f",loudnorm=I={f.get('lufs', -16)}:TP=-2:LRA=9,aresample=48000") for f in R['falas'].values()]
    ef = [add(f'{PECA}/sfx/{a}.mp3', t, g) for a, t, g in R.get('efeitos', [])]
    fl.append(''.join(voz) + f'amix=inputs={len(voz)}:normalize=0,asplit=2[vz][sc]'); fim = '[vz]' + ''.join(ef); n = 1 + len(ef)
    if R.get('musica'):
        a, t, g = R['musica']; mu = add(f'{PECA}/sfx/{a}.mp3', t, g)
        fl.append(f'{mu}[sc]sidechaincompress=threshold=0.03:ratio=6:attack=60:release=350[md]'); fim += '[md]'; n += 1
    else:
        fl.append('[sc]anullsink')
    # asetpts antes do atrim: sem ele, o ffmpeg 6.1 descarta o silêncio inicial e o som inteiro adianta (erro de 23/12/2026)
    fl.append(f'{fim}amix=inputs={n}:normalize=0,asetpts=N/SR/TB,apad,atrim=0:{FIM},afade=t=out:st={FIM - .35}:d=0.35,loudnorm=I=-15:TP=-1.5:LRA=11,aresample=48000[o]')
    subprocess.check_call(['ffmpeg', '-v', 'error', '-y'] + sum((['-i', e] for e in ent), []) + ['-filter_complex', ';'.join(fl), '-map', '[o]', '-ac', '2', saida + '.wav'])
    # o loudnorm de uma passada erra o alvo em até 2 LU: mede e corrige para -15 LUFS, com o pico em -2 dB
    med = subprocess.run(['ffmpeg', '-hide_banner', '-i', saida + '.wav', '-af', 'ebur128', '-f', 'null', '-'], capture_output=True, text=True).stderr; lu = float(med[med.rindex('I:') + 2:].split()[0])
    subprocess.check_call(['ffmpeg', '-v', 'error', '-y', '-i', saida + '.wav', '-af', f'volume={-15 - lu:.2f}dB,alimiter=limit=0.79:attack=3:release=60:level=disabled', saida]); os.remove(saida + '.wav')


if __name__ == '__main__':
    modo = sys.argv[5] if len(sys.argv) > 5 else ''
    if modo == 'quadros':
        for x in sys.argv[6].split(','):
            cv2.imwrite(f'{PECA}/conf_{float(x):05.2f}.jpg', cv2.resize(quadro(int(round(float(x) * 30))), (405, 720), interpolation=cv2.INTER_AREA))
        sys.exit()
    if modo == 'parte':
        a0, b0 = map(int, sys.argv[6].split('-')); cv2.setNumThreads(1)
        p = subprocess.Popen(['ffmpeg', '-v', 'error', '-y', '-f', 'rawvideo', '-pix_fmt', 'rgb24', '-s', f'{W}x{H}', '-r', '30', '-i', '-', '-c:v', 'libx264', '-preset', 'veryfast',
                              '-crf', '19', '-threads', '1', '-pix_fmt', 'yuv420p', SAIDA], stdin=subprocess.PIPE)
        for i in range(a0, b0): p.stdin.write(quadro(i)[..., ::-1].tobytes())
        p.stdin.close(); sys.exit(p.wait())
    n = int(round(FIM * FPS_OUT)); m = n // 2; tmp = f'{PECA}/_tmp'; os.makedirs(tmp, exist_ok=True); audio(f'{tmp}/trilha.wav')
    ps = [subprocess.Popen([sys.executable, os.path.abspath(__file__), PECA, PASTA, f'{tmp}/{k}.mp4', str(FPS_IN), 'parte', f'{x}-{y}']) for k, (x, y) in enumerate(((0, m), (m, n)))]
    if any(x.wait() for x in ps): sys.exit('a montagem da imagem falhou')
    open(f'{tmp}/l.txt', 'w').write(''.join(f"file '{tmp}/{k}.mp4'\n" for k in (0, 1)))
    subprocess.check_call(['ffmpeg', '-v', 'error', '-y', '-f', 'concat', '-safe', '0', '-i', f'{tmp}/l.txt', '-i', f'{tmp}/trilha.wav', '-map', '0:v', '-map', '1:a', '-c:v', 'copy',
                           '-c:a', 'aac', '-b:a', '192k', '-movflags', '+faststart', SAIDA])
    print('montado:', SAIDA, flush=True)
    sys.exit(subprocess.call([sys.executable, f'{KIT}/../conferir_som.py', SAIDA, f'{PECA}/roteiro.json']))
