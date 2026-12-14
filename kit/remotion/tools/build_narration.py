"""Narração dos vídeos de tela dividida, com a narração gravada em 06/12.

Lê tools/narracao.json (cadeia de tratamento da voz e, para cada vídeo, a tomada e o trecho
de cada frase, na ordem das seções; a última frase vai na tela final) e src/videos.gen.json
(quadros de cada seção, gerado pelo make_split.py). Trata cada tomada inteira (filtro de graves,
redução de ruído, portão suave, equalização, de-esser, compressão), corta as frases, põe cada
uma no início da sua seção (+ "narr_at") e normaliza o vídeo inteiro em -16 LUFS / -1,5 dBTP.
Saída: public/narracao/<id>.wav; marca "narration": true no videos.gen.json.
Uso: python3 tools/build_narration.py [id ...]   (gravações em MJ_NARR)
"""
import json, os, subprocess, sys, tempfile
import numpy as np

HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.join(HERE, '..')
SRC = os.environ.get('MJ_NARR', '/mnt/user-data/uploads/Mercado Junto/Midia/02 Gravacoes brutas/Narracao 2026-12-06')
SR = 48000


def load(path, af=None):
    cmd = ['ffmpeg', '-v', 'error', '-i', path]
    if af:
        cmd += ['-af', af]
    cmd += ['-ac', '1', '-ar', str(SR), '-f', 'f32le', '-']
    return np.frombuffer(subprocess.run(cmd, capture_output=True, check=True).stdout, np.float32).copy()


def fade(x, a=0.025, b=0.06):
    na, nb = int(a * SR), int(b * SR)
    x[:na] *= np.linspace(0, 1, na)
    x[-nb:] *= np.linspace(1, 0, nb)
    return x


def main(only):
    cfg = json.load(open(os.path.join(HERE, 'narracao.json')))
    gen_path = os.path.join(ROOT, 'src', 'videos.gen.json')
    gen = json.load(open(gen_path))
    os.makedirs(os.path.join(ROOT, 'public', 'narracao'), exist_ok=True)
    cache = {}
    for vid, lines in cfg['videos'].items():
        if only and vid not in only:
            continue
        g = gen[vid]
        starts, at = [], 0
        for s in g['sections']:
            starts.append((at, s.get('narr_at', 0.2)))
            at += sum(p['frames'] for p in s['parts'])
        starts.append((at, 0.25))  # tela final
        total = at + round(g['end'].get('dur', 2.5) * 30)
        track = np.zeros(int(total / 30 * SR) + SR, np.float32)
        report = []
        for i, (ln, (f0, off)) in enumerate(zip(lines, starts)):
            if ln['take'] not in cache:
                cache[ln['take']] = load(os.path.join(SRC, ln['take']), cfg['chain'])
            src = cache[ln['take']]
            a, b = max(0, ln['a'] - 0.05), ln['b'] + 0.12
            clip = fade(src[int(a * SR):int(b * SR)].copy())
            t = f0 / 30 + off
            k = int(t * SR)
            track[k:k + len(clip)] += clip
            nxt = (starts[i + 1][0] / 30 + starts[i + 1][1]) if i + 1 < len(starts) else total / 30
            report.append(f'  frase {i + 1}: {t:5.2f}–{t + len(clip) / SR:5.2f}s (próxima em {nxt:5.2f}s) {ln["text"]}')
            if t + len(clip) / SR > nxt - 0.1:
                report[-1] += '   <<< SOBREPÕE'
        track = track[:int(total / 30 * SR)]
        with tempfile.TemporaryDirectory() as td:
            raw = os.path.join(td, 'raw.wav')
            subprocess.run(['ffmpeg', '-v', 'error', '-y', '-f', 'f32le', '-ar', str(SR), '-ac', '1', '-i', '-', raw],
                           input=track.tobytes(), check=True)
            meas = subprocess.run(['ffmpeg', '-hide_banner', '-i', raw, '-af', 'loudnorm=I=-16:TP=-1.5:LRA=9:print_format=json',
                                   '-f', 'null', '-'], capture_output=True, text=True).stderr
            m = json.loads(meas[meas.rindex('{'):meas.rindex('}') + 1])
            af = (f"loudnorm=I=-16:TP=-1.5:LRA=9:measured_I={m['input_i']}:measured_TP={m['input_tp']}:"
                  f"measured_LRA={m['input_lra']}:measured_thresh={m['input_thresh']}:offset={m['target_offset']}:linear=true")
            dst = os.path.join(ROOT, 'public', 'narracao', f'{vid}.wav')
            subprocess.run(['ffmpeg', '-v', 'error', '-y', '-i', raw, '-af', af, '-ar', str(SR), '-ac', '2', '-c:a', 'pcm_s16le', dst], check=True)
        g['narration'] = True
        print(vid, f'{total / 30:.1f}s'); print('\n'.join(report))
    json.dump(gen, open(gen_path, 'w'), ensure_ascii=False, indent=1)


if __name__ == '__main__':
    main(set(sys.argv[1:]))
