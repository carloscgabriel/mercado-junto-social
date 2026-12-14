#!/usr/bin/env python3
"""Monta uma peça nova do kit das redes a partir de um roteiro (kit/roteiros/*.json).

Uso:  python3 tools/montar.py ../roteiros/<id>.json

O roteiro diz o tipo da peça e as seções. Cada seção tem a legenda (texto na tela) e,
se for narrada, o arquivo da narração dessa frase (mp3 da ElevenLabs, baixado para
public/novas/). O script mede cada narração, ajusta a duração da seção para a fala
caber e grava:

  - tipo "remix": src/remix.gen.json (composição remix-<id>), reaproveitando seções de
    V1_15, V1_30, V2 e V3 (src/videos.gen.json). Se a fala for maior que o trecho, a
    imagem segura o último quadro (parte "hold").
  - tipo "dica":  src/dica.gen.json (composição dica-<id>), texto grande com captura
    opcional (public/caps/clean_*.png).
  - a trilha em public/novas/<id>.wav: cada frase começa NARR_AT s depois do início da
    seção, em -16 LUFS / -1,5 dBTP.

Formato do roteiro:
{
  "id": "2026-12-23-ceia-lista",          # vira remix-<id> ou dica-<id>
  "tipo": "remix" | "dica",
  "secoes": [
     # remix: "de" = V1_15 | V1_30 | V2 | V3; "secao" = índice da seção no vídeo de origem
     {"de": "V2", "secao": 1, "legenda": "A Ana põe o peru…", "sub": "", "narracao": "novas/<id>_1.mp3"},
     # dica: "imagem" (opcional) = arquivo em public/caps; "grande": true para frase curta de impacto
     {"legenda": "Cadê a lista\\ndo mercado?", "sub": "No grupo da família?", "imagem": "clean_IMG_0388.png",
      "narracao": "novas/<id>_1.mp3", "min": 2.5}
  ],
  "final": {"linha": "Grátis e sem anúncios", "narracao": "novas/<id>_fim.mp3", "dur": 3}
}
Sem "narracao", a seção dura "min" segundos (padrão 2,5 s; no remix, a duração do trecho).
"""
import json, math, os, subprocess, sys

FPS = 30
NARR_AT = 0.25      # a fala começa um pouco depois de a seção entrar
TAIL = 0.45         # respiro depois da fala, antes da próxima seção
ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
PUB = os.path.join(ROOT, 'public')


def dur(path):
    out = subprocess.check_output(['ffprobe', '-v', 'error', '-show_entries', 'format=duration', '-of', 'csv=p=0', path])
    return float(out.strip())


def load(p):
    with open(p, encoding='utf-8') as f:
        return json.load(f)


def save(p, data):
    with open(p, 'w', encoding='utf-8') as f:
        json.dump(data, f, ensure_ascii=False, indent=1)
        f.write('\n')


def main():
    rot = load(sys.argv[1])
    vid, tipo = rot['id'], rot['tipo']
    src = load(os.path.join(ROOT, 'src', 'videos.gen.json'))
    sections, clips, at = [], [], 0  # clips: (arquivo, início em s)
    for i, s in enumerate(rot['secoes']):
        narr = s.get('narracao')
        nd = dur(os.path.join(PUB, narr)) if narr else 0
        need = math.ceil((NARR_AT + nd + TAIL) * FPS) if narr else 0
        if tipo == 'remix':
            base = src[s['de']]['sections'][s['secao']]
            parts = [dict(p) for p in base['parts']]
            have = sum(p['frames'] for p in parts)
            if need > have:
                last = parts[-1]
                parts.append({'src': last['src'], 'cam': bool(last.get('cam')), 'hold': True,
                              'frames': need - have, 'taps': [], 'boxes': []})
            sec = {'caption': s['legenda'], 'sub': s.get('sub', ''), 'actor': s.get('quem', base['actor']), 'parts': parts}
            frames = sum(p['frames'] for p in parts)
        else:
            frames = max(need, round(s.get('min', 2.5) * FPS))
            sec = {'caption': s['legenda'], 'sub': s.get('sub', ''), 'frames': frames}
            if s.get('imagem'):
                sec['image'] = s['imagem']
            if s.get('grande'):
                sec['big'] = True
        if narr:
            clips.append((narr, at / FPS + NARR_AT))
        sections.append(sec)
        at += frames
        print(f'seção {i}: {frames / FPS:.2f} s' + (f' (fala {nd:.2f} s)' if narr else ''))

    fim = rot.get('final', {})
    end_dur = fim.get('dur', 3.0)
    if fim.get('narracao'):
        nd = dur(os.path.join(PUB, fim['narracao']))
        end_dur = max(end_dur, NARR_AT + nd + 0.6)
        clips.append((fim['narracao'], at / FPS + NARR_AT))
    total = at / FPS + end_dur

    audio = None
    if clips:
        os.makedirs(os.path.join(PUB, 'novas'), exist_ok=True)
        audio = f'novas/{vid}.wav'
        cmd = ['ffmpeg', '-v', 'error', '-y']
        for c, _ in clips:
            cmd += ['-i', os.path.join(PUB, c)]
        chains = ''.join(f'[{k}:a]aresample=48000,adelay={round(t * 1000)}:all=1[a{k}];' for k, (_, t) in enumerate(clips))
        mix = ''.join(f'[a{k}]' for k in range(len(clips)))
        flt = (chains + f'{mix}amix=inputs={len(clips)}:normalize=0,apad=whole_dur={total:.3f},'
               'loudnorm=I=-16:TP=-1.5:LRA=11,aresample=48000[out]')
        cmd += ['-filter_complex', flt, '-map', '[out]', '-ac', '2', '-t', f'{total:.3f}', os.path.join(PUB, audio)]
        subprocess.check_call(cmd)

    if tipo == 'remix':
        gen_p = os.path.join(ROOT, 'src', 'remix.gen.json')
        entry = {'sections': sections, 'end': {'line': fim.get('linha'), 'dur': end_dur},
                 'labels': {'an': ['Ana', 'Android'], 'ip': ['Pedro', 'iPhone']}}
        comp = f'remix-{vid}'
    else:
        gen_p = os.path.join(ROOT, 'src', 'dica.gen.json')
        entry = {'sections': sections, 'end': {'line': fim.get('linha'), 'dur': end_dur}}
        comp = f'dica-{vid}'
    if audio:
        entry['audio'] = audio
    gen = load(gen_p)
    gen[vid] = entry
    save(gen_p, gen)
    print(f'{comp}: {total:.1f} s → ./render_kit.sh {comp}')


if __name__ == '__main__':
    main()
