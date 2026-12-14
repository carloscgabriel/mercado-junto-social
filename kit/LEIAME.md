# Kit de produção das redes do MercadoJunto

Tudo o que a tarefa semanal usa para produzir as peças dos perfis do app. Roda no ambiente da tarefa (Node, Chrome, ffmpeg, Python).
Nada aqui tem dados pessoais. As contas que aparecem nas telas são as de demonstração (Ana e Pedro).

## Conteúdo

| Pasta | O que tem |
|---|---|
| `remotion/` | Projeto Remotion 4 com a identidade do app (fontes, cores, regra do J, j e f do Gelasio em `src/brand.tsx`) |
| `remotion/public/cenas/` | Trechos de tela já cortados, limpos e conferidos dos vídeos V1 (23 s e 47 s), V2 (ceia) e V3 (convite), com o último quadro de cada um. Câmera: `*_cam.mp4` |
| `remotion/public/caps/` | Capturas limpas do app (tabela abaixo) |
| `remotion/public/clips/` | Trechos do iPhone usados na prévia da App Store |
| `roteiros/` | Roteiros das peças (um JSON por peça; os `exemplo-*` mostram o formato) e `pautas.md` (temas, regras de texto e de imagem) |

## Instalar

```
cd kit/remotion && npm ci
```
O Chrome do ambiente fica em `/usr/bin/google-chrome`; se for outro, `export CHROME=<caminho>`.

## Tipos de peça

| Composição | Formato | Para quê |
|---|---|---|
| `dica-<id>` | Vídeo 1080 × 1920, texto grande na identidade do app, captura opcional, narração, tela final | Dicas, humor de identificação, datas. Reels, TikTok, Facebook, Shorts |
| `remix-<id>` | Vídeo 1080 × 1920 de tela dividida (Ana no Android, Pedro no iPhone), com seções dos vídeos V1/V2/V3, legendas e narração novas | Mostrar o app funcionando com outro texto |
| `post-<id>` | Imagem 1080 × 1350 (formato do carrossel), título, subtítulo e 0 a 2 capturas | Post de imagem e carrossel (Instagram, Facebook) |
| `capa-facebook`, `banner-youtube` | 1640 × 624 e 2560 × 1440 | Capas dos perfis |

Os vídeos e as imagens antigos (V1-15, V1-30, V2, V3, carrossel-1 a 5) continuam no projeto, para referência.

## Como produzir uma peça

1. **Roteiro:** criar `roteiros/<AAAA-MM-DD>-<assunto>.json` (formato no cabeçalho de `remotion/tools/montar.py` e nos `exemplo-*`). Uma frase narrada por seção, curta (até ~12 palavras). As regras de texto estão em `roteiros/pautas.md`.
2. **Narração** (só vídeos): uma chamada do conector da ElevenLabs por frase: `creative_generate_speech` com `voice_id` `7dO4VYkbMZTccAiNag1d`, `model_id` `eleven_v4` e `generations_count` 1, todas no mesmo `flow_id`. Uma frase custa de 20 a 50 créditos. Depois, uma consulta a `creative_get_flow_run_status` com as `session_ids` devolve o `media[].url` de cada mp3 (vale algumas horas) e o tempo de cada palavra. Baixar com `curl -s -o remotion/public/novas/<id>_<n>.mp3 "<url>"`. Nunca repetir uma geração para "tentar de novo": cada chamada cobra.
3. **Montar:** `cd remotion && python3 tools/montar.py ../roteiros/<arquivo>.json`. O script ajusta a duração de cada seção à fala, segura o último quadro quando a fala é maior que o trecho e grava a trilha em -16 LUFS.
4. **Posts de imagem:** acrescentar a entrada em `remotion/src/posts.gen.json` (`n` 0 para imagem única; `n` e `total` num carrossel; `last: true` para a imagem final com selos e site).
5. **Renderizar:** `./render_kit.sh <composição> [...]` → `out/<composição>.mp4` (5 a 10 MB no máximo) ou `out/<composição>.png` e `.jpg`. Para conferir quadros soltos: `node render_frames_id.mjs <composição> <quadro> [...]` → `out/*.jpg`.
6. **Conferir** antes de publicar: olhar quadros de cada seção (texto inteiro na tela, sem cortes, captura visível) e ouvir a pronúncia: "iPhone" e "MercadoJunto" precisam soar certo. Se uma palavra sair errada, reescrever a frase (por exemplo, trocar a ordem), não repetir a mesma geração.
7. **Publicar:** a peça final vai para a branch `midia` deste repositório, em `AAAA-MM/AAAA-MM-DD-<assunto>.mp4` (ou `.jpg`), e entra no Buffer pelo endereço `https://raw.githubusercontent.com/carloscgabriel/mercado-junto-social/midia/<caminho>`. Os arquivos gerados (`out/`, `public/novas/`, `src/remix.gen.json`, `src/dica.gen.json`) não vão para a `main`: só o roteiro.

## Seções disponíveis para `remix` (`"de"` e `"secao"`)

| Vídeo | Seção | Legenda original | Duração | Quem age |
|---|---|---|---|---|
| V1_15 | 0 | A Ana e o Pedro usam a mesma lista | 3.9 s | — |
| V1_15 | 1 | Em casa, a Ana põe milho na lista… | 6.2 s | an |
| V1_15 | 2 | …e aparece na hora pro Pedro | 3.0 s | — |
| V1_15 | 3 | No mercado, ele pega o milho… | 3.0 s · câmera | — |
| V1_15 | 4 | …e some da lista da Ana | 3.4 s | ip |
| V1_30 | 0 | A Ana e o Pedro usam a mesma lista, cada um no seu celular | 4.5 s | — |
| V1_30 | 1 | A Ana busca milho e põe na lista… | 6.0 s | an |
| V1_30 | 2 | …e na hora aparece no celular do Pedro | 2.9 s | — |
| V1_30 | 3 | O Pedro quer cebola. | 4.3 s · câmera | ip |
| V1_30 | 4 | Ele tira uma foto e põe na lista… | 7.7 s | ip |
| V1_30 | 5 | …e a Ana já vê | 1.9 s | — |
| V1_30 | 6 | No mercado, o Pedro pega o que precisa… | 5.2 s · câmera | — |
| V1_30 | 7 | …e some da lista da Ana. Ninguém compra em dobro | 4.9 s | ip |
| V1_30 | 8 | Tirou sem querer? É só desfazer, e o item volta pra todo mundo | 4.8 s | ip |
| V2 | 0 | Ceia de Natal? Monte a lista com a família, cada um no seu celular | 4.8 s | — |
| V2 | 1 | A Ana põe o peru… | 3.3 s | an |
| V2 | 2 | …e aparece pro Pedro | 1.9 s | — |
| V2 | 3 | O Pedro lembra do espumante… | 2.2 s | ip |
| V2 | 4 | …e a Ana vê na hora | 2.7 s | — |
| V2 | 5 | No mercado, pegou? Some da lista de todo mundo | 4.7 s | ip |
| V3 | 0 | A Ana já usa o MercadoJunto. O Pedro ainda não. | 4.5 s | — |
| V3 | 1 | Ela toca em Convidar para a lista… | 3.3 s | an |
| V3 | 2 | …e manda o link pelo WhatsApp | 2.3 s | an |
| V3 | 3 | O Pedro toca no link… | 2.0 s | ip |
| V3 | 4 | …e pede para entrar na lista da Ana | 4.4 s | ip |
| V3 | 5 | A Ana recebe o pedido e aprova | 4.2 s | an |
| V3 | 6 | Pronto: os dois usam a mesma lista | 3.7 s | — |

`an` = Ana (Android, à esquerda); `ip` = Pedro (iPhone, à direita). As seções de câmera mostram o mercado (corredor, lata de milho, carrinho) ou a cozinha (cebola da fruteira).

## Capturas (`public/caps/`)

| Arquivo | Tela |
|---|---|
| `clean_FRAME_lista.png` | iPhone: a lista (alho, panettone, sabão, creme de leite, uva-passa, castanha, leite) |
| `clean_IMG_0388.png` | iPhone: a lista (castanha, arroz, grão-de-bico, leite, amêndoa, amendoim, refrigerante) |
| `clean_IMG_0389.png` | iPhone: busca "café", com "Já adicionados" e outros produtos |
| `clean_IMG_0390.png` | iPhone: adicionar item com foto (banana) |
| `clean_IMG_0391.png` | iPhone: a lista com o aviso "Arroz integral removido · DESFAZER" |
| `clean_IMG_0392.png` | iPhone: "Entrar na lista?" (convite por link) |
| `clean_IMG_0400.png` | iPhone: "Gerenciar lista" do participante (permissões) |
| `clean_A_lista_topo.png`, `clean_A_lista_meio.png` | Android: a lista |
| `clean_A_desfazer.png` | Android: a lista com "cebola removido · DESFAZER" |
| `clean_A_foto.png` | Android: adicionar item com foto (manga) |
| `clean_A_quantidade.png` | Android: escolher a quantidade (margarina) |
| `clean_A_resultados.png` | Android: resultados da busca "margarina" |
| `clean_A_pedido.png` | Android: pedido para entrar na lista, com as permissões |
| `clean_A_permissoes.png` | Android: permissões de um participante |

## Privacidade

As cenas e capturas foram conferidas com OCR em 14/12/2026: só aparecem as contas de demonstração e textos do app. Em 14/12, dois quadros de `cenas/V3_2_0_an.mp4` foram trocados pelo anterior, porque mostravam uma conversa pessoal do WhatsApp. Material novo (gravação nova) só entra no kit depois da mesma conferência: `python3 tools/check_privacy.py` com os padrões que ficam fora do repositório, e olhar os quadros em que a tela rola ou muda de app.
