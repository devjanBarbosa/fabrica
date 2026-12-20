definition: A explicação de como um acontecimento recente abriu uma possibilidade que antes não existia, permitindo à pessoa realizar um desejo agora. Aparece principalmente no desejo de realização de ganhar dinheiro, no lugar do mecanismo do problema.
properties:
- name: id
  type: string
  required: true
  pattern: ^om_[a-z0-9_]{3,}$
- name: context
  type: text
  required: true
  description: As condições que já existiam (por exemplo, as verbas de marketing das marcas).
- name: event
  type: text
  required: true
  description: O acontecimento, ou seja, a mudança que abriu a possibilidade (por exemplo, os grandes influenciadores perderam credibilidade).
- name: opportunity
  type: text
  required: true
  description: O que agora ficou possível para a pessoa (por exemplo, pessoas comuns recebem para criar vídeos para marcas, sem seguidores).
- name: why_alternatives_fail
  type: text
  description: Por que as alternativas perdem força diante da oportunidade.
- name: sticky_name
  type: string
  description: O nome chiclete da oportunidade, quando houver (por exemplo, "Influencer anônima"). Nunca nomeia o acontecimento.
rules:
- id: R-OPPORTUNITYMECHANISM-01
  statement: A frase "é uma oportunidade" sozinha não explica nada. É preciso ligar o acontecimento à possibilidade.
  check: llm
  severity: error
- id: R-OPPORTUNITYMECHANISM-02
  statement: Oportunidade não é prazo promocional.
  check: llm
  severity: error
- id: R-OPPORTUNITYMECHANISM-03
  statement: Não é obrigatória em todo desejo de realização. Uma VSL de realização pode usar o mecanismo do problema (o Formato Criativo de Conteúdo usa o algoritmo).
  check: llm
  severity: warning

# Mecanismo único da oportunidade

## Definição

Um acontecimento recente abriu uma possibilidade que antes não existia. É a alternativa ao mecanismo do problema, usada principalmente no desejo de realização de ganhar dinheiro.

| Parte | O que é |
| --- | --- |
| Contexto | O que já existia |
| Acontecimento | A mudança |
| Oportunidade | O que agora ficou possível |

## Como reconhecer

1. Há uma mudança recente.
2. A copy liga essa mudança a algo que a pessoa agora pode fazer.

## Relações

- Parte do mecanismo único, no lugar do M.U.P
- Responde a um desejo primário de realização
- Pode ter nome chiclete: nomeia a oportunidade ou a solução, nunca o acontecimento

## Contraexemplos

- **"Essa é uma oportunidade única, só até domingo."** É prazo promocional (R-OPPORTUNITYMECHANISM-02).

## Perguntas de competência

- O que mudou, e o que isso tornou possível para a pessoa?
