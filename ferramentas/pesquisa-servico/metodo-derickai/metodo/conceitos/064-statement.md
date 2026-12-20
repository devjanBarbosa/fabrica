definition: 'O que a copy declara como verdade fora da tese (na micro-lead, na lead, nas histórias, no PBU, na oferta, no fechamento), sem fazer parte da construção lógica de um argumento. A forma não muda a natureza: uma declaração em forma de pergunta, metáfora ou número continua sendo declaração.'
properties:
- name: id
  type: string
  required: true
  pattern: ^statement_[a-z0-9_]{3,}$
- name: text
  type: text
  required: true
  description: A frase literal da peça (numa ficha) ou a direção da frase (num briefing).
rules:
- id: R-STATEMENT-01
  statement: Fora da tese, o que a copy declara como verdade é uma declaração, e não uma afirmação. Afirmação é só o ponto lógico de um argumento da tese (R-CLAIM-07).
  check: llm
  severity: error
- id: R-STATEMENT-02
  statement: A forma não muda a natureza. Uma declaração em forma de pergunta, metáfora ou número continua sendo declaração, e não prova.
  check: llm
  severity: error

# Declaração

## Definição

O que a copy **declara como verdade fora da tese**: na micro-lead, na lead, nas histórias, no PBU, na oferta e no fechamento. Ela não faz parte da construção lógica de um argumento, por isso não tem objetivo nem justificativa obrigatória, como a afirmação da tese.

## Como reconhecer

1. **Declara algo como verdade**, literal na peça.
2. **Está fora da tese.** Se está dentro da tese e é um ponto lógico de um argumento, é afirmação (R-STATEMENT-01).
3. **Não é prova.** Se a frase dá à pessoa um motivo para acreditar em outra (um estudo, um depoimento, um especialista), é prova.

## Contraexemplos

- **Uma frase da tese que é ponto de um argumento.** É afirmação.
- **"Estudos apoiados por Harvard, Stanford e Oxford apontam que…"** É prova.

## Relações

- Justificada por provas, quando houver
- Mobiliza crenças, dores, medos, benefícios, sonhos, o desejo primário ou soluções comuns
