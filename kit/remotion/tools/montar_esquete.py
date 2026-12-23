#!/usr/bin/env python3
"""Monta uma esquete de IA a partir de um roteiro (kit/roteiros/*.json, tipo "esquete-ia").

Uso:  python3 tools/montar_esquete.py ../roteiros/<id>.json <clipe.mp4> [<narracao.mp3>]

O clipe gerado (ElevenLabs) e a narração são copiados para public/novas/. O script:
  - grava src/esquete.gen.json (composição esquete-<id>) com o trecho, as legendas e a tela final;
  - mixa a trilha em public/novas/<id>.wav: o som do próprio clipe (volume "volume_clipe", padrão 1)
    no trecho usado, e a narração começando em "narracao.inicio" s, tudo em -16 LUFS / -1,5 dBTP;
  - estende a tela final, se preciso, para a narração caber com folga (0,5 s).
Depois: ./render_kit.sh esquete-<id>  →  out/esquete-<id>.mp4
Por último, obrigatório: python3 ../conferir_som.py out/esquete-<id>.mp4 public/novas/<id>_falas.json

Campos usados do roteiro, em "montagem":
  "trecho": {"de": 0, "dur": 8, "congela": 0},
  "legendas": [{"texto": "...", "onde": "topo" | "baixo", "de": 0, "ate": 8}],
  "narracao": {"inicio": 8.0, ...}, "volume_clipe": 1,
  "final": {"linha": "...", "dur": 2.5}
"""
import json, os, shutil, subprocess, sys

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
PUB = os.path.join(ROOT, 'public')


def dur(path):
    out = subprocess.check_output(['ffprobe', '-v', 'error', '-show_entries', 'format=duration', '-of', 'csv=p=0', path])
    return float(out.strip())


def main():
    rot = json.load(open(sys.argv[1], encoding='utf-8'))
    clip_src = sys.argv[2]
    narr_src = sys.argv[3] if len(sys.argv) > 3 else None
    vid = rot['id']
    m = rot['montagem']
    os.makedirs(os.path.join(PUB, 'novas'), exist_ok=True)
    clip = f'novas/{vid}_clip.mp4'
    shutil.copy(clip_src, os.path.join(PUB, clip))
    tr = m.get('trecho', {})
    de, d, cong = tr.get('de', 0), tr.get('dur', dur(clip_src)), tr.get('congela', 0)
    fim = m.get('final', {})
    end_dur = fim.get('dur', 2.5)
    corpo = d + cong

    inputs = ['-ss', f'{de:.3f}', '-t', f'{d:.3f}', '-i', os.path.join(PUB, clip)]
    chains = f"[0:a]aresample=48000,volume={m.get('volume_clipe', 1)}[c];"
    mix = '[c]'
    n = 1
    if narr_src:
        narr = f'novas/{vid}_narr.mp3'
        shutil.copy(narr_src, os.path.join(PUB, narr))
        ini = m.get('narracao', {}).get('inicio', corpo)
        end_dur = max(end_dur, ini + dur(narr_src) + 0.5 - corpo)
        inputs += ['-i', os.path.join(PUB, narr)]
        chains += f'[1:a]aresample=48000,adelay={round(ini * 1000)}:all=1[n];'
        mix += '[n]'
        n = 2
    total = corpo + end_dur
    audio = f'novas/{vid}.wav'
    flt = (chains + f'{mix}amix=inputs={n}:normalize=0,apad=whole_dur={total:.3f},'
           'loudnorm=I=-16:TP=-1.5:LRA=11,aresample=48000[out]')
    subprocess.check_call(['ffmpeg', '-v', 'error', '-y', *inputs, '-filter_complex', flt, '-map', '[out]', '-ac', '2',
                           '-t', f'{total:.3f}', os.path.join(PUB, audio)])

    # onde cada som deve começar no vídeo pronto, para o kit/conferir_som.py medir depois
    falas = {}
    if not de:
        falas['clipe'] = {'inicio': 0, 'arquivo': os.path.join(PUB, clip)}
    if narr_src:
        falas['narracao'] = {'inicio': ini, 'arquivo': os.path.join(PUB, narr)}
    falas_p = os.path.join(PUB, 'novas', f'{vid}_falas.json')
    with open(falas_p, 'w', encoding='utf-8') as f:
        json.dump({'falas': falas}, f)

    gen_p = os.path.join(ROOT, 'src', 'esquete.gen.json')
    gen = json.load(open(gen_p, encoding='utf-8')) if os.path.exists(gen_p) else {}
    gen[vid] = {'clip': clip, 'de': de, 'dur': d, 'congela': cong, 'legendas': m.get('legendas', []),
                'end': {'line': fim.get('linha'), 'dur': round(end_dur, 2)}, 'audio': audio}
    with open(gen_p, 'w', encoding='utf-8') as f:
        json.dump(gen, f, ensure_ascii=False, indent=1)
        f.write('\n')
    print(f'esquete-{vid}: {total:.1f} s (tela final {end_dur:.1f} s) → ./render_kit.sh esquete-{vid}')
    print(f'depois, obrigatório: python3 ../conferir_som.py out/esquete-{vid}.mp4 {falas_p}')


if __name__ == '__main__':
    main()
