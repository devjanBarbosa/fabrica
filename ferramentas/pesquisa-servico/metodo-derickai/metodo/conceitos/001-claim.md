definition: 'O que a copy declara como verdade dentro da tese, como ponto lógico de um argumento, na frase literal da VSL. Cada afirmação tem um objetivo e uma justificativa. A forma não muda a natureza: uma afirmação em forma de metáfora, pergunta ou número continua sendo afirmação. Fora da tese, o que a copy declara é uma declaração (statement).'
properties:
- name: id
  type: string
  required: true
  pattern: ^claim_[a-z0-9_]{3,}$
- name: text
  type: text
  required: true
  description: A frase literal da VSL (numa ficha) ou a direção da frase (num briefing).
- name: objective
  type: text
  required: true
  description: Por que a afirmação está sendo dita, na forma "convencer a pessoa de que…", "mostrar que…", "reforçar…", "ressignificar…", "tirar a objeção…" ou "fechar a premissa…".
- name: proof_exempt
  type: enum
  values:
  - contact_point_opening
  - self_evident
  description: Quando a afirmação não precisa de prova. contact_point_opening = uma das 2 ou 3 primeiras da tese, que partem do ponto de contato; self_evident = lógica ou imediatamente aceitável ("O cérebro controla tudo no nosso corpo").
rules:
- id: R-CLAIM-01
  statement: 'Toda afirmação da tese precisa de justificativa. Só há duas exceções: as 2 ou 3 primeiras, que partem do ponto de contato, e as afirmações lógicas ou imediatamente aceitáveis ("O cérebro controla tudo no nosso corpo", "Temos neurônios e neurotransmissores"). Fora delas, afirmação sem prova é erro.'
  check: llm
  severity: error
- id: R-CLAIM-02
  statement: A forma não muda a natureza. Uma afirmação em forma de metáfora, pergunta ou número continua sendo afirmação, e não prova.
  check: llm
  severity: error
- id: R-CLAIM-03
  statement: Para separar justificativa de afirmação nova, pergunte se a frase seguinte sustenta esta ou declara algo novo. Se declara algo novo, é outra afirmação.
  check: llm
  severity: warning
- id: R-CLAIM-04
  statement: O objetivo usa reforçar ou ressignificar, e nunca quebrar, derrubar ou contrariar uma crença do público.
  check: llm
  severity: error
- id: R-CLAIM-05
  statement: Quando a frase seguinte explica por que o que a afirmação disse acontece ("Isso acontece, porque…"), inclusive descartando a explicação que o público costuma dar, ela é justificativa do tipo reason why, e não uma afirmação nova.
  check: llm
  severity: error
- id: R-CLAIM-06
  statement: O objetivo diz o efeito que a afirmação quer causar na crença da pessoa (convencer a pessoa de que…, fazer a pessoa se ver em…, tirar a culpa da pessoa…), e não repete a afirmação com outras palavras.
  check: llm
  severity: error
- id: R-CLAIM-07
  statement: 'Afirmação só existe na tese, estruturada como ponto lógico de um argumento. Fora da tese, o que a copy declara é uma declaração (statement), e não uma afirmação: ''hoje eu vivo disso'', ''isso é 8x mais eficaz que dieta cetogênica'' (decisão do Derick, 08/10/2026).'
  check: llm
  severity: error

# Afirmação

## Definição

O que a copy **declara como verdade dentro da tese**, como ponto lógico de um argumento. Fora da tese, o que a copy declara é uma declaração. Cada afirmação vem com dois campos:

| Campo | O que é | Exemplo |
| --- | --- | --- |
| **Objetivo** | Por que ela está sendo dita | "Dar causa física ao 'volume alto' da dor" |
| **Justificativa** | A prova que a sustenta (tipo + trecho), ou N/A quando é isenta | "Estudo: Karolinska, 2012, interleucina-8 no líquor" |

A forma não muda a natureza: "Seu cérebro não é como um recipiente, ele é um músculo elétrico" é afirmação, mesmo sendo metáfora.

## Quando a prova não é obrigatória

Só em dois casos:

1. **As 2 ou 3 primeiras afirmações da tese**, que partem do ponto de contato: a pessoa as aceita sem raciocinar.
2. **Afirmações lógicas ou imediatamente aceitáveis**: "O cérebro controla tudo no nosso corpo", "Temos neurônios e neurotransmissores".

Fora disso, afirmação sem prova é erro (R-CLAIM-01).

## Como reconhecer

1. **Declara algo como verdade**, literal na VSL.
2. **Pode ser sustentada por uma prova**, ou é isenta por um dos dois motivos acima.
3. **A frase seguinte sustenta esta ou declara algo novo?** Se declara algo novo, é outra afirmação (R-CLAIM-03). Exemplo: "Seu cérebro é capaz de se reorganizar em qualquer idade" não justifica o 4º pilar do Paulo Porto; é a afirmação seguinte.
4. **A frase seguinte explica por que isso acontece?** Então é justificativa do tipo reason why, e não afirmação nova (R-CLAIM-05). Por exemplo, no Prosperity, a afirmação é "Você já percebeu que muitas pessoas quando vão orar pedem paz, dinheiro e prosperidade… e acontece, justamente, o contrário?!" As duas frases seguintes são o reason why dela: *"Algumas pessoas acreditam que isso é uma provação ou um teste divino… Mas, isso não é verdade!"* (descarta a explicação comum) e *"Isso acontece, porque, muitas pessoas acabam deixando para orar quando estão sentindo medo, angústia ou ansiedade."* (dá o motivo).

## O objetivo

O objetivo diz **o que a afirmação quer fazer na cabeça da pessoa**, e não o que ela diz (R-CLAIM-06).

| Afirmação | Objetivo fraco (repete a afirmação) | Objetivo certo (o efeito na crença) |
| --- | --- | --- |
| "Você já percebeu que muitas pessoas quando vão orar pedem paz, dinheiro e prosperidade… e acontece, justamente, o contrário?!" | Mostrar que algumas orações produzem o resultado oposto. | Trazer a experiência que a pessoa já vive: ela pede e a vida piora. |
| "Ele queria entender a diferença entre o cérebro desses padres… E a diferença de pessoas comuns que acreditam em Deus, mas… não tinham suas preces atendidas." | Mostrar qual diferença o estudo queria explicar. | Levar a fé para dentro do cérebro e fazer a pessoa se ver no grupo das pessoas comuns que acreditam e não são atendidas. |

## Relações

- Parte de um argumento, em ordem
- Justificada por provas
- Mobiliza crenças, dores, medos, benefícios, sonhos ou soluções comuns

## Contraexemplos

- **"Estudo de Michigan, 2002, com ressonância."** É prova, e não afirmação.
- **"Vamos derrubar a crença de que é psicológico."** Objetivo escrito errado: a copy ressignifica, e não derruba (R-CLAIM-04).

## Perguntas de competência

- Que afirmações a tese faz, e cada uma tem prova ou um motivo para não ter?
- Qual é o objetivo de cada afirmação?
- Alguma afirmação do meio da tese ficou sem prova?
