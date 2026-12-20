definition: 'A avaliação mental que a pessoa faz do produto: "eu pagaria X por isso". É esse X, comparado com o preço, que define se a oferta é percebida como ruim, justa ou Big Offer.'
properties:
- name: id
  type: string
  required: true
  pattern: ^pv_[a-z0-9_]{3,}$
- name: thought
  type: text
  required: true
  description: O pensamento da pessoa, na forma "eu pagaria X por isso".
- name: amount
  type: number
  description: O X que a pessoa pagaria.
rules:
- id: R-PERCEIVEDVALUE-01
  statement: O valor percebido é construído pelas partes da oferta e pelos três critérios (dimensão de valor, esforço necessário e alcançabilidade), nunca por bônus ou garantia.
  check: llm
  severity: warning

# Valor percebido

A avaliação mental "**eu pagaria X por isso**" que a pessoa faz do produto.

Comparado com o preço, define a percepção da oferta: X menor que o preço é bad offer, igual é fair offer, infinitamente maior é Big Offer.

Ele cresce com a dimensão de valor e a alcançabilidade, e com um esforço necessário menor.
