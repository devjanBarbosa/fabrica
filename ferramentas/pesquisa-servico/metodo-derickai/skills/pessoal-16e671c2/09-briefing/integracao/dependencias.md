# Dependências — Skill09 Briefing

## Ferramentas registradas

- `listar_arquivos`, `ler_arquivo` — recuperar decisões e fontes da campanha.
- `consultar_repertorio`, `ler_do_repertorio` — localizar referências de modelagem.
- `buscar_web` — apenas lacunas específicas; briefing não deve reexecutar pesquisa ampla sem necessidade.
- `salvar_artefato`, `salvar_resultado_estruturado`, `atualizar_tarefa` — persistência/checkpoints.

## Dependência de Skills01–05

O briefing consome artefatos produzidos por pesquisa/extração. Ele não deve substituir Skill02/03/04/05 quando falta a própria análise especializada.

Especialmente para Ads, preferir extrações da Skill05 com:

- Hook/Body/CTA;
- visual separado da fala;
- formato;
- speaker;
- conceito/ângulo quando sustentados;
- benefícios/provas/resultados diferenciados;
- microesqueletos/famílias funcionais.

## Integrações novas

Nenhuma integração externa nova é obrigatória para a lógica de briefing. Se uma referência audiovisual ainda depende de Twelve Labs ou outra capacidade pendente, a lacuna pertence à etapa de extração, não deve ser escondida pelo briefing.
