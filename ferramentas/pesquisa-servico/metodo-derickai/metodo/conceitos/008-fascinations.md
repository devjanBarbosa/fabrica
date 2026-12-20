definition: 'Um mini gancho: uma frase curta que desperta curiosidade sobre uma informação que a peça promete revelar, quase sempre ligada a um benefício, sem entregar a resposta inteira. Cria desejo aos poucos, pela vontade de "saber" o segredo que ela promete.'
properties:
- name: id
  type: string
  required: true
  pattern: ^fasc_[a-z0-9_]{3,}$
- name: text
  type: text
  required: true
  description: A fascination, literal.
- name: information
  type: text
  required: true
  description: A informação real por trás dela, ou seja, o que ela promete revelar (por exemplo, "a fruta é a banana, porque alimenta as bactérias ruins").
- name: revelation
  type: enum
  values:
  - blind
  - partial
  required: true
  description: blind = esconde a resposta inteira; partial = revela parte do segredo, às vezes algo que a pessoa já pode usar.
- name: has_benefit
  type: boolean
  description: Traz um benefício claro e desejado.
- name: has_specificity
  type: boolean
  description: Traz especificidade (número, prazo, preço, página).
- name: has_mechanism
  type: boolean
  description: Revela o meio, o método ou o sistema que entrega o benefício.
- name: has_credibility
  type: boolean
  description: Traz credibilidade (autoridade, estudo, nome conhecido).
rules:
- id: R-FASCINATION-01
  statement: Toda fascination abre um loop. Uma frase que só anuncia um benefício e não esconde nada é benefício, e não fascination (nem bullet).
  check: llm
  severity: error
- id: R-FASCINATION-02
  statement: A informação prometida existe e é paga, no texto da VSL ou no produto. Uma fascination não promete o que não existe.
  check: llm
  severity: error
- id: R-FASCINATION-03
  statement: A fascination é congruente com a tese e com o mecanismo da VSL.
  check: llm
  severity: error
- id: R-FASCINATION-04
  statement: Numa sequência de fascinations, os tipos e os tamanhos variam (curtas e longas, cegas e reveladas). Fascinations chatas ou repetitivas fazem a pessoa passar o olho e parar de ler.
  check: llm
  severity: warning
- id: R-FASCINATION-05
  statement: As fórmulas "segredo" e "sneaky" não são usadas em excesso; se tudo é segredo, nada parece especial e a pessoa fica cética.
  check: llm
  severity: warning
- id: R-FASCINATION-06
  statement: 'Quando o prometido é uma informação específica escondida que não é o resultado principal da peça nem um componente do produto (um truque, um segredo, um porquê, um erro), o trecho é só fascination, mesmo com a moldura "você vai descobrir". Exemplo: "nesse vídeo você também vai descobrir um truque para não sentir fome na hora de comer". Quando promete o resultado de um componente do produto, ele também é grande promessa do tipo componente (R-BIGPROMISE-03).'
  check: llm
  severity: error

# Fascination

## Definição

Um **mini gancho**: uma frase curta que desperta curiosidade sobre uma informação que a peça promete revelar, quase sempre ligada a um benefício, sem entregar a resposta inteira. A pessoa quer "saber" o segredo, e esse desejo cresce aos poucos, fascination após fascination.

**Bullet e fascination são a mesma coisa.**

A fascination é a frase; o loop é a lacuna que ela abre. Nem toda frase de benefício é fascination: "Nervos antes adormecidos estão voltando à vida…" não esconde nada; é um benefício, e não fascination.

## O que uma fascination faz

- Estimula a curiosidade e a intriga.
- Faz a pessoa continuar assistindo ou lendo.
- Constrói desejo aos poucos, pela vontade de saber o segredo.
- Prende a atenção e dá ritmo à peça.
- Dá variedade, evitando a sequência de benefícios "chatos".
- Vira matéria-prima de headline: as melhores fascinations costumam virar headlines e subtítulos.

## Os elementos de uma fascination forte

Uma fascination fica mais forte a cada elemento que ganha (o "Makepeace Makeover"):

| Elemento | O que traz |
| --- | --- |
| **Benefício** | O que a pessoa ganha |
| **Especificidade** | Números, prazos, preços, páginas ("307%", "nos próximos 60 dias") |
| **Mecanismo** | O meio, o método ou o sistema que entrega o benefício ("o 'Bull Market X-Factor' de Warren Buffett") |
| **Credibilidade** | Autoridade, estudo, nome conhecido |
| **Intriga** | O que fica escondido |

| Versão | Fascination |
| --- | --- |
| Fraca | "Como lucrar com ações em 2006…" (só benefício) |
| Melhor | "Como lucrar 307% com ações de ouro em 2006…" (+ especificidade + mecanismo) |
| Forte | "Como usar o 'Bull Market X-Factor' de Warren Buffett e lucrar 307% com ações de ouro nos próximos 60 dias…" (+ credibilidade + intriga) |

O que importa não é o tamanho nem a complexidade da fascination, e sim o quanto ela cria desejo de forma crível.

## Cega ou parcial

- **Cega:** esconde a resposta inteira ("A fruta que nunca deveria estar no café da manhã de quem tem fibromialgia").
- **Parcial:** revela parte do segredo, às vezes algo que a pessoa já pode usar.

O grau de revelação depende de onde a fascination está: no fim da lead, elas não entregam; na Big Offer, podem entregar parte.

## Tipos

Cada fascination é classificada por uma ou mais das 21 fórmulas. As fórmulas se combinam (por exemplo, "Como fazer" + "Certo… Errado!"; "Número" + "Gimmick" + "Segredo").

## Como elas se organizam

- **Ataque por vários ângulos:** cada informação pode virar 2 ou 3 fascinations, com fórmulas diferentes.
- **Tema:** um grupo coeso de fascinations sobre o mesmo tópico, por vários ângulos, dá a sensação de algo completo.
- **Sequência:** cada fascination alimenta a seguinte, e o conjunto conta uma ideia.
- **Variedade:** curtas e longas, cegas e parciais.

## Onde aparecem

- Nas promessas do fim da lead ("nos próximos instantes eu vou te mostrar…").
- Na amostra do que tem dentro do produto, na Big Offer.
- Nos bônus.
- Em headlines e subtítulos.

## Relações

- Classificada por fórmula de fascination
- Abre um loop
- Liga-se a um benefício
- Pode executar a big idea

## Contraexemplos

- **"Nervos antes adormecidos estão voltando à vida…"** É benefício: não esconde nada (R-FASCINATION-01).
- **Uma fascination sobre um conteúdo que não existe no produto.** Promete o que não paga (R-FASCINATION-02).

## Perguntas de competência

- Que informação cada fascination promete, e onde ela é paga?
- Quais elementos ela tem (benefício, especificidade, mecanismo, credibilidade)?
- A sequência varia em fórmula, tamanho e grau de revelação?
