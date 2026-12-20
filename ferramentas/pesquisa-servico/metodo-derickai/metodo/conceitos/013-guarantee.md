definition: 'A promessa de devolver o dinheiro (ou mais) se o produto não der certo. Ela maximiza a segurança e tira o risco da compra. Ela não gera credibilidade: credibilidade vem do reason why, antes do preço.'
properties:
- name: id
  type: string
  required: true
  pattern: ^guar_[a-z0-9_]{3,}$
- name: name
  type: string
  description: O nome da garantia (por exemplo, "garantia exclusiva", "garantia condicional de 60 dias").
- name: duration
  type: text
  required: true
  description: O prazo (por exemplo, 60 dias, 90 dias, 1 ano; ou prazos crescentes).
- name: condition
  type: text
  required_if: type = conditional ou escalated
  description: O que a pessoa precisa fazer ou sentir para pedir a garantia.
- name: payout
  type: text
  required: true
  description: O que ela ganha se não der certo (dinheiro de volta, acesso mantido, pedido de desculpas, ficar com os potes…).
rules:
- id: R-GUAR-01
  statement: A garantia é longa (60 dias, 90 dias, 1 ano). Nunca 7 dias por medo de reembolso; quem pede, pede nos primeiros 7 dias.
  check: llm
  severity: error
- id: R-GUAR-02
  statement: A garantia mostra que a pessoa ganha nos dois caminhos (dá certo, ou devolvo o dinheiro e ainda…), e que o risco é todo do vendedor.
  check: llm
  severity: warning
- id: R-GUAR-03
  statement: A garantia vem sempre depois do preço.
  check: llm
  severity: error

# Garantia

## Definição

A promessa de devolver o dinheiro (ou mais) se não der certo. Ela **maximiza a segurança**; ela **não** gera credibilidade, porque credibilidade vem do reason why, antes do preço.

O Jason resume o porquê: quem assume o risco do cliente ganha o mercado. O Hormozi mostra a conta: a garantia vende mais do que devolve.

## Como apresentar

- **Comparar com o mínimo legal e prolongar:** *"Segundo o Código de Defesa do Consumidor, toda compra feita na internet tem um direito de 7 dias… eu decidi PROLONGAR essa garantia!"* (Frases da Paixão)
- **Dois caminhos, sem risco:** *"A primeira é o programa dar certo… A segunda é o programa não dar certo, eu devolver seu dinheiro, seu acesso ao programa continuar e você ainda receber um pedido de desculpas… O risco aqui é todo meu!"*
- **Dar mais que o dinheiro de volta:** acesso mantido e pedido de desculpas público (Frases da Paixão); ficar com os potes (LipoGummies).
- **Depoimento da garantia:** a cliente que pediu e recebeu na hora.
- **Golpe na alternativa:** *"Quando foi que a farmácia devolveu seu dinheiro pelo remédio que não tirou a dor?"* (Protocolo Reset)
- **No nutra, garantia maior para o kit maior.**

## Tipos

Ver tipo de garantia: incondicional, condicional, escalonada, por desempenho. Pode combinar (por exemplo, 7 dias incondicional + 60 dias condicional).

## Contraexemplos

- **"Você tem 7 dias de garantia."** Curta demais (R-GUAR-01).
- **"Compre com 60 dias de garantia, por apenas R$ 97."** Garantia antes do preço (R-GUAR-03).
