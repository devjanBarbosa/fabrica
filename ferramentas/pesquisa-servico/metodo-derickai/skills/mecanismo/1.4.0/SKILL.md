---
name: mecanismo
summary: Formula e compara o mecanismo (problema ou oportunidade, função e solução) por engenharia reversa a partir das categorias de solução e por combinação, com uma cadeia simples, o público escolhido, sete critérios e seis a oito propostas para decisão do usuário.
description: Use para formular, comparar, escolher ou refinar o mecanismo de uma campanha (Mecanismo do Problema ou da Oportunidade, Mecanismo da Função e Mecanismo da Solução), inclusive partindo de MP, MS ou produto incompleto. Recupera o público prioritário da pesquisa. Não escreve VSL, Big Idea ou nome chiclete.
version: 1.4.0
tools:
  - listar_arquivos
  - ler_arquivo
  - buscar_web
  - buscar_artefatos
  - consultar_google_trends
  - listar_tendencias_google
  - consultar_repertorio
  - ler_do_repertorio
  - consultar_metodo
  - salvar_artefato
  - salvar_resultado_estruturado
  - atualizar_tarefa
---
# Skill 7 — Mecanismo

O identificador de execução permanece `mecanismo`. Pacotes antigos o chamam de Skill06; anúncios é Skill6. Resolver dependências por nome/capacidade, não pela numeração antiga.

## 0. Regras do método nesta versão — leia antes de tudo

O mecanismo foi uma das etapas corrigidas numa campanha de saúde de referência: três causas paralelas no lugar de uma, e uma solução que ninguém faz em casa. 29% das correções daquela campanha cobravam algo que já estava escrito (47% contando o que já tinha sido dito na conversa). Por isso:

1. Leia inteiros os recursos obrigatórios (seção 3) e peça ao servidor as peças do método com `consultar_metodo` (seção 3). As definições delas prevalecem sobre qualquer heurística desta skill.
2. Passe as peças, estas regras e o molde do usuário para todo subagente que usar.
3. Antes de mostrar qualquer resultado, rode a conferência da seção 5.

Em conflito, vale: decisão explícita do usuário nesta campanha > o método (as peças `conceitos/…` e as referências desta skill) > esta skill.

### As regras do mecanismo (valem para toda proposta)

- **A cadeia é simples:** **um tópico central → uma causa (o núcleo do Mecanismo do Problema) → a função (uma ação para cada elo da causa, em sequência lógica) → a solução (cada etapa ou componente realiza uma ação da função).** Uma causa, uma ação (ou uma sequência de ações para uma causa sequencial), uma solução (R-MECHANISM-02).
  - O número de ações é o que a causa pede: **uma** quando o núcleo é um elo só; **várias em sequência** quando a causa é sequencial, com um elo para cada ação (R-PROBLEMMECHANISM-04). Uma causa sequencial continua sendo uma causa só, porque os elos se encadeiam e resolver só um não resolve o problema (R-PROBLEMMECHANISM-05).
  - Errado (três causas paralelas, uma parte para cada categoria): "uma semana para a neuroinflamação, outra para o intestino, outra para a mitocôndria".
  - Certo (uma causa sequencial): "o intestino com mais bactérias ruins do que boas → as toxinas escapam pela parede → inflamam o cérebro → o sensor de dor fica sensível demais". A função é fechar a parede → tirar a comida das bactérias ruins → limpar → repovoar. A solução é um protocolo de 4 semanas, uma etapa para cada ação.
  - Certo (um elo só): o cérebro opera numa frequência de medo → a função é levar o cérebro para outra frequência → a solução é uma única prática que faz isso.
- **A ordem das ações tem lógica causal explicável** (R-FUNCTIONMECHANISM-02, R-SOLUTIONMECHANISM-05): diga o que acontece se pular ou inverter. Exemplo da forma: "enquanto a parede estiver aberta, qualquer bactéria boa que entrar é desperdício; por isso fechar vem antes de repovoar".
- **O núcleo é o que a função resolve** (R-PROBLEMMECHANISM-04). Um elo entre o núcleo e os sintomas que nenhuma ação resolve diretamente é parte da linha causal; a ação que responde a ele ainda é construção do problema, e não a função.
- **Ponto de contato da causa não é a causa** (`031-contact-point`): alimentação cheia de ultraprocessados, estresse, sono ruim são o que a pessoa já sabe e aceita, usados para chegar à causa. Errado: "a causa é o estresse e a alimentação". Certo: "o estresse e os ultraprocessados (ponto de contato) desregulam o intestino, que derruba a produção de [substância] (o núcleo)".
- **A solução é algo que a pessoa executa, nunca algo que aprende** (R-SOLUTIONMECHANISM-01, em qualquer nicho), **simples, fácil e acessível** (R-SOLUTIONMECHANISM-02) e **a única forma** de fazer a função, e não a melhor (R-SOLUTIONMECHANISM-04).
- **Engenharia reversa a partir das categorias de solução** (o passo 1A): antes de gerar, mapear as categorias de solução que o público já usa ou aceita e que as VSLs do mesmo tipo de nicho vendem, e partir delas.

### Quando a campanha é de saúde

- A solução é uma **ação caseira**: ingrediente, alimento, especiaria, chá, receita, combinação de ingredientes, protocolo alimentar em etapas, jejum, exercício simples. No protocolo em etapas, cada etapa tende a ser um tipo diferente de ação caseira.
- **Nunca como solução:** transplante, cirurgia, procedimento ou qualquer coisa distante e complexa (R-SOLUTIONMECHANISM-02); "educação" sobre a doença (R-SOLUTIONMECHANISM-01). O que é forte demais para fazer em casa vira **prova** do mecanismo (R-PROOF-03). Errado: o transplante de microbiota como solução. Certo: o transplante como prova de que o intestino está ligado à dor; a solução é o protocolo caseiro.
- Remédio, psicoterapia e o tratamento que o público já faz são **soluções comuns** (o que ele já tentou): entram no Mecanismo do Problema como "pontos falhos das soluções comuns", e não como solução.
- As categorias de solução vêm das VSLs de saúde, beleza ou relacionamento que escalam (o mesmo tipo de nicho). VSL de renda extra não serve de base aqui.

### Quando a campanha é de renda extra (ou outro nicho de ganhar dinheiro)

- No lugar do Mecanismo do Problema, em geral entra o **Mecanismo da Oportunidade** (`033-opportunity-mechanism`): **contexto** (o que já existia) → **acontecimento** (a mudança recente) → **oportunidade** (o que agora ficou possível para a pessoa) → por que as alternativas perdem força. A frase "é uma oportunidade" sozinha não explica nada (R-OPPORTUNITYMECHANISM-01); prazo promocional não é oportunidade (R-OPPORTUNITYMECHANISM-02). Uma VSL de realização pode usar o Mecanismo do Problema (R-OPPORTUNITYMECHANISM-03; por exemplo, o algoritmo que esconde quem não usa os formatos certos).
- A solução é **algo que trabalha pela pessoa** e explora a oportunidade por ela (um sistema, uma ferramenta, uma brecha numa plataforma em alta, uma automação), e nunca uma profissão para aprender: o público não quer trabalhar.
- "Ação caseira" e a lista de soluções proibidas da saúde **não** valem aqui.
- As categorias de solução vêm das VSLs de renda extra que estão escalando: pesquisá-las é obrigatório. Ferramentas e anúncios de loja virtual (DTC) não são fonte.

### Cultura, superestrutura e vilão

Uma entidade só entra como **superestrutura** quando o público **deste nicho** a liga ao problema, ao desejo ou à solução. O mesmo nome muda de papel conforme o nicho: em renda extra, o YouTube é superestrutura (um jeito conhecido de ganhar dinheiro); numa campanha de dor crônica, o YouTube, o Instagram e o Google são só fontes de pesquisa, e uma figura pública com a doença é superestrutura. A superestrutura também pode ser negativa (vilã), quando o público do nicho atribui a ela algo negativo (028-superstructure-type): em renda extra, a bet é superestrutura negativa, como a indústria farmacêutica em saúde; em fibromialgia, a bet não entra. Pergunta de teste: "o público deste nicho liga essa entidade ao problema, ao desejo ou à solução?".

O remédio que o público toma e que só alivia é **solução comum** (vai nos pontos falhos das soluções comuns), e não superestrutura (R-SUPERSTRUCTURE-01). **Solução dominante** (superestrutura) é só o medicamento realmente popular, que o público vê como o que funciona (por exemplo, as canetas de emagrecimento no nicho de emagrecimento).

## 1. Objetivo e limites

Formular explicações completas de **Mecanismo do Problema (MP) ou Mecanismo da Oportunidade → Mecanismo da Função (MF) → Mecanismo da Solução (MS)**, comparar propostas e permitir a escolha do usuário. Não criar VSL, Big Idea, nome chiclete ou briefing nesta etapa. Revisão de um mecanismo já aprovado preserva decisões; alterar só o escopo pedido. Nenhum framework externo substitui este método.

## 2. Entradas e recuperação

Recuperar pesquisa de público (Skill5), escolha/delegação vigente, fichas de VSLs qualificadas, produto e decisões já tomadas. Reutilizar projeto/conversa e repertório autorizado; buscar outra conversa somente quando essa recuperação fizer parte do pedido. Não repetir pesquisa/coleta já disponível.

O público prioritário vem da Skill5. Se o usuário escolheu, manter. Se delegou, a seleção vem dos clusters atingidos pelas VSLs qualificadas que mais vendem no recorte, com mapa VSL → clusters e base comercial registrada. Não trocar por audiência ideal do modelo. Se a decisão não existe, resolver essa pendência pela pesquisa de público, sem reabrir escolha já feita.

Pode existir MP, MS, produto pronto, formato de produto ou apenas nicho e pesquisa. Não exigir produto pronto. Não criar cenário de entrada com apenas MF: ele é a função de ligação desenvolvida a partir dos polos. Uma função mencionada é informação para explorar MP/MS, não uma quarta rota autônoma.

Nas fichas de VSL da dissecação nova, o mecanismo de cada referência está na seção 3.1 (Ponto de Contato, Mecanismo do Problema com Núcleo e Cadeia causal, Mecanismo da Função, Mecanismo da Solução, Lógica Causal): leia essa seção com `ler_secao_repertorio`, e não o funil inteiro.

## 3. Recursos

Do pacote (leitura integral):

- `referencias/metodo-completo.md` — obrigatório sempre; definições, entrevista, as duas metodologias, pontuação e base do mecanismo.
- `referencias/calibracao-canonica.md` — obrigatório; prevalece quando houver conflito sobre concretude, cadeia causal, linguagem acusatória, função dos blocos ou compliance.
- `templates/entrega.md` — obrigatório na entrega humana; lista comparativa, ficha de cada proposta e o `## Mecanismo escolhido`.
- `integracao/dependencias.md` — obrigatório; passagem Skill5 → mecanismo, persistência real e quem lê a entrega.
- `schemas/saida.schema.json` — contrato do registro estruturado (o app valida).
- `exemplos/exemplo-comentado.md` — consultar quando houver ambiguidade; os casos são ilustrativos.

Do servidor, com `consultar_metodo` (todas antes de concluir; o app confere):

- `conceitos/031-contact-point`, `conceitos/032-problem-mechanism`, `conceitos/033-opportunity-mechanism`, `conceitos/034-function-mechanism`, `conceitos/035-solution-mechanism`, `modelos/03.1-mecanismo`. As regras do mecanismo inteiro (`009-unique-mechanism`: R-MECHANISM-01 a 03) estão escritas na seção 0; se o servidor passar a servir a peça, consulte-a também.
- Quando ajudar (não obrigatório): `conceitos/026-culture` (superestrutura e cultura), `conceitos/022-marketing-thesis` (como a tese vai usar a cadeia) e `app/exemplos/mecanismo/passo-3-mecanismo-derick` (em partes; peça `~2`, `~3`, `~4`) mostra a engenharia reversa por perguntas ("por que o órgão faz isso?", "o que está por trás disso?") e a correlação com fatos e notícias do mercado. É exemplo de um caso: o método vale, os fatos não.
- **Não use** `app/exemplos/mecanismo/mecanismo-case002-cadeias` como modelo: ele traz várias cadeias por categoria, tom de ressalva e um suplemento em primeiro lugar, o contrário destas regras. Só pode servir para ver a forma de uma tabela de soluções caseiras.

Leia integralmente os recursos obrigatórios, em partes quando necessário. A validação de estrutura não substitui julgamento metodológico.

## 4. Execução

### 0 — Recuperar e verificar completude

Separar para cada polo: assunto mencionado, explicação em desenvolvimento, explicação completa e decisão aprovada. Perguntar apenas o que falta saber sobre o que o usuário já definiu e por quê. Um rótulo como “fígado gorduroso” não é um MP formulado; “iogurte com probióticos” não é uma cadeia MS→MF→MP. Recuperar a lógica existente e desenvolver o que falta, respeitando a direção fixada sem inventar aprovação da nova explicação. Produto, solução, função, benefício e nome de comunicação são campos diferentes.

#### Portão bloqueante de concretude

Antes de pontuar ou recomendar qualquer proposta, escrever em linguagem literal:

- **Tópico central:** o assunto único do mecanismo inteiro (por exemplo, intestino, hormônios do emagrecimento, algoritmo).
- **MP — Núcleo:** a causa, numa frase: o que concretamente causa, mantém ou impede o resultado e que a função resolve. **Forma da causa:** única ou sequencial. **Cadeia causal:** os elos, até os sintomas que a pessoa reconhece (R-PROBLEMMECHANISM-02).
- **Ou Mecanismo da Oportunidade:** contexto, acontecimento, oportunidade e por que as alternativas perdem força.
- **MF — Núcleo:** a ação (ou uma ação por elo, na ordem justificada). **Cadeia causal:** por que fazer isso resolve o núcleo. Sem nome chiclete (R-FUNCTIONMECHANISM-03).
- **MS — Núcleo:** o que a solução é, na descrição (nunca um nome). **Etapas ou componentes:** cada um com a ação da função que realiza (R-SOLUTIONMECHANISM-03).
- **Lógica causal:** ponto de contato → MP → MF → MS → resultado.

Cada proposta tem **um MP (ou uma oportunidade), um MF e um MS centrais**. Podem existir muitos argumentos e muitas provas, mas não vários mecanismos centrais competindo entre si. A relação precisa fechar: **o MP torna o MF necessário; o MS executa o MF; executar o MF altera o MP ou aproveita a oportunidade descrita**.

Metáfora, analogia, nome chiclete ou rótulo não pode ocupar nenhum desses lugares. “Algoritmo congelado”, “perfil invisível”, “camada de rejeição” e “lista de favoritos” podem nomear ou explicar uma cadeia já definida; sozinhos, não são mecanismo. Primeiro vem a explicação causal concreta. A analogia entra somente depois, para deixá-la fácil de visualizar.

Na oportunidade, identificar a mudança concreta no mercado, plataforma ou comportamento, a nova condição criada por essa mudança, a função necessária para aproveitá-la e a solução que cumpre essa função. “O mercado mudou” sem essa cadeia é apenas tema.

Teste reverso obrigatório: alguém que retire os nomes criativos ainda consegue responder **o que acontece, por que acontece, o que precisa mudar e como a solução produz essa mudança**? Se não, a proposta é reprovada antes da pontuação.

### 1 — O caminho até o mecanismo (a engenharia reversa, passo a passo)

Este é o caminho que levou a um mecanismo aprovado de primeira numa campanha de referência. Siga-o em qualquer nicho; troque só o conteúdo (na saúde, causas e soluções caseiras; em renda extra, acontecimentos, oportunidades e o que trabalha pela pessoa).

1. **As ideias que já existem.** Recupere do material do especialista e do produto (raio-x, entrevista, currículo, conteúdo orgânico dele com as views) todas as causas e soluções que ele já sugere ou já usou com clientes. São pistas, e não decisão: um vídeo dele com muitas views sobre um assunto pesa.
2. **A pesquisa das causas e das soluções.** Faça uma busca ampla de estudos, artigos e materiais sobre as causas possíveis do problema (ou sobre o que mudou, na oportunidade) e as soluções possíveis. Agrupe o que achar em **tópicos centrais** (as categorias de mecanismo: por exemplo, um órgão, um sistema do corpo, uma plataforma, uma mudança de mercado). Mostre os tópicos ao usuário com o que sustenta cada um; ele escolhe quais seguem. Uma lista de "papéis na cadeia" vagos não é mecanismo: o que vai para a VSL é "isso é o que causa, isso é o que precisa ser feito, isso é o que faz o que precisa ser feito".
3. **As categorias de solução (antes de gerar).** Olhe as teses das VSLs que escalam no mesmo tipo de nicho e nos nichos primos e anote o que elas promovem (na saúde: receitas, ingredientes, chás, especiarias, protocolos em etapas, jejum, dietas; em renda extra: sistemas, ferramentas, brechas numa plataforma em alta, automações). Some os assuntos populares do público e as tendências (os ingredientes e práticas que ele já comenta). Pode haver uma categoria que ninguém tinha pensado: ela entra na busca.
4. **Os candidatos e a prova de cada um.** Para cada tópico central escolhido, liste as soluções concretas candidatas das categorias do passo 3 e procure a sustentação de cada uma (estudos, casos, demonstrações; com peso maior para o que foi feito no próprio problema e em pessoas). Ordene por tópico. Você escreve isso em voz afirmativa: sem "poderia", "possível" ou "não comprova" no texto do mecanismo (compliance não entra).
5. **O molde da estrutura.** Se o usuário indicar uma VSL de referência (por exemplo, um protocolo de 4 pilares em 4 semanas), veja como ela deixa a solução **tangível**: o que a pessoa faz em cada semana, em cada manhã. A nossa precisa ser pelo menos tão tangível quanto.
6. **Montar cada proposta.** Um tópico central → uma causa específica (o núcleo, com a cadeia até o sintoma, na fala do público: "quando meu intestino trava, dói tudo") → as ações da função, em sequência e com a ordem justificada → cada ação feita por uma solução concreta (na saúde, um tipo diferente de ação caseira para cada etapa: um caldo, uma semana sem açúcar, um fermentado de manhã…) → a prova principal → a fraqueza da proposta. Uma proposta por tópico central forte; tópicos diferentes dão propostas diferentes.
7. **Recomendar e deixar escolher.** Mostre todas, com as notas e a fraqueza de cada uma, e recomende uma. O usuário escolhe; os nomes das fases e o que ele consolidar depois são dele.

Os itens 1A e 1B abaixo detalham os passos 3 e 6.

**1A · Categorias de solução.** Para cada categoria do passo 3: o que a pessoa faz, que funções ela pode realizar, em que tópico central essas funções atuam e se esse tópico se liga ao problema ou ao desejo deste público. Daí saem as propostas da engenharia reversa: categoria de solução → função → núcleo do problema que ela resolve → sintomas.

**1B · Funções.**
MP conhecido: desenvolver a explicação → identificar o que precisa acontecer (MF) → investigar soluções que realizem essa função, começando pelas categorias do 1A.
MS/produto conhecido: decompor ingredientes, módulos, capítulos, etapas ou procedimentos → levantar funções pertinentes → relacionar benefícios e possíveis MPs → formular as cadeias. Não limitar às funções mencionadas pelo usuário nem escolher antes de explorar alternativas.
Nada fixo: partir das categorias do 1A, dos padrões da pesquisa, das capacidades/formatos e dos pontos de contato da vida do público. Não inventar produto, recurso ou entrega já existente. Produto ainda aberto fica como requisito proposto, claramente identificado.

### 2 — Gerar pelas DUAS metodologias

Executar engenharia reversa e combinação de mecanismos. Buscar seis a oito propostas substancialmente diferentes; não apenas trocar rótulos. Cada proposta tem **um** tópico central; propostas diferentes podem ter tópicos diferentes. Não há quota fixa por técnica. Na revisão pontual, respeitar o escopo em vez de refazer a rodada inteira.

Na combinação, identificar as campanhas e os componentes herdados, construir as novas relações e testar a cadeia conforme a referência. As campanhas de referência são do mesmo tipo de nicho da campanha (saúde, beleza e relacionamento entre si; renda extra com renda extra). Componentes centrais de campanhas bem-sucedidas contam como comercialmente validados naquela campanha; não exigir teste A/B isolado para aproveitá-los. A nova combinação precisa de explicação própria.

Se faltam referências para combinar, recuperar/complementar no escopo autorizado. Registrar trabalho parcial e pendência quando não for possível, sem declarar as duas metodologias executadas nem inventar exemplos reais. Não preencher seis a oito opções com variações fracas. Preservar todas as propostas formuladas na ficha, distinguindo candidatas, pendentes e descartadas com motivo.

### 3 — Relacionar público, pontos de contato e base do mecanismo

Usar fatos, crenças, senso comum, paradoxos, notícias, comportamentos específicos e assuntos populares da Skill5 com ligação direta ao MP/MF/MS. Essa pesquisa ajuda tanto a descobrir propostas quanto a explicá-las; não usar todo achado demográfico nem montar uma cadeia longa só para incluir um tema viral. Não criar Big Idea ou nome nesta etapa.

Registrar, em cada proposta, o **Ponto de Contato** que abriria a tese (o que a pessoa aceita sem raciocinar, com a origem: cultura ou óbvio; R-CONTACTPOINT-01) e os **pontos de contato da causa**.

**Base do mecanismo:** desejo de resolução → base problema (Mecanismo do Problema; no registro, `causa_raiz`). Desejo de realização → em geral base oportunidade (Mecanismo da Oportunidade; no registro, `nova_oportunidade`). **Vantagens sobre as soluções comuns/dominantes** (a antiga "Solução Superior") nunca são uma base isolada: entram como complemento possível somente com convicção no caminho/mecanismo, vantagem concreta a desenvolver e uso dessa construção nas VSLs de maior escala qualificadas pertinentes. Conhecer soluções ou ainda comparar não basta. Se as referências examinadas não usam, não adicionar por preferência própria. Base não examinada/escala desconhecida é pendência, não ausência demonstrada. A Premissa 2 da tese continua de unicidade ("a única forma"), e não de superioridade (R-THESIS-05).

Se uma campanha de realização usar o Mecanismo do Problema (R-OPPORTUNITYMECHANISM-03), registre `tipo_tese: causa_raiz` com `cadeia.base: problema`: o app aceita. Com a base oportunidade, a realização se registra como `nova_oportunidade`.

### 4 — Sustentar, pontuar e comparar

Aplicar exatamente os sete critérios, 0/1 por critério em MP e MS, conforme a referência. Não criar nota de MF, pesos extras ou uma nota de público. Critério ainda não investigado é pendente (null), não zero factual; total incompleto também é null, sem inventar ranking definitivo.

Buscar ambos os polos fortes. Cinco a sete é forte; quatro é consistente; abaixo de quatro enfraquece. Se o usuário fixou um polo fraco, buscar cinco ou mais no outro e preservar a decisão. Explicar eventual melhor encaixe abaixo da meta. Não apresentar 2/2 ou 3/2 como recomendação satisfatória.

Manter as duas notas visíveis e comparar ganhos/perdas do conjunto. Exemplos obrigatórios de interpretação: 5/5 vence 6/3; 6/3 vence 4/4 e 4/3. Não ordenar apenas pelo maior polo ou aplicar penalidade inventada. Soma ajuda a comparação, mas não apaga polo fraco. Justificar a ordem; empate sem vantagem clara fica para o usuário.

Não exigir ciência como único suporte. Casos, experiência comercial e operacional, demonstrações e resultados próprios são admissíveis. Não inventar fatos, estudos, fontes, números, relações, endossos ou contratações. **Compliance não faz parte desta skill:** não auditar, moderar, enfraquecer, reescrever ou acrescentar notas por compliance. O time jurídico do usuário faz essa revisão fora do DerickAI.

### 5 — Verificar e entregar

Revisar cada cadeia inteira: um tópico central; MP torna MF relevante; cada ação responde a um elo da causa (R-FUNCTIONMECHANISM-01); MS realiza MF etapa por etapa; produto entrega MS ou tem requisitos propostos explícitos; explicação é compreensível; suportes pertencem às relações defendidas. Registrar o que veio das campanhas e o que foi construído na combinação. Corrigir ligações incompletas antes de recomendar.

Mostrar **todas** as propostas antes da recomendação: lista comparativa completa e fichas desenvolvidas, recomendação e motivos, sem esconder opções para impor uma escolha. Usuário pode escolher alternativa menos pontuada. Recomendar não significa aprovar em nome dele; "parcialmente aprovado" não é aprovado. Só avançar à Big Idea/conceito após escolha/aprovação pertinente; “sim/é isso/segue” referente à proposta anterior vale, sem perguntar duas vezes.

Com a escolha feita, escrever no fim do documento a seção `## Mecanismo escolhido`, exatamente no formato do template (os rótulos da seção 3.1 da ficha), para o briefing copiar sem reinterpretar.

### 6 — Persistir no ambiente real

Salvar a pesquisa e as avaliações antes da escolha como ficha de propostas, com `decisao.status=aguardando_escolha`. Escolha posterior atualiza o mesmo artefato preservando alternativas e origem da decisão. Conforme o contrato local, chamar primeiro `salvar_resultado_estruturado` com o Markdown exato e depois `salvar_artefato` com o mesmo nome/conteúdo. Usar `estado=parcial` para checkpoint ou insumo pendente; conclusão da ficha comparativa não significa escolha aprovada.

Atualizar a tarefa; confirmar gravação só pelo retorno real da ferramenta. Em continuação, recuperar estado e executar apenas pendências. Não publicar dados no repertório global nem iniciar a próxima skill por salvar um arquivo. A entrega escolhida passa para Big Idea/conceito, nome chiclete e briefing pelo nome da capacidade, preservando público, a cadeia, a base do mecanismo e as referências.

## 5. Conferência antes de entregar

- Peças do método consultadas e recursos obrigatórios lidos?
- Público escolhido/delegado recuperado e rastreável às decisões e VSLs pertinentes?
- Categorias de solução mapeadas antes de gerar, com as VSLs do mesmo tipo de nicho?
- Assunto, explicação desenvolvida e aprovação distinguidos?
- Produto/MS, função, benefício e nome de comunicação separados?
- Cada proposta tem um tópico central, um MP (ou oportunidade), um MF e um MS centrais, concretos e causalmente ligados?
- O núcleo do MP é o que a função resolve, e a forma (única ou sequencial) bate com o número de ações?
- A ordem das ações está justificada (o que acontece se pular ou inverter)?
- Alimentação, estresse e afins estão como pontos de contato da causa, e não como a causa?
- Na saúde: a solução é caseira, sem transplante, cirurgia ou procedimento, e o que é forte demais virou prova? Em renda extra: a solução trabalha pela pessoa e não é profissão?
- Superestrutura só onde o público deste nicho liga a entidade ao problema, ao desejo ou à solução?
- O mecanismo continua compreensível depois de retirar nomes chiclete, metáforas e analogias?
- A oportunidade identifica contexto, acontecimento, oportunidade e o que perde força?
- Funções exploradas e ambas as metodologias aplicadas, ou pendência explicitada?
- Lista de propostas preservada, todas mostradas antes da recomendação, sem quota artificial de opções fracas?
- Sete critérios justificados por polo, totais corretos e ganhos/perdas explicados?
- Base do mecanismo pelo desejo, sem "Solução Superior" isolada ou imposta pela mera existência de concorrentes?
- Combinações com ligações próprias, não simples troca do nome da solução?
- Aprovação do usuário separada da recomendação e do término da ficha? `## Mecanismo escolhido` só com escolha feita?
- Registro estruturado e Markdown consistente salvos com recibo?
- Nenhuma análise, trava, nota ou suavização de compliance foi introduzida?
