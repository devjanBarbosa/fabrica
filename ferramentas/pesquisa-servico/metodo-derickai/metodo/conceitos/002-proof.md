definition: 'O elemento que dá à pessoa um motivo para acreditar numa afirmação (na tese) ou numa declaração (fora da tese) da copy: um estudo, uma analogia, um depoimento, uma demonstração, uma experiência que ela visualiza. Na tese, é a justificativa de cada afirmação.'
properties:
- name: id
  type: string
  required: true
  pattern: ^proof_[a-z0-9_]{3,}$
- name: excerpt
  type: text
  required: true
  description: O trecho da VSL que traz a prova.
- name: status
  type: enum
  values:
  - fact
  - creation
  description: Opcional. fact = existe de verdade; creation = criado para a copy. Só informativo, nunca freio de compliance (compliance é do jurídico do cliente).
- name: source
  type: text
  description: Opcional. A fonte, quando houver e for útil para o time (estudo com ano e instituição, PMID, link).
- name: scope
  type: enum
  values:
  - thesis
  - product
  description: thesis = sustenta uma afirmação da tese (sobre a causa ou a solução); product = sustenta que o produto funciona (depoimento de cliente).
rules:
- id: R-PROOF-02
  statement: Uma metáfora ou analogia só é prova quando sustenta outra afirmação. Sozinha, é afirmação.
  check: llm
  severity: error
- id: R-PROOF-03
  statement: Prova forte não vira conceito nem mecanismo da solução (por exemplo, o transplante de fezes é prova do mecanismo, e não a solução).
  check: llm
  severity: warning
- id: R-PROOF-04
  statement: A justificativa é um trecho diferente da afirmação que ela sustenta. Repetir a própria afirmação, ou um pedaço dela, como prova não é justificativa. Se não há outro trecho que sustente a afirmação, a justificativa é N/A.
  check: llm
  severity: error
- id: R-PROOF-05
  statement: 'O relato de OUTRA pessoa sobre o próprio resultado (um depoimento, de um cliente, de um paciente, de um aluno) é prova. Já quando quem apresenta a peça fala da própria vida ("eu ganhei muito dinheiro", "hoje eu vivo disso"), o relato só é prova se trouxer um elemento de credibilidade: mostra o resultado (o extrato, o exame ou o antes e depois, na tela), um número verificável, uma testemunha ou uma autoridade. Sem isso, é uma declaração (afirmação) ou, quando faz quem assiste imaginar a vida assim, future pacing.'
  check: llm
  severity: error

# Prova

## Definição

O que dá à pessoa **um motivo para acreditar** numa afirmação. Na tese, cada afirmação tem uma justificativa, que é uma prova (ou nenhuma, quando a afirmação é isenta).

Cada prova é classificada por um ou mais tipos de prova, em cinco famílias: visuais, lógicas, científicas, sociais e de credibilidade.

**Prova visual não é só o que se mostra na tela.** Também é o que a pessoa visualiza mentalmente: "nos dias em que o seu intestino trava, você sente o dobro de dor" é uma prova visual de experiência vívida, porque ela vê a cena da própria vida.

## Como reconhecer

1. **Sustenta uma afirmação.** Se tirar a prova, a afirmação fica sem motivo para ser aceita.
2. **Tem um tipo** (estudo, analogia, depoimento, demonstração…).

## Relações

- Classificada por tipo de prova
- Justifica afirmações

## Contraexemplos

- **Um comentário no Instagram dizendo "minha dor é real".** É evidência sobre o público, e não prova da copy.
- **"Seu cérebro é um músculo elétrico", sozinha.** É afirmação (R-PROOF-02).
- **A afirmação usada como prova de si mesma.** Afirmação: *"…geralmente são empresários, artistas, atletas, vencedores da loteria…"*; justificativa: o mesmo trecho. Não há prova; a justificativa é N/A (R-PROOF-04).

## Perguntas de competência

- Que prova sustenta cada afirmação, e de que tipo?
- Quais famílias de prova a VSL usa pouco?
