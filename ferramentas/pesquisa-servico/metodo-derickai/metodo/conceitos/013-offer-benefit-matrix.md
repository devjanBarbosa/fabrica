definition: 'A técnica que parte de cada componente do produto e desdobra o que ele entrega em três camadas: o benefício funcional (o que o componente faz pela pessoa), o benefício emocional (o que isso gera nela emocionalmente) e os benefícios dimensionais (como isso se estende pelas várias camadas da vida dela, ligados aos benefícios de marketing). Cada linha da matriz é um componente.'
properties:
- name: id
  type: string
  required: true
  pattern: ^obm_[a-z0-9_]{3,}$
- name: functional_benefit
  type: text
  required: true
  description: O que o componente faz pela pessoa (por exemplo, "retarda o esvaziamento gástrico").
- name: emotional_benefit
  type: text
  required: true
  description: O que esse benefício funcional gera na pessoa emocionalmente (por exemplo, "não sentir mais culpa por comer demais").
rules:
- id: R-OBM-01
  statement: Cada componente do produto tem a sua linha na matriz.
  check: llm
  severity: warning
- id: R-OBM-02
  statement: A linha segue a ordem componente → benefício funcional → benefício emocional → benefícios dimensionais, e cada camada sai da anterior.
  check: llm
  severity: error

# Matriz de benefícios

## Definição

Parte de cada componente do produto e desdobra o que ele entrega em três camadas:

| Camada | O que é |
| --- | --- |
| **Componente** | O recurso ou atributo do produto |
| **Benefício funcional** | O que o componente faz pela pessoa |
| **Benefício emocional** | O que isso gera nela emocionalmente |
| **Benefício dimensional** | Como isso se estende pelas várias camadas da vida dela (os benefícios de marketing) |

As partes 3, 4 e 5 da oferta (quais componentes, quais benefícios funcionais, como aparecem na vida) são a matriz.

## Relações

- Uma linha por componente
- Os benefícios dimensionais são benefícios de marketing
- Alimenta as partes 3, 4 e 5 da oferta e os benefícios funcionais da USP
- Constrói a dimensão de valor

## Contraexemplos

- **"Agonista de GLP-1 → emagrecer."** Pulou o funcional e o emocional, e "emagrecer" é o desejo primário, não um benefício dimensional.

## Perguntas de competência

- Todo componente tem a sua linha?
- Cada camada sai da anterior?
