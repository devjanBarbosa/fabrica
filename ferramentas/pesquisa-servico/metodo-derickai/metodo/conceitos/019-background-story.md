definition: 'A apresentação de quem fala na VSL. Responde "por que eu deveria confiar em você?" com credibilidade (motivos para confiar: formação, livro, prêmio, resultados) e/ou familiaridade (motivos para se reconhecer: nome, idade, família, trabalho, cidade). O peso de cada uma segue o tipo de herói.'
properties:
- name: id
  type: string
  required: true
  pattern: ^bg_[a-z0-9_]{3,}$
- name: credibility_elements
  type: text
  description: Os motivos para confiar (formação, cargo, livro, prêmio, mídia, número de pessoas ajudadas, resultados).
- name: familiarity_elements
  type: text
  description: Os motivos para se reconhecer (nome, idade, estado civil, filhos, trabalho, cidade).
- name: text
  type: text
  description: O texto do bloco.
rules:
- id: R-BG-01
  statement: O peso de credibilidade e familiaridade segue o tipo de herói. O expert que ajudou alguém é 100% credibilidade; a pessoa comum é familiaridade.
  check: llm
  severity: warning
- id: R-BG-02
  statement: A credibilidade pode ser concreta ou abstrata que soa concreta ("diretor de pesquisa da publicadora de saúde natural que mais cresce no Brasil").
  check: llm
  severity: warning

# Background story

Apresenta **quem fala** e responde *"por que eu deveria confiar em você?"*.

| Dimensão | O que dá | Exemplo |
| --- | --- | --- |
| **Credibilidade** | Motivos para confiar | *"…professor na Universidade de São Paulo e autor do livro Emagrecer Depois dos Trinta, que foi best-seller no ano de seu lançamento… ajudou cerca de 16 mil pessoas…"* (Dr. Julio) |
| **Familiaridade** | Motivos para se reconhecer | *"Oi, meu nome é João, eu sou uma pessoa comum assim como você… casado… três filhos… operador de máquina em Campinas"* |

A familiaridade funciona porque *"esse cara é um cara normal igual eu… não faz sentido esse cara tá mentindo"*.

## Relações

- Parte da história; responde à primeira pergunta
- Classificada pelo tipo de herói
- Vem depois da lead e antes da emotional story
