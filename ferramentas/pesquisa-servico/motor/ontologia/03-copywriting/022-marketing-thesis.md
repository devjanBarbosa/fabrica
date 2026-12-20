---
id: marketing-thesis
kind: object-type
label: Tese de marketing
aliases: [tese, tese de marketing, marketing thesis]
version: 0.4.1
status: draft
parent: null
definition: >-
  O bloco da VSL que instala, argumento por argumento, todas as crenças que a pessoa precisa ter para chegar à conclusão inevitável. Ele leva o espectador a aceitar as duas premissas (o que ele precisa para alcançar o desejo primário e a única forma de conseguir isso), sem apresentar nem vender o produto.
distinct_from:
  - id: product-build-up
    difference: >-
      A tese instala as crenças que tornam a solução inevitável; o PBU conta como a solução, já aceita, chega até quem assiste e vira produto. Um teste ou resultado pertence ao bloco cuja função serve: se o trecho prova o mecanismo, é tese.
  - id: big-offer
    difference: >-
      A tese termina antes do produto. A frase que apresenta o produto ("eu criei o que eu chamo de [produto]") em geral já é Big Offer.
  - id: discovery-story
    difference: >-
      A discovery narra como se chegou à causa ou à solução; a tese instala a crença de que aquilo é verdade. Uma discovery da solução pode aparecer dentro da tese, como história, fora da numeração dos argumentos.
library: null
properties:
  - name: id
    type: string
    required: true
    pattern: "^thesis_[a-z0-9_]{3,}$"
  - name: premise_1
    type: text
    required: true
    group: logic
    description: >-
      Premissa 1, na forma "Para [desejo primário], eu preciso [mecanismo da função]". Sustentada pelos argumentos do problema e da função.
  - name: premise_2
    type: text
    required: true
    group: logic
    description: >-
      Premissa 2, na forma "A única forma de [mecanismo da função] é através de [mecanismo da solução]". Sustentada pelos argumentos da solução.
  - name: inevitable_conclusion
    type: text
    required: true
    group: logic
    description: >-
      As duas premissas juntas: "Para [desejo primário], eu preciso [mecanismo da função]. E a única forma de conseguir isso é através de [mecanismo da solução]". É a crença construída na cabeça de quem assiste, e não uma frase obrigatória na copy.
  - name: spine
    type: text
    group: structure
    description: A espinha da tese, ou seja, a lista curta e numerada dos movimentos, na ordem em que aparecem.
  - name: delivery
    type: enum
    values: [monologue, interview]
    group: structure
    description: Como a tese é falada. monologue = o especialista fala sozinho; interview = alguém faz perguntas que funcionam como objeções e transições (por exemplo, a entrevistadora do Brazilian Mounjaro).
relations:
  - name: primary_desire
    predicate: uses
    target: primary-desire
    cardinality: "1"
    group: logic
    description: O desejo primário do nicho, o mesmo da 02-market. A tese não cria outro.
  - name: contact_points
    predicate: has_part
    target: contact-point
    cardinality: "1..n"
    ordered: true
    group: structure
    description: O ponto de contato que abre a tese e os que abrem argumentos novos.
  - name: arguments
    predicate: has_part
    target: argument
    cardinality: "1..n"
    ordered: true
    group: structure
    description: Os argumentos A1…An, na ordem em que aparecem.
  - name: stories
    predicate: has_part
    target: [discovery-story, emotional-story]
    cardinality: "0..n"
    ordered: true
    group: structure
    description: Histórias contadas dentro da tese (a discovery da solução, a emotional story of solution). Ficam fora da numeração dos argumentos.
  - name: mechanism
    predicate: uses
    target: unique-mechanism
    cardinality: "1"
    group: logic
    description: O mecanismo único, com as suas três partes (problema ou oportunidade, função e solução).
  - name: beliefs
    predicate: uses
    target: belief
    cardinality: "0..n"
    group: logic
    description: As crenças do público que a tese reforça ou ressignifica pelo caminho.
  - name: open_items
    predicate: has_part
    target: open-item
    cardinality: "0..n"
    group: structure
    description: O que a tese deixa em aberto na construção da copy (loops sem pagamento, promessas que não batem, afirmações sem prova, uma prova só). Cada um é um ponto em aberto (R-THESIS-10).
rules:
  - id: R-THESIS-01
    statement: Todo argumento da tese sustenta a premissa 1 ou a premissa 2. Um trecho que explica ou argumenta, mas não instala crença para nenhuma das duas, não é tese.
    check: llm
    severity: error
  - id: R-THESIS-02
    statement: A tese não apresenta nem vende o produto. A frase que apresenta o produto ("eu desenvolvi/criei o que eu chamo de [produto]") na maioria das vezes já é Big Offer, com algumas exceções. A frase que nomeia o método ou o mecanismo da solução continua sendo tese.
    check: llm
    severity: error
  - id: R-THESIS-03
    statement: Bloco não volta. Começou o PBU ou a Big Offer, acabou a tese, e não há retomada depois.
    check: llm
    severity: error
  - id: R-THESIS-04
    statement: Congruência interna. Todo "lembra que eu te falei…" se refere a algo dito antes, e o mecanismo da solução não traz nada que a tese não construiu.
    check: llm
    severity: error
  - id: R-THESIS-05
    statement: As premissas seguem as formas fixas, e a premissa 2 é de unicidade ("a única forma"), e não de superioridade ("a melhor forma").
    check: llm
    severity: error
  - id: R-THESIS-06
    statement: A conclusão inevitável é uma crença construída na cabeça de quem assiste. A copy não precisa dizer a frase "essa é a única solução".
    check: llm
    severity: warning
  - id: R-THESIS-07
    statement: O desejo primário da tese é o desejo primário do nicho, nas palavras do nicho. Não é uma paráfrase da dor.
    check: llm
    severity: error
  - id: R-THESIS-08
    statement: >-
      As seções da tese (problema ou oportunidade, função, solução) também não voltam. Se a divisão ficaria problema, função, problema de novo, a primeira "função" é uma conclusão intermediária dentro da construção do problema. A seção de cada trecho é dada pela construção inteira, e não pela frase isolada.
    check: llm
    severity: error
  - id: R-THESIS-09
    statement: >-
      A seção da solução começa onde a solução é explicada (o que é, como funciona, por que é a forma de fazer a função), e não onde ela é só mencionada. Uma menção que apenas gera curiosidade sobre a solução (nome, benefícios, preço, facilidade, "já vou te contar") é um loop dentro da seção em que aparece, e não abre a seção da solução.
    check: llm
    severity: error
  - id: R-THESIS-10
    statement: >-
      Ao analisar uma tese, o que fica em aberto é olhado pela construção da copy, e não por compliance. Entram loops sem pagamento (da tese ou do bloco anterior), promessas que não batem entre blocos (por exemplo, o prazo), afirmações sem prova onde a prova era obrigatória (R-CLAIM-01) e uma prova só sustentando a tese inteira. Não entra julgar se um fato, um estudo ou um número é verdadeiro ou tem fonte, nem se pode ser checado. Isso é do jurídico do cliente, e a análise não pode limitar a criatividade.
    check: llm
    severity: error
used_by: []
sources:
  - "Mapa da ficha (08/10/2026): campos e ligações para a ficha virar objetos, aprovados pelo Derick depois da verificação de colisões"
  - Método próprio
  - "Case-002 (Dr. Demian Borges): ficha da tese e tese aprovada"
  - "VSLs de referência: Programa ACTIVE, Formato Criativo de Conteúdo, Brazilian Mounjaro (LipoGummies)"
---
# Tese de marketing

## Definição

O bloco da VSL que **instala as crenças**. Ele leva o espectador, argumento por argumento, a aceitar duas premissas que, juntas, formam a conclusão inevitável.

Explicar e argumentar também acontecem em outros blocos (na lead, no PBU, na Big Offer). O que faz um trecho ser tese é estar instalando as crenças das duas premissas.

| Peça | Forma | Sustentada por |
| --- | --- | --- |
| Premissa 1 | "Para [desejo primário], eu preciso [mecanismo da função]." | Argumentos do problema e da função |
| Premissa 2 | "A única forma de [mecanismo da função] é através de [mecanismo da solução]." | Argumentos da solução |
| Conclusão inevitável | As duas juntas | (é o resultado, e não uma frase obrigatória) |

## Como reconhecer

1. **Começa quando a primeira crença começa a ser instalada**, quase sempre por um [[031-contact-point|ponto de contato]]: algo que a pessoa aceita sem raciocinar.
   - "Olha, não é novidade pra ninguém que Mounjaro realmente emagrece." (Programa ACTIVE)
   - "Você já ouviu falar que o nosso cérebro é dividido em dois?" (Formato Criativo de Conteúdo)
   - "Todos os dias o nosso corpo entra em contato com toxinas!" (Brazilian Mounjaro)
2. **Termina quando a última crença da premissa 2 está instalada**, ou seja, quando a pessoa já aceita que a única forma é o mecanismo da solução.
3. **O que vem depois é outro bloco:**
   - [[023-product-build-up|PBU]], quando o trecho passa a contar como a solução virou produto (ver a ficha do PBU). Por exemplo, o trecho que começa em "Em seguida, minha irmã começou a procurar esses ingredientes aqui nos Estados Unidos… Mas, ela não encontrou eles nas dosagens e pureza ideal";
   - [[024-big-offer|Big Offer]], quando o produto é apresentado ("eu resolvi criar o curso **Formato Criativo de Conteúdo**").
4. **"Eu desenvolvi/criei o que eu chamo de…"**: se nomeia o **produto**, é Big Offer; se nomeia o **método** ("decidi apelidar esse meu método de Protocolo de Reativação Hormonal"), ainda é tese.
5. **Teste que forma a solução, prova do mecanismo e caminho para virar produto.** Um teste que descobre como a solução precisa ser (os 500 pacientes do ACTIVE, em dois grupos, que mostram que é preciso desinflamar antes) é discovery da solução, dentro da tese, quando é feito ou vivido pelo herói ou narrador. Se a descoberta é só de terceiros (cientistas, uma universidade, uma instituição), contada como pesquisa, ela é construção do argumento, e não discovery story (R-DISC-04). Um teste ou uma demonstração cuja função é provar que o mecanismo funciona é tese, mesmo quando é longo e não segue a estrutura convencional (por exemplo, um experimento ou um reality mostrado do começo ao fim). O teste da solução pronta em pessoas é PBU quando o trecho em que ele está conta como a solução virou produto (por exemplo, as pacientes que o Dr. Demian passa a atender com o protocolo, no trecho em que o protocolo vai virando produto), e não quando o trecho prova o mecanismo. O trecho do teste da Dra. Miller com a irmã ainda prova a teoria: é a última prova da tese.

**As seções da tese não voltam** (R-THESIS-08), do mesmo jeito que os blocos da VSL (R-VSL-03). Começou a função, acabou o problema; começou a solução, acabou a função. Uma seção pode faltar: a função, por exemplo, pode ficar implícita (R-FUNCTIONMECHANISM-05). Por isso a seção de um trecho é dada pela construção inteira:

- O [[032-problem-mechanism|mecanismo do problema]] vai até o **núcleo**, o que a função resolve (R-PROBLEMMECHANISM-04). Elos intermediários, e as ações que respondem a eles, fazem parte dessa construção.
- O [[034-function-mechanism|mecanismo da função]] começa onde se diz a ação que responde ao núcleo (R-FUNCTIONMECHANISM-04).
- O [[035-solution-mechanism|mecanismo da solução]] começa onde se busca ou se explica a forma de fazer essa ação. Mencionar a solução só para gerar curiosidade não abre a seção (R-THESIS-09; ver "Pausa de curiosidade", abaixo).
- Quando a copy usa a solução para mostrar o que precisa acontecer, o trecho é da função; quando explica o que a solução é e por que essa forma é a única, é da solução (R-FUNCTIONMECHANISM-06). Uma menção da solução pode, então, abrir a seção da função.

Por exemplo, no Prosperity, a tese parece ter dois problemas e duas funções: "intenção" e "Frequência da Fé", depois "Onda Beta" e "Onda Theta". Olhando a construção inteira, é uma linha causal só:

| Seção | Começa em | Por quê |
| --- | --- | --- |
| Problema | *"Então, observe o texto a seguir:"* | Vai da intenção da oração até *"o real motivo… é porque, todo esse tempo, seu cérebro esteve operando na Onda Beta."* A Frequência da Fé é um elo intermediário; o núcleo é a Onda Beta |
| Função | *"Logo… Tudo que você precisa fazer é alterar sua frequência cerebral para Onda Theta…"* | A ação que responde ao núcleo |
| Solução | *"Veja bem: Após realizar esse estudo, o Papa e os pesquisadores…"* | A busca pela forma de levar o cérebro da Beta para a Theta (a música, as frequências sonoras) |

Os argumentos continuam numerados na ordem em que aparecem; uma seção pode ter vários argumentos e mais de um ponto de contato.

### Pausa de curiosidade

Às vezes, no meio de uma parte técnica longa, a copy volta a falar da solução que a pessoa veio ver, só para dar uma dose de curiosidade e segurar a atenção, e depois retoma a explicação. É uma construção pouco comum, e não é toda tese que tem.

Essa pausa **não é a seção da solução**, porque não explica o que a solução é nem como ela funciona: só abre um [[003-loop|loop]] (R-THESIS-09). Ela fica dentro da seção em que aparece, e o loop é pago depois, na seção da solução.

Por exemplo, no Programa ACTIVE, depois da explicação técnica do GLP-1 e do GIP, vem *"O segredo está nisso aqui 一 o iogurte. Olha, eu sei o que parece…"*: ativos estudados por universidades, "mais eficaz que o próprio Mounjaro", o nome Iogurte Bariátrico, 4 ingredientes, 12 reais, *"Eu imagino que você esteja ansiosa pra descobrir como fazer a receita… E eu já vou te contar. Mas, antes…"*. Tudo isso é curiosidade, dentro da construção do problema. A tese do ACTIVE fica assim:

| Seção | Começa em | Por quê |
| --- | --- | --- |
| Problema | *"Olha, não é novidade pra ninguém que Mounjaro realmente emagrece."* | Vai do GLP-1 e do GIP, passando pela pausa de curiosidade do iogurte, pelo segundo cérebro e pela Akkermansia, até a disbiose. O núcleo é sequencial: o intestino desregulado → a produção da Akkermansia cai. *"A chave para emagrecer é estimular seu corpo a produzir GLP-1 e GIP"* responde a um elo intermediário |
| Função | (sem seção) | A função existe (desinflamar o intestino → aumentar a produção da Akkermansia), mas fica implícita: a copy vai do núcleo direto para a solução (R-FUNCTIONMECHANISM-05) |
| Solução | *"A boa notícia? Esse 'Iogurte Bariátrico' age justamente aqui."* | Explica o que o iogurte faz (estimula a Akkermansia), passa pelo teste dos 500 pacientes feito pelo narrador (discovery da solução, dentro da tese) e termina no Protocolo de Reativação Hormonal, que é o mecanismo da solução (o iogurte é uma parte dele). O PBU começa em *"Desde que eu criei esse protocolo… Eu comecei a compartilhá-lo em consultorias particulares"* |

**A solução dominante costuma entrar duas vezes:** primeiro como ponto de contato aceito ("Mounjaro emagrece"), depois ressignificada ("Mas, a que custo?"; "eles apenas simulam o hormônio"). É a crença do público sobre a [[028-superstructure-type|superestrutura]] sendo ressignificada, e não quebrada.

## O que a tese deixa em aberto

Numa ficha da tese, esta parte olha para a **construção da copy** (R-THESIS-10):

- loops que a tese ou o bloco anterior abriram e a tese não paga (por exemplo, no Prosperity, o bloco anterior promete "uma oração poderosa", e a tese entrega frequências sonoras);
- promessas que não batem entre blocos (por exemplo, "ainda essa semana" antes da tese e 28 dias no PBU);
- afirmações sem prova onde a prova era obrigatória (R-CLAIM-01);
- uma prova só sustentando a tese inteira (por exemplo, o mesmo estudo do Papa sustentando a causa e a solução).

**Não é compliance.** A análise não julga se um fato, um estudo ou um número é verdadeiro, tem fonte ou pode ser checado. Isso é do jurídico do cliente (marcas grandes, que sabem o que estão fazendo). O objetivo é achar as ideias mais fortes e impactantes, e não limitar a criatividade.

## Relações

- Usa o [[002-primary-desire|desejo primário]] do nicho
- Tem como partes os [[031-contact-point|pontos de contato]] e os [[029-argument|argumentos]], na ordem
- Pode conter histórias: [[021-discovery-story|discovery da solução]], [[020-emotional-story|emotional story of solution]]
- Usa o [[009-unique-mechanism|mecanismo único]]: o do problema (ou da oportunidade), o da função e o da solução
- Reforça ou ressignifica [[008-belief|crenças]] do público
- Vem depois da [[021-discovery-story|Discovery Story]] e antes do [[023-product-build-up|PBU]] ou da [[024-big-offer|Big Offer]]

## Exemplo de instância

```yaml
id: thesis_reset_neural
instance_of: marketing-thesis
primary_desire: pd_acabar_com_as_dores
premise_1: "Para acabar com as dores da fibromialgia, eu preciso fechar os furos do intestino, diminuir as bactérias ruins, remover as toxinas do cérebro e aumentar as bactérias boas."
premise_2: "A única forma de fazer isso é através do Reset Neural: as 4 fases, nessa ordem."
inevitable_conclusion: "Para acabar com as dores da fibromialgia, eu preciso fechar os furos do intestino, diminuir as bactérias ruins, remover as toxinas do cérebro e aumentar as bactérias boas. E a única forma de conseguir isso é através do Reset Neural."
delivery: monologue
contact_points: [cp_cerebro_controla_tudo]
arguments: [arg_a1_sensor_de_dor, arg_a2_dor_real, "..."]
stories: [es_sandra]
mechanism: um_reset_neural
```

Outras três teses, no mesmo formato:

| VSL | Premissa 1 | Premissa 2 |
| --- | --- | --- |
| Programa ACTIVE | Para emagrecer, preciso desinflamar meu intestino e aumentar a produção da Akkermansia | A única forma é o Protocolo de Reativação Hormonal: desinflamar o intestino e depois povoá-lo com o Iogurte Bariátrico e outras receitas probióticas |
| Formato Criativo de Conteúdo | Para crescer, preciso entrar na lista de favoritos do algoritmo, ativando o loop gatilho → rotina → recompensa | A única forma é usar formatos virais validados e repeti-los |
| Brazilian Mounjaro | Para emagrecer, preciso desinflamar as células de gordura e ter uma resistência celular forte | A única forma é estimular o GLP-1 natural com os 3 ingredientes brasileiros |

## Contraexemplos

- **"Eu finalmente consegui criar o que eu chamo de Programa ACTIVE."** Apresenta o produto; é a primeira frase da Big Offer (R-THESIS-02).
- **Uma explicação técnica na lead.** Explica, mas está abrindo loops, e não instalando as premissas; é lead.
- **"Essa é a única solução para você."** A copy não precisa dizer a conclusão (R-THESIS-06).

## Perguntas de competência

- Quais são a premissa 1, a premissa 2 e a conclusão inevitável desta VSL?
- Que crença cada argumento instala, e qual premissa ele sustenta?
- Onde a tese começa (qual ponto de contato) e onde termina?
- Quais crenças do público a tese reforça e quais ressignifica?

## Pendências

- Definir `product-build-up`, `big-offer` e as histórias, que esta ficha já cita.
