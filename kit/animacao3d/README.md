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
PASSO=2 python3 montagem.py cenas/<peça> quadros_rascunho /tmp/r.mp4 24   # rascunho gravado com PASSO=2
```

Para publicar, até 10 MB: `ffmpeg -i /tmp/peca.mp4 -c:v libx264 -preset veryfast -crf 24 -profile:v high -c:a copy -movflags +faststart saida.mp4`, e medir o som de novo no arquivo que vai ao ar.

A montagem termina chamando `kit/conferir_som.py`, que mede no arquivo pronto onde cada fala começa. Se ele reprovar, o vídeo não serve.

## Arquivos

| Arquivo | O que é |
|---|---|
| `base3d.py` | Peças reutilizáveis: materiais, formas, `Boneco` (olhos com pálpebra, sobrancelhas, boca por fonema), luz, câmera por tomada, gravação |
| `montagem.py` | Câmera 2D, quadros intermediários, legenda palavra por palavra, trilha com a música abaixando sob a voz |
| `facetado.py` | O visual facetado: `tinta` (cor em três tons), `aneis`, `bola`, `bloco`, `tubo`, `fio`, `letra`, e `dois_ossos` para braço e polegar |
| `atuacao.py` | Movimento por quadros-chave em função do tempo: `K`, `KM` (matrizes), `bate`, `mola`, `vida`, `atraso` |
| `elenco.py` | Os personagens de "Consta em Ata" (`valdir`, `bel`, `cida`, `Formiga`), com braços, mãos articuladas e pegadas |
| `avatares.py` | Rosto de cada morador em quadro quadrado, para conversa simulada (`kit/remotion`) e capa |
| `casa.py` | A cozinha, a luz e os objetos da série: prato, fatia, forma, pia, esponja, detergente, faca, colher, caneta, lupa, pinça, régua, prancheta |
| `cenas/<peça>/cena.py` | Cenário, personagens e atuação da peça: `TOMADAS_3D`, `monta()`, `atua(t, q)` |
| `cenas/<peça>/roteiro.json` | Tempos, falas, legendas, câmera 2D e sons |
| `cenas/<peça>/voz/` | `<fala>.mp3`, `<fala>.json` (bocas) e `tempos.json` (início e fim de cada palavra) |
| `cenas/<peça>/sfx/` | Efeitos e música |

`cenas/geladeira` é o exemplo em massinha (23 s, nove tomadas, seis personagens) e a base da série: cenário, luz, cebola, leites, pote e ovos. `cenas/pudim` é o exemplo facetado, com gente, mãos e objetos (25 s, catorze tomadas). `cenas/peru` (14 s, seis tomadas) mostra como fazer outro episódio com esse cenário: carrega a cena da geladeira como módulo, limpa os tempos dela e escreve só a atuação nova. A Travessa mora lá, com `sorriso` (fileira de dentes), `varrido` (tubo de grossura variável por uma curva) e um objeto que se solta do personagem (`bigode`): preso, segue a matriz dele; solto, fica parado no mundo.

## Gente, mãos e objetos

```python
from elenco import *; from casa import *
materiais(); materiais_casa(); cozinha(); luzes(); camera(); v = valdir(); fa = faca()
v.pose(loc, inclina=, cabeca=, ombros=, olhar=, palp=, sobr=, boca=, repouso=, curva=, bochecha=, gole=, pupila=, solto=)
v.mao(0, mao_em(pulso, dedos, palma), 'aberta', dobra)       # mão livre; 0: esquerda da tela, 1: direita
v.segura(1, matriz_do_objeto, 'cabo', altura_no_cabo, giro)  # quem se move é o objeto; a mão vai até ele e fecha
```

- **O objeto manda.** Anime o objeto (`eixos(posição, direção da ponta, referência)`) e deixe a mão e o braço se resolverem. O contrário faz o objeto escorregar.
- **Poses de mão:** `solta`, `mesa`, `aberta`, `cabo`, `pinca` (caneta, colher, pinça), `aponta`, `punho`, `placa` (borda de prancheta), `concha`. `mao(..., pose, dobra, outra_pose, x)` mistura duas.
- **Achar o giro do punho:** `melhor_giro(i, matriz, pose, altura)` devolve os três giros mais naturais, com os graus de torção e quanto falta para o braço alcançar. Acima de 45 graus, mude a direção do objeto; se faltar braço, aproxime o corpo.
- **`atua(t, q)` só pode depender de t.** Todo objeto usado numa tomada recebe posição nela; o que não é citado em `mostra()` fica escondido.
- **O que dá vida:** olhos chegam antes da cabeça, cabeça antes do corpo (0,05 a 0,1 s entre eles); acento de cabeça na sílaba forte (`bate`); cabelo, crachá e coque atrasados (`atraso`, `mola`); piscada no meio da virada; ninguém parado (`vida`).
- **Cada corte recomeça a pose.** Aproxime ou afaste os personagens à vontade entre uma tomada e outra: ninguém percebe, e o quadro agradece.
- Faces no mesmo plano (duas fatias encostadas) saem pretas: encoste sem sobrepor.

## roteiro.json

- `fim`: duração em segundos.
- `falas`: `{id: {inicio, arquivo, voz, texto, lufs}}`; `lufs` é opcional (padrão -16; sussurro, -19).
- `tomadas`: `[nome, início, fim]`, sem buraco entre elas.
- `camera2d`: por tomada, `zoom: [de, até]` e `centro: [x, y]`; `entrada: [zoom extra, segundos]` faz o corte entrar com impacto; `passeio: [de, até]` percorre um quadro mais largo que a tela (`LARGURAS` na cena).
- `tremidas`: `[segundo, força]`.
- `cartelas`: `{tipo, linhas, de, ate, x, y, tam, giro, serie}`; `papel` é a etiqueta clara com faixa vermelha (título), com o nome da série escrito na faixa se houver `serie`, `carimbo` é o carimbo vermelho, que bate 0,11 s depois de `de`.
- `legendas`: `[fala, cor, [palavras exatamente como em tempos.json]]`. Somem no corte, sem passar para a tomada seguinte. `legenda_y`: `{fala: altura}` desce ou sobe a legenda de uma fala (padrão 262), para dividir a tela com uma cartela.
- `efeitos`: `[arquivo, segundo, ganho em dB]`; `musica`: um só, no mesmo formato.

## Tempos e limites

- 720 x 1280 com 10 amostras, 30 quadros por segundo, em massinha: 8 a 10 s por quadro, e 14 a 16 s com plástico filme em primeiro plano. Peça de 14 s: cerca de 1h20.
- 540 x 960 com 8 amostras: 2 a 6 s por quadro em 2 núcleos. Peça de 15 s a 24 por segundo: 25 a 35 min.
- 720 x 1280 com 8 amostras, 30 quadros por segundo (`FPS=30`, e `30` na montagem): cerca de 8 s por quadro facetado; 25 s de vídeo, por volta de 1h40. É a qualidade final das peças facetadas.
- Rascunho completo antes da gravação final: `PASSO=2 python3 cena.py render 0 <fim> 270 4 quadros_rascunho` (4 min para 25 s). Olhe a folha de quadros e só então grave.
- O primeiro quadro de cada tomada sai inteiro; os seguintes só redesenham o que mudou. Se a câmera 3D anda ou há muita sombra em movimento, declare a tomada em `INTEIRAS`. Por isso o movimento de câmera é 2D, na montagem.
- Grave em segundo plano e acompanhe pelo registro. Se cair, recomece do primeiro quadro de uma tomada.
- Confira o rosto em qualidade final (um quadro de cada tomada, em 720) antes de gravar tudo: em 270 não se vê a boca passando da borda do corpo.
- Pesam: relevo procedural, luz rebatida, plástico transparente em close.
- 12 quadros por segundo parecem travados. Se faltar tempo, grave a 12 e deixe a montagem calcular os intermediários, mas grave a 24 os trechos de movimento rápido, em `<pasta>_24/`: `FPS=24 PASSO=2 python3 cena.py render <ímpar> <fim> 540 8 quadros_24`.

## Fontes

Lilita One e Baloo 2, da coleção Google Fonts, licença SIL Open Font License 1.1.
