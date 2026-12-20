# Ficha-briefing, seções 1.1 e 1.2: Lead, Anúncios e Micro-lead

Peça do método (DerickAI 1.0.50). Uma parte da ficha-briefing (`app/briefing/ficha-briefing` tem as regras gerais): os rótulos da seção, o que a operação decide e as checagens antes de entregar.

## O que a operação decide

**Lead (1.1 e Lead N da 1.2).** Peça antes o banco de dores e sonhos (`app/contexto/banco-de-dores-e-sonhos`) e as regras de lead
(`app/contexto/regras-derick~3`). Se a skill `lead-vsl` está no catálogo, carregue-a e siga o processo dela (a referência dissecada, a
tabela de troca para o nicho); a entrega continua sendo a 1.1 e a Lead N. A lead vende a experiência que a VSL vai entregar, e não o
produto (R-LEAD-02); nunca o preço. Decide a ligação com a Big Idea (executa a Big Idea, ideia própria ou nenhuma: R-BIGIDEA-03), o
gancho, o formato, o speaker, a referência estrutural, o microesqueleto completo, as dores, desejos, benefícios e promessas, as pistas
do mecanismo, as objeções, as provas, os loops e as Fascinations, o que revela, o que retém e a costura para a Storyline.
- **Pistas:** revelar o suficiente para o mecanismo parecer plausível e desejável, e reter o suficiente para existir razão forte para
  assistir; o mecanismo é dito, e não explicado (R-LEAD-03); a lead não revela o que a tese trata como mistério (R-LEAD-04).
- **Modelagem de Lead:** pode modelar quase toda a composição estrutural de uma lead vencedora (macroestrutura, microesqueleto,
  sequência de movimentos, posição de prova e de objeção, loops, formato, construção funcional), preservando a função e adaptando o
  conteúdo. Fecha a 1.1 (a headline e o loop principal).
- **Listas enxutas:** de 4 a 9 dores ou sonhos, os mais fortes e diferentes entre si, e não "o máximo de dores" (onde as regras de lead
  pedem listas longas, vale a lista enxuta).

**Anúncios (Anúncio N).** Na primeira bateria, não é preciso um vencedor próprio: pode-se recombinar componentes que já venceram (o
gancho de A, o corpo de B, o CTA de C, o formato de D), cada um com a função preservada e o conteúdo da campanha. **Ordem:** 1. o
microesqueleto (a construção verbal completa da peça-fonte, com as variáveis entre colchetes, preservando ação, condições, limiares,
circunstâncias e conectores; corpo integral e CTA com microesqueleto); 2. os slots; 3. o conteúdo de cada slot. Nada de "dor + prova +
objeção" sem estrutura. O visual hook separa o reconhecimento do formato do scroll stopper. O speaker pode variar por anúncio. Não
completar ligações ausentes na peça-fonte por inferência: uma ligação nova é `Fonte: criação`. Preferir peças já extraídas.

**Micro-lead.** Um anúncio dentro da VSL. Depende da Lead pronta e dos Ads (ou de referências vencedoras). **Regra preferencial:**
escolher **um** anúncio vencedor e adaptar a construção dele quase integralmente.

### 1.1 Big Idea (rótulos de `modelos/01.1-big-idea`)

- `Núcleo` (de onde vem o elemento-chave: `problem-mechanism`, `solution-mechanism` ou `discovery-story`), `Entidades da Ideia`,
  `Crenças sobre as entidades` (cada crença com o que ela é e, *(só no briefing)*, `· reforçar` ou `· ressignificar`), `Ângulo`,
  `Linha da Ideia` (o posicionamento: "posicionar que…"), `Loop Principal` → `Nome Chiclete`, `Headline`.
- A Big Idea é a ideia principal da campanha (a ideia que a etapa de conceito aprova): **elemento-chave +
  ângulo = posicionamento**. Uma por VSL (R-BIGIDEA-01). Nasce de um elemento do MP, do MS ou de uma discovery, sempre ligado ao
  mecanismo (R-BIGIDEA-02, R-BIGIDEA-04); se o conceito aprovado não tem esse elemento, é pendência da etapa de conceito.
- Na operação Tese, a Big Idea entra só como referência, na 3.3 (`Big Idea na tese`). A 1.1 fecha na operação Lead, com a headline e
  o loop principal. A diretriz da 1.1 diz onde ela é executada (nome chiclete, headline, ganchos, fascinations, micro-lead, leads,
  partes da história e da tese) e onde não precisa ser (R-BIGIDEA-03).

### 1.2 Leads *(rótulos só no briefing; a ficha de extração guarda isso nas frases do arquivo do bloco)*

```
### 1.2. Leads:
- ### Micro-lead:
	- **Anúncio-fonte:** [nome (id)] · [por que este, e não outro]
	- **Estrutura preservada:** […]
	- **Elementos substituídos:** [elemento da fonte → elemento da campanha]
	- **Formato, ângulo e tópico:** […] (o tópico é do mundo do avatar, R-ML-01)
	- **O que abre:** [o loop] · pago em: [seção]
	- **O que entrega à lead:** […]
	- ##### Diretriz de escrita
- ### Lead 1:
	- **Estrutura:** Família: [nome] · `[id]`; Fases: 1. [fase] · `[id]` … (os da lead-fonte, quando o repertório tem) · Fonte: …
	- **Consciência de entrada:** […]
	- **Ligação com a Big Idea:** [executa a Big Idea | ideia própria: ângulo e tópico próprios | nenhuma]
	- **Nome Chiclete:** [o nome, e os outros nomes que a lead usa para o mesmo mecanismo | não usa]
	- **Headline:** […]
	- **Gancho:** Copy hook: […] · Visual hook: [reconhecimento do formato | scroll stopper | Não se aplica] · Screen hook: […]
	- **Formato:** […]
	- **Speaker:** […]
	- **Microesqueleto:**
		- Modelo: "[a construção verbal da lead-fonte, com as variáveis entre colchetes]"
		- Preenchido: [o mesmo esqueleto, com o conteúdo desta campanha em cada variável]
		- Fonte: …
	- **Dores:** / **Desejos:** / **Benefícios:** / **Promessas:** […]
	- **Pistas do mecanismo:** [as prévias: o que é dito, sem explicar]
	- **Objeções:** / **Provas:** […]
	- **Loops e fascinations:** [o loop ou a fascination] · pago em: [seção]
	- **Revela:** / **Retém:** […]
	- **Ponto de chegada:** […]
	- ##### Diretriz de escrita
- ### Anúncio 1:
	- **Formato:** [o do gancho e o do corpo, quando mudam] / **Speaker:** / **Ligação com a Big Idea:** / **Ângulo:**
	- **Gancho:** Copy hook · Visual hook (reconhecimento do formato e scroll stopper, separados) · Screen hook
	- **Benefício real do gancho:** [o resultado que a pessoa quer, dito ou implícito]
	- **Tópico do gancho:** [o assunto, o objeto, a notícia ou a solução explorada]
	- **Microesqueleto do gancho:** / **Microesqueleto do corpo:** (inteiro) / **CTA:** cada um com Modelo "…" → Preenchido […]
	- **Slots do corpo:** [função → conteúdo escolhido]
	- **Dores, benefícios e promessas:** / **Pistas do mecanismo:** / **Provas:** / **Objeções:**
	- ##### Diretriz de escrita (com a matriz elemento → fonte → preservado)
```

- **Lead** (017): vende o vídeo, e não o produto (R-LEAD-02); nunca o preço (R-LEAD-01); só prévias, o mecanismo é dito e não
  explicado (R-LEAD-03); não revela o que a tese trata como mistério (R-LEAD-04); todo loop aberto é pago (R-LEAD-05).
- **Micro-lead** (018): um anúncio dentro da VSL; só abre, não explica, não vende o produto (R-ML-02 a R-ML-05).
- **Anúncio:** primeiro o microesqueleto (a construção verbal completa da peça-fonte, com as variáveis entre colchetes, preservando
  ação, condições, limiares, circunstâncias e conectores), depois os slots, depois o conteúdo. Cada componente pode vir de uma fonte.
- Fora da tese, o que a copy declara é declaração (`statement`, 064), e não afirmação (R-CLAIM-07).
- Os anúncios ficam na 1.2 enquanto a ficha dos anúncios não tem modelo próprio.

## Checagens antes de entregar

- **A lead não diz o que a tese guarda** (R-LEAD-03, R-LEAD-04, R-LOOP-03). Procure na lead as palavras que a tese revela (o órgão, o
  nome chiclete, as fases). Errado: "…um veneno que nasce num lugar que nenhum médico olhou em você. O seu intestino. Eu chamo ele de
  [nome chiclete]." Certo: "Há um vazamento tóxico acontecendo agora no seu organismo." e "4 ajustes simples que você pode fazer ainda
  hoje na sua casa", no lugar das 4 fases.
- **Todo loop aberto tem onde é pago** (R-LOOP-01, R-LEAD-05): a lista "loop → pago em" está completa.
- **O contraste da lead é o paradoxo que a própria VSL construiu** (R-BIGIDEA-03). Errado: "Por que duas barbearias na mesma rua… uma
  lota a agenda… e a outra não recebe uma mensagem?" Certo: o paradoxo da própria campanha ("um negócio pequeno, com menos de mil
  seguidores… vive com a agenda lotada… enquanto um perfil com 1 milhão de seguidores…").
- **As dores vêm do banco de dores e sonhos** e não repetem as do bloco vizinho.
- **Superestrutura** (nas Crenças da 1.1) é só a entidade que o público **deste nicho** liga ao problema, ao desejo ou à solução (o
  médico famoso, a igreja, um programa de TV, uma figura pública com o problema). O YouTube, o Instagram e o Google não são
  superestrutura numa VSL de dor; numa de renda extra, o YouTube pode ser (é um jeito conhecido de ganhar dinheiro). Se o público não
  liga, é fonte de pesquisa ou cultura geral. A superestrutura pode ser negativa (vilã): em renda extra, a bet; em saúde, a indústria
  farmacêutica (028-superstructure-type). Um remédio que só alivia é solução comum; solução dominante é só o mais popular.

## Para consultar quando a decisão depender

- Conceitos: `conceitos/026-big-idea`, `017-lead`, `018-microlead`, `027-sticky-name`, `064-statement`.
- Exemplos do padrão (formato antigo, em revisão): `app/exemplos/lead-vsl/leads-case002-especialista` e `app/exemplos/lead-vsl/lead-brazilian-mounjaro`.
