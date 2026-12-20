definition: 'Como a pessoa enxerga a troca, comparando o valor que ela percebe no produto com o preço: ruim (bad offer), justa (fair offer) ou Big Offer.'
properties: []
values:
- id: bad-offer
  label: Bad offer (oferta ruim)
  definition: 'O produto parece valer menos que o custo, e quem sai na desvantagem é o comprador. Num produto de $100, a pessoa pensa: "Eu não pagaria nem $10 por isso."'
  attributes:
    disadvantaged: buyer
- id: fair-offer
  label: Fair offer (oferta justa)
  definition: 'O produto parece valer tanto quanto o custo, e ninguém sai na desvantagem. Num produto de $100, a pessoa pensa: "Isso vale $100. Eu pagaria $100."'
  attributes:
    disadvantaged: none
- id: big-offer
  label: Big Offer
  definition: 'O produto parece valer infinitamente mais que o custo, e quem sai na desvantagem é o vendedor. Num produto de $100, a pessoa pensa: "Esse cara é burro? Eu pagaria $10.000. $100 é uma pechincha."'
  attributes:
    disadvantaged: seller
rules:
- id: R-PERCEPTION-01
  statement: A percepção sai da comparação entre o valor percebido e o preço. Valor percebido menor que o preço é bad offer; igual é fair offer; infinitamente maior é Big Offer.
  check: llm
  severity: error

# Percepção da oferta

Classifica a oferta pelo valor percebido em relação ao preço.

| Percepção | O produto vale… | Quem sai na desvantagem | O que a pessoa pensa (produto de $100) |
| --- | --- | --- | --- |
| Bad offer | Menos que o custo | O comprador | "Eu não pagaria nem $10 por isso." |
| Fair offer | Tanto quanto o custo | Ninguém | "Isso vale $100. Eu pagaria $100." |
| Big Offer | Infinitamente mais que o custo | O vendedor | "Esse cara é burro? Eu pagaria $10.000. $100 é uma pechincha." |

A oferta sozinha, sem bônus e sem garantia, precisa chegar pelo menos em fair offer (R-OFFER-01). O fechamento leva de fair offer para Big Offer.
