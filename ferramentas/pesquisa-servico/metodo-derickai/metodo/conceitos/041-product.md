definition: O veículo, num formato tangível (treinamento, sistema, aplicativo, IA, suplemento em cápsulas, gotas ou gummies, bebida funcional, caneta injetável…), que tem componentes (etapas, aulas, funcionalidades, formulação, peptídeos sintéticos). Cada componente faz uma ação específica, e juntas essas ações realizam o trabalho do mecanismo único da função, formando a proposta única de valor. É o objeto de troca que oferecemos ao consumidor em troca do preço.
properties:
- name: id
  type: string
  required: true
  pattern: ^prod_[a-z0-9_]{3,}$
- name: name
  type: string
  required: true
  description: O nome do produto (por exemplo, Mounjaro, Programa ACTIVE).
- name: product_definition
  type: text
  required: true
  description: 'A linha final que define o produto, reunindo tudo: "O [Nome do Produto] é o primeiro [Formato do Produto] que [Proposta Única de Valor]".'
rules:
- id: R-PRODUCT-01
  statement: As ações dos componentes, juntas, realizam o trabalho do mecanismo da função.
  check: llm
  severity: error
- id: R-PRODUCT-02
  statement: Todo componente prometido na copy existe no produto.
  check: human
  severity: error
- id: R-PRODUCT-03
  statement: O formato do produto não é o tipo de solução. Aplicativo e curso são formatos; protocolo e receita são soluções.
  check: llm
  severity: error

# Produto

## Definição

O **veículo** num formato tangível que oferecemos em troca do preço. É o coração da oferta.

- Tem um formato (aplicativo, cápsulas, caneta injetável…).
- Tem componentes (etapas, aulas, funcionalidades, formulação, peptídeos).
- Cada componente faz uma **ação** específica. Juntas, as ações realizam o trabalho do mecanismo da função.
- Tudo isso forma a USP (proposta única de vendas).

## A definição do produto

Dez itens, na ordem em que são definidos:

1. Desejo primário
2. Mecanismo do problema
3. Mecanismo da função
4. Mecanismo da solução
5. Formato do produto
6. Componentes
7. Ação dos componentes
8. USP (proposta única de vendas)
9. Nome do produto
10. Definição do produto: "O [Nome] é o primeiro [Formato] que [USP]."

## Relações

- Responde a um desejo primário
- Entrega o mecanismo único; os componentes realizam o mecanismo da função
- Classificado por formato
- Tem componentes e uma USP
- É o coração da oferta

## Contraexemplos

- **"Reset Neural."** É o mecanismo da solução, e não o produto (o produto é o Protocolo Reset).
- **"21 Sementes de Dopamina."** É o M.U.S; o produto é o Programa Frases da Paixão.
- **"Brazilian Mounjaro."** É o nome chiclete do M.U.S, e não o M.U.S. O M.U.S é o núcleo: "uma combinação de 3 ingredientes brasileiros que estimula a produção natural de glp-1, desinflama as células de gordura e fortalece a resistência celular". O produto é o LipoGummies.

## Perguntas de competência

- Qual é o formato, quais são os componentes e o que cada um faz?
- As ações dos componentes realizam o mecanismo da função?
- Qual é a definição do produto?
