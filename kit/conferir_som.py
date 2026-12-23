"""Mede, no vídeo pronto, se cada fala começa no tempo do roteiro. Obrigatório em toda peça com voz: se reprovar, a peça não é agendada.

Uso: python3 kit/conferir_som.py <video.mp4> <roteiro.json> [tolerancia em segundos, padrão 0.1]
O roteiro.json precisa de "falas": {id: {"inicio": s, "arquivo": "nome"}}, com a voz em voz/<nome>.mp3 ao lado dele,
ou "arquivo" com o caminho (relativo ao roteiro ou absoluto). Sai com código 1 se algo estiver errado.

Como mede: procura a gravação original de cada fala dentro da trilha do vídeo (correlação cruzada), então vale com música e efeitos por cima.
Não confere a boca: ela segue os mesmos tempos do roteiro, então está certa quando a fala está.
"""
import json, os, subprocess, sys
import numpy as np
SR = 8000


def som(arq):
    r = subprocess.run(['ffmpeg', '-v', 'error', '-i', arq, '-ac', '1', '-ar', str(SR), '-f', 'f32le', '-'], capture_output=True)
    if r.returncode: sys.exit(f'não consegui ler {arq}: {r.stderr.decode()[:200]}')
    return np.frombuffer(r.stdout, np.float32)


def duracao(arq, tipo):
    r = subprocess.run(['ffprobe', '-v', 'error', '-select_streams', tipo, '-show_entries', 'stream=duration', '-of', 'csv=p=0', arq], capture_output=True, text=True).stdout.strip().strip(',')
    return float(r) if r and r != 'N/A' else None


def onde(x, v):
    """Instante em que v aparece em x, e quanto o pico se destaca do resto."""
    n = 1
    while n < len(x) + len(v): n *= 2
    X, V = np.fft.rfft(x, n), np.fft.rfft(v, n); c = np.abs(np.fft.irfft(X * np.conj(V), n)); c = np.concatenate([c[-2 * SR:], c[:len(x)]])
    i = int(np.argmax(c)); fora = np.concatenate([c[:max(0, i - SR // 4)], c[i + SR // 4:]])
    return i / SR - 2, float(c[i] / (fora.max() + 1e-9))


if __name__ == '__main__':
    video, rot = sys.argv[1], sys.argv[2]; tol = float(sys.argv[3]) if len(sys.argv) > 3 else .1
    pasta = os.path.dirname(os.path.abspath(rot)); R = json.load(open(rot)); x = som(video); erros = []
    dv, da = duracao(video, 'v:0'), duracao(video, 'a:0')
    print(f'imagem {dv:.2f} s, som {da:.2f} s')
    if abs(dv - da) > .1: erros.append(f'a imagem tem {dv:.2f} s e o som, {da:.2f} s')
    for k, f in R['falas'].items():
        arq = next((p for p in (f['arquivo'], f"{pasta}/{f['arquivo']}", f"{pasta}/voz/{f['arquivo']}.mp3") if os.path.isfile(p)), None)
        if not arq: erros.append(f"{k}: não achei a gravação {f['arquivo']}"); continue
        t, d = onde(x, som(arq)); dif = t - f['inicio']; ok = abs(dif) <= tol and d > 1.15
        print(f"{'ok ' if ok else 'ERRO'} {k:6s} roteiro {f['inicio']:6.2f} s, vídeo {t:6.2f} s, diferença {dif:+.2f} s (destaque {d:.1f})")
        if not ok: erros.append(f'{k}: diferença de {dif:+.2f} s' if d > 1.15 else f'{k}: não encontrei a fala com clareza no vídeo')
    print('REPROVADO: ' + '; '.join(erros) if erros else 'APROVADO: som no tempo do roteiro'); sys.exit(1 if erros else 0)
