---
id: background-story
kind: object-type
label: Background story
aliases: [background story, background, história de background, apresentação do especialista, apresentação de quem fala]
version: 0.1.1
status: draft
parent: story
definition: >-
  A apresentação de quem fala na VSL. Responde "por que eu deveria confiar em você?" com credibilidade (motivos para confiar: formação, livro, prêmio, resultados) e/ou familiaridade (motivos para se reconhecer: nome, idade, família, trabalho, cidade). O peso de cada uma segue o tipo de herói.
distinct_from:
  - id: emotional-story
    difference: >-
      A background apresenta quem fala e dá motivos para confiar; a emotional conta a dor de alguém parecido com o prospect.
  - id: lead
    difference: >-
      Dizer "meu nome é…" na lead não inicia a background. Ela começa quando a função principal passa a ser apresentar a pessoa e construir confiança nela.
library: null
properties:
  - name: id
    type: string
    required: true
    pattern: "^bg_[a-z0-9_]{3,}$"
  - name: credibility_elements
    type: text
    description: Os motivos para confiar (formação, cargo, livro, prêmio, mídia, número de pessoas ajudadas, resultados).
  - name: familiarity_elements
    type: text
    description: Os motivos para se reconhecer (nome, idade, estado civil, filhos, trabalho, cidade).
  - name: text
    type: text
    description: O texto do bloco.
relations:
  - name: hero
    predicate: classified_as
    target: hero-type
    cardinality: "1"
    description: O tipo de herói, que define o peso de credibilidade e familiaridade.
rules:
  - id: R-BG-01
    statement: O peso de credibilidade e familiaridade segue o tipo de herói. O expert que ajudou alguém é 100% credibilidade; a pessoa comum é familiaridade.
    check: llm
    severity: warning
  - id: R-BG-02
    statement: A credibilidade pode ser concreta ou abstrata que soa concreta ("diretor de pesquisa da publicadora de saúde natural que mais cresce no Brasil").
    check: llm
    severity: warning
used_by: []
sources:
  - Método próprio (aula de história)
  - "Chris Haddad, PIG Method (herói)"
---
# Background story

Apresenta **quem fala** e responde *"por que eu deveria confiar em você?"*.

| Dimensão | O que dá | Exemplo |
| --- | --- | --- |
| **Credibilidade** | Motivos para confiar | *"…professor na Universidade de São Paulo e autor do livro Emagrecer Depois dos Trinta, que foi best-seller no ano de seu lançamento… ajudou cerca de 16 mil pessoas…"* (Dr. Julio) |
| **Familiaridade** | Motivos para se reconhecer | *"Oi, meu nome é João, eu sou uma pessoa comum assim como você… casado… três filhos… operador de máquina em Campinas"* |

A familiaridade funciona porque *"esse cara é um cara normal igual eu… não faz sentido esse cara tá mentindo"*.

## Exemplos de instância (corpus)

| VSL | Herói | O que pesa |
| --- | --- | --- |
| SugarSix | Expert que ajudou alguém | Credibilidade: *"endocrinology specialist for 22 years, a professor at the Johns Hopkins… author of the book Diabetes Freedom… helped around 36,000 people"* |
| Emagrecimento (Dr. Julio, entrevista) | Expert que ajudou alguém | Credibilidade, dita pela apresentadora, o que pesa mais que um autoelogio |
| ED (Gary Palmer) | Avatar transformado | Familiaridade: *"Sou um engenheiro aposentado de 62 anos"*, casado há duas décadas |
| Renda extra (Prisciane) | Expert que sofreu o problema | As duas: *"sou mãe, sou esposa e eu sou influenciadora oficial da Shopee"* |

Nas VSLs do Derick, a background muitas vezes já carrega retenção e vilão. Exemplo: *"I received an email from a mysterious sender warning me to 'be careful'…"* (SugarSix).

## Relações

- Parte da [[058-story|história]]; responde à primeira pergunta
- Classificada pelo [[059-hero-type|tipo de herói]]
- Vem depois da lead e antes da [[020-emotional-story|emotional story]]
