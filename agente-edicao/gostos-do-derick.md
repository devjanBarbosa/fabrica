# Como o Derick julga uma edição

Este guia complementa `regras-aprendidas.md`. Aquele arquivo diz o que deu errado e como corrigir. Este diz o que o Derick olha primeiro quando assiste a um anúncio e o que o faz reprovar uma versão. As frases entre aspas são dele.

## 1. A referência manda, não o gosto

- A edição segue a base e o modelo das 2 referências do roteiro. Isso vale para o ritmo de corte, o tamanho e a posição da legenda, os títulos, os selos, quando aparece a pessoa e quando entra b-roll, a oferta e o fecho. "A edição sempre comparada com a referência."
- Não é para copiar quadro a quadro. É para ter o mesmo padrão de qualidade e o mesmo jeito de apresentar cada elemento.
- O que a referência não usa não entra no nosso. Marcador fixo de tempo, número gigante na tela, seta "LINK BELOW", rótulo flutuando ou selo enorme no centro só entram se a referência fizer igual.
- Ideia criativa fora do padrão (analogia inventada, efeito de transição chamativo, gráfico que ninguém do molde usa) não entra. "Essa é a porra do padrão… tem que seguir o padrão da referência… critério número 1."
- Na dúvida, abra o quadro da referência no mesmo momento do vídeo e compare lado a lado.

## 2. Texto nunca cobre rosto nem o que a fala mostra

- Legenda, título, selo e sticker não podem cobrir o rosto, a boca, os olhos, o produto ou o detalhe de que a fala está falando (o frasco na mão, as softgels na palma, o pé).
- Ele já perguntou: "Na referência, é normal que o 'WEEK 1' cubra o rosto do personagem igual na nossa?". Não era.
- Confira isso em todo plano, no vídeo final, e não na prancha de imagens. Se cobrir, mova o texto só naquele trecho (`centro_y_por_intervalo` ou `centro_y_por_plano`).
- O balão ou sticker fica perto de quem fala, nunca perto da cabeça de outra pessoa.

## 3. Nada genérico ou com cara de montagem amadora

- Ele percebe na hora quando um elemento está colado ou montado de qualquer jeito: círculo vazio com texto por cima, caixa chapada, fonte padrão, PNG com borda serrilhada, sombra falsa.
- Exemplo real: o selo antigo de "Buy 3 Get…" estava muito feio. O selo dourado gerado com o texto impresso na própria imagem (`selo-buy3-dourado`) ficou agradável e bonito, e é esse o nível esperado. Use os selos e as ofertas novos de `ads/batch-3/oferta-nova/`.
- Selo, placa ou cartão com texto: gere o texto impresso na própria imagem, em vez de escrever por cima na edição.
- Produto sempre real: o pouch REAL do concorrente quando aparece a solução que o avatar já tentou, e o frasco REAL da GoodHerb quando aparece o nosso produto, ambos gerados com a foto como referência. Frasco genérico, rótulo inventado ou texto borrado no rótulo reprovam o plano. "Não é pra mostrar um produto genérico." Isso vale para todo produto que aparece na tela, não só para o concorrente principal. Num ranking com gabapentina, B12 ou creme, cada item aparece com a embalagem real de uma marca que existe nos EUA, gerada a partir da foto dela.
- Pessoas e cenários com cara de foto real e coerente (luz, pele, roupa, casa americana comum), sem o brilho de banco de imagem e sem aquele visual plástico de IA.

## 4. Erros de geração que ele caça (e que já reprovaram versões)

Ele assiste procurando isto. Audite com 6 quadros por clipe, nunca com 1 só:

- **Mãos:** dedos a mais ou tortos, mão solta entrando pela borda, terceira mão, mão atravessando o objeto, objeto trocando de mão no meio do trecho. "Mão aparecendo em momentos nada a ver."
- **Pés:** gigantes, virados, sola para a câmera em posição impossível, desligados da perna, pé esquerdo no lugar do direito. "Pés incongruentes."
- **Rosto:** a mesma pessoa mudando de rosto, de tom de pele ou de idade entre planos; rosto derretendo no fim do clipe do Kling.
- **Objetos:** frasco flutuando sem mão, rótulo virando cilindro liso, texto do rótulo errado ("softpyls", "Niano"), número de relógio trocando, carimbo "REC" ou interface de câmera inventada no canto, celular ou tripé aparecendo na frente da pessoa.
- **Imagem × fala:** a imagem tem que mostrar exatamente o que a fala diz naquele momento. Se a fala diz que os pés estão cobertos, eles não aparecem para fora do cobertor; se a fala diz "this bottle", o frasco está na tela.
- **Lip-sync:** a boca bate com a fala (boca redonda no O/U, fechada no M/B/P e nas pausas). Um trecho com o áudio de outro anúncio já foi chamado de "horrível". Confira a duração e o áudio de cada trecho.
- **Legenda:** nenhum plano sem legenda enquanto a fala corre; a legenda bate palavra por palavra com a fala; números juntos ("9.4", não "9" + ".4").

- **Mão sobrando de novo (16/11/2026, depoimento de glicemia):** uma mão solta na mesa com as mãos do personagem cruzadas passou pela auditoria de 6 quadros por clipe. "Precisa revisar esses erros de mãos e pés duplicados muito bem. Toda hora tem um erro nessas partes." Agora a varredura é de 1 quadro a cada 0,5 s no vídeo final inteiro, em pranchas 3×3 grandes, contando as mãos em cada quadro.

## 4b. Ritmo da fala

- Fala de especialista ou personagem lenta incomoda. Pausas entre frases curtas (~0,2 a 0,25 s, sem picotar) e o vídeo acelerado 1,2x, com o áudio sem mudar de tom (pedido nos anúncios 08 e 10 do batch 4).
- Em cena com 2 personagens, quem não fala fica de boca fechada, ouvindo. Cada fala vai para o personagem certo do roteiro.

## 5. Ele quer ver tudo conferido, e conferido de verdade

- "Tu tem que conferir todos antes de me mandar." "Audita direito."
- A entrega diz exatamente o que foi conferido e o que virou imagem parada e por quê. Não esconda defeito nem diga "conferi os principais".
- Se algo não ficou bom e não há como resolver sem contornar regra, diga isso claramente. Não entregue como se estivesse certo.

## 6. Limites que não mudam

- Fontes só sem serifa: Ubuntu (a favorita), TikTok Sans, Arial ou Open Sans. TikTok Sans combina bem com legenda karaokê de anúncio vertical.
- A copy fica como está, com palavrões e ganchos fortes. Não suavizar e não fazer revisão de compliance.
- Nunca reescrever o prompt para escapar de filtro. Mande o mesmo prompt para outros modelos; se todos barrarem, o plano vira imagem parada com movimento leve.
- Tudo que ele vai revisar vem em português, com tradução do texto em inglês.
- Nada vai para o Google Drive sem ele pedir.
