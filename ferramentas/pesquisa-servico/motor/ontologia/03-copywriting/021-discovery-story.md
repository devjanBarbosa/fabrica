---
id: discovery-story
kind: object-type
label: Discovery story
aliases: [discovery story, história de descoberta, discovery, descoberta]
version: 0.1.3
status: draft
parent: story
definition: >-
  A história de como a solução (ou a causa do problema) foi descoberta. Responde "como você descobriu isso?" e faz a transição entre a big idea e a tese: entrega a big idea e termina na entrada da explicação do mecanismo. A descoberta vem de onde os experts não olham. Sempre envolve o herói ou o narrador da história; uma descoberta feita só por terceiros (cientistas, uma universidade, uma instituição) faz parte da construção do argumento, e não é discovery story.
distinct_from:
  - id: marketing-thesis
    difference: >-
      A discovery narra como se chegou à descoberta; a tese instala a crença de que ela é verdade. A discovery termina onde a tese começa.
  - id: emotional-story
    difference: >-
      A emotional vai até o fundo do poço e a decisão de buscar; a discovery conta a busca e o achado.
library: null
properties:
  - name: id
    type: string
    required: true
    pattern: "^disc_[a-z0-9_]{3,}$"
  - name: discovers
    type: enum
    values: [problem, solution]
    required: true
    description: >-
      problem = descoberta do problema (a história aponta para a descoberta da causa do problema); solution = descoberta da solução (a história aponta para a descoberta da solução). Uma VSL pode ter as duas.
  - name: text
    type: text
    description: O texto do bloco.
relations:
  - name: discovery_type
    predicate: classified_as
    target: discovery-type
    cardinality: "1"
    description: O tipo de descoberta.
  - name: big_idea
    predicate: uses
    target: big-idea
    cardinality: "1"
    description: A big idea que a discovery entrega para a tese.
  - name: thesis
    predicate: leads_to
    target: marketing-thesis
    cardinality: "1"
    description: A tese que vem depois.
rules:
  - id: R-DISC-01
    statement: A discovery é sempre ligada à big idea e termina na entrada do mecanismo que ela revela (a tese, ou uma parte dela).
    check: llm
    severity: error
  - id: R-DISC-03
    statement: A descoberta do problema leva ao mecanismo do problema; a descoberta da solução leva ao mecanismo da solução e pode aparecer dentro da tese, depois do mecanismo da função.
    check: llm
    severity: warning
  - id: R-DISC-04
    statement: A discovery story envolve o herói ou o narrador da história. Se a descoberta é feita só por terceiros (cientistas, uma universidade, o Papa e uma equipe de pesquisa), contada como fato ou pesquisa, ela faz parte da construção do argumento, dentro da tese, e não é discovery story.
    check: llm
    severity: error
  - id: R-DISC-02
    statement: A descoberta vem de onde os experts não olham; a ciência entra depois, para confirmar.
    check: llm
    severity: warning
used_by: []
sources:
  - Método próprio (aula de história)
  - "Chris Haddad, PIG Method (Secrets and Magic)"
---
# Discovery story

A história de **como a solução foi descoberta**. Responde *"como você descobriu isso?"* e faz a **transição entre a [[026-big-idea|big idea]] e a [[022-marketing-thesis|tese]]**, qualquer que seja o ângulo da big idea (pergunta paradoxal, conspiração, descoberta científica…).

## Quem descobre

A pergunta é: **a história de descoberta envolve o herói ou o narrador?** (R-DISC-04)

| Caso | O que é | Exemplo |
| --- | --- | --- |
| O herói ou o narrador descobre, procura, é levado à descoberta | **Discovery story** | O Fernando ouve o sino, vai à igreja e encontra o padre (Prosperity); o Gary ouve os sogros, e o sogro passa o número do médico (ED) |
| Terceiros descobrem, e o fato é contado como pesquisa ou notícia | **Construção do argumento** (tese) | *"Essa foi a mesma pergunta que o Papa Francisco fez no ano de 2019… e que o levou a contratar um time de neurocientistas de Stanford"*; *"Após realizar esse estudo, o Papa e os pesquisadores… fizeram inúmeros experimentos"* (Prosperity) |

## Descoberta do problema × descoberta da solução

| Tipo | Para onde aponta | Onde costuma ficar |
| --- | --- | --- |
| **Descoberta do problema** | A descoberta da **causa do problema** | Antes da tese, levando ao [[032-problem-mechanism\|mecanismo do problema]] |
| **Descoberta da solução** | A descoberta da **solução** | Pode ficar dentro da tese, depois do [[034-function-mechanism\|mecanismo da função]], levando ao [[035-solution-mechanism\|mecanismo da solução]] |

Uma VSL pode ter as duas. Exemplo, LipoGummies:

| Bloco | Trecho |
| --- | --- |
| **Descoberta do problema** (bloco 04, antes da tese) | *"Se o que causa o ganho de peso é genética, alimentação, idade ou histórico familiar… Por que eu tinha um corpo magro e minha irmã engordava com qualquer coisa que fizesse?"* → estudo com *"mais de 3 mil duplas de irmãs"* → *"E o que você descobriu?"* → mecanismo do problema |
| **Descoberta da solução** (5.4, dentro da tese, depois da função) | *"eu precisava encontrar alguma forma de desinflamar as moléculas de gordura e melhorar a resistência celular dela…"* → artigo da Harvard sobre o *"segredo das mulheres brasileiras"* → mecanismo da solução |

## Exemplos de instância (corpus)

### SugarSix (ângulo de conspiração, segredo interceptado)

| Parte | Trecho |
| --- | --- |
| Gancho vindo da emotional | *"I had received an offer from Pfizer…"* |
| Abertura | *"…all those conspiracy theories about the pharmaceutical industry manipulating the market for profit were true."* |
| Obstáculo | *"every time we got close to discovering something, my boss would shut us down."* |
| Descoberta | *"There was a sealed document on his desk titled 'Top Secret.'"* |
| Big idea | O açúcar japonês como vingança silenciosa por Hiroshima |
| Entrada da tese | *"the document revealed a way to cure type 2 diabetes… Even while consuming sugar!"* → *"Really? What is this cure?"* |

### Emagrecimento, Dr. Julio (ângulo de pergunta paradoxal, pesquisa)

*"Se todo gêmeo tem a mesma genética, alimentação e DNA, por que alguns são mais magros que os outros?"* → Harvard Medical School → *"Ah, impressionante, doutor, como eles fizeram essa pesquisa?"* → tese.

### ED, Gary Palmer (pessoa misteriosa)

Na viagem ao Maranhão, ouve os sogros a noite inteira (*"Como um homem de quase 80 anos consegue fazer isso…?"*), e o sogro passa o número do médico: *"Esse é o número do homem que me ajudou. Liga pra ele amanhã."*

## Relações

- Parte da [[058-story|história]]; responde à terceira pergunta
- Classificada por [[061-discovery-type|tipo de descoberta]]
- Entrega a [[026-big-idea|big idea]] e leva à [[022-marketing-thesis|tese]]

