"""Trechos sincronizados iPhone + Android para os vídeos de tela dividida (V1, V2, V3).

Lê tools/videos.json (roteiro de cada vídeo: seções com legenda e quem age, e trechos com
tempos das gravações) e gera, para cada trecho, dois arquivos com o mesmo número de quadros
em public/cenas/: <id>_ip.mp4 e <id>_an.mp4 (720 x 1560, 30 fps, barra de status limpa,
desfoques aplicados) e o último quadro de cada um em PNG. Escreve src/videos.gen.json com os
quadros de cada trecho e as marcas (toques e destaques) já convertidas em quadros.

Tempos de um trecho:
- "ip": [início, fim] na gravação do iPhone; "an": [início, fim] na do Android (padrão:
  os do iPhone + deslocamento do par). Início igual ao fim = imagem parada.
- "speed" vale para o lado "lead" (padrão "ip"); o outro lado é esticado para caber.
Marcas (cada uma no relógio do seu lado, "t" ou "t0"/"t1"/"tt"):
- "taps": [{"side", "t", "x", "y"}] — toque (x, y em frações da tela).
- "boxes": [{"side", "t0", "t1", "rect": [x0, y0, x1, y1], "text", "tt"}] — moldura na linha
  que muda no celular de quem recebe; o selo com o texto aparece em "tt". Com o texto
  "Sumiu", a moldura some logo depois de "tt" (a linha saiu) e fica só o selo. Os tempos podem
  passar do fim do trecho (a moldura continua no trecho seguinte).
- "blur": [{"side", "rect", "until"}] — desfoque; "until" no relógio do iPhone.
- "cam": arquivo da pasta de gravações com a câmera (MJ_CAMERA), "t": [início, fim], "speed" — tomada
  em tela cheia, no lugar dos dois celulares (sem toques, molduras nem nomes). Entre duas tomadas seguidas, corte
  seco; entre tomada e telas, dissolução.
- "holds": [{"side", "t", "d"}] — imagem parada por d segundos no instante t (para caber a narração);
  "hold_end": segundos parados no último quadro; "dur": duração fixa do trecho (no lugar de "speed").
Seção: "narr_at" = segundos depois do início da seção em que a frase da narração começa (padrão 0,2).

Uso: python3 tools/make_split.py [id_do_video ...]
"""
import json, os, subprocess, sys
import numpy as np
from PIL import Image, ImageFilter
sys.path.insert(0, os.path.dirname(__file__))
from statusbar import clean, clean_android

HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.join(HERE, '..')
OUT = os.path.join(ROOT, 'public', 'cenas')
SRC = os.environ.get('MJ_VIDEOS', '/mnt/user-data/uploads/Mercado Junto/Midia/02 Gravacoes brutas/Telas 2026-12-03')
CAM = os.environ.get('MJ_CAMERA', '/mnt/user-data/uploads/Mercado Junto/Midia/02 Gravacoes brutas/Camera 2026-12-06 e 07')
W, H, FPS = 720, 1560, 30

# par: (início do iPhone no nome do arquivo, fim do Android no nome, deslocamento em s).
# tempo_android = tempo_iphone + deslocamento. Calibrado em 05/12 pelos eventos de cada par,
# com os quadros exatos do Android: o celular que recebe a mudança a mostra 0,4 a 0,6 s depois
# do toque de quem age. Trechos podem trazer "an" próprio quando um evento pede outro ajuste.
PAIRS = {
    2: ('18-14-09', '181436', 0.70),
    4: ('18-18-37', '181908', 0.33),
    7: ('18-20-56', '182110', -0.09),
    9: ('18-23-21', '182337', 0.20),
    11: ('18-26-23', '182819', 0.70),
    13: ('18-44-00', '184452', 0.83),
}


def path(pair, side):
    a, b, _ = PAIRS[pair]
    if side == 'ip':
        return f'{SRC}/iPhone/ScreenRecording_12-03-2026 {a}_1.mp4'
    return f'{SRC}/Android/Screen_Recording_20261203_{b}.mp4'


def frames_cfr(src, t0, t1, n):
    """iPhone (60 quadros/s constantes): busca direta."""
    if t1 - t0 < 1e-3:
        args, vf, cnt = ['-ss', f'{t0:.3f}', '-i', src], f'scale={W}:{H}:flags=lanczos', 1
    else:
        speed = (t1 - t0) / (n / FPS)
        args = ['-ss', f'{t0:.3f}', '-t', f'{t1 - t0 + 0.3:.3f}', '-i', src]
        vf, cnt = f'setpts=(PTS-STARTPTS)/{speed:.5f},fps={FPS},scale={W}:{H}:flags=lanczos', n
    p = subprocess.run(['ffmpeg', '-v', 'error', *args, '-vf', vf, '-frames:v', str(cnt),
                        '-f', 'rawvideo', '-pix_fmt', 'rgb24', '-'], capture_output=True, check=True)
    a = np.frombuffer(p.stdout, np.uint8).reshape(-1, H, W, 3)
    return [a[min(i, len(a) - 1)] for i in range(n)]


_PTS = {}


def frames_vfr(src, t0, t1, n):
    """Android (grava só quando a tela muda): para cada quadro de saída, o último quadro
    da gravação com horário <= ao pedido. A busca direta do ffmpeg pegaria o próximo quadro
    (que pode estar segundos à frente, depois de uma tela parada)."""
    if src not in _PTS:
        out = subprocess.check_output(['ffprobe', '-v', 'error', '-select_streams', 'v', '-show_entries',
                                       'frame=pts_time', '-of', 'csv=p=0', src]).decode().split()
        _PTS[src] = [float(x) for x in out]
    pts = _PTS[src]
    want = [t0 + (t1 - t0) * k / n for k in range(n)]
    need = {}
    for k, t in enumerate(want):
        idx = max(0, max((i for i, p in enumerate(pts) if p <= t + 1e-4), default=0))
        need.setdefault(idx, []).append(k)
    last = max(need)
    p = subprocess.Popen(['ffmpeg', '-v', 'fatal', '-i', src, '-vf', f'scale={W}:{H}:flags=lanczos',
                          '-vsync', 'passthrough', '-frames:v', str(last + 1), '-f', 'rawvideo',
                          '-pix_fmt', 'rgb24', '-'], stdout=subprocess.PIPE)
    res = [None] * n
    size = W * H * 3
    for i in range(last + 1):
        buf = p.stdout.read(size)
        if len(buf) < size:
            break
        if i in need:
            fr = np.frombuffer(buf, np.uint8).reshape(H, W, 3)
            for k in need[i]:
                res[k] = fr
    p.stdout.close()
    p.wait()
    prev = next(f for f in res if f is not None)
    for k in range(n):
        res[k] = prev = res[k] if res[k] is not None else prev
    return res


def blur(fr, rects):
    if not rects:
        return fr
    im = Image.fromarray(fr)
    for x0, y0, x1, y1 in rects:
        box = (int(x0 * W), int(y0 * H), int(x1 * W), int(y1 * H))
        im.paste(im.crop(box).filter(ImageFilter.GaussianBlur(14)), box)
    return np.array(im)


def encode(frs, dst):
    tmp = dst + '.part.mp4'
    enc = subprocess.Popen(['ffmpeg', '-v', 'error', '-y', '-f', 'rawvideo', '-pix_fmt', 'rgb24',
                            '-s', f'{W}x{H}', '-r', str(FPS), '-i', '-', '-c:v', 'libx264',
                            '-preset', 'veryfast', '-crf', '15', '-pix_fmt', 'yuv420p', '-g', '15',
                            '-movflags', '+faststart', tmp], stdin=subprocess.PIPE)
    for f in frs:
        enc.stdin.write(f.tobytes())
    enc.stdin.close()
    enc.wait()
    os.replace(tmp, dst)
    Image.fromarray(frs[-1]).save(dst[:-4] + '_last.png')  # para a transição e a tela final


def build_cam(pid, p):
    """Tomada com a câmera, em tela cheia (1080 x 1920): {"cam": arquivo, "t": [início, fim], "speed"}."""
    t0, t1 = p['t']
    sp = p.get('speed', 1.0)
    n = max(1, int(round((t1 - t0) / sp * FPS)))
    dst = os.path.join(OUT, f'{pid}_cam.mp4')
    # leve acerto de contraste e cor, igual em todas as tomadas
    vf = (f"setpts=(PTS-STARTPTS)/{sp},fps={FPS},scale=1080:1920:force_original_aspect_ratio=increase,crop=1080:1920,"
          "eq=contrast=1.05:saturation=1.07,format=yuv420p")
    subprocess.run(['ffmpeg', '-v', 'error', '-y', '-ss', str(t0), '-i', os.path.join(CAM, p['cam']), '-t', str(t1 - t0),
                    '-vf', vf, '-frames:v', str(n), '-an', '-c:v', 'libx264', '-crf', '16', '-preset', 'veryfast', dst], check=True)
    got = int(subprocess.run(['ffprobe', '-v', 'error', '-count_frames', '-select_streams', 'v', '-show_entries',
                              'stream=nb_read_frames', '-of', 'csv=p=0', dst], capture_output=True, text=True).stdout.strip())
    # o último quadro exato (a dissolução para as telas parte dele; outro quadro dá um "pulo")
    subprocess.run(['ffmpeg', '-v', 'error', '-y', '-i', dst, '-vf', f'select=eq(n\\,{got - 1})', '-frames:v', '1',
                    dst[:-4] + '_last.png'], check=True)
    return {'frames': got, 'taps': [], 'boxes': [], 'cam': True}


def build_part(pid, p):
    if 'cam' in p:
        return build_cam(pid, p)
    pair = p['pair']
    off = PAIRS[pair][2]
    i0, i1 = p['ip']
    a0, a1 = p.get('an', [i0 + off, i1 + off])
    lead = p.get('lead', 'ip')
    span = (i1 - i0) if lead == 'ip' else (a1 - a0)
    n = max(1, int(round(p['dur'] * FPS))) if 'dur' in p else max(1, int(round(span / p['speed'] * FPS)))
    rng = {'ip': (i0, i1), 'an': (a0, a1)}

    def frame_of(side, t):
        s0, s1 = rng[side]
        if s1 - s0 < 1e-6:
            raise ValueError(f'{pid}: marca no lado {side}, que está parado')
        return int(round((t - s0) / (s1 - s0) * n))

    # pausas na imagem (para a narração): "holds" = [{"side", "t", "d"}] congela o quadro do instante t
    # por d segundos; "hold_end" = segundos parados no último quadro
    holds = sorted((min(n - 1, max(0, frame_of(h['side'], h['t']))), int(round(h['d'] * FPS))) for h in p.get('holds', []))
    if p.get('hold_end'):
        holds.append((n - 1, int(round(p['hold_end'] * FPS))))

    def out_of(f):
        return f + sum(d for h, d in holds if h < f)

    order = []
    for k in range(n):
        order.append(k)
        for h, d in holds:
            if h == k:
                order += [k] * d
    for side, getter, cl in (('ip', frames_cfr, clean), ('an', frames_vfr, clean_android)):
        t0, t1 = rng[side]
        bl = [b for b in p.get('blur', []) if b['side'] == side]
        frs = []
        for k, f in enumerate(getter(path(pair, side), t0, t1, n)):
            t = i0 + k / n * (i1 - i0)  # "until" no relógio do iPhone
            frs.append(blur(cl(f), [b['rect'] for b in bl if t < b.get('until', 1e9)]))
        encode([frs[k] for k in order], os.path.join(OUT, f'{pid}_{side}.mp4'))
    taps = [{'side': t['side'], 'frame': out_of(frame_of(t['side'], t['t'])), 'x': t['x'], 'y': t['y']}
            for t in p.get('taps', [])]
    boxes = [{'side': b['side'], 'f0': out_of(frame_of(b['side'], b['t0'])), 'f1': out_of(frame_of(b['side'], b['t1'])),
              'ft': out_of(frame_of(b['side'], b.get('tt', b['t0']))), 'rect': b['rect'], 'text': b.get('text', ''),
              'gone': b.get('text') == 'Sumiu', 'cont': bool(b.get('cont'))}
             for b in p.get('boxes', [])]
    return {'frames': len(order), 'taps': taps, 'boxes': boxes}


def main(only):
    os.makedirs(OUT, exist_ok=True)
    spec = json.load(open(os.path.join(HERE, 'videos.json')))
    gen_path = os.path.join(ROOT, 'src', 'videos.gen.json')
    gen = json.load(open(gen_path)) if os.path.exists(gen_path) else {}
    for vid, v in spec.items():
        if only and vid not in only:
            continue
        secs = []
        for si, s in enumerate(v['sections']):
            parts = []
            for pi, p in enumerate(s['parts']):
                pid = f'{vid}_{si}_{pi}'
                parts.append({'src': pid, **build_part(pid, p)})
                print(pid, parts[-1]['frames'], 'quadros', flush=True)
            secs.append({'caption': s['caption'], 'sub': s.get('sub', ''), 'actor': s.get('actor', ''), 'parts': parts,
                         'narr_at': s.get('narr_at', 0.2)})
        gen[vid] = {'sections': secs, 'end': v.get('end', {}), 'labels': v['labels']}
        json.dump(gen, open(gen_path, 'w'), ensure_ascii=False, indent=1)
        tot = sum(p['frames'] for s in secs for p in s['parts'])
        print(vid, 'total', tot, 'quadros', f'{tot / FPS:.1f}s + tela final')


if __name__ == '__main__':
    main(set(sys.argv[1:]))
