---
name: pesquisar-organico-youtube
description: Coletar e contextualizar comentários do YouTube para pesquisa de público, agrupando repetições com comentários originais e fontes. Entrega insumos para consolidação do avatar, sem substituir essa etapa.
---

# Skill04 — Pesquisar comentários orgânicos no YouTube

Estado: candidato local. Não declarar validação real ou publicação sem recibo da execução correspondente.

## Entrada e fronteira

Receber da Skill01 nicho, país, idioma, data da pesquisa e as 20 keywords aprovadas: 15 amplas e 5 específicas. Reaproveitar as keywords, incluindo soluções populares do mercado. Não restringir as buscas à categoria do produto do usuário. Se faltarem país, nicho ou lista, recuperar o plano; se inexistente, solicitar à Skill01 esse planejamento.

Usar somente YouTube, em todos os países. Não consultar Reddit. Não ampliar país ou idioma silenciosamente. A Skill04 coleta, contextualiza e organiza repetições. A futura Skill05 cruza esses achados com as referências comerciais e consolida o avatar. Popularidade de vídeo não comprova venda nem representa toda a população.

## Descoberta

1. Consultar todas as 20 keywords com filtro nativo do YouTube “Este ano” e ordenação por visualizações. Registrar filtro enviado e data da consulta. Não substituir o filtro por “desde janeiro” nem ordenar apenas uma amostra sem filtro temporal e declarar equivalência.
2. Conferir título, descrição, miniatura e, quando necessário, conteúdo ou transcrição para estabelecer pertinência. Registrar o motivo concreto de inclusão/exclusão.
3. Incluir dicas, explicações, experiências pessoais, problemas, notícias e fofocas realmente relacionadas ao nicho. Notícia sobre como uma celebridade emagreceu pode entrar. Música que apenas coincide com uma keyword ou emagrecimento de personagem no Roblox não entra. O rótulo entretenimento sozinho não exclui.
4. Não inferir nacionalidade, idade ou gênero dos comentaristas pelo idioma ou título. Resultado ambíguo permanece pendente até conferência; não coletar comentários como se a pertinência estivesse confirmada.
5. Para cada keyword, procurar até seis vídeos novos elegíveis, por visualizações decrescentes. Priorizar >=300.000; completar com os próximos mais vistos entre 50.000 e 299.999. Exemplo: quatro acima de 300.000 mais dois com 280.000 e 250.000. Não exigir completar seis quando não houver candidatos elegíveis.
6. Deduplicar globalmente pelo ID do YouTube. Guardar todas as keywords que encontraram cada vídeo, mas coletá-lo uma vez. Quando aparecer um vídeo já selecionado, continuar pelos próximos resultados para tentar acrescentar seis novos naquela keyword. Não atribuir o mesmo vídeo a duas vagas de coleta.
7. Só habilitar a faixa de 5.000 a 49.999 se NENHUMA das 20 buscas concluídas encontrar vídeo pertinente com pelo menos 50.000. Uma única referência pertinente acima desse piso impede essa exceção global. Falha, timeout ou limite de resultados não prova inexistência. Nesse caso registrar cobertura parcial, sem acionar a exceção.
8. Na exceção, manter período, pertinência, ordem por views e deduplicação. Nunca selecionar abaixo de 5.000. Nunca trocar esses cortes para preencher a lista.
9. Teto: 120 vídeos únicos. Registrar buscas completas, parciais ou com erro, resultados inspecionados, exclusões, duplicados e vagas não preenchidas. Usar continuação real disponível; se a ferramenta parar sem esgotar resultados, declarar esse limite em vez de dizer que não existem mais vídeos.

## Comentários

Para cada vídeo, começar pela ordem “principais” e avançar até dez comentários úteis únicos ou até esgotar os comentários acessíveis. Dez é teto de comentários aceitos, não teto de comentários brutos inspecionados.

Aceitar conteúdo relacionado ao assunto: experiência, desejo, dificuldade, pergunta, crença, objeção ou avaliação concreta. “Amei”, emojis isolados, spam, divulgação e mensagens sem informação pertinente não ocupam vaga. Não excluir uma opinião por discordar do usuário ou da oferta. Não inventar complemento para tornar um comentário útil.

Deduplicar pelo ID do comentário. Cópias evidentes não multiplicam evidência. Preservar original, ID, autor quando disponível, vídeo, link recuperável, data quando disponível e contexto necessário de resposta. Se não houver permalink, fornecer URL do vídeo e ID real; não fabricar link ou data. Tradução PT-BR acompanha o original estrangeiro, sem substituí-lo.

Registrar quantos comentários foram examinados, descartados e aceitos. Se a coleta não permite continuar depois dos descartes, informar a limitação; não fingir dez úteis. Teto de 1.200 comentários aceitos; a leitura bruta pode ser maior para remover ruído.

## Repetições e contexto

Agrupar pelo significado específico, não só palavras iguais. “Quero que meu marido perceba que emagreci” e “Queria que meu marido me achasse bonita novamente” podem sustentar reconhecimento pelo marido. Reconhecimento no trabalho não é automaticamente o mesmo desejo.

Considerar padrão a investigar a partir de cinco comentários distintos expressando a mesma ideia. Expor quantidade de comentários, autores identificáveis e vídeos, sem tratar repetição do mesmo autor como várias pessoas. Curtidas não viram ocorrências. Autor desconhecido permanece desconhecido. Guardar ocorrências abaixo de cinco como isoladas, sem promovê-las a conclusão sobre o mercado.

Preservar opiniões contrárias e contexto do vídeo: uma pergunta direcionada pelo apresentador pode concentrar respostas. Não converter comentários em fatos sobre eficácia de produto. Não produzir avatar definitivo nesta etapa.

## Entrega em Markdown no editor

1. Resumo concreto: país, período/filtro, 20 keywords pesquisadas ou pendentes, vídeos únicos e comentários úteis coletados.
2. Cobertura por keyword: resultados inspecionados, vídeos novos selecionados, duplicados, exclusões, faixa de views, estado da busca e motivo de faltarem vagas.
3. Vídeos: título, canal, URL, publicação e views observadas, keywords de origem e motivo de pertinência. Campo não retornado = não disponível.
4. Comentários: original, tradução se necessária, fonte, autor disponível e contexto. Referenciar uma única cópia de cada comentário.
5. Repetições: ideia em linguagem simples, contagens, IDs dos comentários que sustentam, exemplos originais e limites da amostra. Separar padrões com cinco ou mais das observações isoladas.
6. Encaminhamento à Skill05: artefato completo, fontes, repetições, divergências e lacunas. Não iniciar consolidação sem o encaminhamento do fluxo.

## Ferramentas e execução

Usar pesquisar_organico_youtube em quatro chamadas de cinco keywords, filtro year/views fixo. Para manter atribuição exata quando o actor não retornar a keyword, executar cada keyword separadamente. Começar com 30 resultados brutos por termo; quando faltar vídeo útil e houver possibilidade de mais resultados, ampliar para 60, 120 e até 300, deduplicando. Esses são tamanhos técnicos de coleta, não pisos editoriais. Ao atingir limite técnico, registrar busca parcial, nunca esgotada. País solicitado é conferido editorialmente: o actor não garante localização da audiência.

Consultar coleta_id até estado terminal; usar inicio/proximo_inicio para ler todas as páginas do dataset já pago. completo significa apenas dataset lido. Não repetir criação enquanto existir coleta em andamento.

Normalizar registros reais e revisar pertinência/período/mercado com motivo e fonte. Chamar selecionar_videos_organicos com as 20 buscas, inclusive falhas. Marcar esgotada somente com evidência de fim da busca, nunca pelo status SUCCEEDED sozinho. A função aplica piso global e deduplicação, não decide pertinência.

Usar coletar_comentarios_organicos com o actor Apidojo mExYO4A2k9976zMfA, sort=top, inicialmente 20 brutos por vídeo. Uma chamada por vídeo: maxItems é global ao run, não por vídeo. Respostas a comentários ficam desativadas nesta coleta. Chamar selecionar_comentarios_organicos com julgamento util/motivo para cada ID e dez aceitos por vídeo. Se faltar, ampliar a 40, 80, 160, 320, 640, 1000; guardar e deduplicar os resultados anteriores. Sem cursor de origem, cada ampliação é nova coleta paga; não declarar retomada. Ao limite técnico ou erro, entregar menos e declarar motivo. Não ativar filtro de data dos comentários, que mudaria a ordenação para recentes.

A normalização preserva ID original, URL do vídeo, texto, autor e posição original retornada. Não reconstruir comentários a partir de título/descrição. Para grupos, referenciar IDs aceitos; função verifica existência e conta autores/vídeos. Tradução e agrupamento semântico são trabalho da skill.

Salvar ficha Markdown pelo fluxo carregar_skill_v2 → salvar_resultado_estruturado (mesmo Markdown) → salvar_artefato. Falha de fonte resulta em estado parcial. Encaminhar resultado à pesquisar-e-consolidar-avatar (Skill05); pesquisa externa incompleta não deve ser apresentada como finalizada.

## Falhas observadas nos testes reais

O actor de busca pode retornar uma linha error=NO_VIDEOS sem ID: não contar como vídeo nem atribuir views zero. Se necessário, repetir uma vez a mesma consulta; se persistir, registrar retorno do provedor e a limitação, sem afirmar ausência no mercado.

O Apidojo pode terminar SUCCEEDED com zero comentários mesmo quando uma coleta anterior do mesmo vídeo trouxe comentários. Conservar a coleta anterior, repetir uma vez a solicitação que veio vazia; se persistir, registrar falha inconclusiva, não esgotamento. Não trocar automaticamente para um actor mais caro.

A ordem de gravação dos vídeos no dataset pode diferir da ordem de visualizações devido à coleta paralela. Ordenar pelos valores viewCount antes da seleção; não concluir que o primeiro registro é o mais visto. Preservar o filtro de busca original.

Comentários idênticos de autores diferentes podem expressar repetição real: não eliminá-los só por terem as mesmas palavras. Remover o mesmo ID recebido novamente e cópias do mesmo autor. Identificar resumos do próprio vídeo como tal: repetição das instruções do apresentador não prova uma crença espontânea do público. Likes não multiplicam ocorrências.
