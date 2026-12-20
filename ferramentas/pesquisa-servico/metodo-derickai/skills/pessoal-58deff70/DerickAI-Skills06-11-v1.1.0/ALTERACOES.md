# ALTERAÇÕES — Skills06–11 v1.1.0

## Correções metodológicas aplicadas

### Skill08 — Nome Chiclete
- Restaurada a riqueza útil do método antigo: Mecanismo Viral, Paradoxo, Timing, arquitetura de slots, amplificador, filtros qualitativos, ressonância e colisão.
- Mantidas as correções atuais: MP/MF/MS podem ser nomeados; nenhum é universalmente obrigatório; MF pode ser âncora principal; renda extra não usa MP como Nome Chiclete.
- Explicitamente revogadas regras antigas de par obrigatório, Nome Chiclete obrigatório em toda VSL, primeiros 30%, cabeça rígida por nicho e frequência de corpus como lei.

### Skill09 — Briefing
- Adicionado recurso autocontido de Fascinations.
- Briefings que usam Fascinations agora apontam para esse recurso sem reativar o processo legado de Gancho/Headline.

### Skill10 — Escrita
- Restaurada a microscopia de escrita que havia sido resumida demais: batidas mentais, átomo persuasivo, conectores/rehooks, concretude, verbos/pronomes, disciplina de adjetivos, números com função, analogias, emoção por implicação, contraste, benefícios, oralidade/partitura, frase natural, fragmento-eco, pivô dramático vazio, lei do beneficiário, sintagmas concretos, passagens de revisão e vícios de IA.
- Preservada a arquitetura nova: briefing decide O QUE; writer decide COMO; escrita por bloco; costura invisível; paragrafação Derick; patch explícito de fronteira; ordem de produção atual.
- Regras legadas conflitantes continuam revogadas: Nome Chiclete obrigatório, primeiros X%, 7 cláusulas universais da Lead, frequência de corpus como lei e estrutura mesclada rígida.
- Adicionado recurso de Fascinations para Lead/Big Offer/Close.

### Skill11 — Revisão
- Auditoria ampliada para cobrir frase natural, micro-linhas, fragmento-eco, pivôs vazios, sintagmas irreais, benefícios/beneficiário e Fascinations.
- Mantida separação auditor × writer: revisão não reescreve arbitrariamente.

## Ajustes de integração/empacotamento

- Todas as Skills06–11 foram incrementadas para `1.1.0`.
- Skill06 declara `buscar_artefatos`, `consultar_google_trends` e `listar_tendencias_google`, já existentes no ambiente atual.
- Skill07 mantém Google Trends como integração disponível e declarada.
- Skill08 passa a declarar Google Trends para o ramo de Timing.
- Dependências de Skill09/11 atualizadas: Twelve Labs já está integrado no ambiente, mas deve ser consumido pela etapa de extração quando necessário; Briefing/Revisão não precisam chamá-lo por padrão.
- Recursos relativos verificados; nenhum arquivo depende de Downloads/Obsidian/GitHub para executar o método empacotado.

## Não alterado

- Ordem 06→07→08→09→10→11.
- Skills01–05.
- Aplicativo local, backend, MCP ou APIs.
- Schemas de saída existentes, exceto validação de sintaxe.
