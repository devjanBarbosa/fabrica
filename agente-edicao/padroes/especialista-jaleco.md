# Padrão de edição · Especialista de jaleco/scrub corrige ("você está fazendo errado") · v1

Formato do molde 3 do batch 4: médica/especialista de scrub falando à câmera num consultório, **plano único**, longo (100 a 255 s), com prop didático no gancho e o produto na mão da revelação até o fim. Diferente de `medico-green-screen-pip.md` e `autoridade-de-ia.md`: aqui **não há b-roll, PIP, recorte, insert, trilha nem efeito**. Primeiro caso: `batch-4/para-edicao/05-ed-video-jaleco-01` (15/11/2026). Os anúncios 10 e 15 do batch 4 também usam este padrão.

**Referências medidas (`medir_referencia.py` + `beat-video/<id>/data`):**
- Noverly 216155215 (urologista loira de scrub, 253,6 s, ED): `batch-4/research/swipe-file/noverly.shop/videos/216155215.mp4`
- Nervora 227876045 (neurologista, 108,9 s, neuropatia): `batch-4/research/swipe-file/mynervora.com/videos/227876045.mp4`

## 1. Números das referências

| Medida | 216155215 | 227876045 | Regra |
|---|---|---|---|
| Resolução | 720×1280 | 720×1280 | Lip-sync 720×1280 (OmniHuman 2.0), entregue em 1080×1920 |
| Planos | 6 em 253,6 s (0–12,2 · 12,2–73,1 · 73,1–184,7 · 184,7–201,9 · 201,9–211,2 · 211,2–253,5) | 3 em 108,9 s (0–7,6 close com título · 7,6–76,8 · 76,8–108,8) | **Mesmo enquadramento o vídeo inteiro**, com 3 a 6 cortes secos de pulo (troca de trecho do lip-sync). Cortes a cada 10 s: 0,2 a 0,3 |
| Fala | 3,32 palavras/s, 3 pausas > 0,4 s | 3,16 palavras/s, 9 pausas | 3,1 a 3,3 palavras/s (≈ 18,6 car/s); pausas encurtadas para 0,3 s |
| Loudness | -14,1 LUFS | -14,3 LUFS | -14 LUFS, pico -1 dBTP |
| Trilha / efeitos | nenhum | nenhum | **Só a voz** (+ ambiente de sala muito baixo, opcional) |

## 2. Imagem

- **Plano médio sentada** (216155215): da cabeça aos joelhos cruzados, mocho preto, sala de exame branca e cinza (maca, otoscópio de parede, quadro anatômico, balcão com plantinha). A 227876045 usa plano do peito para cima; qualquer um dos dois, mas o mesmo do começo ao fim.
- **Prop didático** (modelo de artéria/vaso com pera) só nas mãos nos primeiros ~30 s, sem demonstração. Depois mãos livres, gestos de professora.
- **Produto**: aparece na mão quando o nome é falado (59 a 62% do vídeo) e fica até o fim, ao lado do rosto/peito, rótulo para a câmera; na 227876045 troca de mão. Gerar a imagem inicial com a foto real do frasco como referência (Nano Banana Pro); o texto do rótulo vem da foto.
- **Cortes de pulo** nos pontos onde a imagem inicial precisa mudar: prop sai das mãos, frasco entra, softgels na palma (1 a 2 s). Fora isso, trechos longos (OmniHuman até 300 s; na prática 20 a 60 s por trecho para evitar "pulo" interno).

## 3. Texto na tela

| Elemento | Referência | Regra |
|---|---|---|
| Legenda | 216155215: fala inteira, 1 a 3 palavras, CAIXA ALTA **itálica** pesada, branca com contorno preto fino e sombra, **a palavra que está sendo falada em amarelo** (244, 255, 37) (karaokê, conferido quadro a quadro); centro a ~45% da altura (no peito); maiúscula com ~2,4% da altura; quebra em 2 linhas quando passa da largura | Ubuntu Bold Italic, fonte 66 px (maiúscula ≈ 46 px em 1080×1920), contorno 4 px + sombra. Blocos equilibrados por frase (7 palavras = 3+2+2), números em algarismo. **Posição:** a 45% ela cruza o pouch do concorrente no balcão e o frasco ao lado do ombro (regra do Derick: texto não cobre produto); no caso 05 ficou a 1100 px (mãos/colo), 1150 px com o prop nas mãos e 1350 px com as softgels na palma. Confira no vídeo final |
| Título de tutorial | 227876045: caixa branca (2 linhas, texto preto, caixa alta, sem serifa normal) que se digita letra a letra em ~1,6 s + faixa vermelha (224, 0, 13) com texto branco que entra com fade e sobe um pouco, no topo (caixa 9–17% e faixa 19–24% da altura, 82% da largura), **só no 1º plano** (0–7,6 s); no close dela o título fica sobre a testa | Mesmo desenho em Ubuntu Medium (58 px e 44 px), 2 linhas, digitando em 1,4 s, no tempo que o roteiro pedir (até ~13 s). No plano médio sentado, o título fica do topo (24 px) até ~250 px: cobre só o alto do cabelo, nunca o rosto |
| Selos, setas, números grandes, tela de oferta | nenhum | **Nada disso.** Oferta e garantia só faladas e na legenda |

## 4. Etapas

1. Falas por cena (`narracao/cenas.json`), voz no Higgsfield `text2speech_v2/elevenlabs`; `montar_narracao.py <pasta> <vel>` até ~18,6 car/s; `tempos_cenas.py`.
2. Imagens iniciais (Nano Banana Pro, KieAI, com o frame do gancho + foto real do produto como referência; "Change only her pose/what she holds"): prop, mãos livres, frasco, palma.
3. Lip-sync por trecho (`lipsync_trechos.py`), conferido a olho e pela correlação do áudio.
4. Montagem com o editor local `batch-4/para-edicao/05-ed-video-jaleco-01/scripts-locais/editar_jaleco.py` (base: `editar_selfie.py` do batch 3), com a camada de texto convertida em vídeo antes do overlay (lição do texto que sumia).
5. Folha referência × nossa (gancho, pessoa, prop, produto/oferta, fecho).

## Armadilhas do caso 05 (15/11/2026)

- **OmniHuman larga o frasco no balcão** em trecho longo com produto (46 s e 29 s): corte o trecho na frase anterior e gere o resto com "keeps holding the bottle upright in the same hand … never puts the bottle down, never sets it on the counter". Detector em `05-ed-video-jaleco-01/scripts-locais/auditar.py` (pixels brancos na área do frasco + saltos entre quadros).
- Trecho de 80 s com as mãos livres saiu estável: sem objeto na mão, trechos longos funcionam, como a 216155215.
- Oferta: as 2 referências não têm tela de oferta; fica só falada e na legenda.
