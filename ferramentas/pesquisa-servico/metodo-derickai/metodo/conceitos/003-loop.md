definition: 'Uma lacuna de informação aberta de propósito: a copy apresenta ou promete algo sem revelar o que é, o que gera curiosidade e vontade de continuar até descobrir. Todo loop é pago (fechado) num ponto posterior da VSL; a única exceção é o presente surpresa, pago só no produto, depois da compra.'
properties:
- name: id
  type: string
  required: true
  pattern: ^loop_[a-z0-9_]{3,}$
- name: formulation
  type: text
  required: true
  description: A frase que abre o loop.
- name: gap
  type: text
  required: true
  description: O que fica sem resposta (por exemplo, "qual é a toxina e de onde ela vem").
- name: opened_in
  type: string
  required: true
  description: Onde o loop abre (lead, micro-lead, gancho, fascination, história…).
- name: paid_in
  type: string
  description: Onde o loop é pago (tese, Big Offer, fascination, close, produto).
- name: status
  type: enum
  values:
  - paid
  - unpaid
  required: true
  description: paid = pago na VSL (ou no produto, no caso do presente surpresa); unpaid = ficou sem pagamento.
rules:
- id: R-LOOP-01
  statement: Todo loop aberto precisa ser pago. A única exceção é o presente surpresa, pago só no produto, depois da compra.
  check: llm
  severity: error
- id: R-LOOP-02
  statement: Não se abre loop que a VSL não paga.
  check: llm
  severity: error
- id: R-LOOP-03
  statement: A lead não paga os loops da tese; ela só dá prévias, para a tese não perder o mistério.
  check: llm
  severity: error
- id: R-LOOP-04
  statement: O loop esconde uma peça (o que é, qual é, como é), nunca a compreensão. A pessoa sempre entende o assunto, a relevância e a promessa. Abrir muitos loops ao mesmo tempo, sem nada concreto entre eles, soa como manipulação.
  check: llm
  severity: error
- id: R-LOOP-05
  statement: Uma expressão abre loop quando apresenta algo sem revelar o que é. Quando acompanha e traduz um nome técnico já dito, é descritiva e não abre loop. Decide o contexto, e não a palavra.
  check: llm
  severity: error

# Loop

## Definição

Uma **lacuna de informação aberta de propósito**. A copy apresenta ou promete algo sem revelar o que é, e a pessoa continua para descobrir. Exemplo: "você não sabe o que aconteceu" faz surgir "o que aconteceu?".

Todo loop é **pago** (fechado) mais adiante. A única exceção é o presente surpresa, pago só no produto, depois da compra.

## Como reconhecer

1. Deixa uma pergunta na cabeça da pessoa.
2. A resposta existe e vem depois.
3. A pessoa entende do que se trata; só não sabe o detalhe.

## Loop ou descrição? Depende do contexto

| Uso | Exemplo | É loop? |
| --- | --- | --- |
| Apresenta algo sem revelar o que é | "Existe uma toxina venenosa atacando seu cérebro nesse exato momento. Essa toxina faz…" | Sim |
| Acompanha e traduz um nome técnico já dito | "Se trata do [nome técnico], uma 'toxina venenosa' que faz XYZ" | Não, é descritivo |
| Traduz um termo complexo | "córtex somatossensorial, ou o nosso sensor de dor" | Não, é descritivo |

## Esconde uma peça, nunca a compreensão

- **Loop bom:** "Existe uma toxina venenosa atacando seu cérebro e causando essas dores no corpo todo. E ela vem de um lugar que nenhum exame olha." Ela entende o assunto (uma toxina), a relevância (causa as dores dela) e o que falta (qual é e de onde vem).
- **Loop ruim:** "Existe uma coisa que ninguém te conta e que muda tudo." Ela não sabe do que se trata nem por que importa; gera desconfiança, e não curiosidade.

## Tipos

Cada loop é classificado por um tipo de loop, pelo objeto da lacuna.

## Pausa de curiosidade na tese

A tese também pode abrir loops. Por exemplo, numa parte técnica longa, a copy volta a falar da solução (nome, benefícios, preço, facilidade) sem explicar o que ela é, e promete contar depois ("E eu já vou te contar. Mas, antes…"). É um loop dentro da seção em que aparece, e não o começo da seção da solução (tese, R-THESIS-09).

O **callback** ("Lembra daquelas mulheres que eu te contei, lá no começo…") não é um tipo de loop: é uma forma de pagar, fechando o arco com um elemento do início.

## Relações

- Classificado por tipo de loop
- Aberto por leads, micro-leads, ganchos, headlines e fascinations, que são execuções da big idea
- Pago na tese, na Big Offer, nas fascinations, no close ou no produto

## Contraexemplos

- **"4 ajustes… um no café da manhã, outro antes de dormir e dois antes de ir ao banheiro"**, quando os "dois antes de ir ao banheiro" não aparecem em lugar nenhum da VSL. É um loop sem pagamento (R-LOOP-01).
- **"Existe uma coisa que ninguém te conta e que muda tudo."** Esconde a compreensão (R-LOOP-04).
- **"Sensor de dor"** colado a "córtex somatossensorial". É descritivo (R-LOOP-05).

## Perguntas de competência

- Quais loops esta peça abre, e onde cada um é pago?
- Algum loop ficou sem pagamento?
- De que tipos são os loops da lead?
