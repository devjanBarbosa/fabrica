# Padrão · Nota de 1 a 10 (especialista dá nota, filho/filha filma)

Medido em 15/11/2026 nas 2 referências do molde "Especialista dá nota de 1 a 10 (ranking das soluções)", ambas da Aurivita:
- **199097465** · pai urologista na garagem (164,8 s, 720×1280): `ads/batch-4/research/swipe-file/aurivita.co/videos/199097465.mp4`
- **207323419** · pai endocrinologista na cozinha (202,5 s, 720×1280): mesmo lugar, `207323419.mp4`
Dados do beat-video (cortes, palavras) em `.../aurivita.co/beat-video/<id>/data/`. Primeiro anúncio feito com este padrão: `batch-4/para-edicao/04-ed-video-ranking-01` (ED, pai cardiologista).

## Ritmo e câmera

| Medida | 199097465 | 207323419 |
|---|---|---|
| Duração | 164,8 s | 202,5 s |
| "Planos" (cortes detectados) | 44 · mediana 2,9 s · 2,7 cortes/10 s | 56 · mediana 3,1 s · 2,8 cortes/10 s |
| Fala | 2,86 palavras/s · 3 pausas > 0,4 s | 3,11 palavras/s · 6 pausas > 0,4 s |
| Loudness | -14,5 LUFS · pico -0,4 | -14,2 LUFS · pico -0,8 |

- **Um cenário só, uma pessoa só, câmera de celular na mão** (leve balanço). Os "cortes" são **cortes secos de pulo** dentro do mesmo enquadramento (mesma cadeira, mesma roupa), a cada 3 a 4 s, quase sempre na troca de frase ou de item. Não há b-roll, insert, PNG, tela de oferta nem trilha.
- **Abertura:** 0 a 2,5 s mudos com o especialista em pé fazendo outra coisa (bancada / fogão), de costas ou de lado. O filho chama "Dad!", ele vira. O 1º plano dura ~9–11 s (em pé) e corta para ele **sentado, do joelho/coxa para cima, olhando para a lente**, onde fica o resto do vídeo.
- **Produto do anunciante:** só aparece na mão, junto ao peito, nos 15–20% finais (199097465: ~140 s de 165; 207323419: ~165 s de 202), entra por corte seco (não mostra ele indo buscar) e fica até o fim.
- **Áudio:** som direto (voz seca, ambiente quase nulo), sem trilha, sem efeitos. Voz do filho fora de quadro, mais perto do microfone.

## Texto na tela (em px de 1080×1920; a referência é 720×1280, ×1,5)

| Elemento | Como é |
|---|---|
| **Headline** (só no gancho, 0 até o 1º item, ~9–11 s) | 2–3 linhas centradas, sem serifa média (tipo Lato/Ubuntu Medium), **branca, ~45 px de altura de letra**, cada linha numa **caixa vermelha própria** (#E00000 aprox.), cantos levemente arredondados, linhas encostadas. Fica no centro da tela, ~y 1070–1250, **logo abaixo da legenda** (a legenda fica em cima dela). Some quando entra o 1º selo. |
| **Legenda** | 1 a 3 palavras por vez, **sem caixa alta** (como foi falado), **itálico negrito** branco com contorno/sombra preta fina, **a palavra falada no momento em amarelo** (#F5F53C aprox.), as outras brancas. Letra ~66 px. **Centro em y ≈ 950 (49% da altura)**, no peito do especialista. Muda a cada 2–3 palavras. |
| **Selo do item** | Logo abaixo da legenda: caixa vermelha com o nome do item em **caixa alta + "?"** (ex.: "VIAGRA AND CIALIS?"), letra ~58 px (ou 2 linhas menores se o nome for longo), ~y 1035–1135; embaixo, **caixa vermelha menor com a nota "N/10"** em negrito, ~y 1152–1245. Do momento da pergunta até a pergunta seguinte. A nota entra junto com o nome (já na pergunta). |
| **Tarja de pergunta** sem nota | Mesmo estilo do selo, sem a caixa da nota: "WHERE CAN PEOPLE GET THIS?" (207323419), "AURIVITA?" antes de dizer a nota (199097465). |
| **Com o produto na mão** | Não há selo; só a legenda (a embalagem fica abaixo dela, no peito). |
| Oferta e fecho | Só falados e na legenda. **Nenhuma tela de oferta, preço, selo de garantia ou "link below" desenhado.** |

## Estrutura (o que acontece quando)

1. Gancho (0–9/11 s): plano em pé + headline; "Dad!" + pergunta com "rank them 1 to 10".
2. Ranking: 5–6 itens, ~8–20 s cada, um selo por item; o remédio famoso primeiro (6/10), uma nota "honesta" alta (7–8), a solução que o público já tentou com nota baixa e "that's why you tried X and nothing happened".
3. Vencedor por volta de 50–60%: selo com a nota máxima, que fica na tela durante todo o mecanismo.
4. Produto no peito (80–85%), oferta e garantia faladas, "link below", fecho de 1 linha.

## Como produzir com IA (o que usamos)

- **Imagens:** uma imagem base sentado **sem nada nas mãos** (gestos com as duas mãos), uma com a embalagem atacada no peito (só durante a nota dela) e uma com o nosso frasco no peito (do produto ao fim). Todas geradas com a imagem do gancho como referência, para manter rosto, roupa e cenário.
- **Abertura em pé:** Kling (imagem → vídeo, sem som), 10 s, ele limpando a ferramenta e virando para a câmera. Sem lip-sync (só o filho fala).
- **Sentado:** OmniHuman 2.0 (KieAI) com a faixa **só da voz do especialista** (as falas do filho em silêncio), um trecho por bloco de 1 a 3 itens. As falas do filho entram na mixagem por cima, com ele "ouvindo".
- **Cortes de pulo:** alterne um leve zoom (100% ↔ 108–112%) a cada 3–5 s dentro do trecho, na troca de frase, para chegar a ~2,5–3 cortes/10 s como as referências.
