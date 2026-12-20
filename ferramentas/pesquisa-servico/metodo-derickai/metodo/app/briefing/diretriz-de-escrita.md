# A Diretriz de escrita (o fim de cada seção da ficha-briefing)

Peça do método (DerickAI 1.0.50, 14/10/2026). A `briefing-vsl` 2.0.0 escreve uma Diretriz de escrita no fim de cada seção de bloco
da ficha-briefing; a `escrita-vsl` 2.0.0 lê a diretriz antes de escrever o bloco.

## Para que serve

A ficha diz **o que** o bloco vai ter (as decisões, com a fonte). A diretriz diz **como o bloco funciona**: de onde a conversa vem,
em que ordem as decisões entram, o que não pode ser dito, aonde o bloco precisa chegar e o que preservar e adaptar de cada fonte.
É o que a ficha de extração não tem, porque a análise observa o que a copy fez; a diretriz diz o que a copy nova precisa ter.

O briefing decide o que entra, a ordem e o estado no fim do bloco. A escrita decide o fraseado, o ritmo, as imagens e a costura
verbal. Se a posição de um elemento muda a persuasão, a diretriz decide onde ele entra; se a escolha é só de palavra, a escrita decide.

## A forma

```
- ##### Diretriz de escrita
	- **Função do bloco:** [a venda e o trabalho deste bloco]
	- **Ponto de entrada:** [o estado da conversa quando o bloco começa: o que acabou de ser dito e o que a pessoa está pensando]
	- **Sequência:**
		1. [o movimento] → [as decisões da seção que ele usa]
	- **Restrições:**
		- Deve dizer: […] (inclui os obrigatórios do momento e os elementos universais do nicho)
		- Não deve dizer: […]
		- Fixos: [nomes, números, preços, prazos, fases e fatos que não podem mudar]
		- Regras de escrita deste bloco: [os códigos das peças `app/escrita/regras-de-escrita` (E01 a E25) e `app/escrita/guia-de-estilo` (G-01 a G-22) que mais pesam aqui, como E04, E18, G-05]
	- **Ponto de saída:** [o que precisa estar instalado quando o bloco termina]
	- **Passagem para o próximo bloco:** [a necessidade que torna o próximo bloco a coisa óbvia a dizer; não a frase]
	- **Modelagem:**
		| Componente | Fonte | O que preservar | O que adaptar |
		| --- | --- | --- | --- |
	- **Voz:** [quem fala, o registro, o ritmo, os dispositivos do formato e o cotidiano do avatar de onde saem as imagens]
```

## Cada campo

- **Função do bloco:** a venda (Conteúdo, Confiança, Esperança, Valor, Impulso) e o trabalho concreto. Os padrões estão na tabela
  abaixo; escreva o desta VSL.
- **Ponto de entrada:** o estado local da conversa, e não o perfil do avatar. O que a pessoa acabou de ouvir e o que ela está
  pensando agora.
- **Sequência:** a ordem dos movimentos do bloco, cada um ligado às decisões da seção (o A3, a fase 2 da lead, a parte 9 da oferta).
  É a ordem de persuasão, e não a lista de assuntos.
- **Restrições:** o que tem de aparecer (deve dizer: os obrigatórios do momento e os elementos universais do nicho), o que não pode
  aparecer (não deve dizer),
  os fixos e as regras de escrita que mais pesam neste bloco (pelos códigos E01 a E25 e G-01 a G-22; a escrita aplica todas). Os portões abaixo valem sempre e não precisam
  ser repetidos.
- **Ponto de saída:** o que a pessoa precisa acreditar, sentir ou querer quando o bloco termina.
- **Passagem para o próximo bloco:** a necessidade de transição. Blocos são unidades do sistema, e não capítulos que a pessoa
  percebe: nada de "agora vou contar minha história". A escrita faz a passagem sem cartão de capítulo.
- **Modelagem:** uma linha por componente modelado (a macroestrutura, o microesqueleto, a sequência de movimentos, o formato, a
  posição da prova, o CTA, a lógica de productização…). "O que preservar" é a função e a construção; "o que adaptar" é o conteúdo
  da campanha. Modelar a função e a estrutura, e nunca copiar o texto da fonte nem as alegações dela como fatos desta campanha.
- **Voz:** quem fala (monólogo ou entrevista), o registro do nicho e do país, os dispositivos do formato (numa entrevista, as
  perguntas da entrevistadora funcionam como objeções e transições) e o cotidiano do avatar, de onde saem as imagens e as analogias.

## Os padrões de cada bloco

| Bloco | Função | Ponto de saída padrão |
| --- | --- | --- |
| Micro-lead | Um anúncio dentro da VSL: curiosidade extrema ligada a um tópico do mundo do avatar | a atenção entregue à lead, sem sensação de capítulo novo |
| Lead | Venda do Conteúdo: vender o vídeo, e não o produto | a pessoa quer ver o resto; desemboca na história |
| Anúncio | vender a experiência da lead e da VSL | o clique para a VSL |
| Background Story | Venda da Confiança: por que confiar em quem fala | a credibilidade (e a familiaridade) que autoriza a tese |
| Emotional Story | por que você acha que pode me ajudar | a decisão que dispara a busca |
| Discovery Story | como você descobriu isso | a necessidade óbvia de explicar por que aquilo acontece ou funciona |
| Tese | Venda da Esperança: instalar as crenças das duas premissas | a pessoa entende e tende a acreditar na cadeia MP → MF → MS; o próximo desejo é saber como a solução virou algo que ela pode usar |
| Product Build-up | Venda do Valor: como a solução virou produto | a véspera da apresentação comercial do produto |
| Big Offer | Venda do Valor: as 11 partes da oferta | o preço real e o primeiro CTA de compra |
| Close | Venda do Impulso: as 5 funções, depois do primeiro CTA de compra | a decisão de comprar agora |
| Q&A | responder às dúvidas de quem ficou | o último CTA |

## Os portões (valem em toda diretriz, sem precisar escrever)

1. **Escrita acusatória é proibida.** Nunca a sequência "você fez isso, você fez aquilo, e por isso está assim". A copy conversa com
   a pessoa: pergunta, observa, reconhece, tira a culpa.
2. **O mecanismo vem antes da figura.** MP, MF e MS existem em linguagem literal e causal; o nome chiclete, a metáfora e a analogia
   só entram depois, para facilitar.
3. **Concretude.** Dores, benefícios, tentativas, plataformas, ações, valores e cenas com nome, quando há base.
4. **Função vence aparência.** Cada trecho pertence ao bloco cujo trabalho ele faz.
5. **Compliance não entra.** Nada de ressalva, nota ou suavização. Não inventar fato também é obrigatório.

## Separar a diretriz da análise

A diretriz diz o que a copy nova **deve** ter. O que a fonte fez entra como `Modelo:` e como "o que preservar", e nunca como
obrigação: a ausência de um elemento na fonte é dado, e não ordem de repetir a ausência.
