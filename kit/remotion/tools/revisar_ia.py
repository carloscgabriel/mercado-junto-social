#!/usr/bin/env python3
"""Folhas de conferência de um clipe de vídeo gerado por IA.

Uso:  python3 tools/revisar_ia.py <clipe.mp4> <pasta_saida> [--passo 2] [--larg 220]

Gera na pasta de saída:
  - quadros.jpg: um quadro a cada --passo quadros (padrão 2, ou seja 12 por segundo a 24 fps),
    com o tempo escrito, para seguir cada objeto e cada pessoa ao longo do clipe (o que entra,
    o que sai, o que muda de lugar ou de forma) e achar saltos de continuidade;
  - rostos.jpg: os rostos de cada meio segundo, ampliados, lado a lado, para avaliar as
    expressões (naturais ou forçadas, se combinam com o momento da piada);
  - fala.txt: a transcrição do áudio com o tempo de cada trecho (faster-whisper, modelo small).

A avaliação é feita olhando as folhas: o script só as monta.
"""
import argparse, os, subprocess, sys
import cv2
import numpy as np


def frames(path):
    cap = cv2.VideoCapture(path)
    fps = cap.get(cv2.CAP_PROP_FPS) or 24
    out = []
    while True:
        ok, f = cap.read()
        if not ok:
            break
        out.append(f)
    return fps, out


def label(img, text):
    cv2.putText(img, text, (6, 22), cv2.FONT_HERSHEY_SIMPLEX, 0.6, (0, 0, 0), 4)
    cv2.putText(img, text, (6, 22), cv2.FONT_HERSHEY_SIMPLEX, 0.6, (0, 255, 255), 2)
    return img


def grid(imgs, cols):
    h, w = imgs[0].shape[:2]
    while len(imgs) % cols:
        imgs.append(np.zeros((h, w, 3), np.uint8))
    return np.vstack([np.hstack(imgs[i:i + cols]) for i in range(0, len(imgs), cols)])


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument('video')
    ap.add_argument('saida')
    ap.add_argument('--passo', type=int, default=2)
    ap.add_argument('--larg', type=int, default=220)
    a = ap.parse_args()
    os.makedirs(a.saida, exist_ok=True)
    fps, fs = frames(a.video)
    if not fs:
        sys.exit('vídeo sem quadros')
    h, w = fs[0].shape[:2]
    sh = int(h * a.larg / w)
    thumbs = [label(cv2.resize(fs[i], (a.larg, sh)), f'{i / fps:.2f}') for i in range(0, len(fs), a.passo)]
    cv2.imwrite(os.path.join(a.saida, 'quadros.jpg'), grid(thumbs, 16), [cv2.IMWRITE_JPEG_QUALITY, 85])

    xml = os.path.join(os.path.dirname(os.path.abspath(__file__)), 'haarcascade_frontalface_default.xml')
    if not os.path.exists(xml):
        subprocess.run(['curl', '-s', '-o', xml, 'https://raw.githubusercontent.com/opencv/opencv/4.x/data/haarcascades/haarcascade_frontalface_default.xml'], check=False)
    casc = cv2.CascadeClassifier(xml)
    rows = []
    for i in range(0, len(fs), max(1, int(fps / 2))):
        g = cv2.cvtColor(fs[i], cv2.COLOR_BGR2GRAY)
        faces = sorted(casc.detectMultiScale(g, 1.1, 6, minSize=(w // 14, w // 14)), key=lambda r: r[0])
        crops = []
        for (x, y, fw, fh) in faces[:3]:
            m = int(fw * 0.35)
            c = fs[i][max(0, y - m):y + fh + m, max(0, x - m):x + fw + m]
            crops.append(cv2.resize(c, (200, 200)))
        if crops:
            row = np.hstack(crops + [np.zeros((200, 200, 3), np.uint8)] * (3 - len(crops)))
            rows.append(label(row, f'{i / fps:.1f}'))
    if rows:
        cv2.imwrite(os.path.join(a.saida, 'rostos.jpg'), grid(rows, 4), [cv2.IMWRITE_JPEG_QUALITY, 85])

    wav = os.path.join(a.saida, 'audio.wav')
    subprocess.run(['ffmpeg', '-v', 'error', '-y', '-i', a.video, '-ac', '1', '-ar', '16000', wav], check=False)
    try:
        import wave
        from faster_whisper import WhisperModel
        wf = wave.open(wav)
        audio = np.frombuffer(wf.readframes(wf.getnframes()), np.int16).astype(np.float32) / 32768
        segs, _ = WhisperModel('small', compute_type='int8').transcribe(audio, language='pt')
        with open(os.path.join(a.saida, 'fala.txt'), 'w', encoding='utf-8') as f:
            for s in segs:
                f.write(f'{s.start:.2f}-{s.end:.2f} {s.text.strip()}\n')
    except Exception as e:  # sem faster-whisper: pip install --break-system-packages faster-whisper
        print('transcrição não feita:', e)
    print('ok', a.saida)


if __name__ == '__main__':
    main()
