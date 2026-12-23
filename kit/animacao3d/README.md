# Animação 3D por código

Vídeos curtos com personagens, várias tomadas de câmera e boca sincronizada, feitos só por código: Blender como módulo do Python, em CPU. Só as vozes, os efeitos e a música vêm de fora.

## Usar

```
./preparar.sh                                              # uma vez por ambiente
./bocas.sh cenas/<peça>                                    # voz/*.mp3 -> voz/*.json
python3 cenas/<peça>/cena.py still 0.5,3.2,8 270           # quadros parados, para acertar o visual (2 s cada)
python3 cenas/<peça>/cena.py render 0 360 540              # grava os quadros 0 a 359, a 24 por segundo
python3 montagem.py cenas/<peça> quadros - 24 quadros 0,3.2,8    # confere câmera e legenda antes de montar
python3 montagem.py cenas/<peça> quadros /tmp/peca.mp4 24  # monta, põe a trilha e mede o som
```

A montagem termina chamando `kit/conferir_som.py`, que mede no arquivo pronto onde cada fala começa. Se ele reprovar, o vídeo não serve.

## Arquivos

| Arquivo | O que é |
|---|---|
| `base3d.py` | Peças reutilizáveis: materiais, formas, `Boneco` (olhos com pálpebra, sobrancelhas, boca por fonema), luz, câmera por tomada, gravação |
| `montagem.py` | Câmera 2D, quadros intermediários, legenda palavra por palavra, trilha com a música abaixando sob a voz |
| `cenas/<peça>/cena.py` | Cenário, personagens e atuação da peça: `TOMADAS_3D`, `monta()`, `atua(t, q)` |
| `cenas/<peça>/roteiro.json` | Tempos, falas, legendas, câmera 2D e sons |
| `cenas/<peça>/voz/` | `<fala>.mp3`, `<fala>.json` (bocas) e `tempos.json` (início e fim de cada palavra) |
| `cenas/<peça>/sfx/` | Efeitos e música |

`cenas/geladeira` é o exemplo completo (23 s, nove tomadas, seis personagens).

## roteiro.json

- `fim`: duração em segundos.
- `falas`: `{id: {inicio, arquivo, voz, texto, lufs}}`; `lufs` é opcional (padrão -16; sussurro, -19).
- `tomadas`: `[nome, início, fim]`, sem buraco entre elas.
- `camera2d`: por tomada, `zoom: [de, até]` e `centro: [x, y]`; `entrada: [zoom extra, segundos]` faz o corte entrar com impacto; `passeio: [de, até]` percorre um quadro mais largo que a tela (`LARGURAS` na cena).
- `tremidas`: `[segundo, força]`.
- `legendas`: `[fala, cor, [palavras exatamente como em tempos.json]]`.
- `efeitos`: `[arquivo, segundo, ganho em dB]`; `musica`: um só, no mesmo formato.

## Tempos e limites

- 540 x 960 com 8 amostras: 2 a 6 s por quadro em 2 núcleos. Peça de 15 s a 24 por segundo: 25 a 35 min.
- O primeiro quadro de cada tomada sai inteiro; os seguintes só redesenham o que mudou. Se a câmera 3D anda, a tomada inteira é redesenhada (`INTEIRAS`). Por isso o movimento de câmera é 2D, na montagem.
- Grave em segundo plano e acompanhe pelo registro. Se cair, recomece do primeiro quadro de uma tomada.
- Pesam: relevo procedural, luz rebatida, plástico transparente em close.
- 12 quadros por segundo parecem travados. Se faltar tempo, grave a 12 e deixe a montagem calcular os intermediários, mas grave a 24 os trechos de movimento rápido, em `<pasta>_24/`: `FPS=24 PASSO=2 python3 cena.py render <ímpar> <fim> 540 8 quadros_24`.

## Fontes

Lilita One e Baloo 2, da coleção Google Fonts, licença SIL Open Font License 1.1.
