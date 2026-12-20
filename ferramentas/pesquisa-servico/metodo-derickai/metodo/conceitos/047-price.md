definition: O custo do produto que o consumidor terá que pagar. É o objeto que o consumidor oferece em troca do produto.
properties:
- name: id
  type: string
  required: true
  pattern: ^price_[a-z0-9_]{3,}$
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
rules:
- id: R-PRICE-01
  statement: O preço é revelado só depois da âncora (quanto o produto deveria valer e quanto realmente vale).
  check: llm
  severity: error
- id: R-PRICE-02
  statement: O preço vem acompanhado do porquê de ser tão baixo (reason why, parte 11).
  check: llm
  severity: warning

# Preço

O custo do produto que o consumidor terá que pagar. Na troca da oferta, nós oferecemos o produto, e a pessoa oferece o preço.

É a parte 10 da oferta ("quanto vai ser cobrado?"). Antes dele vêm a referência (parte 8) e a âncora (parte 9); depois, o reason why (parte 11).

## Relações

- É o que a pessoa dá em troca do produto
- Comparado com o valor percebido, define a percepção da oferta
- Revelado no fim do bloco Big Offer, junto do primeiro CTA
