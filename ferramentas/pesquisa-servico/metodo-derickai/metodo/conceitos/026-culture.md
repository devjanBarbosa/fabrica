definition: 'Uma referência que o público do mercado já conhece e reconhece. Desde a v0.7.0 (Derick, 10/10/2026, no T5 da etapa 5), de um destes seis grupos (os tipos em culture-type): uma superestrutura (figura pública, instituição, marca, empresa, solução dominante ou lugar a que o público daquele mercado atribui muita credibilidade e confiança, ou, ao contrário, algo negativo, R-CULTURE-03); uma comunidade (as brasileiras, as celebridades, as aeromoças, os médicos); uma religião (Deus); a linguagem do público (a voz do consumidor: "cara de Ozempic", "fonte da juventude", "bigode chinês"; e o senso comum, "o intestino é o nosso segundo cérebro", sempre ligado a uma crença); um ingrediente popular (a banana, a cúrcuma, o sal rosa); ou um momento (uma notícia, uma data, um assunto em alta ou uma tendência viral, sempre com o período em que vale). Não é o que ele acredita, é o que ele conhece; por isso é matéria-prima de atenção e de confiança na copy (gancho, big idea, prova, autoridade
  emprestada, correlação).'
properties:
- name: id
  type: string
  required: true
  pattern: ^E[0-9]{4,}$
  description: O id do cadastro único de entidades (system/ontology/registries/entidades.yaml), E + número, sem o tipo dentro (Derick, 10/10/2026). A mesma entidade pode ter mais de um papel (a cúrcuma é ativo e pode ser cultura), e os papéis ficam no cadastro, e não no id.
- name: name
  type: string
  required: true
  description: O nome da referência (por exemplo, Drauzio Varella, pregabalina, fibrofog).
- name: description
  type: text
  description: O que é e como aparece para o público.
- name: layer
  type: enum
  values:
  - niche
  - audience
  required: true
  description: A camada. niche = cultura do nicho (ligada ao problema); audience = cultura do público (ligada ao corte demográfico, independentemente do problema).
- name: valence
  type: enum
  values:
  - positive
  - negative
  - neutral
  description: Se o público associa a referência a algo positivo (credibilidade, riqueza, sucesso) ou negativo (vilão, inimigo).
- name: association
  type: text
  required_if: culture_type == superstructure
  description: O que o público associa à referência (por exemplo, credibilidade médica absoluta; inimiga que lucra com a doença; símbolo de riqueza).
- name: periodo
  type: text
  required_if: culture_type in [news, dates-milestones, popular-topic, viral-trend]
  description: O período em que o momento vale (desde a v0.7.0; Derick, 10/10/2026), por exemplo "2020 a 2022" (a pandemia), "todo ano, de fevereiro a março" (o Oscar), "2025" (as tarifas do Trump). Fora do período, o sistema não oferece o momento para uma VSL nova.
- name: crenca
  type: text
  required_if: culture_type == common-sense
  description: A crença que a referência carrega (desde a v0.7.0). Obrigatória no senso comum ("o intestino é o nosso segundo cérebro" → o intestino é o segundo órgão mais importante do corpo); opcional na linguagem do público ("cara de Ozempic" → o Ozempic faz perder massa magra).
- name: observed_at
  type: date
  required_if: culture_type in [viral-trend, news] or (layer == audience and culture_type in [public-story, dates-milestones])
  description: Data em que foi observada. Obrigatória para tendência viral e notícia, e, na camada do público, também para história pública e datas, porque vencem rápido.
rules:
- id: R-CULTURE-01
  statement: Cultura não é crença. Se é algo que o público tem como verdade, é crença; se é algo que ele conhece e reconhece, é cultura.
  check: llm
  severity: error
- id: R-CULTURE-03
  statement: Uma superestrutura só entra se for congruente com o contexto do nicho e tiver uma associação clara de credibilidade ou de vilania. Por exemplo, no nicho de fibromialgia, o Dr. Drauzio Varella é superestrutura; o INSS não é, porque não tem a ver com o que o nicho quer resolver.
  check: llm
  severity: error
- id: R-CULTURE-04
  statement: Toda referência do tipo superestrutura tem uma categoria de superestrutura.
  check: code
  severity: error
- id: R-CULTURE-05
  statement: Linguagem do nicho só existe na camada do nicho.
  check: code
  severity: error
- id: R-CULTURE-06
  statement: A cultura do público depende do corte demográfico (país, idade, sexo). Só entra o que esse corte de fato consome; por exemplo, a novela das nove vale para um público brasileiro, e não para um americano.
  check: llm
  severity: error
- id: R-CULTURE-07
  statement: Desde a v0.7.0, um grupo de pessoas é comunidade, e não lugar nem figura pública. O Brasil é lugar; as brasileiras são comunidade. "Celebridades" é comunidade; uma celebridade com nome é figura pública.
  check: llm
  severity: error
- id: R-CULTURE-08
  statement: Desde a v0.7.0, todo momento (notícia, data, assunto em alta, tendência viral) tem período, e o senso comum tem a crença que carrega.
  check: code
  severity: error
- id: R-CULTURE-02
  statement: Tendência viral e notícia sempre têm data de observação, porque perdem valor com o tempo.
  check: code
  severity: error

# Cultura

## Definição

As referências que o público já conhece e reconhece. Quando a copy usa algo da cultura do público, ele sente que "isso é do meu mundo". Por isso a cultura é matéria-prima de atenção e de confiança: gancho, big idea, prova, autoridade emprestada e correlação.

Cada referência é classificada por um tipo de cultura.

## As duas camadas

| Camada | O que é | A pergunta que responde | Exemplo (mulher brasileira de 35 a 55 anos, com fibromialgia) |
| --- | --- | --- | --- |
| Cultura do nicho | Referências ligadas ao problema | O que esse público conhece sobre o problema? | Drauzio falando de fibromialgia, pregabalina, "fibrofog", o Reel viral do Dr. Demian |
| Cultura do público | Referências ligadas ao corte demográfico, independentemente do problema | O que está prendendo a atenção desse corte demográfico agora? | O feriado de 12 de outubro, o Outubro Rosa, a novela das nove, o casamento de uma famosa que esse público adora |

Os mesmos tipos valem para as duas camadas, menos a linguagem do nicho, que só existe na camada do nicho.

A cultura do público depende do contexto do corte demográfico: a novela das nove existe para uma brasileira de 35 a 55 anos, e não para uma americana da mesma idade.

**O cruzamento entre as camadas é o mais valioso.** Por exemplo, uma famosa querida por esse público revela que tem o problema: a notícia é da cultura do público, mas vira história pública do nicho. Ou o Outubro Rosa (cultura do público) abre espaço para falar da saúde da mulher (nicho).

## Como coletar a cultura do público

Referência para a futura skill de coleta. Como essa camada vence rápido, pede atualização periódica (por exemplo, mensal).

| Tipo | Onde buscar |
| --- | --- |
| Datas e marcos | Calendário de feriados nacionais, datas comerciais (Dia das Crianças, Black Friday, Natal) e campanhas de saúde (Outubro Rosa) do país do público |
| Tendência viral e notícias | Google Trends (país do público, "em alta agora"), YouTube em alta, assuntos do momento no X, portais de notícias e de famosos |
| Cultura pop e mídia | A grade da TV aberta (novelas, reality shows, programas), o top 10 do streaming no país |
| Histórias públicas | Portais de famosos: casamentos, separações, doenças e reviravoltas de celebridades queridas por esse público |
| Superestrutura | As figuras, instituições e marcas em que esse público confia no geral |
| Assuntos populares | Google Trends por categoria e comentários nos perfis grandes que esse público segue |
| Marcas e produtos | As marcas que esse público consome e segue |

## Como reconhecer

1. **É algo que o público conhece**, e não algo em que ele acredita.
2. **Ele reconhece pelo nome:** um remédio, um médico, uma novela, uma expressão.
3. **É de um dos quatro grupos:** superestrutura (com credibilidade e confiança no mercado, ou vilã), acontecimento marcante, termo popular ou assunto em alta. O que o público conhece e não é de nenhum dos três não é cultura (ver os contraexemplos).

## Relações

- Classificada por tipo de cultura e, quando é superestrutura, por tipo de superestrutura
- O avatar conhece

## Contraexemplos

- **"Remédio só mascara a dor."** É crença: algo que ela tem como verdade.
- **O canal do YouTube onde ela assiste vídeos.** É fonte de conteúdo.
- **Dietas restritivas, acupuntura, colírios, glibenclamida.** São soluções comuns: o que o público já tentou, e não uma referência de credibilidade (Derick, 10/10/2026).
- **"Remédios para diabetes".** Amplo demais: não é uma referência que o público reconhece pelo nome.
- **A LGPD.** É uma lei, e não superestrutura, acontecimento ou termo popular.
- **O "turmeric hack".** É o nome chiclete do truque da peça (o nome chiclete fica no campo Nome do mecanismo); a cúrcuma, sim, pode ser cultura.

## Perguntas de competência

- Quais superestruturas este público vê como aliadas (credibilidade) e quais vê como vilãs?
- O que está viral neste nicho agora?
- Que expressões próprias o público usa para falar do problema?
