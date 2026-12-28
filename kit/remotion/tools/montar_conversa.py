"""Prepara uma conversa simulada: grava src/conversa.gen.json e a trilha dos avisos (sintetizada aqui, sem gastar crédito).

Uso: python3 tools/montar_conversa.py ../roteiros/<arquivo>.json          (dentro de kit/remotion)
     depois: ./render_kit.sh conversa-<id>
     e, no fim: python3 tools/montar_conversa.py --loop out/conversa-<id>.mp4    (compara o último quadro com o primeiro)

Roteiro (tipo "conversa"): fim, titulo [linhas], grupo, data, pessoas {id: nome, cor, foto, dono}, itens e digitando.
    itens: {t, tipo: aviso | msg | visto, quem, texto, folga}; t negativo = já na tela no primeiro quadro.
    Loop: repita no fim os itens de t negativo. Eles precisam encher a área das mensagens (folga, no primeiro aviso,
    empurra o que sobrar para fora), e o último "visto" cai antes do fim. O som do primeiro quadro é o do "visto".
"""
import json, subprocess, sys
import numpy as np
SR = 48000


def nota(freqs, dur=.5, ataque=.003, queda=9., brilho=.35, f=1.):
    """Toque de marimba: fundamental, um harmônico alto que some rápido e a batida da baqueta."""
    t = np.arange(int(dur * SR)) / SR; y = np.zeros_like(t); r = np.random.default_rng(5)
    for at, fr in freqs:
        k = t - at; m = k >= 0; k = k[m]
        y[m] += (np.sin(2 * np.pi * fr * k) * np.exp(-k * queda) + brilho * np.sin(2 * np.pi * fr * 3.93 * k) * np.exp(-k * queda * 4) + .10 * r.standard_normal(len(k)) * np.exp(-k * 260)) * np.minimum(1, k / ataque)
    return y * f


def bolha(a, b, dur=.13, f=1.):
    """Mensagem enviada: um 'plup' curto que sobe."""
    t = np.arange(int(dur * SR)) / SR; fr = a * (b / a) ** (t / dur); return np.sin(2 * np.pi * np.cumsum(fr) / SR) * np.sin(np.pi * np.minimum(1, t / dur)) ** .6 * np.exp(-t * 9) * f


def trilha(R, saida):
    n = int(R['fim'] * SR); y = np.zeros(n + SR)
    def poe(s, t): i = int(t * SR); y[i:i + len(s)] += s[:len(y) - i]
    visto = nota([(0, 1318.5), (.095, 1760.)], .7, queda=8); poe(visto * .95, 0.)
    tons = {}; esc = [783.99, 1046.5, 659.25, 880.]
    for it in R['itens']:
        t = it['t']
        if t < 0: continue
        if it['tipo'] == 'visto': poe(visto * .55, t)
        elif it['tipo'] == 'aviso': poe(nota([(0, 440.), (.12, 329.6)] if 'saiu' in it['texto'] else [(0, 329.6), (.12, 440.)], .7, queda=7, brilho=.2) * .7, t)
        elif R['pessoas'][it['quem']].get('dono'): poe(bolha(320, 760) * 1.0, t)
        else: poe(nota([(0, tons.setdefault(it['quem'], esc[len(tons)])), (.05, tons[it['quem']] * 1.5)], .5, queda=11) * .85, t)
    y[:SR] += y[n:n + SR]; y = y[:n]                      # o rabo do último som emenda no começo
    y = np.tanh(y * 1.1); y *= .80 / abs(y).max()
    a = (y * 32767).astype('<i2'); p = subprocess.Popen(['ffmpeg', '-v', 'error', '-y', '-f', 's16le', '-ar', str(SR), '-ac', '1', '-i', '-', '-ac', '2', saida], stdin=subprocess.PIPE); p.communicate(np.repeat(a, 1).tobytes())
    med = subprocess.run(['ffmpeg', '-hide_banner', '-i', saida, '-af', 'ebur128=peak=true', '-f', 'null', '-'], capture_output=True, text=True).stderr; print(med[med.rindex('Integrated'):].replace('\n', ' '))


if __name__ == '__main__':
    if sys.argv[1] == '--loop':
        import cv2
        c = cv2.VideoCapture(sys.argv[2]); q = []
        while True:
            ok, f = c.read()
            if not ok: break
            q.append(f if not q else None); ult = f
        b = lambda x: cv2.GaussianBlur(x, (0, 0), 4)       # tira o ruído da compressão; um item fora do lugar continua aparecendo
        d = cv2.absdiff(b(q[0]), b(ult)); print(f'{len(q)} quadros; diferença entre o último e o primeiro: média {d.mean():.2f}, máxima {d.max()} (de 255)'); sys.exit(0 if d.max() < 16 else 'o loop não fecha')
    R = json.load(open(sys.argv[1])); som = f"novas/{R['id']}.wav"; subprocess.call(['mkdir', '-p', 'public/novas']); trilha(R, 'public/' + som)
    G = {R['id']: {**{k: R[k] for k in ('fim', 'titulo', 'grupo', 'data', 'pessoas', 'itens', 'digitando', 'fixada') if k in R}, 'audio': som}}
    json.dump(G, open('src/conversa.gen.json', 'w'), ensure_ascii=False, indent=1); print('ok', R['id'])
