# Padrão de edição · Miniatura de brinquedo narrada (LEGO e diorama) · v1

Critério do agente para o formato "Miniatura de brinquedo narrada" (grupo g2 em `research/swipe-file/grupos-de-video.md`). Validado no `ed-diabetico-video-lego-01` (versão 4 aprovada pelo Derick em 14/11/2026).

**Referências medidas:**
- Nutribella 216508511 (LEGO, 98 s): [vídeo](../../batch-1/research/swipe-file/trynutribella.com/videos/216508511.mp4) · [análise](../../batch-1/research/swipe-file/trynutribella.com/analise-video/216508511.md)
- Lumeo 209596032 (diorama, 67 s): [vídeo](../../batch-1/research/swipe-file/trylumeo.com/videos/209596032.mp4) · [análise](../../batch-1/research/swipe-file/trylumeo.com/analise-video/209596032.md)

---

## 1. O que os números das referências mostram

| Medida | Nutribella | Lumeo | Regra que eu proponho |
|---|---|---|---|
| Quantidade de planos | 43 em 98 s | 25 em 67 s | Cerca de 36 a 40 planos no nosso vídeo |
| Duração de um plano (mediana) | 2,1 s | 2,3 s | Mirar em 2 s |
| Plano mais curto / mais longo | 0,7 s / 4,6 s | 1,0 s / 8,9 s | Entre 0,8 s e 4,5 s. Só o packshot pode passar disso |
| Cortes a cada 10 s | 4,4 | 3,7 | Cerca de 4 |
| Velocidade da narração | 2,85 palavras/s | 2,95 palavras/s | 2,8 a 3,0 palavras/s |
| Pausas na fala acima de 0,4 s | 3 no vídeo todo | 2 no vídeo todo | Fala corrida, quase sem respiro |
| Volume final | -14,1 LUFS | -14,2 LUFS | -14 LUFS, pico máximo de -1 dBTP |
| Resolução | 720×1280, 30 fps | 720×1280 | Entregar em 1080×1920, 30 fps |

**Consequência para o nosso roteiro:** são 238 palavras. Nessa velocidade, a narração dá **cerca de 80 a 84 s**, não os 75 s do roteiro. Ainda fica dentro da faixa do grupo (67 a 98 s), então não precisa cortar texto.

---

## 2. Ritmo e corte

- **Uma ideia, um plano.** Cada frase da narração tem pelo menos um plano. Frases longas (mecanismo, ingredientes) se dividem em 2 a 4 planos.
- **O corte cai sempre no começo de uma palavra**, nunca no meio dela. De preferência, na palavra que muda a imagem (ex.: o corte para o calendário cai exatamente no "Day").
- **Corte seco.** Sem fade, sem transição, sem efeito de passagem. As duas referências só usam corte seco.
- **Imagem nunca parada.** Todo plano tem algum movimento: personagem se mexendo, câmera se aproximando devagar ou objeto em ação. Se um plano gerado sair parado, ele leva um zoom lento de 3 a 5%.
- **Sem tela preta** no começo nem no fim. O vídeo abre direto no gancho e termina no último quadro do CTA.

## 3. Legenda

- **Uma palavra por vez**, em **caixa alta**.
- **Branca, com uma sombra preta suave em volta** (não é um contorno duro), como na Nutribella.
- **Fonte:** Montserrat ExtraBold. É a fonte que a Nutribella parece usar: sem serifa, geométrica, larga e pesada. É gratuita, do Google Fonts.
- **Posição:** igual à Nutribella. Centralizada na horizontal, com o centro da palavra a **82% da altura da tela** (1048 de 1280 px na referência; 1574 de 1920 px no nosso vídeo).
- **Tamanho:** igual à Nutribella. As letras maiúsculas têm **2,9% da altura da tela** (37 de 1280 px na referência; cerca de 55 px no nosso vídeo). O tamanho é o mesmo para todas as palavras. Uma palavra só diminui se passar de 90% da largura da tela.
- **Tempo:** cada palavra entra quando começa a ser falada e fica até a próxima entrar. A legenda nunca some no meio da fala.
- **Tudo branco.** Sem destaque amarelo nem cor diferente para palavra-chave.
- **Palavrão sem censura** (DICK, FUCK, HELL), como na Nutribella.
- A legenda sai dos tempos de cada palavra da narração, então ela fica sincronizada automaticamente.

## 4. Texto dentro da cena

Os modelos de imagem costumam errar letras. Por isso:

| Texto | Como fazer |
|---|---|
| METFORMIN na pílula | Gerado na imagem (já saiu certo no gancho). Conferir em cada plano |
| Calendário DAY 3, DAY 10, WEEK 3 | Gerar **um calendário só, sem nenhum X**, e colocar na edição os X vermelhos (um a um, com "pop") e o DAY/WEEK. O modelo de imagem erra a contagem de X e os números do calendário |
| Mensagem no celular ("what did you GIVE him??") | Gerar o celular com a tela vazia e colocar o balão na edição |
| Selo BUY 3 GET 2 FREE / 90-DAY MONEY BACK | Gerar o selo **já com o texto impresso na imagem** (selo redondo vermelho, borda de pinos brancos, texto branco em caixa alta). Usar o plano como imagem parada com zoom lento, porque o modelo de vídeo deforma o texto. Texto escrito por cima do selo vazio ficou estranho (decisão do Derick, 14/11/2026) |
| Rótulo do frasco GoodHerb | Vem da foto real do frasco. Conferir em cada plano se não deformou |

## 5. Áudio

- **Narração:** voz masculina grave, debochada, de "amigo sem filtro". É sempre o som mais alto.
- **Trilha:** leve e por baixo, sem chamar atenção. Cerca de 20 dB abaixo da voz enquanto ela fala.
- **Efeitos de brinquedo:** clique de peça e "pop" nas ações principais (pílula aparecendo, peças caindo da prateleira, X no calendário, selo da oferta). No máximo um efeito a cada 2 ou 3 planos, para não poluir.
- **Volume final:** -14 LUFS, pico máximo de -1 dBTP.

## 6. Produto

- O frasco aparece **no criado-mudo até os 4 s**, como manda o roteiro.
- O nome GoodHerb só aparece falado no packshot (cerca de 45 s).
- No packshot, o frasco fica centralizado, nítido e com o rótulo legível.

## 7. Como cada etapa é aprovada

| Etapa | Você aprova olhando... | Reprova se... |
|---|---|---|
| Narração | O áudio inteiro | A voz não soa debochada, a velocidade sai de 2,8 a 3,0 palavras/s ou alguma palavra fica errada |
| Lista de planos | A tabela com tempo e descrição de cada plano | Algum plano fica longo demais, alguma ação do roteiro fica de fora ou o corte cai fora da palavra |
| Referências de personagem | Uma folha por personagem e o frasco | Não parece LEGO de verdade ou o frasco deforma |
| Imagem inicial de cada plano | Uma prancha com todas as imagens em ordem | O personagem muda de cara, a banana muda de tamanho ou o texto sai errado |
| Animação | Cada plano animado | Mexe de um jeito estranho, deforma ou parece "IA" demais |
| Edição final | O vídeo montado | Qualquer regra deste documento não foi seguida |

---

## Decisões tomadas

1. **Fonte da legenda:** Montserrat ExtraBold, a mesma família da referência.
2. **Duração:** cerca de 80 a 84 s. Fica dentro da faixa das referências (67 a 98 s).
3. **Posição e tamanho da legenda:** iguais aos da Nutribella (centro a 82% da altura, letras com 2,9% da altura). Decisão do Derick em 13/11/2026. Essa altura fica dentro da margem de segurança da Meta para os Reels (os últimos 35% da tela), então a legenda pode ficar parcialmente coberta quando a descrição é longa ou está aberta. No Feed (corte 4:5), ela fica visível.

## Arquivos de produto

- Foto do frasco: [product/imagens/frasco-goodherb.png](../../../product/imagens/frasco-goodherb.png) (1024×1536). É a referência para todas as cenas com o produto.
