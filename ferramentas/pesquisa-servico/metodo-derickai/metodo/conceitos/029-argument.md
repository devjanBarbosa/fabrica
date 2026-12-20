definition: 'Uma crença que a tese instala, dita numa frase curta (por exemplo, "O culpado disso é a inércia sináptica"). Cada argumento é um degrau: a pessoa aceita este e fica pronta para o próximo. É sustentado por afirmações, e o conjunto dos argumentos sustenta as duas premissas.'
properties:
- name: id
  type: string
  required: true
  pattern: ^arg_[a-z0-9_]{3,}$
- name: number
  type: integer
  required: true
  min: 1
  description: A posição do argumento na tese (A1, A2…), na ordem em que aparece. A numeração é contínua na tese inteira.
- name: statement
  type: text
  required: true
  description: A crença a instalar, numa frase curta escrita por nós (e não o texto da VSL).
- name: section
  type: enum
  values:
  - problem
  - function
  - solution
  required: true
  description: A função do argumento. problem = instala a crença sobre a causa; function = sobre o que precisa acontecer; solution = sobre o que faz isso acontecer.
- name: premise
  type: enum
  values:
  - premise_1
  - premise_2
  required: true
  description: A premissa que o argumento sustenta. Problema e função sustentam a premissa 1; solução sustenta a premissa 2.
- name: conclusion
  type: text
  description: A frase que fecha o argumento, quando existe (por exemplo, "O resultado? Você se sente lento…"). Tem objetivo e não precisa de justificativa.
- name: conclusion_objective
  type: text
  required_if: conclusion
  description: Por que a conclusão está ali (por exemplo, devolver o mecanismo aos sintomas).
rules:
- id: R-ARGUMENT-01
  statement: Todo argumento sustenta uma premissa. Problema e função sustentam a premissa 1; solução sustenta a premissa 2.
  check: llm
  severity: error
- id: R-ARGUMENT-02
  statement: A seção é dada pela função do argumento, e não pela posição nem pelo assunto.
  check: llm
  severity: error
- id: R-ARGUMENT-03
  statement: O passo seguinte de uma cascata é um argumento novo, e não a prova do argumento anterior.
  check: llm
  severity: error
- id: R-ARGUMENT-04
  statement: Uma história contada dentro da tese (discovery da solução, emotional story of solution) não é argumento e fica fora da numeração.
  check: llm
  severity: error
- id: R-ARGUMENT-05
  statement: Um argumento novo começa quando a copy passa a instalar uma crença nova, que vai precisar das próprias afirmações e provas. O que explica, prova ou ilustra a crença atual (reason why, exemplo, citação, cena) fica dentro do argumento atual. Uma afirmação com o seu reason why forma um argumento só.
  check: llm
  severity: error

# Argumento

## Definição

Uma **crença que a tese instala**, dita numa frase curta escrita por nós. Cada argumento é um degrau: a pessoa aceita este e fica pronta para o próximo. O conjunto dos argumentos sustenta as duas premissas da tese.

A estrutura completa:

- **Argumento** (A#): a crença a instalar.
  - **Afirmação** #1, #2…: o que a copy declara (afirmação).
    - **Objetivo**: por que ela está sendo dita.
    - **Justificativa**: a prova que a sustenta.
  - **Conclusão** (opcional): a frase que fecha o argumento, com objetivo e sem justificativa.

Esta estrutura substitui os antigos "pontos lógicos de sustentação". O ponto lógico se dividiu em afirmação e justificativa; o objetivo e o nível do argumento são novos.

## Como reconhecer

1. **É uma crença**, e não um assunto: "A dor é real; o cérebro sente em dobro", e não "o cérebro".
2. **Sustenta uma premissa**, direta ou indiretamente.
3. **Muda o que a pessoa acredita** antes de passar ao degrau seguinte.
4. **Começa quando entra uma crença nova** (R-ARGUMENT-05). O que só explica, prova ou ilustra a crença atual fica no mesmo argumento.

Por exemplo, no Prosperity, o argumento *"Quem pede prosperidade e recebe o contrário não está sendo provado: está orando com a intenção errada"* tem uma afirmação só:

- **Afirmação #1:** "Você já percebeu que muitas pessoas quando vão orar pedem paz, dinheiro e prosperidade… e acontece, justamente, o contrário?!"
  - **Objetivo:** trazer a experiência que a pessoa já vive: ela pede e a vida piora.
  - **Justificativa:** reason why
    - "Algumas pessoas acreditam que isso é uma provação ou um teste divino… Mas, isso não é verdade!"
    - "Isso acontece, porque, muitas pessoas acabam deixando para orar quando estão sentindo medo, angústia ou ansiedade."

A crença seguinte (*"esses sentimentos são a intenção do seu coração"*) já é um argumento novo, porque vai precisar das próprias provas.

## Relações

- Parte da tese, em ordem
- Tem como partes as afirmações, em ordem
- Pode ser aberto por um ponto de contato, quando começa uma linha nova
- Reforça ou ressignifica crenças do público

## Contraexemplos

- **"Argumento lógico: se os furos continuam abertos, nada adianta."** É um tipo de prova, usado como justificativa.
- **A história da Sandra dentro da tese.** É história, e não argumento (R-ARGUMENT-04).
- **"Seu cérebro é um músculo elétrico."** É uma afirmação; o argumento é a crença por trás dela ("O cérebro funciona como um músculo").

## Perguntas de competência

- Que crença cada argumento instala, e em que ordem?
- Qual premissa cada argumento sustenta?
- Algum argumento não sustenta nenhuma premissa?
