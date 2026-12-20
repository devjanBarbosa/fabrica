# Padrão de edição · Montagem de clipes UGC com voz off · v2

Grupo "Montagem de clipes UGC e de banco com voz off" do batch 3 (neuropatia, `ads/batch-3/research/swipe-file/grupos-de-video.md`). O primeiro caso é `ads/batch-3/criativos/np-video-montagem-voz-off-01`, feito em 15/11/2026 sem paradas de aprovação.

**Referências medidas** (`scripts/medir_referencia.py` com a pasta `beat-video/<id>/data`):
- Nuubu 194173656, escada de estágios, 78,8 s: [vídeo](../../batch-3/research/swipe-file/nuubu.com/videos/194173656.mp4) · [análise](../../batch-3/research/swipe-file/nuubu.com/analise-video/194173656.md)
- Root of Nature 224995904, pé marcado com caneta, 108,6 s: [vídeo](../../batch-3/research/swipe-file/rootofnature.com/videos/224995904.mp4) · [análise](../../batch-3/research/swipe-file/rootofnature.com/analise-video/224995904.md)

## 1. Números das referências

| Medida | Nuubu | Root | Regra |
|---|---|---|---|
| Duração | 78,8 s | 108,6 s | A do roteiro (o nosso tem 89,7 s) |
| Planos | 38 | 33 | Um clipe por frase. Frases longas viram 2 planos (o nosso tem 39) |
| Duração do plano (mediana) | 1,86 s | 2,87 s | Mirar em 2 a 2,5 s. Os planos de 0,7 a 1,2 s servem para listas ("toes, ankles, calves") |
| Cortes a cada 10 s | 4,8 | 3,0 | 4 a 4,5 |
| Velocidade da fala | 2,86 palavras/s | 2,57 palavras/s | A voz de IA já sai mais rápida (3,1). Encurte as pausas para 0,3 s e só acelere para bater a duração do roteiro |
| Pausas acima de 0,4 s | 2 | 4 | Quase nenhuma |
| Volume | -14,4 LUFS | -14,2 LUFS | -14 LUFS, pico -1 dBTP |

## 2. Imagem

- **Cara de celular caseiro.** No prompt, use "vertical amateur smartphone video frame, handheld, mild phone-camera grain… looks like a real home video posted on TikTok, not an ad". Mostre só pés, pernas e mãos, sem rosto, no gancho e nos sintomas.
- **Banco de imagem realista** para os idosos, o laboratório, a cozinha e a escada ("realistic stock-footage style photo").
- **3D anatômico escuro** para o mecanismo: pé translúcido com nervos azuis, partículas pretas espinhosas para o problema e douradas para a solução. Gere um quadro-base e use-o como referência dos outros 3D, para manter o estilo.
- **Produto** sempre em imagem parada, porque o Kling deforma o rótulo. A oferta usa os 5 frascos com os selos do batch 2 colados com Pillow.
- **"smartphone video frame" às vezes desenha interface de câmera** (hora, ícone de gravação). Confira e, nesses casos, troque por "realistic candid photo… no user interface, no timestamp".

## 3. Rótulos escritos no corpo (STAGE 1 a 4)

- A IA erra os rótulos (no gancho saíram duplicados e trocados). Gere o pé só com as linhas de caneta e aplique os rótulos em **Arial Bold, cor de caneta (28, 28, 32)**.
- No vídeo, o pé se mexe e a câmera desliza. O `scripts-locais/rotular_pe.py` rastreia o pé quadro a quadro (ORB + `estimateAffinePartial2D` contra o 1º quadro, com máscara sem a mão) e move os rótulos junto. A correlação de fase não serviu, porque a câmera também muda de escala.
- O "STAGE 4" entra só quando a 4ª linha está pronta. Ele fica do lado esquerdo da linha, porque a mão com a caneta ocupa a direita.

## 4. Legenda (v2, depois da comparação com a referência)

| Item | Regra |
|---|---|
| Gancho | Blocos inteiros da frase em maiúsculas, **rosa-coral (255, 102, 122)**, maiúscula de 62 px, contorno preto. As palavras-chave do gancho ("STAGE 3", "FUCKING CLUE") vão em amarelo |
| Corpo | Como a Nuubu: **frase em caixa normal** (não tudo maiúsculo). Cada frase, até a pontuação, é dividida em partes equilibradas de até 9 palavras, para não sobrar palavra sozinha ("down", "at all"). O "a.m." não conta como fim de frase. A legenda é branca, maiúscula de 38 px, com 1 ou 2 palavras-chave em amarelo (255, 221, 0). Contorno preto e sombra. Na v1 era tudo maiúsculo em grupos de 3, o que a referência não faz |
| Posição | Centro a ~50% da altura (980 px), como a Nuubu. Nos planos com rótulos ou linha de caneta no pé e nos frascos da oferta, desce para 1600 a 1640 px |
| Fonte | Ubuntu Bold (`fontes/Ubuntu-B.ttf`, copiada da simulação). `edicao.json` → `legenda.fonte` e `legenda.caixa_alta: false` |
| Palavrão | Sem censura |
| Números | Junte os pedaços do Whisper: 3 + a + .m. = 3 a.m., 28 + ,000, 4 + .8, 51 + %, R + -alpha, 50 + -50, soft + gels. "Goodherb" → "GoodHerb" (`trocas`) |

## 5. Elementos na tela (v2)

As duas referências **não usam** título de estágio no topo nem número grande na tela. O estágio aparece escrito no pé (caneta) e falado na legenda. Os números do estudo (51%, placebo 32) ficam só na legenda, em amarelo.

- **Sem** "STAGE 1/2/3/4" ou "3 A.M." em título grande, **sem** "51% IN 5 WEEKS" e "PLACEBO: 32%" (estavam na v1 e saíram).
- Rótulos escritos no pé com caneta: ficam (é o recurso da Root).
- Página do produto com a nota 4.8 montada com Pillow: fica (a Root mostra prints de avaliações). Não tem depoimento inventado.
- Oferta: os 5 frascos com **um selo pequeno marrom e creme no canto superior direito** (≈20% da largura; `scripts-locais/selos_discretos.py`), primeiro "BUY 3 / GET 2 FREE", depois "90-DAY / MONEY-BACK". A Root fecha num packshot limpo com uma pílula de garantia pequena, e a Nuubu põe a oferta na legenda. Os selões vermelhos da v1 saíram.
- **Sem** tarja "TAP THE LINK BELOW" com seta: o CTA fica na legenda.
- Camada de texto: o `editar_montagem.py` converte as PNGs num `texto.mov` (qtrle) antes do overlay. Com o concat direto, a legenda sumia nos planos 5 e 6.
- Folha de comparação: `scripts-locais/comparar_referencia.py <video> <saida.jpg> <rótulo>` (6 momentos, Nuubu e Root em cima, nossa embaixo).

## 6. Áudio

- Voz Mark (Higgsfield/ElevenLabs), firme.
- Trilha da ElevenLabs Music tensa até ~45 s e leve depois, 18 dB abaixo da voz.
- Sem efeitos sonoros, como pede o roteiro.

## 7. Ferramenta

`scripts-locais/editar_montagem.py` (variação local do `editar.py`) aceita:
- legenda em grupos com palavra-chave colorida;
- gancho em blocos;
- posição da legenda por plano;
- títulos com início em segundos.

Ele apaga o `edicao-tmp` no fim. Se o formato voltar, vale promovê-lo para `scripts/`.

## 8. Auditoria de 6 quadros (v2)

Na v1, o plano 34 ("the stabbing quiets down", mulher descalça no piso) passou no quadro do meio, mas o Kling fazia um pé flutuar, virava os dedos para o lado errado e fazia surgir uma tornozeleira no meio do clipe. Voltou para a imagem parada com zoom leve. Pés andando ou pisando no Kling: conferir 6 quadros e, se deformar, usar a imagem parada.
