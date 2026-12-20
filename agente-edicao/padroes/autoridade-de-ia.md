# Padrão de edição · Autoridade de IA à câmera com prop · v1

Critério do agente para o formato "Autoridade de IA à câmera com prop fálico ou demonstração" (grupo g3 em `research/swipe-file/grupos-de-video.md`). Primeiro caso: `ed-diabetico-video-autoridade-prop-01`.

**Referências medidas:**
- Aurivita 211236217 (enfermeira com modelo, 57 s): [vídeo](../../batch-1/research/swipe-file/aurivita.co/videos/211236217.mp4) · [análise](../../batch-1/research/swipe-file/aurivita.co/analise-video/211236217.md)
- Nutribella 223262375 (monge, "Reply to…", 219 s): [vídeo](../../batch-1/research/swipe-file/trynutribella.com/videos/223262375.mp4) · [análise](../../batch-1/research/swipe-file/trynutribella.com/analise-video/223262375.md)

---

## 1. O que os números das referências mostram

| Medida | Aurivita | Nutribella | Regra que eu proponho |
|---|---|---|---|
| Resolução | 712×1276 | 720×1280 | 720×1280 vindo do lip-sync, entregue em 1080×1920 (a legenda é desenhada em 1080) |
| Planos | 17 em 57 s | 7 em 219 s | **Edição como a Aurivita:** a personagem falando, intercalada com b-rolls de IA que ocupam a tela inteira enquanto ela continua falando no canto |
| Duração de plano (mediana) | 2,6 s | 13,3 s | Mirar em cerca de 2,5 a 3 s, como a Aurivita |
| Cortes a cada 10 s | 3,0 | 0,3 | **Cerca de 3**, como a Aurivita |
| Velocidade da fala | 2,81 palavras/s | 2,71 palavras/s | 2,7 a 3,0 palavras/s (o roteiro foi calculado a 2,9) |
| Pausas acima de 0,4 s | 2 | 4 | Poucas. Encurtar para 0,3 s as que passarem de 0,4 s |
| Volume | -14,2 LUFS | -14,1 LUFS | -14 LUFS, pico de -1 dBTP |

## 2. Personagem falando (lip-sync)

- **Modelo:** OmniHuman 2.0 (KieAI), imagem + áudio da fala. Sai em 720×1280, sem upscale.
- **Um vídeo por trecho de fala**, de 4 a 30 s, sempre cortado entre frases. A imagem inicial de cada trecho mostra a personagem na pose e com os objetos daquele trecho (modelo mole ou firme, caixa de metformina, frasco etc.).
- **A mesma personagem em todos os trechos:** todas as imagens saem da mesma folha de referência.
- A expressão segue o roteiro: seca e séria nos trechos sérios, sorriso de canto debochado no gancho e no fim.

## 3. Ritmo e corte

- **Plano médio** (como a imagem do gancho) é a base.
- **Close** nas frases de impacto marcadas no roteiro: zoom de recorte de 1,35× no rosto, feito na edição, sem gerar outro vídeo. Corta seco, sem animação de zoom.
- **B-roll com a personagem recortada (como a Aurivita):** em boa parte do vídeo, não só nos mecanismos, um b-roll de IA ocupa a tela inteira (ingrediente, mecanismo no corpo, frasco genérico, seringa etc.) e a personagem continua falando **recortada, sem fundo**, na parte de baixo da tela, ocupando cerca de 42% da largura e 40% da altura, encostada na borda de baixo. O recorte vem do próprio vídeo de lip-sync (remoção de fundo de vídeo do Higgsfield).
- A tela alterna entre ela em tela cheia (gancho, frases de impacto, apresentação do produto, oferta) e b-roll com ela recortada.
- Corte seco, sem transição.

## 4. Legenda

| Item | Aurivita | Nutribella | Regra que eu proponho |
|---|---|---|---|
| Palavras por vez | 2 a 3 | 2 a 3 | **2 a 3**, quebrando entre frases (nunca juntar o fim de uma frase com o começo da outra) |
| Caixa | minúscula, itálico | **CAIXA ALTA** | **Estilo do monge (Nutribella)**: CAIXA ALTA |
| Fonte | sem serifa pesada, itálico | sem serifa pesada | Montserrat ExtraBold, sem itálico |
| Cor | branca, palavra-chave amarela | branca, palavra-chave amarelo-limão (227, 240, 19) | Branca com contorno e sombra preta; palavras em **negrito** na coluna "Texto na tela" do roteiro em **amarelo-limão (227, 240, 19)**, como o monge |
| Posição (centro) | 50% da altura | 77% da altura | **77%**, como a Nutribella (o roteiro pede "terço inferior") |
| Tamanho | letras com cerca de 2% da altura | maiúsculas com 2,0% da altura | Maiúsculas com **2,0% da altura** (38 px em 1080×1920), como o monge |
| Palavrão | sem censura | sem censura | Sem censura |

## 5. Elementos na tela

| Elemento | Como fazer |
|---|---|
| Balão "Reply to diabetic_dave62's comment" | Feito na edição: cartão branco com cantos arredondados, bolinha cinza de avatar, "Reply to …'s comment" em cinza pequeno e a pergunta em preto negrito. No **topo**, como na imagem do gancho aprovada, de 0,5 s a 6 s |
| Produto | Gerado na imagem, na mão dela, a partir da cena da apresentação do produto (como na Aurivita). Nunca colado por cima |
| Oferta (BUY 3 GET 2 FREE), garantia (90-DAY MONEY BACK) e SOLD OUT | Selos gerados na imagem, no estilo aprovado no LEGO (selo redondo vermelho, borda clara, texto impresso), aplicados como sobreposição sobre o plano dela com o frasco |
| Prop (modelo anatômico) | Mole do gancho até o agravamento; firme a partir da prova de resultados. Cada estado entra na imagem inicial do trecho |

## 6. Áudio

- Voz feminina de IA, rouca, seca e debochada. É o som mais alto.
- Trilha discreta, cerca de 22 dB abaixo da voz (as referências quase não têm trilha).
- Poucos efeitos: só "pop" nos selos de oferta e um "whoosh" leve na entrada dos inserts.

---

## Decisões do Derick (14/11/2026)

1. **Legenda no estilo do monge (Nutribella):** caixa alta, 2 a 3 palavras, palavra-chave em amarelo-limão, a 77% da altura.
2. **Edição no estilo da enfermeira (Aurivita):** b-rolls de IA na tela inteira com a personagem recortada, sem fundo, falando na parte de baixo. Cerca de 3 cortes a cada 10 s.
3. **Vídeo acelerado para 1,2x no fim** (vídeo e áudio juntos): a versão em velocidade normal ficou "meio lenta". A narração passa de cerca de 3,2 para 3,9 palavras/s. Com isso, a fala de IA pode ser gerada no ritmo natural da voz e acelerada na edição (`"velocidade": 1.2` no edicao.json).
4. **Legenda no centro da tela (50% da altura) só durante os b-rolls**; com a personagem na tela, ela fica a 77% (`"centro_y_broll_px": 960`).
5. **Texto de objetos deformado pelo lip-sync** (rótulo, caixa): corrigido na edição com `scripts/corrigir_rotulo.py`, que cola o rótulo certo da imagem inicial seguindo o objeto. Plano em que o objeto gira de lado vira b-roll (v3: plano 42 virou casal na cozinha).

**Status:** v3 aprovada em 14/11/2026. Formato validado.

## Etapas do formato (o que muda em relação ao LEGO)

1. Narração inteira com a voz da personagem (Higgsfield `text2speech_v2`/elevenlabs), transcrita com `transcrever.py`; `fala.txt` com o texto do roteiro para a legenda.
2. `planos.json` com `trechos` (4 a 30 s, cortados entre frases, cada um com imagem inicial, expressão e, se tiver b-roll recortado, `recorte`) e `planos` com `tipo` (fala, close, broll, broll_recorte) e `trecho`.
3. Imagem inicial de cada trecho (Nano Banana Pro, com a folha da personagem e de objetos).
4. Lip-sync de cada trecho: `lipsync_trechos.py` (OmniHuman 2.0 no KieAI). Conferir a sincronia de cada trecho.
5. Recorte dos trechos usados em b-roll (Higgsfield `remove_background` de vídeo + máscara por diferença).
6. B-rolls: imagem + Kling 3.0 pro sem som.
7. `corrigir_rotulo.py` nos trechos com rótulo/caixa visível.
8. `editar_autoridade.py` (legenda do roteiro com tempos do Whisper, selos, comentário, trilha, 1,2x).

**Custo da enfermeira (116 s finais):** lip-sync cerca de 2.200 créditos KieAI; imagens, b-rolls, voz, selos e recortes cerca de 300 créditos Higgsfield.

## Variante Q&A em selfie, sem prop (batch 2, `bs-video-especialista-qa-01`, 14/11/2026)

Endocrinologista respondendo 5 perguntas de comentário (referências 206308872, 207323364, 210079999). O que muda em relação à enfermeira:
- **Editor:** `scripts/editar_falado.py` (o `editar_autoridade.py` continua para a enfermeira). Tipos `fala`, `close`, `split` e `broll`.
- **Inserts em tela dividida** (`split`): ela na metade de cima (recorte do lip-sync a partir de `split.y_src`), insert de IA 1:1 na metade de baixo. É o que as 3 referências fazem; não há b-roll em tela cheia com ela recortada.
- **Um balão "Reply to" por pergunta** (`comentarios`, com `plano` e `atraso: -0.3`), emoji colorido opcional (`"emoji"`), avatar de cor diferente por comentarista. O nome só no balão; na fala ela lê "Question one…five".
- **YES ✅ gigante** no "Yes" do gancho (`textos` com `check: true`, 191338403).
- **Sem trilha e sem efeitos** (as 5 referências do grupo só têm a voz).
- **Legenda:** 2 a 4 palavras, caixa alta, palavras-chave em amarelo (255, 221, 0); 77% da altura com ela na tela, 830 px na tela dividida.
- **Ritmo:** cerca de 2,1 a 2,4 cortes a cada 10 s (as referências de Q&A são mais calmas que a enfermeira); corte de pulo entre as respostas, close nas frases de impacto.
- **Produto:** só a partir da cena 13, na mão dela. O `corrigir_rotulo.py` funciona bem aqui (frasco parado, ECC 0,92 a 0,95). Plano com rótulo que o rastreamento perdeu vira tela dividida com o packshot real.
- **Lip-sync com a fala já acelerada 1,15x** (funciona; o problema do médico era áudio trocado entre criativos no upload, não a aceleração).
