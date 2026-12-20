definition: 'Cada opção que a oferta põe à venda, com a quantidade paga, a quantidade levada, o tempo de uso e o preço por unidade. No nutra, é o kit (1, 3 ou 6 frascos); no infoproduto, pode ser o plano (mensal, anual). Várias peças da VSL apontam para uma opção: a recomendação do kit maior, o presente surpresa só no kit de 6, o "paga 3, leva 6".'
properties:
- name: id
  type: string
  required: true
  pattern: ^opt_[a-z0-9_]{3,}$
- name: label
  type: string
  required: true
  description: Como a copy chama a opção (por exemplo, "kit de 6 frascos", "estoque de 3 potes").
- name: units_paid
  type: integer
  required: true
  description: Quantas unidades a pessoa paga.
- name: units_received
  type: integer
  required: true
  description: Quantas unidades ela leva (maior que a paga quando há unidades de graça).
- name: duration
  type: string
  description: O tempo de uso (por exemplo, "6 meses de tratamento").
- name: unit_price
  type: string
  required: true
  description: O preço por unidade, como a copy diz (por exemplo, "U$49 por pote").
- name: recommended
  type: boolean
  description: Se é a opção que a copy recomenda.
rules:
- id: R-OPTION-01
  statement: Quando a copy recomenda uma opção, ela diz o porquê (o tratamento completo, a dose que pode ser maior, o resultado permanente).
  check: llm
  severity: warning

# Opção de compra

Cada **opção** que a oferta põe à venda. No nutra, é o kit.
