---
id: emotional-story
kind: object-type
label: Emotional story
aliases: [emotional story, história emocional, emotional]
version: 0.1.1
status: draft
parent: story
definition: >-
  A história de alguém parecido com o prospect e em situação pior que a dele, que tentou as soluções comuns, falhou e chegou ao fundo do poço. Responde "por que você acha que pode me ajudar?": se essa pessoa, que estava mais afundada, conseguiu, o caso do prospect "vai ser fichinho". Termina na motivação do herói e na transição para a descoberta.
distinct_from:
  - id: background-story
    difference: >-
      A background apresenta quem fala; a emotional conta a dor de alguém (que pode ser quem fala, alguém que ele ama ou um paciente).
  - id: discovery-story
    difference: >-
      A emotional vai até o fundo do poço e a decisão de buscar; a discovery conta como a solução foi encontrada.
library: null
properties:
  - name: id
    type: string
    required: true
    pattern: "^emo_[a-z0-9_]{3,}$"
  - name: protagonist
    type: enum
    values: [narrator, loved-one, patient-client]
    required: true
    description: De quem é a história. narrator = o próprio narrador; loved-one = alguém que ele ama; patient-client = um paciente ou cliente. Definido pelo tipo de herói.
  - name: ordinary_life
    type: text
    required: true
    group: parts
    description: Parte 1. O personagem parecido com o prospect e a vida comum dele.
  - name: problem
    type: text
    required: true
    group: parts
    description: Parte 2. O problema aparece ("ela tinha uma vida comum, até que…").
  - name: symptoms
    type: text
    group: parts
    description: Parte 3. Os sintomas se expandem.
  - name: failed_solutions
    type: text
    required: true
    group: parts
    description: Parte 4. As soluções que ele tentou (as mesmas que o prospect tentou) e por que cada uma falhou. São os becos sem saída (Haddad).
  - name: frustrations
    type: text
    group: parts
    description: Parte 5. Frustrações e medos expandidos; as consequências (aftermath, Haddad).
  - name: hero_motivation
    type: text
    required: true
    group: parts
    description: Parte 7. A motivação do herói ("prometi pra mim mesmo…"); é a escolha (Haddad).
  - name: hope_transition
    type: text
    group: parts
    description: Parte 8. A transição para a discovery ("até que encontrei uma esperança").
relations:
  - name: crisis
    predicate: has_part
    target: crisis-moment
    cardinality: "1"
    group: parts
    description: Parte 6. O momento de crise (fundo do poço).
  - name: villains
    predicate: uses
    target: villain
    cardinality: "0..n"
    description: Os vilões que explicam por que as soluções falharam.
rules:
  - id: R-EMO-01
    statement: O personagem está pior que o prospect ("se essa pessoa, que estava mais afundada que eu, conseguiu…").
    check: llm
    severity: error
  - id: R-EMO-02
    statement: As soluções tentadas são as que o prospect já tentou, e cada uma falha com um motivo. A culpa nunca é do prospect.
    check: llm
    severity: error
  - id: R-EMO-03
    statement: A emoção é mostrada, e não nomeada (pelo corpo, pela cena, pelo diálogo).
    check: llm
    severity: warning
  - id: R-EMO-04
    statement: A história termina na motivação do herói e passa para a discovery.
    check: llm
    severity: warning
used_by: []
sources:
  - Método próprio (aula de história)
  - "Chris Haddad, PIG Method (beat map)"
---
# Emotional story

A história de alguém **parecido com o prospect e em situação pior que a dele**. Responde *"por que você acha que pode me ajudar?"*.

Derick: *"se essa pessoa, que estava mais afundada que eu, conseguiu, eu vou ser fichinho pra ele."* Haddad: *"I'm just like you… or maybe much worse."*

## As partes (roteiro do Derick, com o beat do Haddad)

| # | Parte | Beat do Haddad |
| --- | --- | --- |
| 1 | Personagem parecido com o prospect, vida comum | Setup |
| 2 | O problema aparece | Setup |
| 3 | Os sintomas se expandem | Setup |
| 4 | As soluções tentadas e **por que falharam** | Becos sem saída |
| 5 | Frustrações e medos | Consequências (aftermath) |
| 6 | [[060-crisis-moment\|Momento de crise]] (fundo do poço) | Momento de crise / PIG line |
| 7 | Motivação do herói ("prometi pra mim mesmo…") | A escolha |
| 8 | "Até que encontrei uma esperança" | Transição para segredos e mágica |

Para descobrir sintomas, soluções tentadas e frustrações do nicho, o Derick olha outras VSLs do nicho: os sintomas e as soluções costumam ser os mesmos, e o que muda é o fundo do poço.

## Exemplo de instância (Dr. Julio Lombardi, emagrecimento)

| Parte | Trecho |
| --- | --- |
| Vida comum | *"Ela sempre foi uma mulher muito preocupada em saúde e aparência… sempre se alimentou bem"* |
| Problema | *"Principalmente após os 30… quando ela teve o nosso primeiro filho"* |
| Soluções que falharam | Exercícios, jejum intermitente e a dieta do próprio doutor: *"perdeu apenas 5 quilos"* |
| Frustrações | *"Não queria mais aparecer em fotos porque a papada ficava marcando"*; *"Como especialista em emagrecimento… não consegue ajudar a própria mulher?"* |
| Fundo do poço | *"Acordei de madrugada e ouvi ela chorando com o travesseiro em cima da cabeça"* |
| Motivação | *"Eu prometi pra mim mesmo que ia encontrar uma solução definitiva"* |

## Outras instâncias (corpus)

| VSL | Protagonista | Fundo do poço |
| --- | --- | --- |
| SugarSix | A esposa do expert | *"the moment she put the third bite of cake in her mouth… She lost her balance… And collapsed"* (coma no aniversário do neto) |
| ED (Gary Palmer) | O próprio narrador | *"Nós passamos meses, sem, sequer, encostar um no outro. Eu estava desesperado."* |
| Relacionamento (João Pars) | A Carol, ajudada pelo expert | Ele vai tomar banho enquanto ela faz as malas, e ela passa *"a noite toda em lágrimas"* |
| Sexualidade (Talita Goes) | A paciente Karina, a parceira do prospect | A caminho do motel com o ex, *"sua consciência pesou e as lágrimas começaram a descer"* (vira ameaça ao prospect, e não espelho) |

## Relações

- Parte da [[058-story|história]]; responde à segunda pergunta
- Tem um [[060-crisis-moment|momento de crise]]
- Usa [[062-villain|vilões]]
- O protagonista vem do [[059-hero-type|tipo de herói]]
- Passa para a [[021-discovery-story|discovery story]]
