definition: 'A abertura da VSL. Responde "por que eu deveria assistir este vídeo?" e faz a venda do conteúdo: vende o vídeo, e não o produto. Prende a atenção, chama a dor e promete uma solução única e crível, sempre com prévias: diz, mas não explica.'
properties:
- name: id
  type: string
  required: true
  pattern: ^lead_[a-z0-9_]{3,}$
- name: text
  type: text
  description: O texto da lead.
- name: bridge
  type: text
  description: A ponte, a frase final que passa para o próximo bloco (quase sempre a background), por exemplo "Ah… eu nem me apresentei, né?".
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

# Lead

## Definição

A abertura da VSL. Responde *"por que eu deveria assistir este vídeo?"* e faz a **venda do conteúdo**: vende o **vídeo**, e não o produto. O que vai mudar a vida da pessoa é o que ela vai descobrir assistindo.

Ela prende a atenção, chama a dor e promete uma solução única e crível, sempre com **prévias**: diz, mas não explica.

## Elementos obrigatórios

| Elemento | Conceito |
| --- | --- |
| Gancho | Gancho |
| Promessa do vídeo | Grande promessa do tipo conteúdo |
| Inviabilização das soluções comuns | Solução comum |
| Prévia do mecanismo da solução | Loop do tipo solução |
| Qualificadores | Qualificador |

## Elementos frequentes

| Elemento                        | Conceito                                                | Observação                                                                                                                               |
| ------------------------------- | ------------------------------------------------------- | ---------------------------------------------------------------------------------------------------------------------------------------- |
| Prévia do mecanismo do problema | Loop do tipo mecanismo do problema        | Comum em todos os nichos, menos renda extra (1 de 15 no corpus)                                                                          |
| Prévia da descoberta            | Loop do tipo personagem ou história       | —                                                                                                                                        |
| Elementos de prova              | Prova, tipo de prova | —                                                                                                                                        |
| CTA de ficar até o fim          | CTA do tipo retenção                       | —                                                                                                                                        |
| Fascinations                    | Fascinations                      | —                                                                                                                                        |
| Vilão                           | Vilão                                  | —                                                                                                                                        |
| Nome chiclete                   | Nome chiclete                      | —                                                                                                                                        |
| Ponte                           | Campo da lead                                           | A frase final que passa para o próximo bloco: *"Ah… eu nem me apresentei, né?"*, *"Deixa eu me apresentar rapidamente"*, *"My name is…"* |

## Contraexemplos

- **"O Protocolo Reset custa 12x de R$ 29,74."** Mostra o preço (R-LEAD-01).
- **"Aperte o glúteo e sinta: os fios elétricos que ligam o seu cérebro ao músculo estão…"** Explica o mecanismo na lead (R-LEAD-03).
