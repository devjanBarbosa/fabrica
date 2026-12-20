# Dependências — Skill07 Correlação/Conceito

## Ferramentas registradas

- `listar_arquivos`, `ler_arquivo` — recuperar mecanismo/pesquisa.
- `buscar_web` — notícias, fatos, crenças e elementos atuais específicos quando necessário.
- `consultar_repertorio`, `ler_do_repertorio` — precedentes e construções do mercado.
- `salvar_artefato`, `salvar_resultado_estruturado`, `atualizar_tarefa` — persistência.

## Google Trends específico

**INTEGRADO E VERIFICADO — 12/09/2026.** A chave SerpAPI existente atende às duas ferramentas MCP:

- `consultar_google_trends(consulta, geo='BR', periodo='now 7-d', tipo='TIMESERIES', propriedade='', idioma='pt', fuso_minutos=180)`: série de interesse; `RELATED_QUERIES` para consultas relacionadas, `RELATED_TOPICS` para assuntos e `GEO_MAP_0` para regiões. Relacionados/regiões aceitam um termo; séries aceitam até cinco separados por vírgula. Períodos incluem `now 7-d`, `today 1-m` (30 dias) ou intervalo explícito `YYYY-MM-DD YYYY-MM-DD`.
- `listar_tendencias_google(geo='BR', horas=168, idioma='pt', inicio=0, limite=50, recibo_id='')`: tendências sem palavra-chave. Janelas de 4, 24, 48 ou 168 horas. Retorna página e `proximo_inicio`; continue com o `recibo_id` retornado até `completo=true`, sem repetir a consulta externa. Não representa varredura sem keyword de 30 dias.

Ambas guardam consulta, origem, data da coleta, cobertura e dados do provedor. Interesse relativo não prova volume absoluto, vendas ou eficácia de copy. Dados ausentes não viram zero. Resultados relacionados vazios e pontos parciais devem ser declarados como tais.

- **Etapa afetada:** matéria-prima de correlação/tendência.
- **Bloqueia o fluxo principal?** Não. A skill pode funcionar com pesquisa, web, notícias e repertório existentes.
- **Verificação real:** série BR/7 dias, consultas relacionadas BR/30 dias e varredura BR/7 dias retornaram sucesso pelo MCP. A lógica de assuntos/regiões passou em testes de contrato; não foi feita consulta paga desses dois tipos nesta verificação.

## Regra de ambiente

Não inventar nomes de comandos para integrações pendentes. Se uma capacidade não estiver anunciada na sessão, declarar a lacuna e continuar pelos ramos válidos do método.
