definition: A explicação causal do que está por trás do problema, a ação (função) que precisa ser feita para resolvê-lo e uma solução única e específica (ingrediente, receita, protocolo, sistema, algoritmo, exercício ou algo do tipo) que realiza essa ação. No desejo de realização (ganhar dinheiro), a explicação do problema pode dar lugar ao mecanismo da oportunidade.
properties:
- name: id
  type: string
  required: true
  pattern: ^um_[a-z0-9_]{3,}$
- name: central_topic
  type: string
  required: true
  description: O tópico central do mecanismo inteiro (por exemplo, intestino, hormônios do emagrecimento, algoritmo).
- name: causal_logic
  type: text
  description: A lógica causal em passos, do ponto de contato ao resultado, com os núcleos dos mecanismos (ponto de contato → problema → função → solução → resultado).
rules:
- id: R-MECHANISM-01
  statement: Tem um mecanismo do problema ou um mecanismo da oportunidade (um dos dois), mais um mecanismo da função e um mecanismo da solução.
  check: code
  severity: error
- id: R-MECHANISM-02
  statement: 'Uma causa, uma ação, uma solução: um tópico central só, sem uma parte para cada categoria.'
  check: llm
  severity: error
- id: R-MECHANISM-03
  statement: Congruência em cadeia. A função responde à causa que o M.U.P explicou, e o M.U.S realiza a função que foi dita. O M.U.S não traz nada que a tese não construiu.
  check: llm
  severity: error
- id: R-MECHANISM-04
  statement: A explicação é uma causa proposta, e não causalidade comprovada. Mesmo assim, estudo ou número citado como real precisa existir.
  check: human
  severity: warning

# Mecanismo único

## Definição

Três partes juntas:

| Parte | Responde a | No desejo de realização (ganhar dinheiro) |
| --- | --- | --- |
| Mecanismo do problema (M.U.P) | Por que isso acontece, e por que nada resolveu? | Pode dar lugar ao mecanismo da oportunidade: o que mudou e o que ficou possível agora? |
| Mecanismo da função (M.U.F) | O que precisa ser feito? | (igual) |
| Mecanismo da solução (M.U.S) | O que faz isso, de forma específica? | (igual) |

**A cadeia:** o M.U.P explica o problema → exige uma função → o M.U.S realiza a função → o produto fornece o M.U.S → a oferta propõe a compra.

**"Único":** a solução é única e específica, e a tese a posiciona como a única forma (premissa 2).

## Como reconhecer

1. Há uma causa (ou uma oportunidade), uma ação necessária e uma solução específica.
2. As três estão ligadas: a ação responde à causa e a solução realiza a ação.

## Relações

- Tem como partes o M.U.P (ou o da oportunidade), o M.U.F e o M.U.S
- Usado pela tese: premissa 1 = desejo primário + função; premissa 2 = função + solução
- Crenças do público podem se referir a ele, e clusters podem estar convictos dele
- Na VSL: só como prévia na lead; explicado na tese; retomado na Big Offer

## Contraexemplos

- **"Protocolo Reset" (o aplicativo).** É o produto.
- **Transplante de fezes em camundongos.** É prova do mecanismo.

## Perguntas de competência

- Qual é a causa, a ação e a solução desta VSL?
- A cadeia é congruente do problema à solução?
