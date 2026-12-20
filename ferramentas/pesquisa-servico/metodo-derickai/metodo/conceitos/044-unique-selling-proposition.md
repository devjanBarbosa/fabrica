definition: 'A frase que diz o que o produto faz de único: o formato do M.U.S, combinado com os componentes do produto, vira o M.U.S, que exerce o M.U.F, fornecendo os benefícios funcionais e alcançando a grande promessa. É a última peça da definição do produto ("O [Nome] é o primeiro [Formato] que [USP]").'
properties:
- name: id
  type: string
  required: true
  pattern: ^usp_[a-z0-9_]{3,}$
- name: statement
  type: text
  required: true
  description: 'A USP escrita na fórmula: "[Formato do M.U.S] combinado com [Componentes do Produto] viram [M.U.S] que exerce [M.U.F] fornecendo [Benefícios Funcionais] e alcançando [Grande Promessa]".'
rules:
- id: R-UVP-01
  statement: A USP tem todos os elementos da fórmula (formato do M.U.S, componentes, M.U.S, M.U.F, benefícios funcionais e grande promessa).
  check: llm
  severity: error
- id: R-UVP-02
  statement: Os benefícios funcionais citados na USP estão na matriz de benefícios da oferta.
  check: llm
  severity: warning

# Proposta única de vendas (USP)

## Definição

A frase que diz o que o produto faz de único. Ela fecha a definição do produto: "O [Nome] é o primeiro [Formato] que **[USP]**".

**Fórmula:**

> [Formato do M.U.S] combinado com [Componentes do Produto] viram [M.U.S] que exerce [M.U.F] fornecendo [Benefícios Funcionais] e alcançando [Grande Promessa].

## Como reconhecer

A frase anda da solução até o resultado: do que o produto é feito → no que isso se transforma → o que isso faz → o que a pessoa ganha → aonde ela chega.

## Relações

- Fecha a definição do produto
- Usa o formato do M.U.S, os componentes, o M.U.S e o M.U.F
- Cita os benefícios funcionais da matriz de benefícios
- Termina na grande promessa

## Contraexemplos

- **"Perca até 62lbs em 12 semanas sem dieta."** É só a grande promessa; falta o caminho até ela (R-UVP-01).
- **"Uma caneta com GLP-1 e GIP."** É só formato e componentes; falta o que eles fazem e aonde a pessoa chega.

## Perguntas de competência

- A USP tem os seis elementos da fórmula?
- Os benefícios funcionais citados estão na matriz?
