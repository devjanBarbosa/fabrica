definition: A crença, o tópico ou o assunto que usamos para começar a tese, um argumento novo ou a explicação da causa. Vem da cultura do público ou é algo óbvio, que a pessoa aceita sem nem raciocinar. Por isso as primeiras afirmações que partem dele não precisam de prova.
properties:
- name: id
  type: string
  required: true
  pattern: ^cp_[a-z0-9_]{3,}$
- name: statement
  type: text
  required: true
  description: A crença, o tópico ou o assunto, do jeito que a copy o usa.
- name: origin
  type: enum
  values:
  - culture
  - obvious
  required: true
  description: culture = vem da cultura do público (pesquisada); obvious = é óbvio, qualquer pessoa aceita (por exemplo, "o cérebro controla absolutamente tudo").
- name: position
  type: enum
  values:
  - thesis_opening
  - new_argument
  - cause_link
  required: true
  description: thesis_opening = abre a tese; new_argument = abre um argumento ou uma linha nova dentro da tese; cause_link = liga a causa do problema a algo que a pessoa já sabe (por exemplo, a alimentação cheia de ultraprocessados, a rotina estressante).
rules:
- id: R-CONTACTPOINT-01
  statement: O ponto de contato é aceito sem raciocinar. Se a pessoa precisaria pensar, duvidar ou ser convencida, não é ponto de contato.
  check: llm
  severity: error
- id: R-CONTACTPOINT-02
  statement: Toda tese abre com um ponto de contato. Argumentos novos podem abrir com outro.
  check: llm
  severity: warning

# Ponto de contato

## Definição

A **porta de entrada** da tese: uma crença, um tópico ou um assunto que a pessoa aceita sem nem raciocinar. Como ela já concorda, as primeiras afirmações não precisam de prova, e a tese consegue avançar do familiar para o novo.

Ele vem de dois lugares:

- **Da cultura do público**: "Não é novidade pra ninguém que Mounjaro realmente emagrece" (uma solução dominante); "o intestino é o nosso segundo cérebro" (senso comum).
- **De algo óbvio**: "O cérebro controla absolutamente tudo" não veio da pesquisa de cultura, mas ninguém duvida.

Pode haver **mais de um** ponto de contato numa tese, principalmente quando um argumento novo começa. No ACTIVE, a tese abre com o Mounjaro e, mais adiante, reabre com "o intestino é o nosso segundo cérebro".

## Ponto de contato da causa

Quando a copy explica de onde vem a causa do problema, ela costuma partir de coisas que a pessoa já sabe e ouve no dia a dia: "todo mundo sabe que a alimentação de hoje é cheia de ultraprocessados", "a rotina de hoje é muito estressante". Isso **não é a causa**, nem uma "causa da causa": é um ponto de contato. Serve para começar a falar da causa através de algo em que a pessoa já acredita, e torna mais fácil ligar o argumento ao problema.

| VSL | Ponto de contato da causa | A causa (o núcleo) |
| --- | --- | --- |
| Programa ACTIVE | Estresse crônico, ultraprocessados, sono de baixa qualidade | O intestino desregulado, que derruba a produção da Akkermansia |
| Dr. Demian | Açúcar, ultraprocessados, emulsificantes | As bactérias ruins dominando o intestino |

## Como reconhecer

1. **A pessoa concorda de imediato**, sem pensar.
2. **Abre a tese, um argumento novo ou a explicação da causa.**
3. **Vem da cultura ou é óbvio.**

## Relações

- Parte da tese; pode abrir um argumento
- Vem da cultura ou de uma crença do público, quando não é só óbvio

## Contraexemplos

- **"Nos dias em que o seu intestino trava, você sente o dobro de dor."** É prova visual de experiência vívida.
- **"A fibromialgia nasce no intestino."** É a novidade que a tese quer instalar; a pessoa precisaria ser convencida (R-CONTACTPOINT-01).
- **"O intestino desregulado derruba a produção da Akkermansia."** É a causa que a tese quer instalar. Os ultraprocessados e o estresse, que vêm antes, são o ponto de contato.

## Perguntas de competência

- Qual é o ponto de contato que abre a tese, e de onde ele vem?
- Que argumentos abrem com um ponto de contato novo?
- A causa do problema foi ligada a algo que a pessoa já sabe? A quê?
