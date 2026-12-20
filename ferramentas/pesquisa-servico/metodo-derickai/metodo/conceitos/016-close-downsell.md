definition: 'A técnica em que, dentro da própria VSL, depois que a pessoa perde todos os bônus, o produto é oferecido sozinho, sem bônus, por um preço menor e com a mesma garantia. O argumento é de justiça: não é justo pagar o valor cheio sem receber os presentes.'
properties:
- name: id
  type: string
  required: true
  pattern: ^cds_[a-z0-9_]{3,}$
- name: fairness_argument
  type: text
  required: true
  description: O argumento de justiça ("Não é justo você pagar o valor cheio… sendo que você não vai mais receber os presentes").
- name: reduced_price
  type: text
  required: true
  description: O preço menor, com o parcelamento e o preço por dia.
rules:
- id: R-CDS-01
  statement: O downsell do close oferece só o produto, sem nenhum bônus.
  check: llm
  severity: error
- id: R-CDS-02
  statement: A garantia é a mesma da oferta principal.
  check: llm
  severity: error
- id: R-CDS-03
  statement: O downsell do close só vem depois da perda total dos bônus.
  check: llm
  severity: error

# Downsell do close

Dentro da VSL, depois que a pessoa perde todos os bônus na retirada de bônus, o produto é oferecido **sozinho, mais barato e com a mesma garantia**.

Não confundir com o **downsell** do funil (junto com o upsell), que é um conceito próprio.

## Relações

- Vem depois da retirada de bônus
- Usa o produto e a garantia
- Fecha com um CTA de compra
