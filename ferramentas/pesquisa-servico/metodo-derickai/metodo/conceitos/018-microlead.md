definition: 'Um bloco curto (em geral de 1 a 2 minutos) colado no topo da VSL, antes da lead. Gera uma curiosidade extrema, que não deixa a pessoa sair da cadeira sem a resposta. Nasce da junção de um formato, um ângulo e um tópico do mundo do avatar, que criam uma situação forte e imprevisível, entregue num formato de conteúdo extremamente nativo (a pessoa sente que vai assistir a um conteúdo, e não a um anúncio). É trocável: a mesma lead pode ter várias micro-leads na frente.'
properties:
- name: id
  type: string
  required: true
  pattern: ^ml_[a-z0-9_]{3,}$
- name: situation
  type: text
  required: true
  description: A situação, ou seja, o momento forte e imprevisível que nasce da junção do formato, do ângulo e do tópico (por exemplo, a paciente que cospe na cara do médico depois que ele receita pregabalina).
- name: text
  type: text
  description: O texto da micro-lead.
- name: transition
  type: text
  required: true
  description: A transição para a lead, em geral um CTA de retenção (por exemplo, "esse quarto elemento… presta muita atenção, porque ele é muito mais poderoso").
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

# Micro-lead

## Definição

Um bloco curto, em geral de **1 a 2 minutos** (150 a 300 palavras), colado no topo da VSL, **antes da lead**. Gera uma **curiosidade extrema**: a pessoa não consegue sair da cadeira sem saber a resposta.

É **trocável**: a mesma lead pode ter várias micro-leads na frente, testadas entre si.

## Como ela nasce: formato + ângulo + tópico → situação

| Parte | O que é | Exemplo (cuspe no médico) |
| --- | --- | --- |
| **Formato** | Um conteúdo que o público já consome no dia a dia, por isso parece conteúdo, e não anúncio | Câmera escondida + react |
| **Ângulo** | A perspectiva (aqui, o ângulo do gancho) | Fofoca / Polêmica, com Frustração acumulada no "de novo" |
| **Tópico** | Um elemento do mundo do avatar: crença, superestrutura, solução comum, mecanismo (o da VSL ou um comum), dor, medo, benefício, desejo, sonho | A pregabalina, uma solução comum do nicho |
| **Situação** | O momento forte e imprevisível que nasce da junção dos três | A paciente cospe na cara do médico depois que ele receita pregabalina |

A situação gera a curiosidade (*"por que ela cuspiu no médico por causa da pregabalina?"*), e o tópico garante que essa curiosidade é do nicho.

## Elementos obrigatórios

| Elemento | Conceito |
| --- | --- |
| Formato | Formato |
| Ângulo | Ângulo |
| Tópico | Um conceito do mundo do avatar (ver acima) |
| Situação | Campo da micro-lead |
| Gancho | Gancho |
| Loop de curiosidade | Loop |
| Transição para a lead | Campo da micro-lead, em geral um CTA de retenção |

## Elementos frequentes

| Elemento | Conceito |
| --- | --- |
| Elementos de prova | Prova |
| Vilão | Vilão |
| Nome chiclete | Nome chiclete |

## Contraexemplos

- **Abertura com promessa, inviabilização, prévia do mecanismo, qualificadores e a ponte** (por exemplo, o "Olhe mais de perto" do aquário). Tem todos os elementos da lead: é uma **lead curta**, e não uma micro-lead.
- **Uma situação forte sem ligação com o nicho** (uma briga qualquer, sem a traição e a disfunção). Prende, mas a pessoa sai na lead (R-ML-01).
