definition: 'Um limite de quantidade na oferta: vagas, frascos, os primeiros N, um bônus limitado. Faz a pessoa agir porque pode ficar sem.'
properties:
- name: id
  type: string
  required: true
  pattern: ^scar_[a-z0-9_]{3,}$
- name: scarcity_type
  type: enum
  values:
  - seats
  - stock
  - first-n
  - limited-bonus
  required: true
  description: seats = vagas; stock = estoque (frascos, potes); first-n = só os primeiros N ganham algo; limited-bonus = bônus em quantidade limitada.
- name: limit
  type: text
  description: O número ("150 vagas", "86 frascos", "os 10 primeiros").
- name: reason
  type: text
  required: true
  description: O motivo do limite, dito na copy.
- name: consequence
  type: text
  description: O que acontece quando acaba (por exemplo, "sobe automaticamente pra R$ 597").
rules:
- id: R-SCARCITY-01
  statement: Toda escassez tem um motivo dito na copy. Sem motivo, soa como truque.
  check: llm
  severity: error
- id: R-SCARCITY-02
  statement: A escassez tem um número concreto ("150 vagas"), e não só "vagas limitadas".
  check: llm
  severity: warning

# Escassez

Um limite de **quantidade**. O Hormozi insiste que é diferente de urgência, que é tempo. O Jason dá o porquê: a gente quer o que não pode ter.

## Relações

- Faz parte do fechamento
- Distinta da urgência
