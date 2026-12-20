# Dependências — Skill06 Mecanismo

## Ambiente

Executor local DerickAI via Claude Code/Opus. Usar somente ferramentas MCP realmente anunciadas na sessão.

## Ferramentas registradas utilizadas

- `listar_arquivos` — localizar pesquisa/artefatos atuais.
- `ler_arquivo` — ler fontes e artefatos por partes.
- `buscar_artefatos` — recuperar material de outra conversa somente quando houver pedido/necessidade explícita de recuperação.
- `buscar_web` — preencher lacunas objetivas de evidência; resultado de busca não equivale a leitura integral de página.
- `consultar_google_trends` / `listar_tendencias_google` — sinais de tendência quando relevantes aos critérios; interesse relativo não prova vendas/causalidade.
- `consultar_repertorio` / `ler_do_repertorio` — precedentes e marketing interno/externo quando pertinente.
- `salvar_artefato` — documento humano.
- `salvar_resultado_estruturado` — registro privado estruturado.
- `atualizar_tarefa` — checkpoint/continuidade.

## Integrações externas adicionais

Nenhuma nova integração é obrigatória para o núcleo desta skill. Estudos, notícias e fontes abertas podem ser pesquisados pelas capacidades já disponíveis. Se uma fonte necessária não puder ser acessada, registrar a lacuna no critério correspondente; não transformar ausência em zero ou fato negativo.

## Regra de precedência

1. decisão explícita e aprovada do usuário na campanha;
2. artefatos atuais aprovados do projeto;
3. método desta skill;
4. pesquisa/repertório atual;
5. materiais legados apenas como referência.

Não importar Documento Mestre, “Critério Dominante” como T3 atual ou estruturas legadas em conflito.
