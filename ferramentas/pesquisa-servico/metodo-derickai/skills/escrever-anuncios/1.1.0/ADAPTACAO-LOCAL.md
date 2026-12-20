# Adaptação para DerickAI Local

Fonte: o pacote de origem do método. Versão local do pacote: 1.1.0, a 1.0.0 alinhada à ontologia atual (a lista dos ajustes está em `ALINHAMENTO.md`; a fonte não declara versão semântica). Na importação inicial, originais e recursos foram preservados byte a byte (a cópia integral continua na versão 1.0.0); o ponto de entrada e esta adaptação agora explicitam também as correções posteriores do autor sobre extração. As referências históricas não desfazem essas correções.

## Acesso e persistência

Caminhos dentro deste pacote são relativos a ele. Para ler, use os caminhos completos retornados pelo carregador, que já incluem a pasta de importação. `listar_arquivos()` lista somente anexos e documentos autorizados; não aceita parâmetro de área. `consultar_repertorio(consulta="", pais=..., nicho=..., escopo=..., inicio=0, limite=30)` aceita filtros e paginação. Use o recorte do pedido e repita com `inicio=proximo` até `proximo=null`; a primeira página não representa o acervo inteiro. Respeite `origem` e o escopo solicitado: falha do global não permite tratá-lo como vazio nem trocar por material pessoal sem indicação. `ler_do_repertorio(funil_id, anuncio_id)` recupera o item pelo ID retornado. Para funil global, a resposta é um índice: leia as seções necessárias com `ler_secao_repertorio(funil_id, secao, inicio=0, limite=45000)` seguindo `proximo` até null. Confira que `versao` permanece a mesma entre partes; se mudar, reinicie a leitura dessa seção e não misture versões. Índice, nomes e contagens não substituem transcrição ou análise. Não aceite caminhos de pastas antigas como IDs. Dados ausentes não são fonte analisada. Não ler pastas do computador fora do repertório e dos anexos.

As referências auxiliares mantêm a redação da origem e descrevem o ambiente antigo. Menções a conhecimento pré-carregado não valem aqui: ler o recurso correspondente. Chamadas antigas não são ferramentas disponíveis. As decisões explícitas do usuário neste projeto prevalecem sobre exemplos e documentos históricos.

`salvar_artefato` e `salvar_resultado_estruturado` são a persistência de documentos na conversa/projeto. Não são publicação ou indexação em galeria DTC/orgânica. Em resultado parcial, registre a pendência no JSON e no texto; salve o documento como parcial. Não reescreva arquivos aprovados sem pedido. Nome do arquivo deve ser o mesmo nas duas ferramentas de saída.

O schema de saída é um envelope técnico novo, curto e explícito, sem alegação de equivalência semântica automática. `fontes` são referências reais da execução, nunca os exemplos do método tratados como campanha do usuário. O checklist e decisões vêm do método, não de regras novas do schema. Não preencher lacunas só para cumprir campos.

## Rota de anúncios para VSL

Preservar integralmente as fases F0–F6, os dois portões, os cortes >10/100%/≥60%, a composição 50/50, o CTA pago, a variável orgânica única e o chiclete aprovado, quando a VSL tem um (sem nome chiclete na VSL, o processo segue igual e nenhuma peça inventa um). Lote ímpar sem convenção aprovada: pedir a decisão necessária; não inventar arredondamento como regra do método.

### Métodos auxiliares

- Análise do pago: a especialista vigente é `extrair-informacoes-anuncios`. Os dois auxiliares de análise neste pacote são históricos; servem para entender os oito trabalhos, não para reintroduzir definições já corrigidas. A extração atual identifica os elementos; a escrita usa os cortes e a composição próprios das fases F3–F6.
- Dissecação da VSL: reutilizar a extração aprovada, quando suficiente. Se necessária, usar `preparar_vsl` e a skill `extrair-informacoes-vsl`. (Na 1.1.0, o método de DX, o exemplo de dissecação e as referências com nomes de casos de terceiros saíram do pacote; veja `ALINHAMENTO.md`.)
- Mineração de funis, se necessária: `referencias/operacoes/spy-funis.md` e a especialista `encontrar-qualificar-campanhas`. O corte próprio de F2 continua >10 anúncios ativos com destino VSL; não importar um corte diferente do auxiliar.
- Naming: `referencias/operacoes/nome-chiclete.md`; teoria e criação estão ao lado. São apoio de identificação; não criar um chiclete novo quando a tarefa pede o da VSL já aprovada. A skill local `nome-chiclete` existente permanece inalterada.
- Orgânico: `referencias/operacoes/conteudo-organico.md`. Nesta composição, somente Instagram; regras gerais de TikTok/YouTube do auxiliar não autorizam trocar a F4 de plataforma. O processo de ganchos e repertório auxiliares estão na mesma pasta, somente sob necessidade.

### Ferramentas e limites

- `buscar_anuncios_meta` e `inspecionar_funil`: usar suas assinaturas reais do executor, não copiar parâmetros da versão antiga. Confirmar destino e número de anúncios observado antes de qualificar.
- `analisar_anuncios_visual` não existe aqui. Usar `baixar_video` → `transcrever_video` para áudio; `iniciar_analise_audiovisual` → `consultar_analise_audiovisual` para visual. Esperar a conclusão real de cada operação antes de declarar análise. Reutilizar resultados existentes; não repetir gastos.
- `indexar_anuncios` local não transcreve: apenas registra dados fornecidos. `anexar_funil`/`indexar_anuncios` não equivalem a observar vídeo. Não inventar visual nem texto falado a partir do primary text.
- `minerar_instagram`, `anexar_organico`, `salvar_dissecacao_anuncios`, `revisar_transcricao` e `corrigir_transcricao` da origem não estão disponíveis como chamadas locais. Não executar esses nomes. A mineração automática F4 e a indexação na galeria orgânica ficam bloqueadas sem adaptador; solicitar materiais/dados reais e aprovação para as partes independentes. Documentos locais preservam a pesquisa, mas não cumprem automaticamente a indexação exigida na origem. Nunca declarar o processo completo se uma exigência segue pendente.
- Correções de transcrição autorizadas: preservar fonte original, salvar revisão documental identificada e não afirmar que todas as camadas da galeria foram sincronizadas.
- `medir_escrita(texto)` foi portado do código original; mede cada peça sem tabelas. A função devolve métricas, não compreensão. Conferir também as linhas longas e a faixa exigida pela skill — o veredito numérico não substitui o checklist.
- `vocabulario_do_nicho(nicho, pais, termos)` lê a fala no repertório local. Não inclui corpus fora do repertório nem pesquisa na web. Sem fala recuperável, a auditoria da Lei 55 continua não executável. Referências recebidas fora do índice devem ser vinculadas ao repertório autorizado antes da contagem.

Mantenha separado o que já pode ser escrito e o que depende de recursos faltantes. Não substituir uma metade do lote por conteúdo inventado para contornar o Instagram.

## Definições atuais de extração para as tabelas de composição

Estas regras prevalecem sobre as definições antigas dos auxiliares deste pacote. Carregar a especialista de extração quando precisar produzir ou corrigir as fichas; reutilizar material suficiente evita nova coleta paga.

- **Benefício principal:** resultado que a pessoa deseja obter ou problema que deseja resolver, explícito ou implícito no gancho. “Aqui está o motivo de você não conseguir perder peso” comunica perder peso; descobrir o motivo é promessa de conteúdo. Conservar só prazo e condições que a peça sustenta.
- **Tópico principal:** assunto concreto da entrada (objeto, ingrediente, tecnologia, produto citado, notícia ou pessoa em um acontecimento). Não preencher com dor, nicho, medo ou desejo. Não exigir prova de viralidade para identificá-lo. Usar fala e texto na tela como fontes distintas; o rótulo legado `trend topic` não obriga que tudo seja dito em voz alta.
- **Gancho visual:** descrição literal + característica visual do formato + scroll stopper quando identificável + relação com fala e texto. Formato reconhecível não implica interrupção inesperada; ausência de scroll stopper é válida. Não inventar retenção.
- **Nome chiclete:** nome curioso de MP ou MS com referente na peça. Termo técnico e nome comercial do produto são categorias distintas. Não ligar um ingrediente do gancho ao protocolo por suposição. Na escrita, manter o nome de mecanismo já escolhido na VSL.
- **Conceito e ângulo:** registrar a ideia concreta e a perspectiva, separando emoção e registro de linguagem. Não substituir conceito por resumo do mecanismo posterior.
- **Microesqueletos:** conservar construção verbal integral, ordem, ação, condição, limiar e circunstância. Família funcional e lista de argumentos não substituem microesqueleto do corpo ou CTA. Construções internas complementam o bloco completo.
- **Escopo:** extração não pontua qualidade ou eficácia. As contagens reais de ocorrência e os cortes 100%/60% desta composição continuam; as porcentagens históricas de “chance de validação” não viram notas da ficha. A análise visual é obrigatória na mineração própria destinada ao repertório; copy avulsa pode ser extraída no escopo textual conforme a decisão do usuário. Correções inequívocas de ruído já autorizadas podem entrar na revisão, preservando a fonte original; dúvida real permanece identificada.

(A referência de genealogia saiu do pacote na 1.1.0.)

## Alinhamento com a ontologia (1.1.0)

- A ontologia atual vem do servidor, pedida com `consultar_metodo('conceitos/<arquivo>')`. Esta skill pede `conceitos/026-big-idea` antes da F1 e `conceitos/027-sticky-name` na F1, quando há dúvida sobre qual é o nome chiclete da VSL. Quando uma referência antiga desta pasta diz outra coisa, vale a ontologia.
- Os pontos em que as referências já foram ajustadas estão em `ALINHAMENTO.md`, cada um com a regra que o justifica. O texto ajustado aparece marcado com "(1.1.0)" ou "(ontologia, 1.1.0)" dentro de cada referência.
- O nome chiclete é frequente, e não obrigatório, na lead (017-lead) e no anúncio (001-ad): a VSL pode ter ou não. Quando tem, a grafia é fixa (R-STICKYNAME-09). Nome da função e nome do produto não são nome chiclete (R-FUNCTIONMECHANISM-03, R-STICKYNAME-01).
- O contrato de saída não mudou: peça sem nome chiclete grava `nome_chiclete: ""`.
- **Desde a fusão da 1.1.0 (processo combinando),** o `SKILL.md` é a fonte do processo e das regras e vale sobre esta adaptação onde as
  duas diferem: a contagem é por operação (FIXA em 100% das operações, CONTROLE em ≥60%); a coleta parte dos links da biblioteca
  (`coletar_anuncios_lote` ou `coletar_anuncios_meta`), e sem links a skill minera no nicho por conta própria, como na 1.0.0 (decisão do Derick, 14/10/2026); o processamento é em
  levas de até 5 anúncios; sem orgânico, o lote pode sair só do pago, com a pergunta ao usuário e o estado parcial. Esta adaptação e
  as referências da pasta são consultadas no passo em que servem, e não são leitura obrigatória.
