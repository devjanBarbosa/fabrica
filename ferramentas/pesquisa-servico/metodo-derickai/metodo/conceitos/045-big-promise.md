definition: 'O resultado concreto que a pessoa vai ter, em quanto tempo e sem qual esforço: "[Resultado Concreto] em [Prazo] sem [Esforço Necessário]". O resultado vem do desejo primário. Existem três tipos: a promessa de um conteúdo, a promessa de um componente (em forma de fascination) e a promessa da oferta.'
properties:
- name: id
  type: string
  required: true
  pattern: ^bp_[a-z0-9_]{3,}$
- name: statement
  type: text
  required: true
  description: A promessa escrita na fórmula "[Resultado Concreto] em [Prazo] sem [Esforço Necessário]".
- name: concrete_result
  type: text
  required: true
  description: O resultado concreto, mensurável ou visível (por exemplo, "perder até 62lbs de gordura").
- name: timeframe
  type: text
  required: true
  description: Em quanto tempo o resultado acontece (por exemplo, "já nas próximas 12 semanas"). É a parte 6 da oferta.
- name: effort_removed
  type: text
  required: true
  description: O esforço que a pessoa não vai precisar fazer (por exemplo, "sem dieta, sem contar calorias, sem academia, sem cirurgia").
- name: promise_type
  type: enum
  values:
  - content
  - component
  - offer
  required: true
  description: content = a promessa de um conteúdo; component = a promessa de um componente, em forma de fascination; offer = a promessa da oferta inteira.
rules:
- id: R-BIGPROMISE-01
  statement: A grande promessa tem as três partes da fórmula (resultado concreto, prazo e esforço que a pessoa não vai precisar fazer).
  check: llm
  severity: error
- id: R-BIGPROMISE-02
  statement: O resultado concreto vem do desejo primário.
  check: llm
  severity: error
- id: R-BIGPROMISE-03
  statement: 'A promessa do tipo componente é escrita como fascination. O trecho é as duas coisas ao mesmo tempo: uma fascination (pela forma: esconde o como e abre curiosidade) e uma grande promessa do tipo componente (pela função: promete o resultado concreto que aquele componente entrega), e se refere ao componente.'
  check: llm
  severity: warning
- id: R-BIGPROMISE-04
  statement: O compromisso de entrega ("nesse vídeo eu vou te mostrar", "você vai descobrir", "nesse produto você vai…") é só a moldura, a forma da família promessa de revelação, e não decide a função. O que decide é O QUE é prometido e QUEM entrega. (1) O resultado principal, que vem do desejo primário (passa no teste da universalidade, R-PRIMARYDESIRE-05), com a fórmula resultado + prazo + sem esforço (inteira ou em parte), prometido pelo conteúdo, é grande promessa do tipo conteúdo; prometido pela oferta inteira (a parte 6), é do tipo oferta. (2) O resultado que um componente do produto entrega (uma fase, um ingrediente, uma frase pronta) é grande promessa do tipo componente, escrita como fascination. (3) Uma informação específica escondida que não é o resultado principal nem um componente (um truque, um segredo, um porquê, um erro) é só fascination. (4) Uma consequência boa, sem compromisso de entrega e sem esconder nada, é benefício.
  check: llm
  severity: error

# Grande promessa

## Definição

O resultado concreto que a pessoa vai ter, em quanto tempo e sem qual esforço.

> [Resultado Concreto] em [Prazo] sem [Esforço Necessário]

O resultado concreto sai do desejo primário.

## Os três tipos

| Tipo | Onde aparece |
| --- | --- |
| **Conteúdo** | A promessa de um conteúdo (um anúncio, um post) |
| **Componente** | A promessa de um componente, escrita como fascination |
| **Oferta** | A promessa da oferta inteira; é a parte 6 ("em quanto tempo?") |

## Como reconhecer

Tem um resultado que dá para ver ou medir, um prazo e um "sem" que tira o esforço.

## Relações

- Vem do desejo primário
- É onde a USP termina
- É a parte 6 da oferta
- O prazo e o esforço alimentam os critérios de esforço necessário e alcançabilidade

## Contraexemplos

- **"Emagreça de vez."** Não tem resultado concreto, nem prazo, nem o "sem" (R-BIGPROMISE-01).

## Perguntas de competência

- Qual é o resultado concreto, o prazo e o esforço que sai?
- De que tipo é a promessa?
