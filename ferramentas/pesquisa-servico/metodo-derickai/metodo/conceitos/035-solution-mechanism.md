definition: 'A solução única e específica que realiza a função: um ingrediente, uma receita, um protocolo, um sistema, um algoritmo, um exercício ou algo do tipo. É algo simples, fácil e acessível, que a pessoa executa, e completa a premissa 2 da tese ("A única forma de [função] é através de [mecanismo da solução]").'
properties:
- name: id
  type: string
  required: true
  pattern: ^sm_[a-z0-9_]{3,}$
- name: core
  type: text
  required: true
  description: O núcleo, a descrição do que a solução é (por exemplo, "uma combinação de 3 ingredientes brasileiros que estimula a produção natural de GLP-1, desinflama as células de gordura e fortalece a resistência celular"). É o mecanismo; o nome chiclete só batiza o núcleo e nunca o substitui.
- name: name
  type: string
  description: O nome da solução, chiclete ou descritivo (por exemplo, Reset Neural, Protocolo de Reativação Hormonal). Quando é chiclete, o nome também é um objeto nome chiclete.
- name: sticky_name
  type: boolean
  description: Se o nome é nome chiclete.
- name: steps
  type: text
  required: true
  description: As etapas ou os componentes, cada um com a função que realiza.
- name: order_rationale
  type: text
  description: Quando a ordem importa, por que ela é essa, ou seja, o que acontece se pular ou inverter uma etapa. Nesse caso a ordem vira argumento.
- name: specificity
  type: text
  description: Dose, prazo e frequência (por exemplo, 4 semanas; antes de dormir; 15 minutos).
- name: experience
  type: text
  description: O que a pessoa faz e o que sente em cada etapa.
- name: advantages
  type: text
  description: As vantagens sobre as soluções comuns e dominantes (por exemplo, "o Ozempic e o Mounjaro só simulam o GLP-1; os 3 ingredientes fazem o corpo produzir").
rules:
- id: R-SOLUTIONMECHANISM-01
  statement: O M.U.S é posicionado como algo que a pessoa executa (segue, faz, "copia e cola"), e nunca como algo educacional ("aprender algo"). Vale mesmo quando o produto é um curso.
  check: llm
  severity: error
- id: R-SOLUTIONMECHANISM-02
  statement: O M.U.S é simples, fácil e acessível, algo que dá para fazer em casa. Nunca é posicionado como algo distante ou complexo (transplante, cirurgia, procedimento). Exercício pode, desde que seja simples, fácil e acessível.
  check: llm
  severity: error
- id: R-SOLUTIONMECHANISM-03
  statement: Cada etapa ou componente do M.U.S realiza uma das ações do mecanismo da função.
  check: llm
  severity: error
- id: R-SOLUTIONMECHANISM-04
  statement: O M.U.S é único e específico, e é posicionado como a única forma de realizar a função, e não como a melhor.
  check: llm
  severity: error
- id: R-SOLUTIONMECHANISM-05
  statement: Quando a ordem das etapas importa, cada inversão é justificada.
  check: llm
  severity: warning

# Mecanismo único da solução (M.U.S)

## Definição

A **solução única e específica** que realiza a função. Completa a premissa 2: "A única forma de [função] é através de [M.U.S]".

Duas condições definem o M.U.S:

- **É algo que a pessoa executa:** segue, faz, "copia e cola". Nunca é "aprender algo", mesmo quando o produto é um curso.
  - O **Formato Criativo de Conteúdo** é um curso, mas o M.U.S é um protocolo de 3 passos.
  - O **Programa Frases da Paixão** é um curso de relacionamento, mas o M.U.S é uma série de frases que a mulher copia e manda para o homem.
- **É simples, fácil e acessível, algo que dá para fazer em casa.** "Em casa" quer dizer "não é complexo nem distante". Todo mundo pode comer uma gummy de vinagre de maçã ou seguir 3 passos de criação de conteúdo; ninguém faz um transplante de fezes em casa. Exercício pode, se for simples.

## Como reconhecer

1. É específica: tem nome, etapas ou componentes, dose ou prazo. "Comer bem" não é M.U.S.
2. Cada etapa ou componente realiza uma das ações da função.
3. A pessoa entende o que é e consegue executar.

## Relações

- Realiza o mecanismo da função
- Classificado por tipo de solução
- Justificado por provas
- Fornecido pelo produto
- Parte do mecanismo único; pode ter nome chiclete

## Contraexemplos

- **"Aprender sobre neurociência da dor."** É educacional (R-SOLUTIONMECHANISM-01).
- **"Transplante de microbiota."** É distante e complexo (R-SOLUTIONMECHANISM-02).
- **"Protocolo Reset" (o aplicativo).** É o produto.
- **"Comer melhor e dormir bem."** Não é específico.

## Perguntas de competência

- Qual é a solução, e que ação cada etapa realiza?
- A pessoa consegue executar isso em casa, de forma simples?
- Está posicionada como algo que se executa, e não como algo que se aprende?
