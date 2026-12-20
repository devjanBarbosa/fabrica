# Integração da skill de mecanismo

ID estável: `mecanismo`, chamada Skill7 pelo usuário; pacote legado usava número 06. Resolver outras capacidades por nome: pesquisar-e-consolidar-avatar, extração/dissecação de VSL, Big Idea/conceito (`conceito-correlacao`), nome chiclete e briefing. Não renumerar IDs existentes nem importar um método antigo só pelo número.

## Entrada de público

Skill5 entrega `decisao_publico`, `mapa_vsl_clusters`, clusters, crenças, recusas, campanhas/fontes, `vida_cotidiana`, `relacoes_vida_problema` e `pontos_de_contato`. Escolha do usuário prevalece. Delegação usa os mesmos clusters atingidos pelas VSLs qualificadas que mais vendem, examinando todas as disponíveis pertinentes e declarando limites do ranking. Não substituir por popularidade orgânica. Ausência da decisão exige resolver essa pendência, não repetir toda a pesquisa.

## Ferramentas reais

Usar somente capacidades anunciadas: listar_arquivos, ler_arquivo, buscar_artefatos para recuperação autorizada, consultar_repertorio/ler_do_repertorio, buscar_web para lacuna objetiva, consultar_google_trends/listar_tendencias_google para sinais de conteúdo. Busca relativa não comprova compra nem escala. Salvar com salvar_resultado_estruturado, salvar_artefato e atualizar_tarefa. Falha de fonte registra pendência; não inventa nota.

## Saída e ordem de gravação

Registro privado de acordo com schemas/saida.schema.json, contendo público herdado, estado do trabalho, mapa de entradas, funções, duas metodologias, lista de propostas com MP/MF/MS, critérios por polo, referências, cadeia, contatos, tese, comparação e escolha. Sem teto de duas alternativas. Escolha é ID de uma proposta, preservando o conjunto e distinguindo recomendada de escolhida.

Contrato local: carregar skill com escopo e recursos; ler recursos obrigatórios; chamar salvar_resultado_estruturado com resultado e Markdown exato; depois salvar_artefato com mesmo nome/conteúdo. Checkpoint pode ser parcial. Ficha comparativa pronta pode estar completa_no_escopo e aguardando_escolha; não afirmar trio aprovado por causa da gravação.

Downstream recebe o ID escolhido e sua ficha integral, a decisão de público, fontes e a base do mecanismo (problema ou oportunidade, com ou sem vantagens sobre as soluções comuns/dominantes). As vantagens nunca viram uma base isolada. Não avançar a conceito, naming ou escrita sem pedido/aprovação pertinente.

Precedência: decisão explícita atual do usuário → artefatos vigentes → método atual → referências legadas. Não sobrescrever decisões por nova pontuação. Preservar dados privados e versões; salvar não publica no repertório global.

## Ferramentas do método (1.4.0)

`consultar_metodo(peca)` traz as peças do servidor: `conceitos/031-contact-point`, `032-problem-mechanism`, `033-opportunity-mechanism`, `034-function-mechanism`, `035-solution-mechanism` e `modelos/03.1-mecanismo` são obrigatórias (o app confere antes de salvar). Peça em partes quando a resposta disser `partes` (`<peça>~2`). Nas fichas de VSL da dissecação nova, leia a seção do mecanismo (3.1) com `ler_secao_repertorio`, e não o funil inteiro.

## Quem lê a entrega (1.4.0)

- `conceito-correlacao` (Big Idea): o MP, o MF e o MS aprovados.
- `nome-chiclete`: o Núcleo do MP, do MS ou do Mecanismo da Oportunidade (o que eles são), nunca a função.
- `briefing-vsl` 2.0.0, operação Tese: a seção `## Mecanismo escolhido` vira a 3.1 Mecanismo e a Base do mecanismo; o Núcleo do Mecanismo da Função é o Desejo Necessário da 3.2.
- `escrita-marketing-thesis`: a cadeia, pela ficha-briefing.

Os rótulos são os de `docs/release-1.0.50/contratos/mecanismo.md` (os da seção 3.1 da ficha). No registro estruturado, a cadeia vai em `propostas[].cadeia` e o caminho em `caminho`; `mp`, `mf` e `ms` (texto) continuam com a explicação completa de cada polo, e `tipo_tese` continua com os nomes antigos (`causa_raiz`, `nova_oportunidade`, `…_com_solucao_superior`).
