definition: 'A categoria de uma referência que o público conhece. Desde a v0.7.0 (Derick, 10/10/2026, no T5 da etapa 5), os tipos se agrupam em seis grupos (attributes.group): superestrutura (superestrutura, marcas de referência, histórias públicas, cultura pop e mídia); comunidade (grupos de pessoas que o público reconhece: as brasileiras, as japonesas, as celebridades, as aeromoças, os médicos); religião (Deus, a fé); linguagem do público (a voz do consumidor: como o público fala do problema, do desejo e das soluções, e o senso comum, sempre ligado a uma crença); ingrediente popular (a coisa comum, de casa ou do mercado, que o público já associa ao resultado: a banana, a cúrcuma, o sal rosa); e momento (notícias, datas, assuntos em alta e tendências virais, sempre com o período em que valem). Antes, eram quatro grupos (superestrutura, acontecimento marcante, termo popular, assunto em alta; R2-28).'
properties: []
values:
- id: popular-topic
  label: Assunto em alta
  definition: Um tema em discussão no nicho num período, com o motivo de estar em alta (o preço subiu, um truque viralizou). Desde a v0.7.0, a coisa estável em si (a banana, a cúrcuma) é ingrediente popular, e o assunto em alta é o momento dela, com período.
  attributes:
    group: momento
    requires: periodo
    observed_from: anúncios, vídeos orgânicos e padrões observados, e não as VSLs (Derick, 10/10/2026)
- id: superstructure
  label: Superestrutura
  definition: Figuras públicas, instituições, empresas e marcas, soluções dominantes, povos e lugares, ou mídia e programas, congruentes com o contexto do nicho, a que o público associa credibilidade absoluta ou algo negativo (um vilão, um inimigo). As categorias estão em superstructure-type.
  attributes:
    group: superestrutura
- id: public-story
  label: Histórias públicas
  definition: Famosos ou casos conhecidos que viveram o problema.
  attributes:
    group: superestrutura
- id: pop-culture-media
  label: Cultura pop e mídia
  definition: Novelas, programas, filmes, séries e memes que o público conhece.
  attributes:
    group: superestrutura
- id: news
  label: Notícias e descobertas
  definition: Acontecimentos e estudos recentes de que o público ouviu falar (a pandemia, as tarifas do Trump). Só valem dentro do período.
  attributes:
    group: momento
    requires: periodo
- id: reference-brand
  label: Marcas e produtos de referência
  definition: Nomes comerciais que o público reconhece.
  attributes:
    group: superestrutura
- id: niche-language
  label: Linguagem do público no nicho
  definition: A voz do consumidor do nicho, tirada das VSLs, dos anúncios e da pesquisa - os termos, apelidos e metáforas com que o público fala do problema, do desejo e das soluções ("cara de Ozempic", "fonte da juventude", "bigode chinês", "pé de galinha", "bochecha de bulldog", "fibrofog"). Liga-se à entidade a que se refere e à crença que carrega ("cara de Ozempic" refere-se ao Ozempic e carrega a crença de que ele faz perder massa magra). Só existe na camada do nicho.
  attributes:
    group: linguagem-do-publico
- id: popular-language
  label: Linguagem do público em geral
  definition: Expressões, ditados e metáforas que o público em geral conhece e usa, fora do nicho (por exemplo, "tiro e queda", "guardado a sete chaves", "remédio milagroso"). Vale nas duas camadas.
  attributes:
    group: linguagem-do-publico
- id: common-sense
  label: Senso comum
  definition: O que todo mundo acha óbvio e repete, sempre ligado a uma crença ("o intestino é o nosso segundo cérebro", ligado à crença de que o intestino é o segundo órgão mais importante; "a comida de hoje está cheia de agrotóxicos e conservantes", ligado à crença de que a alimentação ficou industrializada demais; "usamos só 10% do cérebro"). Desde a v0.7.0.
  attributes:
    group: linguagem-do-publico
    requires: crenca
- id: community
  label: Comunidade
  definition: Um grupo de pessoas que o público reconhece e a que associa algo (credibilidade, um resultado, um estilo de vida). Não é lugar - o Brasil é lugar, as brasileiras são comunidade; o Japão é lugar, as japonesas são comunidade; a África é lugar, os africanos são comunidade. Exemplos - as celebridades, as aeromoças, as modelos russas, os médicos, os professores, os atores pornô (muito usados em VSL de disfunção erétil). Desde a v0.7.0.
  attributes:
    group: comunidade
- id: religion
  label: Religião
  definition: Deus, a fé, a Bíblia e as referências religiosas que o público reconhece ("plano de Deus", "bênção divina"). Desde a v0.7.0.
  attributes:
    group: religiao
- id: popular-ingredient
  label: Ingrediente popular
  definition: Uma coisa comum, de casa ou do mercado, que o público já associa ao resultado, e por isso empresta credibilidade (a banana, a cúrcuma, o sal rosa do Himalaia, a maçã). Não é ativo (o ativo é a substância da fórmula, como a berberina) e não é assunto em alta (o assunto em alta morre; o ingrediente fica). Cada vez que ele viraliza ("o truque da banana viralizou em 2023") é um momento, com período, ligado a ele. Desde a v0.7.0.
  attributes:
    group: ingrediente-popular
- id: viral-trend
  label: Tendência viral
  definition: Conteúdos e buscas que chamaram atenção num período (o truque da banana em 2023).
  attributes:
    group: momento
    requires: periodo
    observed_from: anúncios, vídeos orgânicos e padrões observados, e não as VSLs (Derick, 10/10/2026); sempre com a data em que foi visto
- id: dates-milestones
  label: Datas e marcos
  definition: Datas que o público vive, lembra ou comemora (o Natal, o Oscar, o Met Gala). Só valem dentro do período (o Oscar, na época do Oscar).
  attributes:
    group: momento
    requires: periodo
rules: []

# Tipo de cultura

## Os seis grupos (Derick, 10/10/2026, v0.7.0)

| Grupo | Tipos | Exemplos |
| --- | --- | --- |
| Superestrutura | superestrutura, marcas e produtos de referência, histórias públicas, cultura pop e mídia | a figura pública, a instituição, a marca, a empresa ou a solução dominante a que o público do mercado atribui muita credibilidade (ou algo negativo); os lugares (o Brasil, o Japão) |
| Comunidade | comunidade | as brasileiras, as japonesas, as celebridades, as aeromoças, os médicos, os professores, os atores pornô |
| Religião | religião | Deus, "plano de Deus", "bênção divina" |
| Linguagem do público | linguagem do público no nicho, linguagem do público em geral, senso comum | "cara de Ozempic" (→ Ozempic; crença: faz perder massa magra), "fonte da juventude", "bigode chinês", "pé de galinha"; senso comum: "o intestino é o nosso segundo cérebro" |
| Ingrediente popular | ingrediente popular | a banana, a cúrcuma, o sal rosa do Himalaia, a maçã |
| Momento | notícias, datas e marcos, assunto em alta, tendência viral | a pandemia (2020 a 2022), o Oscar (fevereiro a março), as tarifas do Trump (2025), o truque da banana (viral em 2023); sempre com período |

**Por que mudou (T5, 10/10/2026):** na revisão das entidades, "Celebridades" estava como figura pública e "Aeromoças" como lugar; o
Derick viu que faltava a camada de comunidade. "Deus" estava como termo popular. "Termo popular" misturava a voz do consumidor
("cara de Ozempic") com o senso comum ("intestino, o segundo cérebro"). E a banana, a cúrcuma e o sal rosa estavam como assunto em
alta, que morre, quando são ingredientes que ficam; o que viraliza é o momento deles.

Classifica cada referência de cultura, nas duas camadas (cultura do nicho e cultura do público). A linguagem do nicho só existe na camada do nicho.

| Tipo | Exemplo (fibromialgia) |
| --- | --- |
| Assunto popular | Pregabalina, magnésio, cúrcuma, CBD, intestino |
| Superestrutura | Positivas: Drauzio Varella, Dr. Demian, Mayo Clinic, o *Fantástico* (com a entrevista sobre fibromialgia), corredores que correm muito e não sentem dor · Vilã: a indústria farmacêutica (por exemplo, a Pfizer) |
| Histórias públicas | Carol Castro, Deborah Blando |
| Cultura pop e mídia | A novela *Quem Ama Cuida*, o *Fantástico*, o meme da estátua dos Sims |
| Notícias e descobertas | O estudo sobre transplante de fezes, Mounjaro e dor no corpo |
| Marcas e produtos de referência | Lyrica, Cymbalta, Miosan |
| Linguagem do nicho | "Fibrofog", "crise", "parece que fui atropelada", "dedo na tomada" |
| Linguagem popular | "Tiro e queda", "guardado a sete chaves", "remédio milagroso" |
| Tendência viral | Reel de 4 milhões de views sobre família e incompreensão |
| Datas e marcos | Dia Mundial da Fibromialgia (12 de maio), Janeiro Branco, Black Friday |

## Superestrutura

Figuras públicas, instituições, empresas e marcas, soluções dominantes, povos e lugares, ou mídia e programas a que o público associa **credibilidade absoluta** ou **algo negativo**. As categorias estão em tipo de superestrutura. Tem duas condições:

1. **Ser congruente com o contexto do nicho.** No nicho de fibromialgia, o INSS não é superestrutura: a pessoa até busca o INSS para se aposentar, mas ele não tem a ver com o que o nicho quer resolver.
2. **Ter uma associação clara**, positiva ou negativa (campo `valence` e campo `association` em cultura).

A mesma superestrutura pode mudar de sinal conforme o nicho:

| Superestrutura | Nicho | Associação |
| --- | --- | --- |
| Indústria farmacêutica (Pfizer) | Saúde | Vilã, inimiga que lucra com a doença |
| Meta, Google, TikTok | Ganhar dinheiro na internet | Positiva, símbolos de riqueza |
| Bancos (Itaú, Bradesco) | Ganhar dinheiro | Positiva, símbolos de riqueza |
| Governo | Saúde (público mais conspiracionista, por exemplo, sobre vacina) | Vilão |
| Governo | Renda extra (no Brasil, por causa dos benefícios) | Positivo ("o governo liberou um benefício para você") |
| Dr. Drauzio Varella | Fibromialgia | Positiva, credibilidade médica |
| O *Fantástico*, com a entrevista sobre fibromialgia | Fibromialgia | Positiva, credibilidade |
| Corredores que correm muito e não sentem dor | Dores | Positiva (às vezes usada como paradoxo) |
| Mounjaro, cirurgia bariátrica | Emagrecimento | Positiva, soluções dominantes que realmente emagrecem |
| Viagra | Desempenho sexual | Positiva, solução dominante que realmente funciona |
| Botox, lifting, retinol | Parecer mais jovem | Positiva, soluções dominantes que realmente funcionam |
| Japoneses de Okinawa | Viver mais | Positiva, longevidade |
| Coreanas | Parecer mais jovem e atraente | Positiva, pele |

Medicamento, cirurgia ou procedimento só é superestrutura quando é uma **solução dominante**: realmente funciona e é vista assim. A pregabalina na fibromialgia é popular, mas só alivia e a pessoa já acha ruim; por isso é solução comum, e não superestrutura.

O banco de linguagem de cada caso (por exemplo, `language-bank.md`) é cultura do tipo linguagem do nicho.
