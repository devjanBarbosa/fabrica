definition: 'Uma pessoa ou organização que nasce dentro da peça, com o papel que tem nela: quem apresenta, o especialista, o avatar transformado, um caso, um parceiro. É o que liga cada frase a quem fala, cada garantia a quem a sustenta e cada história a quem a vive.'
properties:
- name: id
  type: string
  required: true
  pattern: ^char_[a-z0-9_]{3,}$
- name: name
  type: string
  required: true
  description: O nome como a peça diz (por exemplo, "Dra. Diane Miller", "Marta", "Eight Labs").
- name: character_kind
  type: enum
  values:
  - person
  - organization
  required: true
  description: person = uma pessoa; organization = uma empresa, laboratório, programa ou equipe criados na peça.
- name: role
  type: enum
  values:
  - narrador
  - autoridade
  - pessoa-proxima
  - caso-individual
  - organizacao
  - apresentador
  - avatar-transformado
  - parceiro
  required: true
  description: O papel na peça. Os cinco primeiros são os mesmos ids dos papéis de pessoa do registro das estruturas invisíveis (value-types.yaml), para a frase e o personagem falarem a mesma língua. apresentador = quem conduz o programa ou a entrevista; avatar-transformado = quem viveu o problema e foi transformado; parceiro = quem ajuda a solução a virar produto (um laboratório, um sócio).
- name: description
  type: text
  description: Quem ele é na peça, com as credenciais quando houver (por exemplo, "especialista em endocrinologia há 15 anos, formada em Stanford").
rules:
- id: R-CHARACTER-01
  statement: Pessoas e organizações conhecidas fora da peça (figuras públicas, instituições, marcas) são cultura, e não personagem, mesmo quando aparecem em cena.
  check: llm
  severity: error

# Personagem

Uma pessoa ou organização que **nasce dentro da peça**, com o papel que tem nela. É o que permite:
- ligar cada frase da transcrição a quem fala;
- ligar a garantia a quem a sustenta (a Eight Labs);
- achar, entre VSLs, "a irmã como avatar transformado" ou "o laboratório como parceiro".

## Papéis

| Papel | Exemplo (LipoGummies) |
| --- | --- |
| Apresentador | Helen Palmer, apresentadora do programa |
| Autoridade | Dra. Diane Miller; Dr. Robert Blake (pesquisador de Harvard); Dr. Gary Weiter (chefe de pesquisas) |
| Avatar transformado | Marta, a irmã |
| Caso individual | Karen (a dose individual); Perry, de 59 anos (o depoimento do close) |
| Pessoa próxima | John, o marido da Marta |
| Parceiro / organização | Eight Labs (o laboratório) |

## O que não é personagem

- **O Dr. Oz, a Gisele, Harvard, a FDA, a NASA:** são cultura, porque o público já os conhece fora da peça (R-CHARACTER-01).
- **A indústria farmacêutica:** é o vilão.
