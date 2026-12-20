definition: 'Um conceito que liga um elemento-chave (do mecanismo do problema, do mecanismo da solução, da discovery story of problem e/ou da discovery story of solution) a um ângulo, num posicionamento. Mesmo quando vem de uma história, o elemento está sempre ligado ao mecanismo. Não precisa ser dito na copy: é o contexto da VSL, que pode ser executado pelo nome chiclete, por headlines, ganchos, fascinations, micro-leads, leads e partes da história e da tese.'
properties:
- name: id
  type: string
  required: true
  pattern: ^bi_[a-z0-9_]{3,}$
- name: key_element
  type: text
  required: true
  description: A informação-chave usada, tirada do mecanismo ou de uma história ligada a ele (por exemplo, "as brasileiras têm GLP-1 mais alto por causa de uma receita de 3 ingredientes").
- name: positioning
  type: text
  required: true
  description: O posicionamento, na forma "posicionar que…" (por exemplo, "posicionar que as brasileiras são magras e sexy mesmo comendo comida gordurosa todo dia").
rules:
- id: R-BIGIDEA-01
  statement: Uma big idea por VSL.
  check: code
  severity: error
- id: R-BIGIDEA-02
  statement: A big idea vem depois dos mecanismos, da tese e da história, e nasce de um elemento do M.U.P, do M.U.S ou de uma história (descoberta do problema ou descoberta da solução). Nunca o contrário.
  check: llm
  severity: error
- id: R-BIGIDEA-03
  statement: A big idea pode ser executada pelo nome chiclete, por headlines, ganchos, fascinations, micro-leads e leads, mas nem toda peça dessas precisa vir dela (um gancho, por exemplo, pode não ter relação com a big idea).
  check: llm
  severity: error
- id: R-BIGIDEA-04
  statement: O elemento-chave está sempre ligado ao mecanismo, mesmo quando vem de uma história.
  check: llm
  severity: error

# Big Idea

## Definição

**Elemento-chave + ângulo = posicionamento.** O elemento-chave vem do M.U.P, do M.U.S, e/ou da história de descoberta (do problema ou da solução), e está sempre ligado ao mecanismo, mesmo quando vem de uma história; o ângulo é a perspectiva; o posicionamento é a big idea ("posicionar que…").

A big idea não precisa ser dita na copy. Ela é o **contexto** da VSL, e as peças que falam dela são execuções. Ela pode ser executada pelo nome chiclete, pelas headlines, pelos ganchos, pelas fascinations, pelas micro-leads, pelas leads e por partes da história e da tese. Nem toda peça dessas precisa vir dela: um gancho, por exemplo, pode não ter relação com a big idea.

## A ordem no método

1. Definir os mecanismos, criar a tese e a história.
2. Escolher o ângulo e criar a big idea.
3. A partir dela, criar o nome chiclete, as headlines, os ganchos, as fascinations, as micro-leads e as leads.

## Uma big idea por VSL

Cada VSL tem uma big idea. Uma nova VSL pode manter o mesmo mecanismo, a mesma história e até a mesma oferta, com pequenos ajustes de contexto, e trocar a big idea.

| VSL | Big idea | O que muda |
| --- | --- | --- |
| VSL 1 | "Iogurte Bariátrico que queima gordura 6x mais rápido que o Mounjaro" | (original) |
| VSL 2 | "Japanese Breakfast que queima gordura 6x mais rápido que o Mounjaro" | Entra a pergunta paradoxal das japonesas, e o iogurte do M.U.S vira o iogurte do café da manhã delas |

## Como reconhecer

1. Dá para escrever como "posicionar que…".
2. Vem de um elemento do mecanismo ou de uma história ligada a ele.
3. Vários ganchos, headlines e leads diferentes saem dela.

## Relações

- Vem de um elemento do M.U.P, do M.U.S e/ou da discovery story (of problem ou of solution)
- Sempre ligada ao mecanismo único
- Classificada por um ângulo
- Pode ser executada pelo nome chiclete, por headlines, ganchos, fascinations, micro-leads e leads

## Contraexemplos

- **"Paradoxo."** É só o ângulo.
- **"As mulheres brasileiras não tomam Mounjaro…"** É um gancho, execução da big idea.

## Perguntas de competência

- Qual é a big idea desta VSL, e de que elemento e ângulo ela nasce?
- O nome chiclete, os ganchos e as leads estão ligados a ela?
