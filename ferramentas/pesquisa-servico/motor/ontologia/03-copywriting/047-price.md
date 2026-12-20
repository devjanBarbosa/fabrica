---
id: price
kind: object-type
label: Preço
aliases: [preço, price, valor cobrado]
version: 0.1.2
status: draft
parent: null
definition: >-
  O custo do produto que o consumidor terá que pagar. É o objeto que o consumidor oferece em troca do produto.
distinct_from:
  - id: perceived-value
    difference: >-
      O preço é quanto é cobrado; o valor percebido é quanto a pessoa acha que o produto vale.
  - id: anchoring
    difference: >-
      O preço é o que realmente vai ser cobrado (parte 10); a âncora é quanto o produto realmente vale (parte 9), mostrada antes para o preço parecer pequeno.
library: null
properties:
  - name: id
    type: string
    required: true
    pattern: "^price_[a-z0-9_]{3,}$"
  - name: amount
    type: number
    required: true
    description: O valor cobrado.
  - name: currency
    type: string
    required: true
    description: A moeda (por exemplo, USD, BRL).
  - name: payment_terms
    type: text
    description: Como é pago (por exemplo, à vista, em 12 parcelas, por pote).
relations: []
rules:
  - id: R-PRICE-01
    statement: O preço é revelado só depois da âncora (quanto o produto deveria valer e quanto realmente vale).
    check: llm
    severity: error
  - id: R-PRICE-02
    statement: O preço vem acompanhado do porquê de ser tão baixo (reason why, parte 11).
    check: llm
    severity: warning
used_by: []
sources:
  - Método próprio (workshop Big Offer)
---
# Preço

O custo do [[041-product|produto]] que o consumidor terá que pagar. Na troca da [[010-offer|oferta]], nós oferecemos o produto, e a pessoa oferece o preço.

É a parte 10 da oferta ("quanto vai ser cobrado?"). Antes dele vêm a referência (parte 8) e a [[012-anchoring|âncora]] (parte 9); depois, o reason why (parte 11).

## Relações

- É o que a pessoa dá em troca do [[041-product|produto]]
- Comparado com o [[048-perceived-value|valor percebido]], define a [[046-offer-perception|percepção da oferta]]
- Revelado no fim do bloco [[024-big-offer|Big Offer]], junto do primeiro [[016-cta|CTA]]

## Exemplos de instância (corpus)

A escada da referência até o preço:

| Produto | Referência (parte 8) | Âncora (parte 9) | Preço (parte 10) |
| --- | --- | --- | --- |
| Protocolo Reset | "Quase R$ 2.500" por ano de pregabalina | "No mínimo, uns R$ 1.500"… "Nem R$ 1.000. Nem mesmo R$ 800."… "valor oficial… R$ 597" | 12x R$ 29,74 ou R$ 297 à vista |
| Formato Criativo de Conteúdo | Formação de R$ 1.600 | "O preço justo é R$ 700"… "nem R$ 500" | 12x R$ 29 ou R$ 288 à vista ("menos de R$ 1 por dia") |
| Programa Frases da Paixão | Não tem | "No mínimo R$ 497"… "nem mesmo 297 reais" | 12x R$ 13,76 ou R$ 137 à vista (com testes de R$ 97 e R$ 67) |
| LipoGummies | "12x mais forte que o Ozempic" (sem valor) | "$210" na primeira leva… "ao invés de $199… $89" | $49 por pote no tratamento de 6 meses |
