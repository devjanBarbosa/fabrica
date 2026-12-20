---
id: lead
kind: object-type
label: Lead
aliases: [lead, leads, abertura da VSL, lide]
version: 0.1.2
status: draft
parent: null
definition: >-
  A abertura da VSL. Responde "por que eu deveria assistir este vídeo?" e faz a venda do conteúdo: vende o vídeo, e não o produto. Prende a atenção, chama a dor e promete uma solução única e crível, sempre com prévias: diz, mas não explica.
distinct_from:
  - id: ad
    difference: >-
      O anúncio convence a clicar; a lead convence a ficar até o fim.
  - id: microlead
    difference: >-
      A micro-lead é um bloco curto e autossuficiente que vem antes da lead.
  - id: marketing-thesis
    difference: >-
      A lead dá a prévia do mecanismo; a tese explica e prova.
  - id: background-story
    difference: >-
      A lead termina onde a apresentação de quem fala começa.
library: system/references/vsl-funnel-references/03-vsl-lead-lib
properties:
  - name: id
    type: string
    required: true
    pattern: "^lead_[a-z0-9_]{3,}$"
  - name: text
    type: text
    description: O texto da lead.
  - name: bridge
    type: text
    description: A ponte, a frase final que passa para o próximo bloco (quase sempre a background), por exemplo "Ah… eu nem me apresentei, né?".
relations:
  - name: hook
    predicate: has_part
    target: hook
    cardinality: "1"
    group: required
    description: O gancho.
  - name: video_promise
    predicate: uses
    target: big-promise
    cardinality: "1"
    group: required
    description: A promessa do vídeo, uma grande promessa do tipo conteúdo.
  - name: discredited_solutions
    predicate: rejects
    target: common-solution
    cardinality: "1..n"
    group: required
    description: A inviabilização das soluções comuns.
  - name: solution_preview
    predicate: opens
    target: loop
    cardinality: "1..n"
    group: required
    description: A prévia do mecanismo da solução, um loop do tipo solução. Os outros loops (mecanismo do problema, personagem ou história) também entram aqui.
  - name: qualifiers
    predicate: uses
    target: qualifier
    cardinality: "1..n"
    group: required
    description: Os qualificadores.
  - name: proofs
    predicate: justified_by
    target: proof
    cardinality: "0..n"
    group: frequent
    description: Os elementos de prova (depoimento, reason why, estudo, apoio de especialista ou instituição, mídia, celebridade, antes e depois…).
  - name: watch_cta
    predicate: has_part
    target: cta
    cardinality: "0..n"
    group: frequent
    description: O CTA de retenção (ficar até o fim).
  - name: fascinations
    predicate: has_part
    target: fascinations
    cardinality: "0..n"
    group: frequent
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
rules:
  - id: R-LEAD-01
    statement: A lead nunca mostra o preço.
    check: llm
    severity: error
  - id: R-LEAD-02
    statement: A lead não vende o produto; vende o vídeo.
    check: llm
    severity: error
  - id: R-LEAD-03
    statement: Só prévias. O mecanismo é dito, e não explicado.
    check: llm
    severity: error
  - id: R-LEAD-04
    statement: A lead não revela o que a tese trata como mistério.
    check: llm
    severity: error
  - id: R-LEAD-05
    statement: Todo loop aberto na lead é pago na VSL.
    check: llm
    severity: error
used_by: []
sources:
  - Método próprio (aula de leads; regras de lead dos cases)
  - "Stefan Georgi, módulo de leads e capítulo de lead do 1000 Buyers A Day"
  - "Justin Goff, 1000 Buyers A Day"
  - "Corpus de leads: EUA 2018–21, EUA 2024–26, Brasil infoproduto, renda extra"
---
# Lead

## Definição

A abertura da VSL. Responde *"por que eu deveria assistir este vídeo?"* e faz a **venda do conteúdo**: vende o **vídeo**, e não o produto. O que vai mudar a vida da pessoa é o que ela vai descobrir assistindo.

Ela prende a atenção, chama a dor e promete uma solução única e crível, sempre com **prévias**: diz, mas não explica.

## Elementos obrigatórios

| Elemento | Conceito |
| --- | --- |
| Gancho | [[007-hook\|Gancho]] |
| Promessa do vídeo | [[045-big-promise\|Grande promessa]] do tipo conteúdo |
| Inviabilização das soluções comuns | [[013-common-solution\|Solução comum]] |
| Prévia do mecanismo da solução | [[003-loop\|Loop]] do tipo solução |
| Qualificadores | [[057-qualifier\|Qualificador]] |

## Elementos frequentes

| Elemento                        | Conceito                                                | Observação                                                                                                                               |
| ------------------------------- | ------------------------------------------------------- | ---------------------------------------------------------------------------------------------------------------------------------------- |
| Prévia do mecanismo do problema | [[003-loop\|Loop]] do tipo mecanismo do problema        | Comum em todos os nichos, menos renda extra (1 de 15 no corpus)                                                                          |
| Prévia da descoberta            | [[003-loop\|Loop]] do tipo personagem ou história       | —                                                                                                                                        |
| Elementos de prova              | [[002-proof\|Prova]], [[030-proof-type\|tipo de prova]] | —                                                                                                                                        |
| CTA de ficar até o fim          | [[016-cta\|CTA]] do tipo retenção                       | —                                                                                                                                        |
| Fascinations                    | [[008-fascinations\|Fascinations]]                      | —                                                                                                                                        |
| Vilão                           | [[062-villain\|Vilão]]                                  | —                                                                                                                                        |
| Nome chiclete                   | [[027-sticky-name\|Nome chiclete]]                      | —                                                                                                                                        |
| Ponte                           | Campo da lead                                           | A frase final que passa para o próximo bloco: *"Ah… eu nem me apresentei, né?"*, *"Deixa eu me apresentar rapidamente"*, *"My name is…"* |

## Exemplos de instância (corpus)

| Lead | Gancho | Prévia do mecanismo da solução |
| --- | --- | --- |
| Protocolo Reset, 1.1 | *"Isso é o que realmente acontece no seu cérebro quando você toma pregabalina."* | *"4 ajustes simples… um no café da manhã, outro antes de dormir e dois antes de ir ao banheiro"* |
| LipoGummies, 1.2 | *"Stop for 5 seconds and take a close look at these photos…"* | A receita brasileira, *"9x mais eficaz que o Mounjaro"* |
| Meticore (EUA, 2020) | *"Aaron, you okay?"* | *"morning trigger"* |
| Home Cash (renda extra) | *"vou te mostrar como você pode trabalhar para grandes empresas…"* | Tarefas para empresas, sem explicar como |

No corpus, o que aparece em todos os períodos e grupos é: gancho, promessa, inviabilização, prévia da solução, qualificadores e **zero preço (0 de 49)**.

## Contraexemplos

- **"O Protocolo Reset custa 12x de R$ 29,74."** Mostra o preço (R-LEAD-01).
- **"Aperte o glúteo e sinta: os fios elétricos que ligam o seu cérebro ao músculo estão…"** Explica o mecanismo na lead (R-LEAD-03).

## Pendências

- [[018-microlead|Micro-lead]]: manter a definição antiga (bloco opcional de 30 a 90 segundos antes da lead) até haver material.
