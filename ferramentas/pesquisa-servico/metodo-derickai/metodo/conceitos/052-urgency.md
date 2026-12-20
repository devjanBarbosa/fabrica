definition: Um limite de tempo na oferta (o preço sobe, o bônus sai, a oportunidade não volta, a janela fecha) ou no problema (quanto mais a pessoa espera, mais ele piora). Faz a pessoa agir agora, e não depois.
properties:
- name: id
  type: string
  required: true
  pattern: ^urg_[a-z0-9_]{3,}$
- name: urgency_type
  type: enum
  values:
  - price-increase
  - bonus-leaves
  - offer-ends
  - seasonal
  - cohort
  - problem-worsens
  required: true
  description: price-increase = o preço sobe; bonus-leaves = o bônus sai (inclui a retirada no Q&A); offer-ends = a oportunidade não volta ou o vídeo sai do ar; seasonal = data do calendário; cohort = a turma fecha; problem-worsens = o problema piora com o tempo ("pra começar o tratamento o quanto antes, porque diabetes não é brincadeira"), a urgência da fase o custo de esperar.
- name: reason
  type: text
  required: true
  description: O motivo do prazo, dito na copy.
rules:
- id: R-URGENCY-01
  statement: Toda urgência tem um motivo dito na copy.
  check: llm
  severity: error

# Urgência

Um limite de **tempo**. Quanto mais a pessoa sente que pode perder, mais age: perder dói mais do que ganhar dá prazer (Jason).

## A versão mais forte: a retirada de bônus

A urgência do tipo "bônus sai" vira drama na retirada de bônus, em que a oferta vai encolhendo diante da pessoa enquanto ela assiste ao Q&A.

## Relações

- Faz parte do fechamento
- Distinta da escassez
