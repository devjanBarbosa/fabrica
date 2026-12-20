# Dependências — Skill09 Briefing

## Ferramentas registradas

- `listar_arquivos`, `ler_arquivo` — recuperar decisões/fontes.
- `consultar_repertorio`, `ler_do_repertorio` — referências de modelagem.
- `buscar_web` — somente lacunas específicas; não reexecutar pesquisa ampla sem necessidade.
- `salvar_artefato`, `salvar_resultado_estruturado`, `atualizar_tarefa` — persistência/checkpoint.

## Dependência de Skills01–05

O briefing consome artefatos produzidos por pesquisa/extração. Ele não substitui Skill02/03/04/05 quando falta a própria análise especializada.

Para Ads, preferir extrações da Skill05 com Hook/Body/CTA, visual separado da fala, formato, speaker, conceito/ângulo quando sustentados, benefícios/provas/resultados diferenciados e microesqueletos/famílias funcionais.

## Audiovisual

Twelve Labs já está integrado no ambiente por `iniciar_analise_audiovisual` e `consultar_analise_audiovisual`, mas **Skill09 não precisa chamar essas ferramentas por padrão**. Se o briefing exige evidência visual que ainda não foi extraída, retornar à etapa/skill de extração adequada e consumir o resultado confirmado depois.

## Integrações novas

Nenhuma integração externa nova é obrigatória para a lógica de briefing.
