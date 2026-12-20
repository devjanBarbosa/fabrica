---
id: product-build-up
kind: object-type
label: Product Build-Up (PBU)
aliases: [product build-up, product build up, product buildup, PBU, construção de produto, bloco de construção de produto]
version: 0.3.1
status: draft
parent: null
definition: >-
  O trecho que, lido inteiro, conta como a solução virou produto: como o que foi descoberto e provado passou a chegar a outras pessoas e até quem assiste. A tese responde "isso funciona, e por quê?"; o PBU responde "como isso virou algo que eu posso ter?". Começa onde começa o trecho que cumpre essa função, depois da tese, e termina na apresentação do produto (em geral, quando o nome é dito pela primeira vez), onde começa a Big Offer.
distinct_from:
  - id: discovery-story
    difference: >-
      A discovery conta como a solução foi descoberta; o PBU conta como ela virou produto.
  - id: marketing-thesis
    difference: >-
      A tese prova que o mecanismo funciona; o PBU conta como ele chega até quem assiste e vira algo que se compra. Testes, resultados e casos podem aparecer nos dois: pertencem ao bloco cuja função servem (se o trecho prova o mecanismo, é tese; se conta como a solução virou produto, é PBU).
  - id: big-offer
    difference: >-
      O PBU termina na apresentação do produto; a Big Offer começa ali e vai até o preço.
library: system/references/vsl-funnel-references/06-vsl-product-build-up-lib
properties:
  - name: id
    type: string
    required: true
    pattern: "^pbu_[a-z0-9_]{3,}$"
  - name: solution_to_product
    type: text
    required: true
    group: required
    description: A passagem da solução ao produto, ou seja, como o que foi descoberto virou algo que a pessoa pode ter (uma fórmula, um aplicativo, um programa, uma formação).
  - name: sharing_motive
    type: text
    required: true
    group: required
    description: O motivo para compartilhar, ajudar mais pessoas (por exemplo, "percebi que mais pessoas precisavam saber disso"; "esse conhecimento não podia ficar restrito às paredes do meu consultório").
  - name: scarcity
    type: text
    group: frequent
    description: >-
      A escassez da solução ou o acesso restrito. Em nutra, a dificuldade de encontrar ("a aneurina só existe no continente asiático"); em expert ou médico, o acesso caro ("o único jeito era vir ao meu consultório"); em info, o acesso restrito ("uma mentoria individual comigo custa mais de R$30 mil").
  - name: effort
    type: text
    group: frequent
    description: O esforço até conseguir (por exemplo, "negociei com inúmeros fornecedores"; "após 60 dias de muito trabalho"; "analisei mais de 5 mil vídeos virais").
  - name: prototype
    type: text
    group: frequent
    description: O protótipo ou a versão inicial (por exemplo, a primeira fórmula; o método colocado primeiro no produto mais caro ou na consultoria).
  - name: volunteer_test
    type: text
    group: frequent
    description: O teste em voluntários e os resultados (por exemplo, "400 homens… 91% voltaram a ter ereções normais após o oitavo dia"; "peguei pessoas super comuns e ensinei meu método").
  - name: others_asking
    type: text
    group: frequent
    description: Os outros pedindo (por exemplo, "minha caixa de e-mails chegou a ficar lotada"; "Pri, você tem um treinamento gravado?").
  - name: production_quality
    type: text
    group: frequent
    description: A qualidade e a legitimidade da produção, frequente em nutra (por exemplo, "ingredientes de alta qualidade… laboratórios próprios… aprovada pela FDA").
  - name: need_justification
    type: text
    group: frequent
    description: >-
      A justificativa de por que a pessoa precisa do produto, quando outras ferramentas ou ativos são apresentados antes dele (por exemplo, no MVM, o sistema MVM Scoped e o Certificado MVM, até "a única coisa que você precisa fazer pra receber acesso a tudo isso… é passar pela nossa Formação Creator AI"). Isso ainda é PBU; a Big Offer começa quando o produto é apresentado.
  - name: big_result
    type: text
    description: O resultado grande, quando vem no PBU, e não só na tese (por exemplo, o resultado da esposa com o extrato de aneurina).
  - name: text
    type: text
    description: O texto do bloco.
relations:
  - name: solution
    predicate: uses
    target: [solution-mechanism, unique-mechanism]
    cardinality: "1"
    description: A solução que vira produto.
  - name: product
    predicate: results_in
    target: product
    cardinality: "1"
    description: O produto apresentado no fim do bloco.
  - name: proofs
    predicate: justified_by
    target: proof
    cardinality: "0..n"
    group: frequent
    description: Os resultados dos voluntários, os depoimentos e as provas de qualidade da produção.
  - name: future_pacing
    predicate: uses
    target: future-pacing
    cardinality: "0..n"
    group: frequent
    description: O future pacing, frequente em renda extra (por exemplo, "como é que seria a sua vida fazendo mais de 7 mil reais todos os meses?").
  - name: thesis
    predicate: based_on
    target: marketing-thesis
    cardinality: "0..1"
    description: A tese que vem antes.
  - name: big_offer
    predicate: leads_to
    target: big-offer
    cardinality: "1"
    description: A Big Offer, que começa na apresentação do produto.
rules:
  - id: R-PBU-01
    statement: O PBU conta como a solução virou produto.
    check: llm
    severity: error
  - id: R-PBU-02
    statement: O motivo para compartilhar é ajudar mais pessoas, e nunca o lucro.
    check: llm
    severity: warning
  - id: R-PBU-03
    statement: Não traz preço nem bônus (isso é Big Offer e fechamento).
    check: llm
    severity: error
  - id: R-PBU-04
    statement: >-
      Sinais que costumam aparecer no trecho do PBU: outras pessoas querem, pedem ou já usam a própria solução; o herói decide ou projeta compartilhar e distribuir; o limite de acesso; a fala voltada para quem assiste como futuro usuário. São indicadores, e não a definição: o PBU é o trecho que, lido inteiro, conta como a solução virou produto (R-VSL-02), e nenhum sinal sozinho faz o bloco.
    check: llm
    severity: warning
used_by: []
sources:
  - Método próprio (aula de Product Build-Up, Formação Copywriter 7 Dígitos)
  - "Stefan Georgi, RMBC, módulo 5 (Copy Overview: Product Buildup + Reveal)"
  - "Corpus de PBU: nutra (ED avatar transformado), expert/médico (Dr. Marcelo Roxo, Dr. Paulo Porto), relacionamento (Sementes de Dopamina), info (Formato Criativo de Conteúdo), renda extra (Rafaela Chagas, Método Shopee Lucrativo, Sistema Milionário), Restart"
---
# Product Build-Up (PBU)

## Definição

O trecho que, **lido inteiro, conta como a solução virou produto**: como o que foi descoberto e provado passou a chegar a outras pessoas e até quem assiste, até um [[041-product|produto]] que a pessoa pode ter. Na aula do Derick: *"Você encontrou o mecanismo, descobriu, testou, deu certo, mas como esse produto surgiu?"*

A [[022-marketing-thesis|tese]] responde *"isso funciona, e por quê?"*; o PBU responde *"como isso virou algo que eu posso ter?"*.

- **Começa** onde começa o trecho que cumpre essa função, depois da tese (ver "Como reconhecer").
- **Termina** na apresentação do [[041-product|produto]] (em geral, quando o nome é dito pela primeira vez), onde começa a [[024-big-offer|Big Offer]].

## Como reconhecer

O PBU se identifica pela **função do trecho inteiro** (R-VSL-02): lido do começo ao fim, o trecho está contando como a solução virou produto, ou seja, como o que foi descoberto e provado passou a chegar a outras pessoas e até quem assiste. Cada frase do trecho pode ter um papel próprio (um esforço, um pedido, um resultado, uma decisão), mas é a função que elas cumprem juntas que faz o bloco.

**Sinais que costumam aparecer dentro desse trecho** (R-PBU-04). Nenhum deles, sozinho, faz o PBU:

- outras pessoas querem, pedem ou já usam a própria solução (*"minha caixa de e-mails chegou a ficar lotada"*; *"Pri, você tem um treinamento gravado?"*; *"Desde que eu criei esse protocolo… Eu comecei a compartilhá-lo em consultorias particulares que eu fazia para algumas pessoas"*, no Programa ACTIVE);
- o herói decide ou projeta compartilhar e distribuir a solução (*"Foi aí que a gente percebeu que isso não era apenas uma forma de ajudar nossos criadores… Essa era, simplesmente, a melhor oportunidade para qualquer pessoa"*, no MVM; *"Percebi que mais pessoas precisavam saber disso"*, na ED);
- o limite de acesso (*"o único jeito de ter acesso a esse protocolo era vir ao meu consultório"*, no Dr. Paulo Porto; *"a aneurina só existe no continente asiático"*);
- a fala voltada para quem assiste como futuro usuário (*"agora é a sua vez de ter esse resultado"*);
- o esforço, o protótipo, o teste da fórmula, a produção (ver os elementos abaixo).

O PBU **começa onde começa o trecho que cumpre essa função**, e não na primeira frase que traz um desses sinais. Como os blocos não voltam (R-VSL-03), ele só existe depois da tese; um pedido de ajuda contado na lead, por exemplo, faz parte da função da lead.

### Testes, resultados e casos: tese ou PBU?

Eles aparecem nos dois blocos. Um teste, um resultado ou um caso pertence ao bloco cuja função ele serve, e isso se vê pelo trecho em que ele está:

- **Se o trecho prova que o mecanismo funciona, é tese**, mesmo quando é um experimento longo, mostrado do começo ao fim, ou um teste com uma pessoa próxima. Na LipoGummies, o trecho de *"Mas, eu ainda precisava testar essa teoria com a minha irmã!"* ainda prova que a teoria funciona: é a última prova da tese. O trecho seguinte, em que a irmã procura os ingredientes e não os encontra *"nas dosagens e pureza ideal"*, já conta a solução virando produto: é PBU.
- **Se o trecho conta como a solução virou produto, é PBU**: o teste da fórmula final, a qualidade da produção, os resultados de quem recebeu a solução e passou a pedir mais (no Programa Frases da Paixão, o João compartilha as frases com outras mulheres, os resultados geram indicações e e-mails, e isso leva ao programa).

## Elementos

| Elemento | Obrigatório? | Conceito |
| --- | --- | --- |
| **Passagem da solução ao produto** | **Sim** | [[035-solution-mechanism\|Mecanismo da solução]] → [[041-product\|produto]] |
| **Motivo para compartilhar** (ajudar mais pessoas) | **Sim** | Campo do PBU |
| Escassez ou acesso restrito | Frequente | Campo do PBU |
| Esforço | Frequente | Campo do PBU |
| Protótipo ou versão inicial | Frequente | Campo do PBU |
| Teste em voluntários e resultados | Frequente | [[002-proof\|Prova]] |
| Outros pedindo | Frequente | Campo do PBU |
| Qualidade e legitimidade da produção | Frequente em nutra | [[002-proof\|Prova]] |
| Justificativa da necessidade do produto (ferramentas ou ativos apresentados antes do produto) | Frequente | Campo do PBU |
| Future pacing e depoimentos | Frequente em renda extra | [[011-future-pacing\|Future pacing]], [[002-proof\|prova]] |
| Resultado grande | Pode vir aqui ou na tese | Campo do PBU |

## Os elementos em cada nicho

| Elemento | Nutra | Expert ou médico | Info / renda extra |
| --- | --- | --- | --- |
| **Escassez ou acesso restrito** | *"A aneurina só existe no continente asiático… não existe um único lugar no Brasil"* | *"O único jeito de ter acesso a esse protocolo era vir ao meu consultório… uma consulta tem um custo que a maioria não consegue arcar"* (Paulo Porto) | *"Uma mentoria individual comigo custa mais de R$30 mil"*; *"somente pessoas muito próximas a mim tinham acesso"* (Rafaela, Pri) |
| **Esforço** | *"Negociei com inúmeros fornecedores… finalmente consegui"*; *"após 60 dias de muito trabalho"* (ED) | *"Mais de 15 anos de neurocirurgia"* (Roxo) | *"Analisei mais de 5 mil vídeos virais, postei muito mais de mil vídeos"* (FCC) |
| **Protótipo** | A primeira fórmula, o extrato | — | *"Coloquei isso no meu produto mais caro… cobrei até R$54 mil"* (FCC) |
| **Teste em voluntários** | *"400 homens… 91% relataram terem voltado a ter ereções normais após o oitavo dia"* (ED) | — | *"Peguei algumas pessoas que eram super comuns… e ensinei meu método"* (Rafaela); *"compartilhei com a Juliana… com a Bruna… com a Fernanda"* (relacionamento) |
| **Outros pedindo** | — | — | *"Minha caixa de e-mails chegou a ficar lotada"* (relacionamento); *"Pri, você tem um treinamento gravado?"* |
| **Motivo para compartilhar** | *"Percebi que mais pessoas precisavam saber disso"* (ED) | *"Esse conhecimento não podia ficar restrito às paredes do meu consultório"* (Roxo) | *"Despertou em mim a necessidade e a vontade de mudar a realidade de ainda mais pessoas"* (Pri) |
| **Qualidade da produção** | *"Ingredientes de alta qualidade… laboratórios próprios… certificada e aprovada pela FDA"* (ED) | — | *"Contratei uma equipe profissional de gravação e edição"* (relacionamento) |
| **Future pacing** | — | — | *"Como é que seria a sua vida fazendo mais de 7 mil reais todos os meses com a Shopee?"* (Pri) |

## Exemplos de instância (corpus)

| VSL | Nicho | Como o PBU acontece |
| --- | --- | --- |
| ED (avatar transformado) | Nutra, EUA | Voluntários (400 homens, resultados em %), qualidade (FDA, laboratórios próprios), esforço (*"após muitos meses de esforço"*) → *"E é com muita alegria… que eu quero te apresentar o…"* |
| Aneurina (aula do Derick) | Nutra, BR | Escassez (*"só no continente asiático"*), esforço (fornecedores), protótipo (o extrato), resultado grande (a esposa), 2 mil voluntários, decidiu compartilhar → *"É com muito orgulho que eu quero te apresentar…"* |
| Dr. Paulo Porto | Expert médico | Acesso restrito ao consultório → *"quantas mulheres… nunca vão chegar até um consultório como o meu?"* |
| Dr. Marcelo Roxo | Expert médico | *"Condensei 15 anos de neurocirurgia em um passo a passo… não podia ficar restrito às paredes do meu consultório"* |
| Sementes de Dopamina | Relacionamento, info | Compartilhou com clientes, resultados, fama, caixa de e-mails lotada, a ideia dos vídeos, equipe de gravação |
| Formato Criativo de Conteúdo | Info | Anos de estudo, protótipo no produto mais caro e em consultoria, resultados de clientes |
| Rafaela Chagas / Método Shopee Lucrativo | Renda extra | Acesso restrito (mentoria cara), pessoas pedindo, teste com pessoas comuns, depoimentos, future pacing |
| Influenciador Oculto (MVM) | Renda extra | Começa em *"Foi aí que a gente percebeu que isso não era apenas uma forma de ajudar nossos criadores…"*: a solução vira oportunidade para qualquer pessoa, os 2 problemas, a criação do MVM Scoped, as flash interviews, o future pacing, o certificado e as marcas parceiras, até *"…é passar pela nossa Formação Creator AI"*. O sistema e o certificado são a justificativa de por que a pessoa precisa da formação, que é o produto |
| Restart | Nutra, BR | Sem PBU próprio: a origem do produto cabe numa frase dentro do reason why (*"foi estudando muito… que assim foi desenvolvido o protocolo RESTART"*) |

## Contraexemplos

- **"…o Método Profissão do Futuro custa 12 vezes de R$30,72… o primeiro bônus é…"** dentro do bloco marcado como PBU (Rafaela). Preço e bônus já são Big Offer e fechamento (R-PBU-03).
- **"Decidi lançar porque vi que dava para faturar muito com isso."** O motivo é o lucro, e não ajudar mais pessoas (R-PBU-02).

## A ordem

A aula do Derick tem 5 passos em sequência (escassez → esforço → protótipo → voluntários → decidiu compartilhar), e o Stefan tem a dele (procura uma versão pronta → ela é falha → cria a própria → testes e tropeços → avanço → outros pedem → o produto nasce). A ontologia registra os **elementos**; a ordem fica nas skills, que seguem o que mais funciona no nicho.

## Relações

- Vem depois da [[022-marketing-thesis|tese]] e leva à [[024-big-offer|Big Offer]]
- Transforma o [[035-solution-mechanism|mecanismo da solução]] no [[041-product|produto]]
- Usa [[002-proof|provas]] (voluntários, depoimentos, qualidade) e, em renda extra, [[011-future-pacing|future pacing]]
- Distinto da [[021-discovery-story|discovery story]]
