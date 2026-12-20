# Adaptação para DerickAI Local

Fonte: Downloads/derick-ai 5. Versão local do pacote: 1.0.0 (a fonte não declara versão semântica). Os originais e recursos foram preservados byte a byte; o ponto de entrada recebeu mapeamento de ambiente, sem substituir o método.

## Acesso e persistência

Caminhos dentro deste pacote são relativos a ele. Para ler, use os caminhos completos retornados pelo carregador, que já incluem a pasta de importação. `listar_arquivos()` lista somente anexos e documentos autorizados; não aceita parâmetro de área. `consultar_repertorio(consulta="", pais=..., nicho=..., escopo=..., inicio=0, limite=30)` aceita filtros e paginação. Use o recorte do pedido e repita com `inicio=proximo` até `proximo=null`; a primeira página não representa o acervo inteiro. Respeite `origem` e o escopo solicitado: falha do global não permite tratá-lo como vazio nem trocar por material pessoal sem indicação. `ler_do_repertorio(funil_id, anuncio_id)` recupera o item pelo ID retornado. Para funil global, a resposta é um índice: leia as seções necessárias com `ler_secao_repertorio(funil_id, secao, inicio=0, limite=45000)` seguindo `proximo` até null. Confira que `versao` permanece a mesma entre partes; se mudar, reinicie a leitura dessa seção e não misture versões. Índice, nomes e contagens não substituem transcrição ou análise. Não aceite caminhos de pastas antigas como IDs. Dados ausentes não são fonte analisada. Não ler a pasta Downloads durante a execução.

As referências auxiliares mantêm a redação da origem e descrevem o ambiente antigo. Menções a conhecimento pré-carregado não valem aqui: ler o recurso correspondente. Chamadas antigas não são ferramentas disponíveis. As decisões explícitas do usuário neste projeto prevalecem sobre exemplos e documentos históricos.

`salvar_artefato` e `salvar_resultado_estruturado` são a persistência de documentos na conversa/projeto. Não são publicação ou indexação em galeria DTC/orgânica. Em resultado parcial, registre a pendência no JSON e no texto; salve o documento como parcial. Não reescreva arquivos aprovados sem pedido. Nome do arquivo deve ser o mesmo nas duas ferramentas de saída.

O schema de saída é um envelope técnico novo, curto e explícito, sem alegação de equivalência semântica automática. `fontes` são referências reais da execução, nunca os exemplos do método tratados como campanha do usuário. O checklist e decisões vêm do método, não de regras novas do schema. Não preencher lacunas só para cumprir campos.

## Rota de native DTC

Ler integralmente `referencias/escrita-long-form-native-ads.md` e `referencias/regras-dtc.md` a cada execução. Não aplicar a lei de anúncio VSL (produto proibido/CTA aula gratuita) à peça DTC. A peça segue o idioma do mercado; decisões, relatório e explicações em PT-BR.

`consultar_dtc` e `anexar_peca_dtc` não existem no executor local. A árvore de marcas e a filtragem automática por tag não foram importadas. Consultar `listar_arquivos` e as referências DTC efetivamente fornecidas, com a tag por peça comprovada nos metadados; ler as dissecações pertinentes. Catálogo genérico de funis não prova que as 73 peças do corpus-fonte estejam disponíveis. Não copiar o nicho da marca para todas as peças.

Se não houver referência DTC acessível na tag, declarar a lacuna e usar os moldes gerais do documento-mãe, exatamente como a skill original permite. Priorizar as três peças de maior longevidade quando esses dados existirem; não inventar datas, estrelas ou performance. A ausência do corpus não impede o caminho explicitamente permitido pelo método; um insumo essencial de produto/mecanismo continua obrigatório.

Salvar o anúncio e suas decisões como artefato da conversa/projeto. A publicação/indexação na galeria DTC é uma capacidade ausente, separada da escrita. Não afirmar que ela foi realizada. `medir_escrita(..., informativo=True)` é opcional e suprime o veredito VSL; a revisão de qualidade desta peça continua pelas Partes VI–VIII do documento-mãe.

A dupla passada de revisão é um procedimento explícito do executor nesta skill; o backend local não garante duas chamadas de modelo. Registrar o checklist de revisão na entrega, sem expor raciocínio interno nem afirmar enforcement inexistente.

## Checklist por regime e família

A Parte I separa a peça que vende dentro da peça que entrega o clique; a família G5 dispensa expressamente vilão e mecanismo. Essas condições prevalecem sobre a lista genérica da Parte VIII e os campos genéricos da entrega. No entrega-clique, não exigir os blocos de compra nem uma explicação completa do mecanismo. No depoimento curto G5, marcar vilão/mecanismo e eventual analogia ausente como `não se aplica — G5`, sem inventá-los para preencher a ficha. Nas peças longas das demais famílias, preservar os blocos que o regime exige. A revisão continua conferindo todos os itens, distinguindo violação de item que não se aplica. Os originais permanecem preservados.
