---
name: extrair-informacoes-anuncios
description: Extrai informações da copy de vídeos publicitários para VSL, completos ou no recorte pedido. Reaproveita texto, vídeo e visual existentes; pode receber referências selecionadas da mineração. Organiza gancho, corpo e CTA; identifica comunicação e formas reutilizáveis entre nichos, com fontes e limites. Não analisa texto primário como copy do vídeo, não escreve novos anúncios e não ativa DTC.
metadata:
  versao: "1.3.0"
  skill: "06"
  status: "revisao-local-extracao"
---

# Skill06 — Extrair informações de anúncios

## Objetivo e escopo

Transformar anúncios existentes em fichas específicas e recuperáveis: o que comunicam, como constroem essa comunicação e quais construções podem ser consultadas depois, inclusive em outra peça ou nicho. Não reconstruir a VSL nem completar a copy com o que só ela explica. Extrair não é melhorar a concorrente. Não dar notas, pontuação, ranking de qualidade, profundidade ou sugestões de melhoria do anúncio. A conferência verifica fidelidade da extração, não eficácia comercial.

A transcrição da copy falada registra o que se diz no vídeo. A comunicação do anúncio inclui também o texto na tela e o visual efetivamente disponível. Texto primário da plataforma é texto primário, não substituto da transcrição. Vídeo, fala, texto na tela e descrição visual são camadas distintas. Imagem estática e carrossel ficam fora desta operação atual (frente DTC posterior). Áudio/transcrição de um anúncio são entradas válidas, sem visual fictício.

Atender peça avulsa, lote, recorte, revisão, complemento e anúncios encontrados no workflow. Não exigir Skills01–04, avatar fechado, VSL de destino ou prova de escala para extrair texto suficiente. Um pedido composto pode incluir descoberta e extração, mas a coordenação só aciona operações e recursos realmente necessários/autorizados. Não fingir capacidade ausente.

## Leitura seletiva obrigatória por trabalho

O núcleo abaixo é obrigatório. Recursos opcionais no manifesto são condicionais por tarefa, não autorização de ignorar regra necessária. Ler o módulo pertinente inteiro; sem ele, registrar bloqueio do ramo. Na ficha integral, ler os módulos de segmentação, construções, comunicação, conceito, persistência, checklist e o template da ficha, além do núcleo. Em recortes, ler somente os módulos pertinentes. Consultar o schema ao preparar o resultado estruturado; exemplos são calibração, não respostas a copiar. Fonte completa pode ser lida progressivamente com cobertura e continuidade.

| Trabalho | Recurso |
|---|---|
| Invariantes de toda execução | [Núcleo](referencias/nucleo.md) |
| Entrada por link/mídia, lote, descoberta ou repetição | [Entradas e seleção](referencias/entradas-selecao-e-midia.md) |
| Delimitar blocos e alinhar fala/cenas | [Segmentação e roteiro](referencias/segmentacao-e-roteiro.md) |
| Família, microesqueleto e partes reutilizáveis | [Construções](referencias/estruturas-reutilizaveis.md) |
| Conceito/ângulo ou dúvida com loop/nome/tópico | [Conceito e exclusões](referencias/conceito-angulo-e-exclusoes.md) |
| Formato, avatar, participantes, benefício/dor/tópico | [Comunicação](referencias/formato-avatar-e-comunicacao.md) |
| Referências, revisões, consulta e entrega | [Persistência e recuperação](referencias/fontes-persistencia-e-recuperacao.md) |
| Checagem antes da entrega | [Checklist](referencias/checklist-fidelidade.md) |
| Dúvida localizada de aplicação | [Exemplos calibrados](referencias/exemplos-calibrados.md) |
| Renderizar só as seções pedidas | [Ficha](templates/ficha-anuncio.md), [roteiro](templates/roteiro.md) |

## Procedimento

### 1. Entender o pedido e reaproveitar o que já existe

Usar conversa/projeto/fontes autorizadas. Material solto sem intenção resolvida: perguntar o que deseja. Pedido explícito com texto legível: extrair diretamente. Usar só os recortes/peças solicitados. Não repetir briefing, seleção ou autorização válidos. Anotações do usuário: respeitar preservar/complementar ou revisar/propor; aplicar mudanças apenas autorizadas. “Corrija” explícito dispensa confirmação idêntica, não abre novos objetivos.

### 2. Obter somente as camadas e peças necessárias

Em pesquisa, a Skill02 deixa tabela de funis e links específicos de retorno às fontes, VSL completa e materiais disponíveis. O usuário escolhe funis e quantidade; a Skill06 reaproveita a escolha. Confirmar VSL exata, não apenas domínio/página. Priorizar repetições da mesma copy quando observáveis; sem esse sinal, seleção aleatória entre elegíveis é permitida. N anúncios significa buscar N copies diferentes, sem processar dez vezes uma fala repetida; preservar execuções e contagem como sinal.

Anúncios minerados pelo software para indexação no repertório exigem análise visual de cada execução audiovisual indexada. Fala idêntica permite reaproveitar extração textual, não presumir visual idêntico. Em anúncio avulso enviado pelo usuário, a análise visual é opcional: se a intenção não estiver resolvida, perguntar se deseja incluí-la e solicitar vídeo/link quando necessário, enquanto extrai a copy disponível. Pedido explícito de visual ou decisão anterior já autoriza esse escopo; não perguntar de novo. Copy avulsa sem visual pode ficar completa no escopo textual. Anúncio destinado à indexação sem visual permanece parcial. Registrar descoberto, hospedado, transcrito, visual processado e ficha revisada como estados diferentes. Hospedagem concluída não significa análise concluída. Não usar URL temporária de mídia como única identidade. Vídeos selecionados devem ser preservados no caminho privado autorizado; não arquivar toda biblioteca por padrão. Exceções e falhas estão no módulo de entradas.

### 3. Ler e organizar o anúncio antes de interpretá-lo

Cobrir a fonte integral para extração integral; para recorte, ler contexto suficiente e declarar cobertura. ASR é a fonte recebida, não verdade corrigida: preservar palavras, nomes, números, reinícios e truncamentos. Segmentação não edita a fonte.

Macroestrutura: **gancho → corpo → CTA**. Gancho atrai/abre/amplifica curiosidade; corpo passa a desenvolver narrativa, explicação ou argumento, ainda podendo gerar curiosidade. Não usar segundos ou frases fixas. CTA começa no convite VERBAL ao conteúdo, inclusive apresentação da aula para assistir e sua promessa, e segue até o fim. Chamada escrita não antecipa o bloco falado; instrução de clicar na ferramenta demonstrada não é CTA externo. Transições e turning point ficam dentro da estrutura onde existirem, sem campos/blocos obrigatórios independentes.

Com visual disponível, organizar fala original, cena concreta e texto na tela lado a lado; se a cena muda no meio da frase, dividir linhas sem mudar palavras/ordem. Cena sem fala recebe registro. Localizadores só reais. Texto pronto não permite fingir visual; inferências fundamentadas ficam separadas de observado e de descrição fornecida.

### 4. Extrair comunicação e apresentação

Avatar comunicado: síntese concreta de público/situação/dor/benefício/crença principal quando sustentados, com demografia só quando houver base; não pesquisa inteira nem perfil do speaker como comprador. Participantes: quem fala, aparece, só é citado e papel; não inventar atores pelo diálogo.

Formato: categoria/família → ramificação → execução concreta. Talking head é categoria válida quando sustentada; monólogo textual sozinho não comprova rosto em câmera. Podcast em estúdio/ao ar livre pertencem à categoria Podcast; recurso interno como celular não cria formato combinado automaticamente. Separar formato do gancho e corpo somente se houver mudança entre eles; mudança só no CTA não exige dupla categoria. Gancho visual exige quatro registros separados: descrição literal, característica visual do formato, scroll stopper (quando identificável) e relação com fala/texto. Explicar qual expectativa o elemento interrompe. Sem interrupção identificável, registrar essa ausência; não inventar efeito de retenção.

Benefício principal = resultado desejado que o gancho comunica, explícita ou implicitamente. Perguntar: “O que a pessoa quer obter ou deixar de sofrer, e por isso quer esta explicação?”. “Aqui está o motivo de você não conseguir perder peso” comunica **perder peso**; “entender o motivo” é promessa de conteúdo. Usar fala, texto na tela e visual com fontes separadas. Preservar apenas prazo, intensidade e condições sustentados; não criar promessa nova ao explicitar o benefício. Se não há resultado identificável, declarar a ausência, sem preencher com “descobrir o segredo”.

Tópico principal/core topic = assunto específico usado como entrada: objeto, ingrediente, produto citado, tecnologia, notícia, pessoa em um acontecimento ou evento reconhecível. Magnésio é tópico; eliminar o intestino preso é benefício; intestino preso é problema. “Kelly Clarkson perdeu peso” pode ser o assunto/evento; não reduzir ao desejo genérico de emagrecer. Não exigir viralidade para extrair tópico. Dor, medo, benefício, nicho e promessa de conteúdo têm seus campos; não usá-los para preencher tópico ausente.

Separar termos técnicos, nomes de produtos/soluções, loops e nomes chiclete. **Nome chiclete é nome curioso dado ao mecanismo do problema ou da solução**, com referente identificável na peça. Sem referente ao mecanismo, não classificar como nome chiclete. Termo técnico não vira apelido; nome comercial não vira mecanismo. Registrar relações que a peça estabelece e lacunas que ela deixa, sem ligar um ingrediente do gancho ao produto por conta própria.

### 5. Extrair conceito e ângulo sem forçá-los

Conceito do anúncio é situação, relação ou questão específica interessante além de apenas prometer resultado/esconder mecanismo. Descrever ideia e motivo de acompanhar; rótulo “paradoxo” não basta. Conceito de VSL é distinto e não é importado do destino. Conceito pode coexistir com benefício, loop e nome; nem toda peça tem conceito identificável.

Ângulo é perspectiva; emoção dominante orienta os casos emocionais e não precisa ser negativa ou inventada para todo caso. Dor/benefício + ângulo é caminho de criação, não fórmula universal de detecção. Mesma dor/ângulo pode gerar ideias diferentes. Turning point fica na família/microesqueleto, não em campo separado nem no conceito como resumo da história inteira. Aplicar as exclusões e exemplos do módulo específico.

### 6. Extrair construções que sirvam a outros nichos

Para cada bloco existente de gancho, corpo e CTA: família estrutural, microesqueleto INTEGRAL e verbatim integral/localizador. Não entregar apenas o “núcleo” do corpo. Lista de argumentos não substitui microesqueleto do CTA. No resultado estruturado, dividir cada bloco em segmentos consecutivos, cada um com seu verbatim e microesqueleto; a soma deve cobrir o bloco inteiro, na ordem, sem lacunas ou duplicações. Família abstrai funções; microesqueleto conserva construção verbal com campos semânticos funcionais. Não apenas trocar Instagram por [PLATAFORMA] e manter o texto preso ao setor. Não ficar tão genérico que perca relações, sequência, condições ou voz da construção.

Conservar o vínculo de campos à função do mecanismo e dependências visuais, sem importar do destino o que a fonte não disse. Quando a fala exige mostrar resultado, preservar instrução funcional e a referência à prova; não fabricar a prova na aplicação. Construções internas úteis podem ser consultadas sozinhas, vinculadas ao corpo completo, sem ficha independente por frase. Mesma família pode ter diferentes microesqueletos de pergunta/afirmações. Não criar ID de taxonomia que não foi retornado.

### 7. Relacionar variantes, evidência e argumentos

Agrupar copy integralmente idêntica após limpeza estritamente de formatação, preservando origens. ASR/palavras diferentes requerem análise de variantes, não fusão automática. Corpo compartilhado mantém ganchos/CTAs distintos. Repetições confirmadas são forte sinal de escala/validação segundo o autor, não número de vendas nem validação causal de cada elemento. Métricas ficam na execução, período e fonte certos; não somar marcadores ambíguos.

No CTA, registrar os argumentos concretos e sua sequência: convite, conteúdo prometido, aplicação, barreiras, disponibilidade etc. Não exigir todos nem reduzir tudo a “urgência/benefício”. Extrair o CTA que existe; anúncio concorrente que vende produto não será reescrito como convite à aula, nem ativará outro método.

### 8. Conferir, persistir e encerrar

Aplicar checklist no escopo pedido. Revisar os campos contra os trechos disponíveis, incluindo OCR; não basta acrescentar observações visuais ao final de uma ficha textual antiga. Se o visual muda benefício, tópico, conceito ou ângulo, atualizar os campos correspondentes. Preservar cortes já aprovados e transcrição; erro de classificação não exige retranscrição. Guardar fonte, revisão, links de origem, peça, execuções, texto/visual, análise e partes consultáveis. Fonte imutável e ficha editável são distintas. O backend resolve IDs/dono/projeto/chat e confirma recibo; “draft” do pacote não equivale a proibir consulta às fichas automaticamente extraídas. Elas são recuperáveis sem aprovação manual, com status e limitações.

Atualização autorizada reflete-se no editor e na próxima consulta; derivados antigos não viram revisão atual. Falha parcial preserva trabalho independente; falha só na gravação não repete coleta paga. Não anunciar persistência sem retorno verificável. Entregar síntese, ficha e limites relevantes. Encerrar na extração; pedido composto continua pelo coordenador no escopo autorizado, sem campanha nova silenciosa.

## Contrato e conclusão local

O contrato desta versão é `schemas/saida.schema.json`, schema_version 2. Declare `tipo_entrega` (integral, recorte ou reuso) e `tipo_ficha` correspondente. Em toda ficha informe `modalidade`: origem avulsa/mineração própria, destino de indexação e cobertura visual. Não disfarçar pedido integral como recorte para concluir. Ausência real de um elemento é válida; falta de leitura ou de um bloco existente é pendência. Na ficha integral, todo bloco aparece em `blocos` ou em `blocos_ausentes` com motivo real; nunca omitir silenciosamente corpo ou CTA.

Antes de `salvar_artefato(estado=concluido)`, chamar `salvar_resultado_estruturado` com o resultado e o mesmo Markdown exato. O contrato confere campos separados, cobertura dos microesqueletos e presença deles no documento; não certifica compreensão semântica nem desempenho do anúncio. Uma falha mantém a entrega parcial e indica a pendência. Não concluir diretamente por scripts de montagem nem chamar hospedagem/observação visual de extração concluída. Não reprocessar serviços pagos para corrigir classificação quando os insumos já existem.

## Salvamento no repertório do funil — integração local

Na execução com anúncios vinculados a um funil, persistir a extração no próprio funil ao concluir o escopo pedido. Usar `consultar_repertorio`/`ler_do_repertorio` para recuperar o `funil_id` já existente; a relação precisa vir da seleção do usuário, da coleta ou de um destino confirmado. Mesmo nicho, anunciante ou assunto não prova vínculo. Se houver ambiguidade, preservar a ficha no editor e pedir somente o vínculo que falta. Não criar outro funil para contornar a identificação.

1. Salvar a ficha completa em Markdown com `salvar_artefato`, seguindo `templates/ficha-anuncio.md`; manter também a ficha estruturada prevista no contrato desta skill. Não reduzir a análise aos oito campos antigos do repertório.
2. Chamar `indexar_anuncios(funil_id, anuncios)` usando o ID persistido do anúncio. Cada item preserva os metadados efetivamente recebidos: `ad_archive_id`, `page_name`, `page_profile_picture_url`, `ad_library_url`, `primary_text`, `destination_url`, `thumbnail` e `video`/`arquivo_local`. O ID da Biblioteca não é o ID do vídeo. Não preencher avatar com logo do funil, nome com o produto ou texto principal com a fala. Campo ausente continua ausente; URLs completas e texto literal são preservados.
3. No mesmo item, salvar `transcricao` (fala integral disponível), `fala_segmentos` com `inicio`, `fim`, `texto`, `visual` e `texto_tela` quando observados, `dissecacao_markdown` (a ficha completa, não seu resumo), `ficha_skill06` (resultado estruturado) e `fontes_documentos` com ID/versão/hash retornados pelo salvamento. Separar a cena do texto sobreposto. Não inventar visual a partir do áudio. Fichas parciais mantêm cobertura e pendências explícitas.
4. Releia `ler_do_repertorio(funil_id, anuncio_id)` e confira identidade, texto principal, vínculo, conteúdo integral e fontes. Só declarar salvo depois do retorno e conferência. Uma nova análise atualiza o mesmo anúncio, preservando os demais anúncios e a VSL.

A página do repertório apresenta identidade e texto principal como referência da Biblioteca; o detalhamento apresenta transcrição e ficha da Skill06. Isso não altera as regras do método nem autoriza compra de mídia adicional ou publicação no repertório global.


## Contrato operacional — análise audiovisual e indexação

1. Reutilize a hospedagem confirmada no Twelve Labs. Um vídeo com player funcionando ainda precisa de uma tarefa audiovisual. Nunca derive cenas da fala.
2. Para completar anúncio já indexado: `analisar_anuncio_repertorio(funil_id, anuncio_id)`. A ferramenta reutiliza o asset hospedado, retoma a mesma tarefa e salva o resultado visual no anúncio. Repetir enquanto preparando/processando; não recriar upload. Para material avulso, usar iniciar_analise_audiovisual e consultar_analise_audiovisual.
3. Leia as observações completas retornadas e revise formato, gancho visual, participantes, cenas, texto na tela E os campos de comunicação (benefício, tópico, conceito, ângulo, emoção, nomes e relações) na ficha da Skill06. Preserve a transcrição literal e os limites reais do serviço. Um resultado parcial não vira integral.
4. Use sempre ad_archive_id e o ID local retornado. Indexar atualiza esse anúncio, sem criar outra ficha depois da coleção bruta. Complete metadados reais da coleta quando já disponíveis.
5. `indexar_anuncios` retorna cobertura por item e analise_integral_concluida. Se false, não anunciar todos como dissecados: continuar os itens pendentes no escopo autorizado. Se uma falha impedir conclusão, informar quantos foram hospedados, transcritos, visualmente analisados e quais pendências permanecem.
6. O pedido de N anúncios completos exige conferir N IDs, N mídias reproduzíveis, N transcrições, N resultados visuais e N fichas atualizadas. Documento de lote salvo não substitui os anúncios gravados no funil. Releia o funil e a ficha antes de encerrar.

7. Prefira `video_hd_url` da coleta para análise; uma versão SD pode ser hospedável e estar abaixo de 360×360, sendo recusada na análise visual. Quando isso ocorrer, use a versão HD do MESMO ID Meta e preserve a origem e o recibo anterior. Não subir novamente os vídeos já aceitos.
