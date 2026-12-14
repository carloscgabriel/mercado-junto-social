"""Corta, acelera e limpa (barra de status) os trechos do iPhone para a prévia
da App Store. Saída: public/clips/<nome>.mp4, H.264, 30 fps, 740 px de largura."""
import json, subprocess, sys, os
import numpy as np
sys.path.insert(0, os.path.dirname(__file__))
from statusbar import clean

SRC = '/mnt/user-data/uploads/Mercado Junto/Midia/02 Gravacoes brutas/Telas 2026-12-03/iPhone/ScreenRecording_12-03-2026 {}_1.mp4'
OUT = os.path.join(os.path.dirname(__file__), '..', 'public', 'clips')
W, H, FPS = 740, 1604, 30

SEGS = json.load(open(os.path.join(os.path.dirname(__file__), 'segments.json')))


def make(seg):
    name, src = seg['name'], SRC.format(seg['file'])
    t0, t1, speed = seg['t0'], seg['t1'], seg['speed']
    frames = int(round((t1 - t0) / speed * FPS))
    dec = subprocess.Popen([
        'ffmpeg', '-v', 'error', '-ss', f'{t0:.3f}', '-t', f'{t1 - t0:.3f}', '-i', src,
        '-vf', f'setpts=(PTS-STARTPTS)/{speed},fps={FPS},scale={W}:{H}:flags=lanczos',
        '-frames:v', str(frames), '-f', 'rawvideo', '-pix_fmt', 'rgb24', '-'], stdout=subprocess.PIPE)
    tmp = os.path.join(OUT, name + '.part.mp4')
    enc = subprocess.Popen([
        'ffmpeg', '-v', 'error', '-y', '-f', 'rawvideo', '-pix_fmt', 'rgb24', '-s', f'{W}x{H}', '-r', str(FPS),
        '-i', '-', '-c:v', 'libx264', '-preset', 'veryfast', '-crf', '14', '-pix_fmt', 'yuv420p',
        '-g', '15', '-movflags', '+faststart', tmp], stdin=subprocess.PIPE)
    n = 0
    size = W * H * 3
    while True:
        buf = dec.stdout.read(size)
        if len(buf) < size:
            break
        fr = np.frombuffer(buf, np.uint8).reshape(H, W, 3)
        enc.stdin.write(clean(fr).tobytes())
        n += 1
    enc.stdin.close(); enc.wait(); dec.wait()
    if enc.returncode == 0:
        os.replace(tmp, os.path.join(OUT, name + '.mp4'))
    print(name, n, 'frames', f'{n / FPS:.2f}s', 'ok' if enc.returncode == 0 else 'ERRO')
    return n


if __name__ == '__main__':
    os.makedirs(OUT, exist_ok=True)
    only = set(sys.argv[1:])
    res = {}
    for s in SEGS:
        if only and s['name'] not in only:
            continue
        res[s['name']] = make(s)
    json.dump(res, open(os.path.join(OUT, 'frames.json'), 'w'))
