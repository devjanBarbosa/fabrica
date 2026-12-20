# Dependências — Skill10 Escrita

## Ferramentas registradas

- `listar_arquivos`, `ler_arquivo` — briefing/contexto/referências.
- `consultar_repertorio`, `ler_do_repertorio` — somente referências explicitamente pertinentes.
- `salvar_artefato`, `salvar_resultado_estruturado`, `atualizar_tarefa` — persistência.

## Integrações externas

Nenhuma API externa nova é necessária para o núcleo da escrita. Pesquisa factual ou extração audiovisual devem ocorrer antes, nas skills apropriadas.

## Regra de ambiente

O executor local não possui shell/Python/browser livre salvo quando anunciado por ferramenta MCP. A skill não deve tentar implementar integrações durante escrita.

## Regra de referência

O briefing aprovado é a fonte estratégica. Repertório serve como modelagem de execução, não como autorização para importar decisões incompatíveis.
