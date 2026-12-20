definition: O trecho da oferta, antes da revelação do preço, que fixa na cabeça da pessoa um valor alto, para que o preço pareça pequeno na comparação. Funciona porque o primeiro número que a pessoa ouve vira a régua com que ela julga os seguintes (o efeito de ancoragem). O centro dela é a âncora, sempre um número (por exemplo, "deveria valer no mínimo R$ 497"). Termina na descida de preço, quando há, que leva da âncora até o preço ("não vou cobrar R$ 497, nem mesmo R$ 297…").
properties:
- name: id
  type: string
  required: true
  pattern: ^anchor_[a-z0-9_]{3,}$
- name: anchor_value
  type: text
  required: true
  description: A âncora, sempre um número (parte 9 da oferta). Por exemplo, "deveria valer no mínimo R$ 497".
- name: anchor_type
  type: enum
  values:
  - fair-price
  - alternative-price
  - sum-of-parts
  - previous-price
  - bigger-version
  required: true
  description: De onde sai o número. fair-price = preço justo declarado ("deveria valer no mínimo R$ 497"); alternative-price = quanto custa a alternativa que a pessoa já usa ou usaria (pregabalina "quase R$ 2.500 por ano"); sum-of-parts = quanto custariam as partes compradas separadamente ("se você fosse comprar esses ingredientes à parte… $130"); previous-price = quanto o produto custava antes ("na nossa primeira leva, um único frasco era vendido por $210"); bigger-version = quanto custa a versão maior do mesmo método (a formação de R$ 1.600 antes do produto de R$ 700).
- name: reference
  type: text
  description: A referência (parte 8 da oferta), quanto a pessoa já gasta ou gastaria com as alternativas (por exemplo, "tem gente gastando R$10.000 por ano com canetas de Mounjaro").
- name: subjective_value
  type: text
  description: O valor subjetivo, a pergunta "quanto vale pra você…?" com a resposta "imensurável" ou "não tem preço".
- name: justification
  type: text
  description: Por que o produto valeria isso (por exemplo, "tem uma equipe gigantesca pra manter um aplicativo como esse funcionando"; "você já gastou muito mais com coisas que não funcionaram").
- name: price_descent
  type: text
  description: A descida de preço, os valores intermediários entre a âncora e o preço (por exemplo, "eu NÃO vou cobrar 497 reais… nem mesmo 297 reais, que seria a metade disso").
- name: text
  type: text
  description: O texto do trecho.
rules:
- id: R-ANCHOR-01
  statement: A âncora vem antes do preço.
  check: llm
  severity: error
- id: R-ANCHOR-02
  statement: A âncora é um número. O valor subjetivo ("imensurável", "não tem preço") sozinho não ancora; ele precisa terminar num valor.
  check: llm
  severity: error
- id: R-ANCHOR-03
  statement: A âncora vem justificada, ou seja, diz por que o produto valeria aquilo.
  check: llm
  severity: warning

# Ancoragem

## Definição

O trecho da oferta, **antes da revelação do preço**, que fixa na cabeça da pessoa um valor alto, para o preço parecer pequeno na comparação.

**Por que funciona:** o primeiro número que a pessoa ouve vira a régua com que ela julga os seguintes. É o efeito de ancoragem, descrito por Tversky e Kahneman. O Jason resume: *"create an anchor of value that's up here so the price is way less than that"* (crie uma âncora de valor lá em cima, para o preço ficar muito abaixo dela). O Hormozi fala em duas âncoras, a de preço e a de valor.

## Elementos

| Elemento | Obrigatório? | O que é | Conceito |
| --- | --- | --- | --- |
| **Âncora** | **Sim** | Quanto o produto realmente vale, sempre um número | Parte 9 da oferta |
| Referência | Frequente | Quanto a pessoa já gasta, ou gastaria, com as alternativas | Parte 8 da oferta; solução comum; superestrutura |
| Future pacing | Frequente | A cena da vida dela com o resultado, que abre o trecho | Future pacing |
| Valor subjetivo | Frequente | *"Quanto vale pra você…?"* → *"imensurável"* | Campo da ancoragem |
| Justificativa | Frequente | Por que valeria isso | Campo da ancoragem |
| Descida de preço | Frequente | Os valores intermediários entre a âncora e o preço: *"não vou cobrar R$ 497… nem mesmo R$ 297…"* | Campo da ancoragem |

## Tipos de âncora (de onde sai o número)

| Tipo | Exemplo |
| --- | --- |
| **Preço justo declarado** (`fair-price`) | *"É justo da minha parte dizer que este programa deveria valer no mínimo R$ 497"* (Frases da Paixão) |
| **Preço da alternativa** (`alternative-price`) | Pregabalina, *"quase R$ 2.500"* por ano (Protocolo Reset); *"R$10.000 por ano com canetas de Mounjaro"* (ACTIVE) |
| **Soma das partes** (`sum-of-parts`) | *"Se você fosse comprar esses ingredientes à parte… você gastaria um total de $130"* (workshop Big Offer) |
| **Preço anterior** (`previous-price`) | *"Na nossa primeira leva, um único frasco de LipoGummies era vendido por $210"* |
| **Versão maior** (`bigger-version`) | A formação de R$ 1.600 → *"o preço justo é R$700"* (FCC). É o que o Hormozi faz ao vender primeiro o caro, que vira âncora do mais barato |

## O que não é ancoragem

- **O empilhamento** do fechamento (ver empilhamento).

## Contraexemplos

- **"Isso não tem preço." → "Hoje você leva por R$ 137."** Só valor subjetivo, sem número antes do preço (R-ANCHOR-02).
- **Preço revelado e, depois, "mas ele deveria valer R$ 497".** A âncora veio depois do preço (R-ANCHOR-01).

## Relações

- Faz parte da oferta (partes 8 e 9) e vem antes do preço
- Em geral aberta pelo future pacing
- Usa a solução comum ou a superestrutura como referência
- Distinta do empilhamento
