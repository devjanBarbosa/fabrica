definition: 'Os três critérios que medem a força de uma oferta: dimensão de valor (o tamanho do que a pessoa recebe), esforço necessário (o trabalho que ela precisa fazer) e alcançabilidade (o quanto ela acredita que consegue). Uma oferta forte tem dimensão de valor alta, esforço necessário baixo e alcançabilidade alta.'
properties: []
values:
- id: value-dimension
  label: Dimensão de valor
  definition: 'O tamanho que a pessoa enxerga no que está sendo oferecido quando compara com as referências de valor que ela já conhece. Quanto maior a distância entre o que ela recebe e essas referências, maior a dimensão. Tem três partes: referência (com o que ela compara), abrangência (o quanto o produto cobre) e equivalência (a quantas referências o produto equivale). Exemplo: a Adapta, comparada ao que a pessoa já conhece de IA.'
  attributes:
    parts: referência, abrangência, equivalência
    offer_parts: 3, 4, 5, 8, 9, 10
    strong_when: high
- id: required-effort
  label: Esforço necessário
  definition: 'O trabalho que a pessoa precisa fazer para ter o resultado. Quanto menor, mais forte a oferta, e o mais forte é o feito para você. Exemplo: 1.200 aulas viram 12 frases, e as 12 frases viram uma IA que escreve por ela.'
  attributes:
    offer_parts: '7'
    strong_when: low
    strongest: feito para você
- id: achievability
  label: Alcançabilidade
  definition: 'O quanto a pessoa acredita que o resultado, naquele prazo e com aquele esforço, é possível para ela. Exemplo: o OzemPatch.'
  attributes:
    offer_parts: 1, 2, 3, 6, 11
    strong_when: high
rules:
- id: R-CRITERION-01
  statement: Uma oferta forte tem dimensão de valor alta, esforço necessário baixo e alcançabilidade alta, sem contar bônus e garantia.
  check: llm
  severity: warning

# Critério da oferta

Os três critérios que medem a força de uma oferta. Os campos `value_dimension`, `effort_level` e `achievability` da oferta guardam a nota de cada um.

| Critério | O que mede | Forte quando | Partes da oferta que o constroem |
| --- | --- | --- | --- |
| **Dimensão de valor** | O tamanho do que ela recebe, comparado às referências que já conhece | Alta | 3, 4, 5, 8, 9, 10 |
| **Esforço necessário** | O trabalho que ela precisa fazer | Baixo (o mais forte é o feito para você) | 7 |
| **Alcançabilidade** | O quanto ela acredita que consegue, naquele prazo e com aquele esforço | Alta | 1, 2, 3, 6, 11 |

## Dimensão de valor

O tamanho que a pessoa enxerga no que está sendo oferecido quando compara com as referências de valor que ela já conhece. Quanto maior a distância, maior a dimensão.

| Parte | O que é |
| --- | --- |
| Referência | Com o que ela compara (o que ela já conhece e quanto custa) |
| Abrangência | O quanto o produto cobre |
| Equivalência | A quantas referências o produto equivale |

## Esforço necessário

Quanto menos a pessoa precisa fazer, mais forte. Do mais fraco para o mais forte: ela faz sozinha → faz com ajuda → é feito para ela.

Exemplo: 1.200 aulas → 12 frases → uma IA que escreve a frase por ela.

## Alcançabilidade

O quanto ela acredita que o resultado é possível para ela. Ela é construída por quem o produto é (parte 1), para quem é (parte 2), o que entrega (parte 3), o prazo (parte 6) e o porquê do preço baixo (parte 11).

## Relação com o Hormozi e o Jason

| Critério do Derick | Hormozi (equação de valor) | Jason |
| --- | --- | --- |
| Dimensão de valor | Resultado dos sonhos + diferença preço × valor | Valor percebido, comparação relativa |
| Esforço necessário | Esforço e sacrifício; feito por você → com você → para você | Energia; cortar o tempo |
| Alcançabilidade | Probabilidade percebida + tempo até o resultado | Risco e medo |
