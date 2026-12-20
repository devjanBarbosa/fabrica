# Alinhamento da escrever-anuncios 1.1.0 com a ontologia

A 1.1.0 é a 1.0.0 com os ajustes abaixo. O processo canônico continua o mesmo: dissecar a VSL, ler ou minerar os anúncios do nicho,
variáveis fixas (100%) e de controle (60% ou mais), orgânico do Instagram, cruzamento orgânico × pago, metade do lote em recombinação
do pago e metade com uma variável do orgânico. Os dois portões e as perguntas ao usuário também são os mesmos. Só mudou o que
contrariava a ontologia atual do método, mais alguns acréscimos pequenos.

Os nomes das regras são os da ontologia: o arquivo do conceito (por exemplo, `017-lead`) e o id da regra (por exemplo, `R-LEAD-03`).
Os conceitos que a skill pede ao servidor com `consultar_metodo('conceitos/<arquivo>')` trazem a definição e as regras atuais.
Quando uma referência antiga desta pasta e a ontologia dizem coisas diferentes, vale a ontologia. No texto das referências, cada
trecho ajustado está marcado com "(1.1.0)" ou "(ontologia, 1.1.0)".

## 0. A fusão com o processo combinando (B5)

Na 1.1.0 final, o `SKILL.md` foi reescrito para funcionar como o processo de escrever anúncios combinando elementos (e a dissecação
de anúncios a partir dos links da biblioteca, que o alimenta), com as ferramentas do app. Os ajustes de ontologia das seções 1 e 2
continuam valendo e estão no novo `SKILL.md`.

| O que mudou | O que era (1.0.0) | O que ficou (1.1.0) | De onde veio |
| --- | --- | --- | --- |
| A contagem | FIXA = 100% e CONTROLE ≥60% **dos anúncios** | FIXA = 100% e CONTROLE ≥60% **das operações** (operação = o anunciante), com n/N e o número de operações, e a advertência "repetição mede aposta, nunca resultado" | processo combinando |
| A fonte do pago | busca no nicho quando não havia anúncio indexado | os **links da biblioteca** do usuário (`coletar_anuncios_lote`, ou `coletar_anuncios_meta` por link); a busca por palavra-chave só se o usuário pedir | dissecação pelos links |
| O processamento | tudo de uma vez | **levas de até 5 anúncios**, a dissecação de cada leva entregue e a pergunta "Quer que eu processe mais 5?" | dissecação pelos links |
| A análise visual | prompt livre | o pedido visual fixo (abertura, estrutura visual, spokesperson, texto na tela, legenda, linha do tempo) no `foco` de `iniciar_analise_audiovisual`, ou `analisar_anuncio_repertorio`; a fala só da transcrição | dissecação pelos links |
| Regras da fala | parte delas | fala suspeita não é evidência; números, preços e nomes suspeitos vão ao usuário; nunca inventar; vídeo diferente = peça distinta; duplicata ≥93%; texto do feed é metadado | dissecação pelos links |
| As variáveis | rótulos dos 8 trabalhos | a tabela "variável → rótulo e chave da ficha do anúncio" | contrato do lote de anúncios |
| A VSL de destino | só a copy | a copy **ou** o mínimo (nicho, nome chiclete ou "sem nome", promessa central); `preparar_vsl` quando é vídeo | processo combinando |
| Sem orgânico | o checklist exigia 50/50 | declara e pergunta "Sigo só com a metade do pago?"; aceito, o lote sai todo do pago, `estado: "parcial"` | processo combinando |
| Regras de escrita | Leis 1 a 63 (leitura obrigatória de 32 KB) | 15 regras no próprio `SKILL.md`: as 9 do processo combinando (fala de 10 a 15 palavras, sem fragmento-eco nem trailer, partitura, vocabulário do espectador, ignorância presumida, beneficiário, tópico dito, clonagem, números com unidade de tempo e conta que fecha), mais as do guia de estilo que servem ao anúncio (mini-cena, promessa com duas soluções comuns negadas, entrar direto, sem bordão, sem atenuar, CAIXA ALTA no contraste) e as correções K38, K41, K43 e K46 | processo combinando; guia de estilo G-01, G-03, G-04, G-08, G-12, G-15, G-16, G-17, G-22; correções do CASE-002 |
| A medição | `medir_escrita` | a mesma ferramenta, com a régua da skill conferida à mão (mediana acima de 15 e linhas acima de 28 palavras, que o veredito da ferramenta não reprova) | processo combinando |
| A entrega | relatório dos portões | o relatório também traz a autoauditoria (violação → regra → correção); a peça diz o nome chiclete usado e se executa a big idea | processo combinando; contrato do lote |
| As fontes por nicho | — | em saúde, beleza e relacionamento, anúncios e VSLs desses nichos; em renda extra, minerar renda extra é obrigatório | correção K22 (Derick, 14/10/2026) |
| O reaproveitamento | — | antes de transcrever ou dissecar, conferir o que já existe | correção K53 |
| A leitura obrigatória | ~115 KB (método de escrita, análise, orgânico, nome chiclete, adaptação) | só o `SKILL.md` e o contrato de saída (~27 KB) e a peça `conceitos/026-big-idea`; o resto é consultado no passo | regra de peso da 1.0.50 |
| As ferramentas no manifest | 11 | as 11 + `consultar_metodo` como obrigatórias e as da coleta, mídia e VSL como opcionais (`coletar_anuncios_lote`, `coletar_anuncios_meta`, `buscar_anuncios_meta`, `inspecionar_funil`, `baixar_video`, `consultar_hospedagem_video`, `transcrever_video`, `anexar_funil`, `indexar_anuncios`, `analisar_anuncio_repertorio`, `iniciar_analise_audiovisual`, `consultar_analise_audiovisual`, `preparar_vsl`, `ler_resultado_ferramenta`), para não sumirem quando o app registra só as ferramentas da skill | ponto de quebra Q03 |
| Nomes de terceiros | exemplos com nomes de operações e de especialistas; uma dissecação de VSL de terceiro | o modelo da matriz com "Operação X, Y, Z"; os nomes de especialistas e domínios das referências que ficaram, trocados; saíram do pacote o exemplo de dissecação, a visão, o glossário, a genealogia, os contratos dos blocos, a teoria e a criação de nomes chiclete, a referência de ganchos e headlines, o método de DX e a cópia da skill de origem (estão íntegros na 1.0.0) | regra da 1.0.50 (nada de clientes e terceiros no pacote) |

**O nome chiclete e as pistas** (decisão do Derick, 14/10/2026): o mecanismo é chamado também por pistas, e não só pelo nome repetido; o nome, quando entra, vem colado ao que ele é, uma ou duas vezes por peça (guia de estilo G-11). Isso substitui o "tamborilar" da Lei 56 (d) nos anúncios.

**Os itens 1.10, 1.11 e 1.12 abaixo** descrevem ajustes feitos em referências que depois saíram do pacote (glossário, contratos dos
blocos, teoria do nome chiclete, ganchos e headlines). Ficam registrados porque as regras que eles apontam continuam valendo pela
ontologia (pedida ao servidor) e pelo `SKILL.md`.

## 1. Os ajustes

### 1.1 Lei 54: o nome chiclete deixa de ser obrigatório

- **Onde:** `referencias/metodo-de-escrita.md`, Lei 54; no app, `auditar_lead` (só com o recurso das skills alinhadas ligado).
- **O que era (regra antiga):** "nome chiclete é obrigatório em toda VSL nossa, sem exceção; ele entra nos primeiros 30% da lead".
- **O que ficou:** o nome chiclete é frequente, e não obrigatório. Quando a VSL tem um nome aprovado, ele é usado sempre com a mesma
  grafia e costuma entrar cedo na lead (os 30% são referência, e não exigência). Quando não tem, a lead faz a prévia do mecanismo da
  solução sem ele, e ninguém inventa um nome só para cumprir regra. No app, a falta do nome nos primeiros 30% vira aviso ("a lead
  não tem o nome chiclete nos primeiros 30%: tudo bem, a ontologia permite"), e não reprovação.
- **A regra:** `017-lead`, relação `sticky_name`, cardinalidade 0..n, grupo "frequente" (os obrigatórios da lead são o gancho, a
  promessa do vídeo, a inviabilização das soluções comuns, a prévia do mecanismo da solução e os qualificadores); `001-ad`, relação
  `sticky_name` 0..n; `026-big-idea`, R-BIGIDEA-03 (o nome chiclete é uma das execuções possíveis da big idea, e nem toda peça
  precisa vir dela); `027-sticky-name`, R-STICKYNAME-09 (grafia fixa).
- **Efeito no anúncio:** uma VSL de emagrecimento que fala de "uma receita de 3 ingredientes que as japonesas tomam antes do café"
  sem batizar a receita. Na 1.0.0, a skill travava ou inventava um nome para a receita. Na 1.1.0, a peça diz "existe uma receita
  de 3 ingredientes que as mulheres japonesas tomam antes do café da manhã… e no vídeo abaixo eu te mostro qual é", grava
  `nome_chiclete: ""` e segue.

### 1.2 O nome chiclete em cada peça do lote

- **Onde:** `SKILL.md`, regras de escrita de cada peça e checklist (na 1.0.0: "nome chiclete da VSL presente" e "nome chiclete da
  VSL em toda peça").
- **O que era:** o nome chiclete da VSL em todas as peças.
- **O que ficou:** a decisão segue a mesma lógica das variáveis do método. Se dizer o nome chiclete é variável fixa do pago do nicho
  (100% dos anúncios), ele vai em todas as peças (regra b da composição); se é variável de controle, vai nas peças que levam essa
  controle; fora disso, a peça escolhe, e a matriz declara. Sem nome, `nome_chiclete: ""` e prévia do mecanismo.
- **A regra:** `001-ad`, `sticky_name` 0..n; `026-big-idea`, R-BIGIDEA-03; `027-sticky-name`, R-STICKYNAME-09.
- **Efeito no anúncio:** no pago do nicho, 7 de 10 anúncios dizem o nome chiclete da própria VSL (controle, 70%). No lote, o nome
  entra nas peças que levam essa controle; as outras podem abrir pelo tópico ("essa canetinha emagrecedora…") e fazer a prévia do
  mecanismo sem o nome. O contrato de saída não mudou.

### 1.3 F1: qual nome é o nome chiclete, e a big idea

- **Onde:** `SKILL.md`, F1; `referencias/operacoes/nome-chiclete.md` (nota no topo, a classe "Mecanismo da Função", regras 1 e 6,
  passo 7); `referencias/operacoes/teoria-do-nome-chiclete.md` (nota no topo).
- **O que era:** "extrair o nome chiclete da VSL — é ele que vai nos anúncios"; a referência dizia que o nome é obrigatório, contava
  o "chiclete do Mecanismo da Função" (Hormônio do Emagrecimento, Enzima Endurecedora) como nome chiclete e usava "2 a 4 palavras"
  como teste.
- **O que ficou:** extrair o nome chiclete quando a VSL tem um. Nome chiclete é o que batiza o mecanismo do problema, o da solução ou o
  da oportunidade; o nome da função e o nome do produto não são nome chiclete. Se a dissecação traz a big idea, a skill registra, e
  cada peça declara na matriz se a executa ou não. O número de palavras não decide se um nome é bom. A pergunta ao usuário (qual
  nome, quando há mais de um) é a mesma.
- **A regra:** `027-sticky-name`, definição e R-STICKYNAME-01; `034-function-mechanism`, R-FUNCTIONMECHANISM-03 ("a função não
  recebe nome chiclete"); `027-sticky-name` v0.6.0 (saiu a regra das duas palavras; vale R-STICKYNAME-13, cada palavra trabalha);
  `001-ad`, relação `big_idea` 0..1; R-BIGIDEA-03.
- **Efeito no anúncio:** se a VSL batiza o mecanismo da solução de "Iogurte Bariátrico" e a função de "Hormônio do Emagrecimento",
  só o primeiro é candidato a nome chiclete dos anúncios. "Hormônio do Emagrecimento" pode aparecer no corpo, mas não conta como o
  nome chiclete na matriz.

### 1.4 LEI MÁXIMA: o que é "produto" e o que é o "vídeo gratuito"

- **Onde:** `SKILL.md`, logo abaixo da LEI MÁXIMA, e o checklist.
- **O que era:** "zero menção a produto, preço ou compra; CTA sempre para a aula/vídeo gratuito".
- **O que ficou:** a lei é a mesma. Acrescentou-se como lê-la: produto inclui o nome e a forma em que ele é vendido (fórmula, goma,
  cápsula, gotas, sérum, creme, curso, aplicativo, kit); o que a pessoa faz em casa (receita, chá, truque) não é produto; o "vídeo
  gratuito" é o conteúdo da VSL, seja aula, apresentação ou entrevista.
- **A regra:** `001-ad`, definição e R-AD-01 ("vende a visualização da VSL, e não o produto"); a lista de formas de produto vem de
  `027-sticky-name`, R-STICKYNAME-01 (veto V1, parte a).
- **Efeito no anúncio:** "essa goma que derrete gordura" reprova no portão (fala da forma do produto); "uma receita caseira de 3
  ingredientes" passa.

### 1.5 Congruência com a VSL (acréscimo ao checklist)

- **Onde:** `SKILL.md`, checklist.
- **O que era:** não havia essa conferência.
- **O que ficou:** toda promessa de conteúdo da peça tem entrega na VSL, e o benefício que a peça promete aparece no fechamento da
  VSL. O que faltar vai na nota final, sem mexer na VSL.
- **A regra:** `001-ad`, R-AD-02 ("o anúncio não contradiz a VSL; toda promessa de conteúdo tem entrega na VSL"); `025-close`,
  R-CLOSE-04 ("o fechamento cobre os benefícios que os criativos prometeram").
- **Efeito no anúncio:** uma peça recombinada que promete "o horário certo de tomar" numa VSL que nunca fala de horário fica
  apontada na nota final, para o usuário decidir.

### 1.6 Lições de escrita do método (acréscimo)

- **Onde:** `SKILL.md`, "Regras de escrita" (itens 4, 11, 12 e 15).
- **O que era:** não estavam na skill.
- **O que ficou:** cinco lições: dor, desejo e crença na voz do público; nunca copiar a atenuação do anúncio-fonte; as soluções
  negadas são as do nicho; entidades viram nome de categoria depois da primeira menção; coisa real se troca por coisa real.
- **A regra:** não são regras da ontologia. São as lições de escrita do Derick dos testes de 10 a 13/10/2026, que valem para toda
  escrita do método; a dor e o desejo na voz do público já eram a Lei 55.
- **Efeito no anúncio:** o anúncio-fonte diz "dieta nem sempre é a melhor maneira de emagrecer"; a peça diz "dieta e academia são as
  PIORES coisas que você poderia fazer pra emagrecer depois dos 40". Depois de citar o Mounjaro uma vez, a peça diz "a caneta".

### 1.7 Lei 9: o nome de produto e o nome da função

- **Onde:** `referencias/metodo-de-escrita.md`, Lei 9.
- **O que era:** "o nome chiclete do mecanismo/produto nunca ganha sinônimo", com o exemplo "resistência celular".
- **O que ficou:** a regra continua (nenhum desses nomes ganha sinônimo inventado), com a nota de que o nome chiclete batiza o
  mecanismo, e não o produto, e de que "resistência celular" é o nome da função, que não é nome chiclete.
- **A regra:** `027-sticky-name`, distinção com `product` e R-STICKYNAME-01; R-FUNCTIONMECHANISM-03; R-STICKYNAME-09.
- **Efeito no anúncio:** nenhum no comportamento; a matriz não registra o nome da função como nome chiclete.

### 1.8 Leis 19, 57 e 61: quando não há nome chiclete

- **Onde:** `referencias/metodo-de-escrita.md`, Leis 19, 57 e 61.
- **O que era:** as três supunham que o nome chiclete existe ("cinco degraus: nome chiclete → …"; "menciona-se o nome chiclete sem
  explicar"; "credencial amarrada ao chiclete").
- **O que ficou:** valem quando há nome chiclete. Sem ele: a escada começa no nome do mecanismo (19); a prévia do mecanismo é dita e
  não explicada (57); a credencial se amarra pelo nome ao mecanismo ou ao método (61).
- **A regra:** `017-lead`, `sticky_name` 0..n; R-LEAD-03 ("só prévias; o mecanismo é dito, e não explicado").
- **Efeito no anúncio:** sem nome chiclete, a Lei 57 continua mandando: "um ingrediente que você já tem na cozinha faz o seu corpo
  voltar a queimar gordura", sem dizer qual nem como.

### 1.9 Lei 56 (d): os outros rótulos da VSL e as entidades

- **Onde:** `referencias/metodo-de-escrita.md`, Lei 56 (d).
- **O que era:** repetir o nome chiclete e os nomes-âncora verbatim; "variação elegante é vício de escritor".
- **O que ficou:** igual, com duas notas: os outros rótulos que a própria VSL já usa para o mesmo referente não são variação
  elegante (o vício é o sinônimo inventado), e as entidades que não são o mecanismo (uma caneta, um remédio famoso) viram nome de
  categoria depois da primeira menção.
- **A regra:** `027-sticky-name`, propriedade `other_labels` ("os outros rótulos que a copy usa para o mesmo referente");
  R-STICKYNAME-09; a lição de escrita das entidades (1.6).
- **Efeito no anúncio:** se a VSL chama a solução de "Mounjaro Brasileiro" e também de "receita brasileira", a peça pode usar os
  dois; não pode inventar "fórmula carioca".

### 1.10 Lei 34: onde a Big Offer começa

- **Onde:** `referencias/metodo-de-escrita.md`, Lei 34; `referencias/conhecimento/30-glossario-conceitos-tecnicas.md`, Big Offer;
  `referencias/conhecimento/contratos-dos-blocos.md`, Big Offer e Close.
- **O que era:** "nomeou, virou oferta" (absoluto); a Big Offer em 9 passos; o Close em dois eixos.
- **O que ficou:** o nome do produto dito pela primeira vez é um indicador forte, e não absoluto, do começo da Big Offer; a Big Offer
  comunica as 11 partes da oferta, e os 9 passos são uma ordem possível; os dois eixos do Close cabem nas cinco funções do fechamento.
- **A regra:** `022-marketing-thesis`, R-THESIS-02 ("na maioria das vezes já é Big Offer, com algumas exceções"); `024-big-offer`,
  R-BIGOFFER-04; `025-close`, definição e R-CLOSE-06.
- **Efeito no anúncio:** nenhum direto (o anúncio não fala do produto). Só a leitura da VSL na F1 fica alinhada.

### 1.11 Glossário: big idea, nome chiclete, Conclusão Inevitável, headline, lead e provas

- **Onde:** `referencias/conhecimento/30-glossario-conceitos-tecnicas.md`.
- **O que era e o que ficou:**
  - **Big Idea:** era "contexto que liga a demanda massiva ao nome chiclete, por um formato e uma narrativa, resumido num gancho".
    Ficou a definição da ontologia (elemento-chave do mecanismo ou da história + ângulo = posicionamento; uma por VSL; não precisa
    ser dita; executada ou não por cada peça). A definição antiga fica como a forma de executar a ideia num conteúdo.
  - **Nome chiclete:** era "curioso, familiar e autoexplicativo". Ficou "curto, memorável e curioso", do mecanismo do problema, da
    solução ou da oportunidade, e nunca da função nem do produto.
  - **Conclusão Inevitável:** a linha que deixava pôr o nome chiclete na Conclusão Inevitável ficou riscada.
  - **Headline:** ganhou a nota de que é o título da página, fora do vídeo, e não automaticamente o texto na tela do anúncio.
  - **Lead:** "apresentar o mecanismo pelo nome chiclete" ficou "quando a VSL tem"; o obrigatório é a prévia do mecanismo.
  - **Prova:** nota de que fora da tese o que a copy diz é "declaração"; analogia e metáfora são tipos separados; acrescentados o
    autoteste e a escala social.
- **A regra:** `026-big-idea` (definição, R-BIGIDEA-01, 02 e 03); `027-sticky-name` (definição, R-STICKYNAME-01 e 14);
  modelo da ficha `conclusao-inevitavel`, regra 1, e `009-unique-mechanism` (o nome chiclete não substitui a explicação);
  `006-headline` (definição, R-HL-01, R-HL-02) e `007-hook`, R-HOOK-03; `017-lead`; `002-proof`, `064-statement` e
  `030-proof-type` (R-PROOF-02; os tipos autoteste e escala social).
- **Efeito no anúncio:** o corpo pode usar o autoteste como prova ("você já fez dieta e não emagreceu? essa é a maior prova de que o
  problema não é você"); o texto na tela é tratado como screen hook, e não como headline; e uma peça pode não executar a big idea,
  desde que a matriz diga.

### 1.12 As outras referências

- `referencias/operacoes/fascinations-ganchos-headlines.md`: "headline exige nome chiclete" ficou "só quando a VSL vai ter nome
  chiclete" (`006-headline`, R-HL-01 e R-HL-04; `017-lead` e `001-ad`, 0..n); o gancho textual ganhou a nota do screen hook
  (R-HOOK-03); a classe "Função" ganhou a nota de R-FUNCTIONMECHANISM-03; o slot do nome chiclete na anatomia da headline e o item do
  checklist ficaram condicionais.
- `referencias/conhecimento/00-visao.md`: "todo mecanismo da solução recebe um nome chiclete" ganhou a nota "na maioria das VSLs, e
  não em todas" (`017-lead`, 0..n).
- `referencias/conhecimento/contratos-dos-blocos.md`: no contrato da lead, o nome chiclete ficou condicional (`017-lead`).
- `referencias/operacoes/analise-de-anuncios.md`: o trabalho #4 ("associar a ideia a um mecanismo, critério ou fato") volta a dizer
  "ligado ao conteúdo da VSL (nome chiclete/mecanismo)", como no documento de origem `referencias/metodo-analise-anuncios.md`
  (`001-ad`: o corpo dá a prévia do mecanismo).
- `ADAPTACAO-LOCAL.md`: a versão, o nome chiclete condicional e a seção "Alinhamento com a ontologia".
- **Efeito no anúncio:** o trabalho #4 é cumprido pela prévia do mecanismo quando a VSL não tem nome chiclete.

### 1.13 Nomes de fornecedores (regra do app, e não da ontologia)

- **Onde:** `referencias/operacoes/analise-de-anuncios.md` (3 trechos), `referencias/operacoes/conteudo-organico.md` (1),
  `referencias/operacoes/spy-funis.md` (4); a cópia da skill de origem, que também tinha um, saiu do pacote.
- **O que ficou:** os nomes dos serviços de transcrição, de análise de vídeo, de mineração e de tráfego deram lugar a termos neutros
  ("a transcrição", "a análise de vídeo do app", "um serviço de estimativa de tráfego"). A cópia byte a byte da origem continua na
  pasta da 1.0.0.
- **Efeito no anúncio:** nenhum.

## 2. O que foi conferido e ficou como está

- **LEI ZERO** (compliance irrelevante): alinhada ao método (nada de compliance; `022-marketing-thesis`, R-THESIS-10).
- **LEI MÁXIMA**: alinhada a `001-ad`, R-AD-01; o "vertical nativo" é escolha de execução desta skill, que escreve anúncios em vídeo
  (`001-ad` aceita vídeo e imagem).
- **Leis 1 a 8, 10 a 18, 20 a 33, 35 a 53, 55, 58, 59, 62 e 63**: não contrariam a ontologia. A Lei 55 já é a lição "dor e desejo na voz
  do público". A Lei 35 (fechamento em 6 ondas) é uma ordem de execução, que o `025-close` deixa para a skill (R-CLOSE-06).
- **Lei 56 (c)** ("precisão sempre real") convive com a LEI ZERO pela nota única `validar/recast` no fim do lote
  (`009-unique-mechanism`, R-MECHANISM-04: o estudo ou o número citado como real precisa existir).
- **Lei 60** ("a story tem uma descoberta só"): veio da story de renda extra. A ontologia aceita a descoberta do problema e a da
  solução na mesma VSL (`021-discovery-story`, R-DISC-03). Não afeta o anúncio; ficou como está, como dúvida para o Derick.
- **Processo F0 a F6**, portões, régua de 100% e 60%, composição 50/50, CTA do pago, uma variável do orgânico por peça: sem mudança.
- **Glossário, micro-lead** ("0:30 a 1:30"): a própria ontologia traz dois números (`017-lead`, pendências: 30 a 90 segundos;
  `018-microlead`: 1 a 2 minutos). Ficou como está.
- **Visão, catálogo de teses (T1 a T4) e "questão dominante"**: os tipos de tese não existem na ontologia; fora do anúncio, não foi mexido.
- **Contrato de saída** (`schemas/saida.schema.json`): sem mudança; `nome_chiclete` aceita texto vazio.
- **Exemplos com nomes de operações e a dissecação de exemplo** (`referencias/exemplos/`): já estavam na 1.0.0; ficaram como estão.

## 3. As decisões do Derick (14/10/2026, itens 10 a 15 da página "Decisões da 1.0.50")

Valem acima do que a 1.1.0 fazia até aqui (fonte: `system/releases/derickai-1.0.50/analise/decisoes-respostas-derick.md`).

- **D10. Nome chiclete em cada anúncio (B):** pela regra das variáveis (fixa → todas as peças; controle → as peças que a levam; as outras fazem a prévia). Já era assim no `SKILL.md`, F6; nada mudou.
- **D11. Sem links do usuário (B):** "Tem a skill pra minerar, uai, tem que procurar. Não é pra mudar isso." Desfaz a linha "A fonte do pago" da seção 0: sem links e sem anúncios do nicho no repertório, a skill minera no nicho por conta própria, como na 1.0.0 (`referencias/operacoes/spy-funis.md` com `buscar_anuncios_meta`, e `coletar_anuncios_lote` para coletar as páginas achadas), com a régua de mais de 10 anúncios e o portão de escolha. Os links, quando vêm, continuam sendo a fonte. Onde: `SKILL.md`, F0 (item 3) e F2 (passo 2).
- **D12. Levas de 5 (A):** fica como está (F2, passo 4).
- **D13. Lei 60 (A):** "uma descoberta só" vale só para a story de renda extra; nos outros nichos vale a R-DISC-03 (descoberta do problema e da solução na mesma VSL). Onde: `referencias/metodo-de-escrita.md`, Lei 60. Fecha a dúvida da seção 2.
- **D14. Nome chiclete depois dos 30% da lead:** "Não é necessário. Geralmente tem, mas não precisa. Se as VSLs principais do nicho não têm, então não precisa." **Nem aviso:** o nome na lead segue o que as VSLs principais do nicho fazem. Desfaz o aviso da 1.1 (seção 1). Onde: `referencias/metodo-de-escrita.md`, Lei 54; `referencias/operacoes/nome-chiclete.md`, item 6; no app, `client/escrita_ads.py` (`auditar_lead`): com `skills_alinhadas` ligado, o veredito do nome chiclete é sempre "ok", com a posição medida só como dado (campo `nota`), sem `aviso`; desligado, igual à 1.0.49 (`tests/test_escrita_ads_lei54.py`).
- **D15. Outros rótulos da VSL:** "Isso aí a gente tem definido que é prévia do mecanismo da solução. Olha os conceitos e entidades que validamos no lab." Os outros nomes que a copy dá ao mecanismo ("receita brasileira" ao lado do nome chiclete) são prévia do mecanismo da solução, o loop do tipo solução (`017-lead`, `003-loop`), e seguem esse conceito: dizem o que a coisa é ou faz sem explicar, e não contam como o nome chiclete na matriz. Onde: `SKILL.md`, F6 ("O nome chiclete em cada peça"); `referencias/metodo-de-escrita.md`, Lei 56 (d). Ajusta a 1.9 (seção 1).
