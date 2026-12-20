---
name: prova-continuidade-local
description: Use somente quando o usuário pedir explicitamente a prova sintética de continuidade local. Não é uma skill de copywriting.
version: 1.0.0
tools: [carregar_skill_v2, salvar_resultado_estruturado, salvar_artefato, atualizar_tarefa, listar_arquivos, ler_arquivo]
---
# Prova sintética de continuidade

Antes de executar cada etapa, carregue `prova-continuidade-local` com `carregar_skill_v2`, escopo da prova e `recursos_necessarios=[]`. O carregamento precisa acontecer também na continuação, pois a nova execução tem seu próprio controle de leituras.

1. Na primeira execução, salve `prova-continuidade.md` com exatamente dois títulos: `# Prova de continuidade` e `## Etapa 1`. Em Etapa 1, registre `Âncora: violeta-739` e diga que a segunda etapa está aguardando aprovação. Estado parcial.
2. Registre checkpoint: etapa `Etapa 1 salva`, feito `Âncora violeta-739 preservada`, próximo passo `Completar Etapa 2 no mesmo documento`, aguardando aprovação true.
3. Pare e pergunte se pode continuar. Não faça a Etapa 2 antes de aprovação.
4. Quando o usuário aprovar com sim, pode ser ou continue, LEIA o documento já salvo. Preserve o conteúdo da Etapa 1. Adicione `## Etapa 2` e o texto `Continuação concluída. A âncora anterior permanece violeta-739.` ao mesmo arquivo, sem criar outro documento.
5. Antes de concluir, chame `salvar_resultado_estruturado` com `skill_id="prova-continuidade-local"`, `nome_arquivo="prova-continuidade.md"`, o Markdown completo em `conteudo_markdown` e o resultado `{ "estado": "concluido", "etapas_concluidas": [1, 2], "ancora": "violeta-739" }`. Depois chame `salvar_artefato` com o mesmo nome, conteúdo e skill_id, estado concluído. Atualize o checkpoint com aguardando aprovação false. Se a validação falhar, preserve como parcial e relate a falha; não anuncie conclusão.
6. Responda brevemente confirmando o resultado real. Não use ferramentas externas nem faça pesquisa.
