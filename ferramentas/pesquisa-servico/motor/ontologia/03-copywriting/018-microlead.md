---
id: microlead
kind: object-type
label: Micro-lead
aliases: [micro-lead, microlead, micro lead, micro-leads, microleads]
version: 0.1.3
status: draft
parent: null
definition: >-
  Um bloco curto (em geral de 1 a 2 minutos) colado no topo da VSL, antes da lead. Gera uma curiosidade extrema, que não deixa a pessoa sair da cadeira sem a resposta. Nasce da junção de um formato, um ângulo e um tópico do mundo do avatar, que criam uma situação forte e imprevisível, entregue num formato de conteúdo extremamente nativo (a pessoa sente que vai assistir a um conteúdo, e não a um anúncio). É trocável: a mesma lead pode ter várias micro-leads na frente.
distinct_from:
  - id: lead
    difference: >-
      A lead vende o vídeo com elementos fixos (promessa, inviabilização, prévia, qualificadores); a micro-lead só gera curiosidade. Se uma abertura curta tem todos os elementos da lead, ela é uma lead curta.
  - id: ad
    difference: >-
      O anúncio pede o clique; a micro-lead já está dentro da VSL e pede para a pessoa ficar.
  - id: hook
    difference: >-
      O gancho é a abertura; a micro-lead é o bloco inteiro, até a transição para a lead.
library: system/references/vsl-funnel-references/02-vsl-microlead-lib
properties:
  - name: id
    type: string
    required: true
    pattern: "^ml_[a-z0-9_]{3,}$"
  - name: situation
    type: text
    required: true
    description: >-
      A situação, ou seja, o momento forte e imprevisível que nasce da junção do formato, do ângulo e do tópico (por exemplo, a paciente que cospe na cara do médico depois que ele receita pregabalina).
  - name: text
    type: text
    description: O texto da micro-lead.
  - name: transition
    type: text
    required: true
    description: A transição para a lead, em geral um CTA de retenção (por exemplo, "esse quarto elemento… presta muita atenção, porque ele é muito mais poderoso").
relations:
  - name: format
    predicate: uses
    target: format
    cardinality: "1..n"
    group: required
    description: O formato nativo (por exemplo, entrevista de TV, podcast, entrevista na rua, pegadinha, receita caseira, câmera escondida, react, vídeo gravado no celular). Pode misturar mais de um.
  - name: angle
    predicate: uses
    target: angle
    cardinality: "1"
    group: required
    description: O ângulo.
  - name: topic
    predicate: refers_to
    target: [belief, superstructure-type, common-solution, problem-mechanism, solution-mechanism, unique-mechanism, pain, fear, benefit, primary-desire, dream]
    cardinality: "1..n"
    group: required
    description: >-
      O tópico do mundo do avatar que a micro-lead trabalha (uma crença, uma superestrutura, uma solução comum, o mecanismo da VSL ou um mecanismo comum, um ponto de dor, um medo, um benefício, um desejo). É o que liga a curiosidade ao nicho.
  - name: hook
    predicate: has_part
    target: hook
    cardinality: "1"
    group: required
    description: O gancho.
  - name: loops
    predicate: opens
    target: loop
    cardinality: "1..n"
    group: required
    description: O loop de curiosidade.
  - name: transition_cta
    predicate: has_part
    target: cta
    cardinality: "0..1"
    group: required
    description: O CTA de retenção da transição, quando ela é feita com um.
  - name: proofs
    predicate: justified_by
    target: proof
    cardinality: "0..n"
    group: frequent
    description: Os elementos de prova.
  - name: villains
    predicate: uses
    target: villain
    cardinality: "0..n"
    group: frequent
  - name: sticky_name
    predicate: uses
    target: sticky-name
    cardinality: "0..n"
    group: frequent
  - name: lead
    predicate: leads_to
    target: lead
    cardinality: "1"
    description: A lead que vem depois.
rules:
  - id: R-ML-01
    statement: A curiosidade é sempre ligada a um tópico do mundo do avatar (dor, desejo, benefício, crença, superestrutura, solução comum ou mecanismo). Sem essa ligação, a pessoa fica pela curiosidade, mas sai na lead.
    check: llm
    severity: error
  - id: R-ML-02
    statement: Parece um conteúdo nativo. O formato é algo que o público já consome no dia a dia.
    check: llm
    severity: error
  - id: R-ML-03
    statement: Só abre e não explica. A resposta vem depois.
    check: llm
    severity: error
  - id: R-ML-04
    statement: Todo loop aberto na micro-lead é pago na VSL.
    check: llm
    severity: error
  - id: R-ML-05
    statement: Não vende o produto e não mostra o preço.
    check: llm
    severity: error
used_by: []
sources:
  - Método próprio
  - "Malu Bertini e Bruna Rodrigues, entrevista sobre micro-leads (PandaCast)"
  - "Micro Leads Masterclass (Genesis)"
---
# Micro-lead

## Definição

Um bloco curto, em geral de **1 a 2 minutos** (150 a 300 palavras), colado no topo da VSL, **antes da [[017-lead|lead]]**. Gera uma **curiosidade extrema**: a pessoa não consegue sair da cadeira sem saber a resposta.

É **trocável**: a mesma lead pode ter várias micro-leads na frente, testadas entre si.

## Como ela nasce: formato + ângulo + tópico → situação

| Parte | O que é | Exemplo (cuspe no médico) |
| --- | --- | --- |
| **Formato** | Um conteúdo que o público já consome no dia a dia, por isso parece conteúdo, e não anúncio | Câmera escondida + react |
| **[[004-angle\|Ângulo]]** | A perspectiva (aqui, o ângulo do gancho) | Fofoca / Polêmica, com Frustração acumulada no "de novo" |
| **Tópico** | Um elemento do mundo do avatar: [[008-belief\|crença]], [[028-superstructure-type\|superestrutura]], [[013-common-solution\|solução comum]], mecanismo (o da VSL ou um comum), [[005-pain\|dor]], [[006-fear\|medo]], [[004-benefit\|benefício]], [[002-primary-desire\|desejo]], [[007-dream\|sonho]] | A pregabalina, uma solução comum do nicho |
| **Situação** | O momento forte e imprevisível que nasce da junção dos três | A paciente cospe na cara do médico depois que ele receita pregabalina |

A situação gera a curiosidade (*"por que ela cuspiu no médico por causa da pregabalina?"*), e o tópico garante que essa curiosidade é do nicho.

## Elementos obrigatórios

| Elemento | Conceito |
| --- | --- |
| Formato | [[005-format\|Formato]] |
| Ângulo | [[004-angle\|Ângulo]] |
| Tópico | Um conceito do mundo do avatar (ver acima) |
| Situação | Campo da micro-lead |
| Gancho | [[007-hook\|Gancho]] |
| Loop de curiosidade | [[003-loop\|Loop]] |
| Transição para a lead | Campo da micro-lead, em geral um [[016-cta\|CTA]] de retenção |

## Elementos frequentes

| Elemento | Conceito |
| --- | --- |
| Elementos de prova | [[002-proof\|Prova]] |
| Vilão | [[062-villain\|Vilão]] |
| Nome chiclete | [[027-sticky-name\|Nome chiclete]] |

## Exemplos

| Micro-lead | Formato | Tópico | Situação |
| --- | --- | --- | --- |
| Cuspe no médico | Câmera escondida + react | Solução comum (pregabalina) | A paciente cospe na cara do médico depois que ele receita pregabalina |
| A briga | Vídeo gravado no celular | Dor (traição → disfunção erétil) | *"Vou quebrar esse cara, ele pegou minha esposa enquanto eu servia o exército"* → *"Esse aqui era eu há seis meses…"* |
| Iogurte bariátrico | Receita caseira | Mecanismo (a receita de 1 dólar, "mais rápida que o Mounjaro") | *"A maioria é tudo mentiroso, agora eu vou te mostrar o jeito certo"* |
| Ranking de ingredientes (Bruna) | Ranking (trend do Instagram) | Mecanismo (os ingredientes) | Transição: *"esse quarto elemento… presta muita atenção, porque ele é muito mais poderoso"* |

## Exemplo de instância

Só a composição: a micro-lead escrita ainda não existe.

```yaml
id: ml_cuspe_medico_pregabalina
instance_of: microlead
format: [hidden-camera, react]
angle: "Fofoca / Polêmica (ângulo do gancho), reforçado por Frustração acumulada (o \"de novo\")"
topic: [sol_pregabalina]
situation: "A paciente cospe na cara do próprio médico, no consultório dele, depois que ele receita pregabalina de novo."
hook:
  - id: hook_cuspe_medico_visual
    hook_type: visual
    content: "Uma mulher no canto inferior direito fazendo react, com um vídeo de fundo em qualidade de câmera de consultório."
    format_recognition: "A mulher reagindo no canto (react) e a imagem de câmera de consultório ao fundo (câmera escondida)."
    scroll_stopper: "A mulher do vídeo de fundo cospe diretamente na cara do médico, no próprio consultório."
  - id: hook_cuspe_medico_copy
    hook_type: copy
    content: "Puta que pariu! Essa mulher CUSPIU na cara do próprio médico depois que ele receitou pregabalina pra ela de novo..."
loops: ["Por que ela cuspiu no médico por causa da pregabalina?"]
text: null        # a micro-lead escrita ainda não existe
transition: null  # idem
```

O ângulo é o **do gancho**: a informação entra por um escândalo protagonizado por outra pessoa e narrado por alguém chocado (Fofoca / Polêmica). O "de novo" traz a Frustração acumulada, e é ele que gera a identificação em quem já ouviu "toma pregabalina" várias vezes. O ângulo Contrário (*"a pregabalina é o problema"*) fica para o pagamento do loop, na VSL.

## Contraexemplos

- **Abertura com promessa, inviabilização, prévia do mecanismo, qualificadores e a ponte** (por exemplo, o "Olhe mais de perto" do aquário). Tem todos os elementos da lead: é uma **lead curta**, e não uma micro-lead.
- **Uma situação forte sem ligação com o nicho** (uma briga qualquer, sem a traição e a disfunção). Prende, mas a pessoa sai na lead (R-ML-01).

## Pendências

- Os ângulos Fofoca / Polêmica e Frustração acumulada ainda não estão na ficha de [[004-angle|ângulo]], que vai virar uma lista aberta.
- "Mecanismo comum" (um mecanismo que o mercado já conhece, e não o da VSL) ainda não tem conceito próprio.
