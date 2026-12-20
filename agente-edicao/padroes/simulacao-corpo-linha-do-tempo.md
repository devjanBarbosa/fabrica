# Padrão de edição · Simulação "o que acontece no corpo" em linha do tempo · v1

Formato do grupo "Simulação 'o que acontece no seu corpo' em linha do tempo" (batch 2, `research/swipe-file/grupos-de-video.md`). Primeiro caso: `ads/batch-2/criativos/bs-video-simulacao-corpo-01` (14/11/2026, feito sem paradas de aprovação).

**Referências medidas (`scripts/medir_referencia.py` com a pasta beat-video/data):**
- Aurivita 226768342 (corpo translúcido no sofá, 102 s): [vídeo](../../batch-2/research/swipe-file/aurivita.co/videos/226768342.mp4) · [análise](../../batch-2/research/swipe-file/aurivita.co/analise-video/226768342.md)
- Noverly 207603996 (diabético com A1C 12.8, 288 s): [vídeo](../../batch-2/research/swipe-file/noverly.shop/videos/207603996.mp4) · [análise](../../batch-2/research/swipe-file/noverly.shop/analise-video/207603996.md)

---

## 1. O que os números das referências mostram

| Medida | Aurivita | Noverly | Regra |
|---|---|---|---|
| Duração | 102,4 s | 288,4 s | A do roteiro (o nosso: 98,6 s) |
| Planos | 50 | 65 | Cerca de 1 plano a cada 2,2 s (o nosso: 44 em 98,6 s) |
| Duração de plano (mediana) | 1,45 s | 3,47 s | Mirar em 2 a 2,5 s, mais perto da Aurivita (formato curto) |
| Cortes a cada 10 s | 4,9 | 2,3 | 4 a 5 |
| Velocidade da fala | 3,10 palavras/s | 3,41 palavras/s | 3,1 a 3,4 palavras/s (≈ 17,5 car/s) |
| Pausas acima de 0,4 s | 1 | 0 | Quase nenhuma. Encurtar para 0,3 s e acelerar a voz se precisar |
| Volume | -14,1 LUFS | -14,1 LUFS | -14 LUFS, pico -1 dBTP |
| Resolução | 720×1280 | 720×1280 | Entregar 1080×1920, 30 fps |

## 2. Ritmo e imagem

- Uma imagem por frase; frases longas em 2 planos. Corte seco, sempre no começo de uma palavra.
- Personagem principal em **corpo translúcido** (vidro leitoso, esqueleto, órgãos e vasos à mostra) em cenários domésticos reais; esposa e médico **realistas**.
- Mergulhos 3D dentro de vasos e células (fundo vermelho-escuro, profundidade curta) para mecanismo do problema e da solução.
- Marcos da linha do tempo (DAY 1/3/7/14/30) sempre com o número do medidor na cena.

## 3. Legenda

| Item | Aurivita | Regra |
|---|---|---|
| Palavras por vez | 1 a 3 | **1 palavra por vez** quando o roteiro pede ("palavra a palavra"); senão, 1 a 3 como a Aurivita |
| Caixa / cor | caixa alta, branca com sombra, sem destaque | Igual. Sem amarelo |
| Fonte | sem serifa pesada | Montserrat ExtraBold |
| Posição | centro a 78% da altura (998 de 1280) | **1497 px** em 1080×1920 |
| Tamanho | maiúsculas com 2,2% da altura (28 de 1280) | **42 px** de maiúscula |
| Palavrão | — | Sem censura (FUCK, PISS) |
| Números | — | Juntar os pedaços do Whisper (3 + :12 → 312, 9 + .4 → 9.4, 28 + ,000 → 28,000). `editar.py` mantém . , / e % entre dígitos |

## 4. Textos de cena

| Texto | Como fazer |
|---|---|
| DAY 1/3/7/14/30 | `titulo` branco no topo (centro 250 px, maiúscula 100 px), repetido em todos os planos do marco com `"atraso": 0` a partir do 2º plano (sem piscar no corte) |
| Número do medidor | Gerado na imagem (plano vira imagem parada) **e** repetido grande na edição (maiúscula 170 px, centro 520 px): vermelho até 268, verde a partir de 148 |
| Laudo A1C 9.4% → 7.1% | Gerado na imagem do monitor (saiu certo de primeira); imagem parada |
| 28,000+ | `titulo` branco sobre a cena de prova social |
| Selos de oferta e garantia | Os selos PNG do batch 1 (`ed-diabetico-mininovela-melhor-amigo-01/selos/`) colados na imagem dos 5 frascos, que fica parada |

## 5. Áudio

- Voz off masculina de IA rápida e firme (aqui: **Mark**, Higgsfield text2speech_v2/elevenlabs, a mais rápida e com menos pausas entre 6 amostras).
- Trilha ElevenLabs Music instrumental, tensa no começo e leve depois do mecanismo da solução, 20 dB abaixo da voz.
- Efeitos poucos: bip do medidor em cada número, clique da fechadura abrindo, chiado nas faíscas, pop nos marcos DAY e nos selos.

## 6. Armadilhas deste formato

- O estilo "what happens to your body / anatomy video" no prompt faz o Nano Banana pôr uma figura anatômica até em cena vazia (corredor). Cena sem gente: prompt de foto simples, sem esse estilo, com "no people, no bodies, no anatomy".
- Folhas de personagem com o pé enfaixado contaminam as cenas de cura (DAY 14 em diante): conferir os pés em cada plano e recortar ou refazer.
- O medidor aparece sozinho na cena e com número errado (312 no consultório, no CTA): pedir "no glucose meter" quando ele não é o assunto.
- Kling bloqueou (nsfw) os cristais sendo sugados para dentro da porta redonda da célula: ficou imagem parada.
- Kling deforma o número do medidor já no 1º segundo: todo plano com número legível fica parado.

## 7. Elementos na tela: o padrão das referências (batch 3, v4 da simulação de neuropatia)

Medido na Nuvel 182335719 e na Olvexa 210051410, depois que o Derick pediu que a edição seja sempre comparada com a referência.

| Elemento | Regra |
|---|---|
| Título fixo | Pequeno, em caixa normal ("What Happens Inside your" numa caixa branca justa, "Nerves Over 90 Days" numa faixa vermelha justa), topo a ~16% da altura, ~85% da largura, letra de ~44 px de maiúscula (medido no vídeo da Nuvel), **só no gancho** |
| Marcadores de tempo (WEEK/DAY/MONTH) | **Nenhum marcador fixo.** O tempo vai só na legenda, com a palavra em amarelo |
| Números e nomes (mg, %, 28,000, ingredientes, relógio) | **Só na legenda**, em amarelo. Nada de número gigante sobreposto nem de rótulo de ingrediente |
| Split DAY 1 / DAY 90 | Rótulos pequenos em letra condensada bold (Arial Narrow Bold), nos cantos de cima, sem faixa atravessada |
| Prova de estudo | Macro do nervo se refazendo enquanto o narrador fala, sem tela de números |
| Oferta e garantia | Selo pequeno (~21% da largura; a Nuvel usa ~25%), cor neutra (marrom e creme), no canto de cima à direita; sem seta e sem texto vermelho extra |
| Fecho | Personagem sorrindo com o frasco na mão, rótulo legível |
| Legenda | 2 a 3 palavras, branca com contorno, palavra-chave amarela, abaixo do rosto |

**Etapa obrigatória antes da entrega:** folha "referência × nossa" com 6 momentos (gancho, pessoa, macro, split, oferta, fecho). Os textos das seções 3 e 4 deste padrão (DAY no topo, número grande do medidor, 28,000+ como título) valeram para o batch 2 e ficam substituídos por esta seção quando a referência for do mesmo tipo da Nuvel ou da Olvexa: confira sempre o que a referência do grupo faz.
