definition: 'A apresentação do produto que estamos oferecendo em troca do dinheiro da pessoa. É uma troca: nós oferecemos o produto, e a pessoa oferece o preço. Conforme o valor que a pessoa percebe no produto em relação ao preço, a oferta é percebida como ruim (bad offer), justa (fair offer) ou Big Offer.'
properties:
- name: id
  type: string
  required: true
  pattern: ^offer_[a-z0-9_]{3,}$
- name: required_effort
  type: text
  required: true
  group: parts
  description: Parte 7. O esforço que a pessoa precisa fazer para ter os benefícios (por exemplo, "só copiar, colar e mandar").
- name: reference_value
  type: text
  required: true
  group: parts
  description: Parte 8. Quanto o produto deveria valer comparado a outros produtos populares (a referência da dimensão de valor).
- name: real_value
  type: text
  required: true
  group: parts
  description: Parte 9. Quanto o produto realmente vale (a âncora).
- name: value_dimension
  type: enum
  values:
  - low
  - medium
  - high
  group: evaluation
  description: Avaliação no critério dimensão de valor (ver offer-criterion).
- name: effort_level
  type: enum
  values:
  - high
  - medium
  - low
  group: evaluation
  description: 'Avaliação no critério esforço necessário; quanto menor, mais forte a oferta (ver offer-criterion). É a escada do esforço: high = ela faz sozinha; medium = faz com ajuda; low = é feito para ela.'
- name: achievability
  type: enum
  values:
  - low
  - medium
  - high
  group: evaluation
  description: Avaliação no critério alcançabilidade (ver offer-criterion).
- name: value_scope
  type: text
  group: evaluation
  description: A abrangência, uma das três partes da dimensão de valor (o quanto o produto cobre). A referência é a parte 8 (reference_value).
- name: value_equivalence
  type: text
  group: evaluation
  description: A equivalência, uma das três partes da dimensão de valor (a quantas referências o produto equivale).
- name: perception_reason
  type: text
  group: evaluation
  description: O porquê da percepção (por exemplo, "o preço fica abaixo de um quarto da âncora, e o esforço é só tomar as gummies").
rules:
- id: R-OFFER-01
  statement: A oferta precisa gerar pelo menos a percepção de fair offer sozinha, sem bônus e sem garantia. Se ela precisou de bônus e garantia para vender, a oferta é ruim.
  check: llm
  severity: error
- id: R-OFFER-02
  statement: Bônus, garantia, escassez e urgência não fazem parte da oferta; são do fechamento.
  check: llm
  severity: error
- id: R-OFFER-03
  statement: O valor percebido supera o preço. Na Big Offer, supera infinitamente.
  check: llm
  severity: error
- id: R-OFFER-04
  statement: A oferta responde às 11 partes. Uma oferta sem a parte 11 (por que tão barato) parece boa demais para ser verdade.
  check: llm
  severity: warning

# Oferta

## Definição

A **apresentação do produto** que estamos oferecendo em troca do dinheiro da pessoa. É uma troca:

- **Nós** oferecemos o produto, o objeto de troca que temos para o consumidor. O produto é o coração da oferta.
- **A pessoa** oferece o preço, o custo que ela vai pagar.

O que decide a troca é o valor percebido, ou seja, a avaliação mental "eu pagaria X por isso". Conforme esse valor em relação ao preço, a oferta tem uma percepção:

| Percepção | O produto vale… | Quem sai na desvantagem | O que a pessoa pensa (produto de $100) |
| --- | --- | --- | --- |
| Bad offer | Menos que o custo | O comprador | "Eu não pagaria nem $10 por isso." |
| Fair offer | Tanto quanto o custo | Ninguém | "Isso vale $100. Eu pagaria $100." |
| Big Offer | Infinitamente mais que o custo | O vendedor | "Esse cara é burro? Eu pagaria $10.000. $100 é uma pechincha." |

## As 11 partes

1. **O que é o produto?** Desejo primário, mecanismo do problema, da função e da solução, formato, componentes, ação dos componentes, USP, nome e definição do produto.
2. **Para quem é?** O qualificador.
3. **Quais componentes entrega?**
4. **Quais benefícios funcionais esses componentes fornecem?**
5. **Como esses benefícios aparecem na vida da pessoa?** (3, 4 e 5 formam a matriz de benefícios.)
6. **Em quanto tempo?** (o prazo da grande promessa)
7. **Qual o esforço necessário?**
8. **Quanto deveria valer comparado a outros produtos populares?**
9. **Quanto realmente vale?**
10. **Quanto vai ser cobrado?**
11. **Por que tão barato?** (o reason why)

As partes 1 a 7 respondem "o que eu levo e se funciona para mim". As partes 8 a 11 respondem "quanto vale e quanto eu pago".

## Os três critérios de uma oferta forte

Ver critério da oferta.

| Critério | O que mede | Partes que o constroem |
| --- | --- | --- |
| **Dimensão de valor** | O tamanho do que ela recebe, comparado às referências que já tem | 3, 4, 5, 8, 9, 10 |
| **Esforço necessário** | O trabalho que ela precisa fazer para ter o resultado | 7 |
| **Alcançabilidade** | O quanto ela acredita que o resultado, naquele prazo e com aquele esforço, é possível | 1, 2, 3, 6, 11 |

## Relação com o Hormozi e o Jason

| Critério do Derick | Hormozi (equação de valor) | Jason |
| --- | --- | --- |
| Dimensão de valor | Resultado dos sonhos + diferença preço × valor | Valor percebido, comparação relativa |
| Esforço necessário | Esforço e sacrifício; feito por você → com você → para você | Energia; cortar o tempo |
| Alcançabilidade | Probabilidade percebida + tempo até o resultado | Risco e medo |

## Relações

- Usa o produto, o qualificador, a matriz de benefícios, a grande promessa e o preço
- Justificada por uma prova do tipo reason why
- Classificada por percepção e avaliada nos três critérios (campos value_dimension, effort_level e achievability)
- Comunicada no bloco Big Offer; o fechamento vem depois

## Contraexemplos

- **"Se você comprar hoje, ganha 3 bônus e 60 dias de garantia."** É fechamento, não oferta (R-OFFER-02).
- **Uma oferta que só converte com bônus e garantia.** A oferta é ruim (R-OFFER-01).

## Perguntas de competência

- As 11 partes estão respondidas?
- Qual é a percepção da oferta sem bônus e sem garantia?
- Como ela se sai em dimensão de valor, esforço necessário e alcançabilidade?
