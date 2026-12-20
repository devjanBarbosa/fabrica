# Formato, avatar, participantes e comunicação

## Categoria de formato → ramificação → execução

Formato é como a peça se apresenta como um tipo de conteúdo orgânico. Categoria agrupa apresentações reconhecíveis; ramificação preserva diferenças úteis; execução descreve o anúncio concreto. Ex.: Podcast → ao ar livre/estúdio/sauna. Mostrar celular durante entrevista não cria por si outro formato. Não gerar categoria nova para qualquer cenário.

Talking head (nome em inglês) é pessoa falando diretamente para a câmera. Monólogo na transcrição não confirma essa apresentação: pode ser voiceover. Podcast exige indícios/visual pertinentes, não apenas duas falas. Série/desafio, react, relato etc. podem ser descrições candidatas quando sustentadas; não afirmar que já há taxonomia global aprovada.

Consulta por categoria deve permitir referências de ramificações; por ramificação, aprofundar a execução específica. Se houver catálogo autorizado, usá-lo antes de nomear. Novo formato: descrição específica e marcação candidata, não ID inventado nem publicação global automática. Escopo de catálogo e permissões seguem o backend configurado; esta classificação não publica dados por conta própria. Não bloquear a extração só porque falta nome padronizado.

Se muda ENTRE GANCHO E CORPO, guardar os formatos por bloco. Se iguais e só muda no CTA, usar predominante com execução/roteiro da mudança preservados, sem dupla classificação obrigatória. Recurso inserido não equivale necessariamente a mudança de formato. Em texto apenas, formato e gancho visual podem ser inferidos com base/localizador e incerteza, nunca como vistos.

Gancho visual: o que acontece especificamente, característica de formato e scroll stopper quando existente. “Podcast” não prova surpresa; “imagem impactante” não substitui cena. Não confundir rótulo da família de formato com nome de conceito ou família da copy.

## Avatar comunicado e participantes

Avatar comunicado é mini síntese específica: quem parece ser abordado, situação principal, dor/benefício/crença pertinentes, demografia quando sustentada. Não montar nova pesquisa nem preencher toda psicografia. Faixa etária/país/gênero não são dados obrigatoriamente dedutíveis. Narradora com filho não prova público de mães; história reiteradamente sobre conciliar maternidade/renda pode sustentar essa leitura. Aparência do speaker não define demografia de compradores.

Participantes distinguem quem fala e aparece, quem fala sem presença visual confirmada, quem aparece sem falar, quem só é citado e de quem é a história. Dois papéis de diálogo não confirmam dois atores; falas citadas não criam speakers observados. Preservar nome se fonte o diz, sem inferir identidade pelo nome do arquivo. Não inventar profissão, parentesco, local ou estado emocional visual a partir de estereótipo.

## Benefício real do gancho

Preencher o resultado que interessa à pessoa, não o formato da promessa de informação.

Procedimento obrigatório:
1. Ler o gancho inteiro e o texto na tela correspondente. Identificar o problema/desejo convocado e as condições explícitas.
2. Separar a promessa de conteúdo (“aqui está o motivo”, “veja como”, “descubra”) do resultado desejado (“perder peso”, “pagar as contas”, “eliminar o intestino preso”).
3. Se o resultado está dito diretamente, marcar `explicito`. Se a frase o comunica por negação, obstáculo ou pergunta, marcar `implicito` e apontar esse trecho. Complementação entre camadas pode ser `explicito_e_implicito`.
4. Redigir uma ação/resultado concreto com os qualificadores sustentados no próprio campo (por exemplo, rapidez), deixando a explicação e os trechos na base. Não esconder qualificador essencial somente na justificativa. Não adicionar prazo, facilidade, dinheiro, ausência de esforço ou superioridade que o gancho não sustenta. Um número ambíguo na fala não vira prazo inventado.
5. Se o gancho não permite identificar resultado, marcar `nao_identificavel`; não usar “entender a causa” como preenchimento automático. Exceção: a informação em si pode ser o resultado final numa peça informacional sem benefício ulterior identificável; explicar essa base, não aplicar ao gancho “por que você não consegue X”.

Exemplo didático: “Aqui está o motivo de você não conseguir perder peso” → benefício **perder peso**, implícito; promessa de conteúdo **explicar o motivo**. “Entender o motivo” como benefício desta frase está errado.

Exemplo didático: fala “veja o que este recurso faz”; tela “reduza o tempo gasto para fechar o caixa” → benefício **reduzir o tempo gasto para fechar o caixa**, explícito na tela. Visual ilustrativo de dinheiro não autoriza inventar aumento de renda.

Outros benefícios conservam bloco de origem. Não substituir benefício principal pelo benefício mais longo do corpo. Ponto de dor descreve o problema concreto; caminho/recurso (“gravar vídeos”) não é resultado apenas por ser citado.

## Tópico principal/core topic

É o assunto específico pelo qual o gancho entra na conversa: objeto, ingrediente, produto citado, tecnologia, notícia ou acontecimento envolvendo alguém. Perguntar “sobre qual assunto concreto ele chama atenção?” e responder com esse assunto, não com o efeito que o espectador deseja.

- Magnésio: assunto/ingrediente. Intestino preso: problema. Eliminar o intestino preso: benefício. Medo de algo oculto: emoção, não tópico.
- Mounjaro: produto/solução citada que pode ser tópico. Emagrecer: benefício, não tópico.
- “Kelly Clarkson perdeu peso”: pessoa + acontecimento usado como assunto, quando essa é a entrada. Pode mencionar um resultado sem se reduzir ao benefício genérico “perder peso”.
- “A nova regra do TikTok Shop mudou as comissões”: acontecimento específico. Ganhar dinheiro é desejo/benefício, não substitui esse assunto.
- “Por que você não consegue dormir?” sem outro assunto específico: benefício dormir; problema dificuldade de dormir; tópico não identificável além do problema. Não inventar melatonina.

Pode haver mais de um assunto; registrar papel e trecho de cada um. Não importar assunto que só aparece no corpo para preencher o gancho. Viralidade é outra informação: nenhum teste de tendência é requisito para reconhecer o tópico. Não chamar de trend sem dados, nem deixar de extrair assunto por falta desses dados.

## Papéis dos nomes e termos

Campos independentes: `termos_tecnicos`, `nomes_produtos_solucoes`, `nomes_chiclete_mp`, `nomes_chiclete_ms`, `loops` e `relacoes_explicitas`.

Nome chiclete exige (a) expressão curiosa, (b) o mecanismo do problema ou da solução que ela apelida e (c) trecho que sustenta esse papel. Sem referente ao mecanismo, não atribuir. A aparência técnica ou curiosa da palavra não basta. Um termo técnico não se transforma em apelido; o nome do produto identifica a entrega. Se uma mesma expressão tem dois papéis explicitamente demonstrados, explicar separadamente, sem presumir equivalência.

Exemplo calibrado: Zonulina = termo técnico usado na explicação do problema; Protocolo SER = solução nomeada; Magnésio = assunto do gancho. Não chamar Zonulina de nome chiclete, nem presumir que o protocolo contém magnésio se o anúncio não liga os dois. Campo de nome chiclete pode ficar não identificável mesmo com vários nomes na peça.

Loop abre curiosidade (“isso aqui”, “o segredo”) e pode não nomear nada. Registrar sua pergunta pendente. Relações ficam somente no que a peça estabelece: ingrediente → função → solução não pode ser completado com conhecimento externo.

## Gancho visual: quatro registros obrigatórios quando há fonte visual

1. **Descrição literal:** o que aparece, com fonte/localizador e sem função presumida.
2. **Característica visual do formato:** o que torna essa apresentação reconhecível (pessoa respondendo à caixinha, conversa de podcast, ranking montado). Descrever concretamente os sinais presentes.
3. **Scroll stopper:** qual elemento rompe a expectativa dessa apresentação e como. Pode ser elemento, ação ou ambiente inesperado. Sem interrupção identificável, registrar ausência; não promover podcast, corte ou legenda rotineiros a stopper por obrigação.
4. **Relação com fala/texto:** o que cada camada comunica e como se complementam, contrastam ou não se conectam.

Podcast em estúdio é característica de formato; podcast num banheiro pode acrescentar quebra de expectativa pelo ambiente. A descrição precisa sustentar o banheiro, sem inferir pelo áudio.

No caso calibrado da matéria marrom sendo pressionada: registrar a ação literal; investigar seu papel como interrupção inesperada e a associação escatológica sugerida pelo contexto. Não afirmar que eram fezes, inventar textura/enquadramento/sons ou dizer que reteve espectadores. Distinguir a montagem da abertura do especialista/animações que aparecem depois; não impor um único formato a todas as cenas.

## Limites da descrição visual e da interrupção

Não completar geometria, posição, enquadramento, ação ou relação espacial pela categoria do formato. “Dois participantes sentados com microfones” não permite acrescentar “frente a frente”. A classificação funcional usa exatamente os sinais fornecidos.

Cada candidato a scroll stopper precisa de uma ruptura específica identificável, além de aparecer na abertura. Uma animação de barriga inchada num vídeo sobre intestino, sem outro elemento inesperado descrito, ilustra o problema; não vira um segundo stopper só por trocar a imagem. Ao não conseguir explicar o que rompe o padrão com os dados disponíveis, registrar não identificável ou hipótese com base e limite; não afirmar surpresa como fato.
