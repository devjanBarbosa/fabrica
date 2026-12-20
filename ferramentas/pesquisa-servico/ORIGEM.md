# De onde vem o serviço de pesquisa (Etapas A, B e C, 30/11/2026)

**Origem:** o DerickAI Founders 2.0.1, em `~/Documents/DerickAI-Founders-Distribution-2.0.1-internacional/` (o programa em `client/`, o servidor de acesso em `gateway/`). É a mesma versão que a máquina do ScaleBrain roda hoje como servidor "metodo" (`data/derickai/client`, `runtime/version.json` = 2.0.1; os arquivos `connectors/` e `connectors/runtime_modules/` usados aqui são iguais nas duas pastas).

**Plano e decisões:** `docs/referencia/migracao-pesquisa-derickai.md`, `docs/referencia/migracao-pesquisa-ferramentas.md` (seção 8), `docs/referencia/migracao-pesquisa-etapa-a.md` `docs/referencia/migracao-pesquisa-etapa-b.md` e `docs/referencia/migracao-pesquisa-etapa-c.md` (o navegador).

As seções abaixo vêm da Etapa A (as 21 ferramentas pequenas), da Etapa B (as outras 53) e da Etapa C (as 7 do navegador, com o instantâneo à parte em `testes/esquemas-origem-navegador.json`). Nas duas, cada ferramenta tem **o mesmo nome, a mesma descrição e os mesmos parâmetros** da origem, inclusive as descrições trocadas no fim do `local_tools.py` com os recursos ligados; o teste confere as 74 contra a origem (`testes/esquemas.py`, `testes/esquemas-origem.json`).

A impressão digital é o começo do sha256 do arquivo.

## Copiados sem mudança

| Arquivo aqui | Origem | sha256 |
|---|---|---|
| `connectors/agregar_recibos.py` | `client/connectors/agregar_recibos.py` | `284a81566192` |
| `connectors/limites.py` | `client/connectors/limites.py` | `8cdfcbcb2a60` |
| `connectors/validation_retry.py` | `client/connectors/validation_retry.py` | `8ed7b31cacc9` |
| `connectors/runtime_modules/research_rules.py` | `client/connectors/runtime_modules/research_rules.py` | `0f5b711422a5` |
| `connectors/runtime_modules/research_inspection.py` | `client/connectors/runtime_modules/research_inspection.py` | `d581b3c8c328` |
| `connectors/runtime_modules/event_log.py` | `client/connectors/runtime_modules/event_log.py` | `e1ce19e434b1` |
| `media_extract.py` | `client/media_extract.py` | `923ad0a58c96` |
| `portable_lock.py` | `client/portable_lock.py` | `4cbedc141f31` |
| `connectors/runtime_modules/research_quiz.py` (Etapa C) | `client/connectors/runtime_modules/research_quiz.py` | `aa0c0c4b00fe` |
| `connectors/visual_probe.py` (Etapa C) | `gateway/visual_probe.py` (igual a `client/connectors/visual_probe.py`) | `c5946a6994df` |

## Copiados com mudança

**`serpapi_trends.py`** (de `client/serpapi_trends.py`, `63cbd050714b`)
- O endereço `https://serpapi.com/search.json` passa a vir de `enderecos.url('serpapi', '/search.json')`. É uma linha, mais o import.

**`core.py`** (de `client/core.py`, `94624641b11a`)
- `DATA` deixa de ser a pasta fixa `client/data`. `dados()` é a pasta da conversa que está chamando: `PESQUISA_DADOS/<conta>/<conversa>/`. Cada `DATA/...` virou `dados()/...`.
- A criação das pastas ao abrir o módulo saiu: `contexto.dados()` cria as mesmas pastas, uma vez por conversa.
- `scope()` lê a chamada do contexto (`contexto.py`), não o ambiente (`DEMO_CID`, `DEMO_PID`, `DEMO_EID`):
  - CID é a execução da trilha, como o ScaleBrain já mandava em `DEMO_CID`;
  - PID é o projeto do ScaleBrain (antes ia vazio);
  - EID continua vazio, como o ScaleBrain mandava. Sem o painel do DerickAI, ninguém lê os eventos da execução.
- O redigir de chaves nos erros (`write_tool_result`) cobre também `OPENROUTER_API_KEY`, `TYPESAFE_API_KEY` e `PESQUISA_TOKEN`.
- Saíram as partes que as ferramentas desta etapa não usam:
  - o catálogo das skills (`catalog`, `hidden_by_feature`);
  - os funis (`normalize_funnel`);
  - as mídias e a apresentação de documentos (`save_media_asset`, `document`, `document_media`, `public_doc`).

**`local_tools.py`** (de `client/local_tools.py`, `fff79b61c1a1`)
- Só as 21 ferramentas da Etapa A, com **o mesmo nome, a mesma descrição e os mesmos parâmetros**. O teste `testes/test_servico.py` confere isso contra a origem (`testes/esquemas.py` e `testes/esquemas-origem.json`).
- O corpo de cada uma é o da origem, com estas trocas:
  - `CID`, `PID` e `EID` viraram `_cid()`, `_pid()` e `_eid()`, lidos a cada chamada (no DerickAI eram fixos por processo);
  - `_research(op, args)` chama `pesquisa_gateway.pesquisar(op, args)` no mesmo processo, em vez de `founders_access.signed('POST', '/research/' + op, …)`. Erro do servidor de acesso continua virando erro da ferramenta, com a mesma mensagem (desde as correções de 30/11, sem o prefixo `HTTP 400:`, como o `GatewayError` da origem; o código fica em `status_code`);
  - `coletar_anuncios_meta` chama `pesquisa_gateway.pesquisar('meta', …)`. Desde as correções de 30/11, o erro sobe como na origem (o `signed()` levanta o `GatewayError` em qualquer resposta ≥ 400); até lá, ele voltava como sucesso `{"detail": …}`;
  - `buscar_web`, `buscar_anuncios_meta` e `pesquisar_reclamacoes` pegam o endereço em `enderecos.py`; desde as correções de 30/11, o `buscar_anuncios_meta` passa pelas travas que o servidor de acesso punha na Apify (`_apify_pelo_servidor`) e o `buscar_web` espera 240 s, o tempo efetivo da origem;
  - os recursos liga-desliga ficaram todos ligados: `@recurso.tool(...)` virou `@mcp.tool()`, e os limites são os do `leitura_em_lote` (48 mil caracteres);
  - a troca de descrição do fim da origem (`_trocar_ferramenta`) ficou para a única ferramenta desta etapa que ela atinge: `classificar_campanha_pesquisa`, com o texto do `sinais_em_lote`. Esse texto cita `medir_sinais_campanhas`, que só entra na Etapa B;
  - na Etapa A, `inspecionar_funil` não chamava `verificar_visibilidade_vsl`, que precisa do Chromium: `verificacao_visual` vinha `inconclusivo`, com o motivo (o mesmo formato que o DerickAI dava quando o navegador do servidor não concluía). Desde a Etapa C ele chama de novo, como na origem (abaixo);
  - `pesquisar_reclamacoes` foi refeita sobre a busca do Google na SerpAPI. Na origem ela chamava `/research-v2/reclamacoes`, rota que não existe no código do servidor de acesso. O nome, a descrição e os parâmetros ficaram os de antes. Ela:
    - busca `site:www.reclameaqui.com.br "<consulta>"`;
    - filtra o período (`ano`, ou os últimos 60 dias, por `research_rules.period_bounds`) com o filtro de data do Google;
    - devolve só os links de reclamação, com o mesmo `id` que o `contar_reclamacoes_pesquisa` usa para tirar repetidas.
- Saíram (não são desta etapa):
  - a guarda da skill (`SkillGuard`);
  - o pedido atual do processo (`_turno_atual`, `_chamadas_no_turno`);
  - a dieta de ferramentas por skill (`_dieta_de_ferramentas`);
  - `founders_access.install()` (o transporte gerenciado);
  - as outras 50 e poucas ferramentas.
- Saiu também o recibo especial de `transcrever_video`, `consultar_base_transcricao` e `carregar_skill` dentro do `logged`: essas ferramentas não estão aqui.
- **Etapa C:** a última linha importa o `navegador.py` (as 7 ferramentas do navegador) e troca `_visibilidade_no_servico` pela `verificar_visibilidade_vsl` de lá. O `inspecionar_funil` volta a chamar a conferência visual como na origem (`visual=verificar_visibilidade_vsl(url)`).

**`media_providers.py`** (de `client/media_providers.py`, `999fad8ce97a`)
- Só a parte do YouTube (TranscriptAPI): `request_json`, `youtube_id`, `youtube_info` e `youtube_transcript`, iguais à origem. Os endereços vêm de `enderecos.py`.
- A parte do Twelve Labs saiu (decisão de Derick, 30/11).

**`media_workflows.py`** (de `client/media_workflows.py`, `a0ba40552996`)
- Só `operation_lock`, `identity`, `credential` e `transcribe`, iguais à origem, com `c.DATA` → `c.dados()`.
- A análise audiovisual do Twelve Labs saiu.

**`pesquisa_gateway.py`** (de `gateway/research.py`, `486986af4c53`)
- A rota FastAPI `POST /research/{op}` virou a função `pesquisar(op, b)`, chamada pelas ferramentas no mesmo processo. Ela roda o mesmo código assíncrono (com `asyncio.run`, na thread da ferramenta).
- O membro da licença virou a conta do ScaleBrain:
  - a coleta (o run da Apify) fica registrada em `PESQUISA_DADOS/<conta>/.coletas/`;
  - só a mesma conta retoma uma coleta. Antes, era a tabela `resources` do banco do servidor de acesso.
- O registro em `calls` saiu: o uso por conta e por ferramenta fica no central, em `public.uso`.
- O `HTTPException` virou `ErroDoServico`, com o mesmo código e a mesma mensagem.
- Só as operações desta etapa: `meta`, `trafego` e `noticias`.
  - `imagem` (xAI) e `visibilidade` (Chromium) não entram nesta etapa (a `imagem` voltou nas correções de 30/11, igual à origem, com a `XAI_API_KEY`);
  - `tiktok`, `youtube`, `instagram`, `comentarios_*` e `youtube_organico` não são das 5 skills de pesquisa.
- Os endereços da Apify e da SerpAPI vêm de `enderecos.py`.

**`connectors/runtime_modules/research_browser.py`** (Etapa C; de `client/connectors/runtime_modules/research_browser.py`, `ab253f8b141f`)
- O mesmo navegador de pesquisa, linha a linha, com estas mudanças (o `diff` com a origem mostra só elas):
  - `vagas`: além das duas sessões por conversa de antes, cada sessão aberta ocupa uma vaga do serviço inteiro (`navegador.Vagas`). Toda sessão que sai (fechada, expirada, com falha ao abrir, ou no `close_all`) devolve a vaga, num lugar só (`_soltar`), que troca os `sessions.pop(sid)['context'].close()` da origem;
  - as sessões ficam em `self.sessions` (na origem, uma variável do `_worker`), para o `navegador.py` saber se a conversa ainda tem sessão aberta;
  - `canal` e `args` no `chromium.launch`: no Railway, o Chromium do Playwright com `--disable-dev-shm-usage` (o `/dev/shm` do container é pequeno; o `visual_probe` da origem já usava esse argumento); nos testes deste Mac, o Chrome instalado (`PESQUISA_NAVEGADOR_CANAL=chrome`);
  - `close_all` fecha também as sessões abertas antes do navegador.

**`connectors/recursos.py`** (troca `client/connectors/recursos.py`, `2b0254c1ea6f`)
- Mesma lista de nomes, com `ligado()` e `algum()` sempre verdadeiros.
- Na origem, os recursos vinham ligados ou desligados por membro, do servidor de acesso. Na cópia do método nas máquinas do ScaleBrain, estavam todos ligados (`runtime/recursos-cache.json`, conferido em 30/11).

## Novos (do ScaleBrain)

| Arquivo | O que é |
|---|---|
| `navegador.py` (Etapa C) | As 7 ferramentas do navegador, com o corpo da origem (`client/local_tools.py`, linhas 1087 a 1110, 1183 a 1221 e 1333 a 1336, mais a troca de descrição do `avancar_quiz_pesquisa` com o `quiz_em_lote`): um `ResearchBrowser` por conversa, guardado entre as chamadas; o limite de sessões do serviço inteiro; a visibilidade só no Chromium do serviço; a imagem da captura limitada ao repasse do central; `GET /saude/navegador` |
| `servidor.py` | O servidor MCP por HTTP: o token do serviço, os cabeçalhos do central, cada ferramenta numa thread com a conta e a conversa de quem chamou, `GET /saude` |
| `contexto.py` | Quem está chamando agora (conta, projeto, execução, Brain) e a pasta dos dados de cada conversa |
| `enderecos.py` | Os endereços dos serviços pagos, trocáveis por `PESQUISA_SERVICO_<NOME>_BASE` (testes) |
| `requirements.lock` | As versões do lock da origem (`client/requirements-lock.txt`), só o que o serviço usa. Etapa C: `playwright` 1.58.0 e `Pillow` 12.1.0 do lock; `greenlet` 3.5.6 e `pyee` 13.0.1, que o lock não fixa, do Python do DerickAI instalado (`runtime/env-1.0.39`) |
| `Dockerfile`, `entrada.sh` | A imagem (Python 3.12, sem root), no molde do `beatvideo` e do central. Etapa C: o Chromium headless do Playwright com as dependências do sistema (`playwright install --with-deps --only-shell chromium`, em `/ms-playwright`) |
| `testes/navegador_teste.py`, `testes/esquemas_navegador.py`, `testes/esquemas-origem-navegador.json` (Etapa C) | Os testes do navegador com páginas locais de mentira, e o instantâneo dos esquemas das 7 ferramentas na origem |
| `testes/` | Os testes, com os serviços pagos de mentira, e o instantâneo dos esquemas da origem |

---

# Etapa B (30/11/2026)

## Copiados sem mudança

| Arquivo aqui | Origem | sha256 |
|---|---|---|
| `skill_guard.py` | `client/skill_guard.py` | `4fa2a319d0e4` |
| `package_contract.py` | `client/package_contract.py` | `c8e8cd472e57` |
| `escrita_ads.py` | `client/escrita_ads.py` | `3d7c51a80bb0` |
| `connectors/image_input.py` | `client/connectors/image_input.py` | `81c74c1bd556` |
| `connectors/document_input.py` | `client/connectors/document_input.py` | `bf7d70b76c73` |
| `connectors/ad_extraction_contract.py` | `client/connectors/ad_extraction_contract.py` | `0d2e31d80551` |
| `connectors/skill_origins.py` | `client/connectors/skill_origins.py` | `7e2383d0126e` |
| `connectors/project_media.py` | `client/connectors/project_media.py` | `bc8d0dcb5edb` |
| `connectors/media_download.py` | `client/connectors/media_download.py` | `aec11d09ca44` |
| `connectors/media_process.py` | `client/connectors/media_process.py` | `9432fe1be02d` |
| `connectors/fechar_transcricao_v2.py` | `client/connectors/fechar_transcricao_v2.py` | `f1de0c53b457` |
| `connectors/dissecacao_v2.py` | `client/connectors/dissecacao_v2.py` | `e1b73621ef3d` |
| `connectors/sinais_lote.py` | `client/connectors/sinais_lote.py` | `b407803f1c5f` |
| `connectors/conferir_congruencia.py` | `client/skills/revisao-vsl/1.3.0/scripts/conferir_congruencia.py` | `2e65729ef6d0` (o sha do manifest da revisao-vsl 1.3.0) |
| `connectors/runtime_modules/method_decisions.py` | `client/connectors/runtime_modules/method_decisions.py` | `432a63a9a6ce` |
| `connectors/runtime_modules/repertoire_ads.py` | `client/connectors/runtime_modules/repertoire_ads.py` | `5e75cbf72691` |
| `connectors/runtime_modules/repertory_transcript.py` | `client/connectors/runtime_modules/repertory_transcript.py` | `d908d5c58cf8` |
| `connectors/runtime_modules/vsl_transcription.py` | `client/connectors/runtime_modules/vsl_transcription.py` | `8fece248d3fc` |
| `connectors/runtime_modules/transcription_cache.py` | `client/connectors/runtime_modules/transcription_cache.py` | `29f57ad7b523` |
| `connectors/runtime_modules/organic_youtube.py` | `client/connectors/runtime_modules/organic_youtube.py` | `f924e6184e95` |
| `connectors/runtime_modules/collection_document.py` | `client/connectors/runtime_modules/collection_document.py` | `4e4ddafce492` |
| `motor/job.py` | `gateway/motor/job.py` | `9a6e7576b9a3` |
| `motor/transcrever.py` | `gateway/motor/transcrever.py` | `ad0bbddadc68` |
| `motor/organizar.py` | `gateway/motor/organizar.py` | `9946ea58371c` |
| `motor/conferir.py` | `gateway/motor/conferir.py` | `7360e24ff64a` |
| `motor/traduzir.py` | `gateway/motor/traduzir.py` | `a22bc9e6e97e` |
| `motor/blocos.py` | `gateway/motor/blocos.py` | `701586796b8d` |
| `motor/idioma.py` | `gateway/motor/idioma.py` | `4e9743de497e` |
| `motor/ontologia_congelada.py` | `gateway/motor/ontologia_congelada.py` | `495f4e0c20e6` |
| `motor/ontologia/`, `motor/references/` (20 arquivos) | `gateway/motor/ontologia/`, `gateway/motor/references/` | iguais (`diff -r` sem diferença) |
| `testes/fixtures/motor/sodaslim.json.gz` | `tests/fixtures/motor/sodaslim.json.gz` | `fa1ee9f26b9a` |

## Copiados com mudança

**`core.py`** (mais estas mudanças, além das da Etapa A)
- Voltaram da origem o catálogo das skills (`catalog`, `hidden_by_feature` e as tabelas `HIDDEN_BY_FEATURE*`), as mídias (`save_media_asset`), `document`, `document_media` e `normalize_funnel`. `public_doc` (a apresentação do documento na tela do DerickAI) não voltou: nenhuma ferramenta usa.
- O catálogo lê `SKILLS_RAIZ/skills` (`PESQUISA_SKILLS_RAIZ`; no Dockerfile, `/app/skills`), montada por `skills_do_servico.py` a partir de `fabrica/skills/`. Só entram os pacotes com `manifest.json` (as skills do método do DerickAI); as skills do laboratório o Brain carrega pelo ScaleBrain. Desde as correções de 30/11, entram também as outras skills que o DerickAI serve (`metodo-derickai/skills/`, seção "Correções de 30/11").
- O `sha256` de cada arquivo no `manifest.json` das 5 de `fabrica/skills/` passa a ser o da cópia (`_hashes_da_copia`). O manifest veio igual da origem, mas a fase 1 mudou de propósito o `SKILL.md` e algumas referências de 2 skills (a peça pedida ao servidor virou a leitura do arquivo; a lista está no `ORIGEM.md` de cada skill). Sem isso, a conferência do pacote (`verify_files`, na guarda) recusaria o texto servido.
- `dados()` cria, na primeira vez de cada conversa, o registro `conversations/<execução>.json`, como o ScaleBrain criava na máquina (`ensureConversa`).

**`local_tools.py`**
- O `logged` voltou a ser o da origem inteiro: com os resumos de `transcrever_video`, `consultar_base_transcricao` e `carregar_skill` quando a resposta passa do tamanho.
- As outras ferramentas da Etapa B ficam em arquivos à parte (abaixo), registradas no mesmo servidor pelo `servidor.py`.

**`ferramentas_base.py`** (de `client/local_tools.py`, `fff79b61c1a1`): `listar_skills`, `carregar_skill_v2`, `consultar_metodo`, `ler_arquivo`, `listar_arquivos`, `salvar_artefato`, `salvar_resultado_estruturado`, `editar_artefato`, `atualizar_tarefa`, `salvar_memoria`, `buscar_artefatos`, `visualizar_imagem`, `visualizar_paginas_pdf` e os auxiliares `media_path`, `_meu_documento`, `allowed_file`, `_texto_da_fonte`.
- `CID`, `PID`, `EID`, `DATA` → `_cid()`, `_pid()`, `_eid()`, `dados()`; `GUARD` → `guarda()` (a guarda da conversa, `guarda.py`); o `ROOT` das skills → `SKILLS_RAIZ`.
- As versões trocadas do fim da origem (todos os recursos ligados): `salvar_artefato` enxuto, `salvar_resultado_estruturado` por partes, `consultar_metodo` em lote.
- `consultar_metodo` lê as peças de uma cópia, não do servidor de acesso (`connectors.motor_client.metodo` → `gateway/motor/metodo.py`). Até 30/11, as 63 peças copiadas para `fabrica/skills/` (índice em `testes/metodo-indice-fase1.json`); desde as correções de 30/11, as 192 que o servidor serve, baixadas dele para `metodo-derickai/metodo/`, com o mesmo índice e as mesmas partes. Saíram o registro por membro e o limite diário de 300 leituras.
- `ler_arquivo`: saiu o ramo que lia os resultados de ferramenta do Claude Code na máquina (`runtime/claude/projects/…/tool-results`); o serviço não tem essa pasta.
- `buscar_artefatos`: "outros chats" são as outras execuções da mesma conta (na origem, todos os documentos do computador). Outra conta nunca entra.
- `visualizar_imagem` e `visualizar_paginas_pdf` são iguais: abrem anexos registrados na conversa (`uploads`). O ScaleBrain não registra anexos na conversa do método (nem antes, na máquina), então elas respondem que a imagem não pertence à conversa, como antes; o Brain abre as imagens da máquina com o Read.

**`guarda.py`** (novo, em volta de `skill_guard.py` sem mudança)
- Uma guarda por conversa (conta + execução), na memória e no disco da conversa (`executions/guarda-<execução>.json`), para continuar depois de o serviço reiniciar. Na origem, uma por processo (na máquina do ScaleBrain, uma por turno).
- `leitura_da_maquina()`: a leitura de um arquivo de skill que o Brain fez com o Read na máquina (o gancho `leitura-metodo` do ScaleBrain manda pelo central, `POST /leitura`) conta como a do `ler_arquivo`, se o texto da máquina tiver o mesmo sha256 do texto do serviço.

**`ferramentas_vsl.py`** e o pacote **`motor/`** (de `client/local_tools.py` e `gateway/motor/`): `preparar_vsl`, `transcrever_video`, `consultar_base_transcricao`, `finalizar_ficha_transcricao_vsl` (por partes), `finalizar_dissecacao_vsl` (com as duas descrições trocadas), `ver_quadros_video`, `baixar_video`, `consultar_hospedagem_video`, `iniciar_analise_audiovisual`, `consultar_analise_audiovisual`, `conferir_congruencia_vsl`.
- `motor/chamadas.py` (`f652f9c7b146`): só os 4 endereços (OpenRouter e TypeSafe) vêm de `enderecos.py`.
- `motor/__init__.py` (`1aa18e076c2f`, reescrito): as rotas `POST /motor/vsl` e `GET /motor/jobs/{id}` viraram as funções `iniciar()` e `estado()`; o `HTTPException` virou `ErroDoMotor` (mesmo código e mensagem); cada parte de áudio chega pelo caminho do arquivo, não em base64; o dono do job é a conta; a idempotência fica em `<home>/_chaves/`, sem o banco; home em `PESQUISA_DADOS/.motor/`; sem `MOTOR_TETO_USD`, sem limite por dia e sem limite por conta (Derick: sem teto). Ficam as vagas do serviço inteiro: `MOTOR_JOBS_SIMULTANEOS=3` e `MOTOR_BLOCOS_SIMULTANEOS=1`.
- `connectors/motor_client.py` (`b64f5f379de8`): o despacho no mesmo processo, sem `founders_access.signed`; mesma parada em 401/402/403 e mesmo `acompanhar()`; `metodo()` saiu (a gramática da dissecação vem de `ferramentas_base._metodo`).
- Espera em segundo plano (`_no_fundo`): o preparo, a transcrição, o download, os quadros de link e a análise rodam numa thread com a conta e a conversa de quem chamou; a ferramenta espera até `PESQUISA_ESPERA_S` (240 s) e, se não acabou, responde "rodando" com `continuar`; a mesma chamada retoma sem pagar. É o corte de 5 minutos do central.
- Endereço interno recusado no download (`_url_publica`): na origem o download rodava no computador do membro; aqui roda no servidor.
- A mídia é `/media/<arquivo>` da conversa.
- `transcrever_video`: o Whisper da OpenRouter direto, no formato do desvio `gateway/transcricao_openrouter.py` (com vozes, todo trecho vem com a voz A, como no desvio). `OPENROUTER_API_KEY`, não `OPENAI_API_KEY`.
- Sem Twelve Labs e sem Stream (Derick, 30/11): `baixar_video` guarda o vídeo no volume (`dados()/media`) e devolve as chaves do download local da origem, mais `hospedagem_id`, `estado`, `media_provider='servico'` e o aviso; `consultar_hospedagem_video` responde pelo recibo local; `iniciar_analise_audiovisual` tira os cortes de cena com o filtro de cena do ffmpeg (no lugar do PySceneDetect do beat-video), salva o documento "Observações audiovisuais" e devolve os quadros, `como_ver` (`ver_quadros_video`), `fala` (`transcrever_video`) e o aviso do que mudou; `consultar_analise_audiovisual` relê esse resultado; `ver_quadros_video` aceita o arquivo da conversa ou um link público, que baixa antes.
- `conferir_congruencia_vsl`: o script da revisao-vsl fica em `connectors/` (a skill não está em `fabrica/skills`), conferido pelo sha256 do manifest.
- `finalizar_ficha_transcricao_vsl`, com a skill 2.2.0, pede leituras que só existem nas versões 1.x (`references/transcricao-aprovada.md`): falha como falhava na origem.

**`ferramentas_lote.py`**, **`mineracao_servidor.py`** e **`connectors/mineracao_lote.py`**: `coletar_anuncios_lote`, `medir_sinais_campanhas`, `ler_reclamacao_pesquisa`, `priorizar_consultas_pesquisa`, `selecionar_videos_organicos`, `selecionar_comentarios_organicos`, `pesquisar_organico_youtube`, `coletar_comentarios_organicos`, `coletar_comentarios_youtube`, `minerar_youtube`, `minerar_tiktok`, `minerar_instagram`.
- `connectors/mineracao_lote.py` (`8580680b26d1`): muda só o import (`connectors.motor_client._chamar` → `mineracao_servidor.chamar`, com o mesmo `MotorBloqueado`).
- `mineracao_servidor.py` (de `gateway/motor/mineracao.py`, `5d3f6e9fd5f4`): as rotas `POST /research/meta/lote` e `GET …/{id}` viraram `iniciar(b)` e `estado(lote_id)`; o lote fica em `PESQUISA_DADOS/<conta>/.lotes/<id>/` e só a mesma conta acompanha; cada busca vira coleta da conta (o `coletar_anuncios_meta` com `coleta_id` lê cada uma); o mesmo lote pedido de novo na mesma conversa é retomado sem pagar enquanto roda e, pronto, até ser entregue uma vez (correções de 30/11; antes, por 2 h depois de pronto; na origem, o mesmo pedido depois da entrega era um lote novo, e voltou a ser); depois de um reinício, o lote continua das coletas já começadas; saíram o registro em `calls` e a conferência do recurso; endereço da Apify por `enderecos.py`; `HTTPException` → `ErroDoServico`.
- `pesquisa_gateway.py`: entraram as operações `tiktok`, `youtube`, `instagram`, `youtube_organico`, `comentarios_organicos` e `comentarios_youtube`, com os atores, as entradas, o tamanho de página e o `maxItems` de `gateway/research.py` (`486986af4c53`). Todas pela Apify (`APIFY_TOKEN`).
- A espera fica abaixo do corte de 5 minutos do central (`PESQUISA_ESPERA_MAXIMA_S`, 240 s): no `coletar_anuncios_lote` o acompanhamento ia até 900 s (o lote segue rodando; o `continuar` diz para chamar de novo, sem pagar); no `medir_sinais_campanhas`, um pedido de até 480 s cai para 240, e o que não chegar volta como pendência, com o `lote_id` para retomar sem pagar. A descrição continua a da origem.
- `ler_reclamacao_pesquisa` chamava `/research-v2/reclamacao_pagina`, rota que não existe no servidor de acesso. Responde `{'erro': …}`: o Reclame Aqui vai pela busca na web (decisão de Derick, 30/11); o caminho validado é `buscar_web` com `site:` e `contar_reclamacoes_pesquisa`.
- `_research` próprio no módulo, cópia da origem com o ramo dos comentários orgânicos (o documento legível e o original guardado).

**`ferramentas_repertorio.py`** (de `client/local_tools.py`, `client/connectors/private_repertoire.py` e `global_repertoire.py`): `consultar_repertorio`, `ler_do_repertorio`, `ler_secao_repertorio`, `exportar_secao_repertorio`, `anexar_funil`, `indexar_anuncios`, `publicar_funil_global`, `consultar_publicacao_global`, `consultar_sincronizacao_pessoal`, `buscar_catalogo_anuncios`, `detalhar_item_catalogo`, `analisar_anuncio_repertorio`, `revisar_transcricao` e `corrigir_transcricao`.
- O repertório pessoal (na origem, `client/data/funnels/` com a cópia na nuvem privada) é o repertório do ScaleBrain da conta (`src/repertorio.ts`), pelo central (`POST /api/pesquisa/repertorio`, com o `PESQUISA_TOKEN`; `PESQUISA_CENTRAL_URL`). O funil continua em `dados()/funnels/<id>.json` e vai para `<nicho>/<produto>/vsl/<id>/` com `funil.json` (o registro inteiro), `transcricao.md`, `ficha.md` e `fonte.md`. A leitura acha também as VSLs que o ScaleBrain guardou por conta própria (peça `vsl`), com o caminho do item como id.
- `private_repertoire.enqueue` (assíncrono) → `_sincronizar` (na hora), com o recibo do mesmo tipo (`private-outbox`) e o estado final; `consultar_sincronizacao_pessoal` repete a que ficou pendente.
- `anexar_funil`: o corpo é o da origem; a capa (`capture_cover`) precisa do navegador da pesquisa, que entra na Etapa C: até lá, a captura fica pendente, com o aviso da origem. `media_hosting.canonical_input` e o recibo do Twelve Labs ficaram (o mesmo laço), mas nada casa sem o Stream e sem o Twelve Labs. `same_media` vem de `repertoire_ads` (na origem, importado por `ad_visual`).
- `exportar_secao_repertorio`: o mesmo documento da origem (`global_repertoire.export_section`), sobre o funil do repertório da conta; `tipo: consulta_repertorio_scalebrain`.
- Sem equivalente, com a resposta dizendo isso: o global (`publicar_funil_global` → `estado: indisponivel`; `consultar_publicacao_global`; funil `g-…`; escopo `global`) e o catálogo do DerickAI (`buscar_catalogo_anuncios`, `detalhar_item_catalogo`).
- `analisar_anuncio_repertorio` (na origem, o Twelve Labs sobre o vídeo hospedado) chama o `iniciar_analise_audiovisual` novo sobre a mídia do anúncio, com o aviso do que mudou.

**`ferramentas_outras.py`**: `gerar_imagem`, `medir_escrita`, `vocabulario_do_nicho`.
- `medir_escrita`: igual.
- `vocabulario_do_nicho`: o mesmo código; o repertório que ele lê (`escrita_ads._LocalRepertorio`) passa a ser o da conta mais os funis da conversa.
- `gerar_imagem`: até 30/11, a imagem saía pela OpenRouter (`openai/gpt-5.4-image-2`). Desde as correções de 30/11, é a da origem: `POST /research/imagem` → xAI (`grok-imagine-image-2.0`), com a `XAI_API_KEY` do serviço, o mesmo pedido e a mesma resposta. Só sem a `XAI_API_KEY` vai pela OpenRouter (`PESQUISA_IMAGEM_MODELO`), com o `aviso`, o `modelo` e o `custo_usd`. A imagem fica no volume do serviço e chega à máquina pelo `GET /midia/<arquivo>` (seção "Correções de 30/11").

**`servidor.py`**: importa os arquivos da Etapa B; `GET /docs`, `GET /docs/<id>` e `POST /leitura`, com o mesmo token e os mesmos cabeçalhos do `/mcp`; o `/saude` mostra também se `PESQUISA_CENTRAL_URL` existe.

## Novos (do ScaleBrain), Etapa B

| Arquivo | O que é |
|---|---|
| `guarda.py` | A guarda da skill por conversa, com as leituras feitas na máquina |
| `skills_do_servico.py` | Monta `skills/` a partir de `fabrica/skills/`, com o `_comum` (o mesmo da instalação na máquina) |
| `metodo-indice.json` | O índice das 63 peças da fase 1. Saiu nas correções de 30/11 (`_to_delete/pesquisa-servico-2026-11-30/`; cópia em `testes/metodo-indice-fase1.json`) |
| `ferramentas_base.py`, `ferramentas_vsl.py`, `ferramentas_lote.py`, `ferramentas_repertorio.py`, `ferramentas_outras.py` | As ferramentas da Etapa B, por grupo |
| `testes/apoio.py` | Os serviços pagos de mentira e o serviço de verdade, para todos os arquivos de teste |
| `testes/test_base.py`, `test_vsl.py`, `test_lote.py` | Os testes da Etapa B |
| `testes/indice_do_metodo.py` | Gerava o `metodo-indice.json`. Saiu nas correções de 30/11 (`_to_delete/pesquisa-servico-2026-11-30/`) |

---

# Correções de 30/11/2026 (as duas auditorias)

**Pedido:** corrigir o serviço com base em `docs/referencia/auditoria-pesquisa-codigo.md` e `docs/referencia/auditoria-pesquisa-execucao.md`, mantendo exatamente o comportamento da execução aprovada e mudando só o que Derick decidiu. O registro achado por achado, com os testes, está em `docs/referencia/correcoes-pesquisa.md`.

## O que voltou a ser como na origem

- **`gerar_imagem`:** o modelo da origem (xAI, `grok-imagine-image-2.0`, `XAI_API_KEY` no serviço), pela operação `imagem` de `pesquisa_gateway.py`, igual à de `gateway/research.py`. Sem a chave, a OpenRouter, com o aviso. Endereço da xAI em `enderecos.py` (`PESQUISA_SERVICO_XAI_BASE` nos testes).
- **A imagem na máquina:** `GET /midias` e `GET /midia/<arquivo>` (`servidor.py`), pelo central (`src/pesquisa.ts`, as mesmas rotas da máquina por onde vêm os documentos). A máquina grava em `<método>/data/media/<arquivo>` (`trilhas.trazerMidiaDoServico`), a pasta em que o programa do DerickAI deixava a imagem e onde o `fabrica/pesquisa/imagens_preparar.py` procura o `--de`. Ela vem na hora, quando o `rodar_pesquisa` roda o `imagens_preparar` com um `--de` que ainda não está na máquina, e depois de cada turno (a trilha no `sincronizarDocs`; o trabalho avulso no `engine.ts`).
- **`coletar_anuncios_meta`:** o erro do servidor é erro da ferramenta (era um sucesso `{"detail": …}`).
- **`buscar_anuncios_meta`:** as travas do servidor de acesso (`gateway/main.py`, `route('apify')` e `provider_call`): só o run-sync do ator da Meta, `count` de 1 a 100, de 1 a 100 links começando por `https://www.facebook.com/ads/library/?`, `maxItems = count`, 240 s, e as mensagens de erro de lá ("Consulta inválida", "Serviço respondeu HTTP N; registro …", "Serviço não confirmou resposta…", "Serviço ainda não configurado pelo administrador"). Saíram só o registro em `calls` e as 4 chamadas ao mesmo tempo por membro (decisão de Derick: sem teto nem limite).
- **O texto dos erros (T2):** `ErroDoServico` e `ErroDoMotor` são `ValueError` com a mensagem do servidor, como o `GatewayError`; o código fica em `status_code`. O `connectors/motor_client.py` voltou a ter a mensagem própria do 403 da origem.
- **O tempo efetivo das chamadas pagas:** na origem, o transporte gerenciado ignorava os 60 s do httpx do programa e esperava o servidor de acesso (240 s). `buscar_web`, `serpapi_trends.py` e `media_providers.py` usam `enderecos.TEMPO_DO_SERVIDOR_S` (240 s).
- **O PID (T1):** volta a ser vazio, como a máquina mandava (`DEMO_PID=""`). O `salvar_memoria` volta a gravar "conversa", e o `anexar_funil` volta a gerar o mesmo id para o mesmo link.
- **O lote pronto:** é reaproveitado só até ser entregue uma vez (`mineracao_servidor.marcar_entregue`); depois, o mesmo pedido é um lote novo, como na origem.
- **O catálogo e o método para todas as skills:** `testes/metodo_derickai.py` copiou do cache do programa instalado (`~/Documents/DerickAI-Founders/client/skills/`, versão 2.0.1) para `metodo-derickai/skills/`, no mesmo caminho de lá (`skills/<id>/<versão>/…`):
  - a versão atual de cada skill do catálogo que não está em `fabrica/skills/`;
  - as 5 pastas `pessoal-*` que o DerickAI trata como oficiais, inteiras (o catálogo da origem lê todas elas: duas skills do catálogo vêm delas, e elas definem a ordem da lista).
  - Cada `SKILL.md` com `manifest.json` foi conferido pelo sha256 que o manifest publicado declara (`package_contract.verify_files`, a mesma conferência da guarda), e cada arquivo é byte a byte igual ao cache (`metodo-derickai/ORIGEM-skills.json`).
  - As 192 peças do método vieram do servidor do DerickAI para `metodo-derickai/metodo/`: 119 baixadas agora; as 73 partes que a fase 1 já tinha baixado e conferido com o servidor vieram da cópia `gateway/metodo/`, conferidas pelo sha256, para não gastar à toa a cota de 300 leituras por dia do membro.
  - O catálogo do serviço junta as 5 de `fabrica/skills/` (com precedência sobre a do DerickAI de mesmo id, que nem é copiada) e as outras; a escolha da versão e a ordem são as da origem.
- **Mensagens e comentários velhos:** `ler_reclamacao_pesquisa` (diz a decisão, não "Etapa C"), `anexar_funil` (a capa), `consultar_repertorio`, `coletar_anuncios_meta`, `ferramentas_lote.py` (o corte), `src/trilhas.ts`, `src/central.ts` e `src/pesquisa.ts`.

## O que ficou diferente, e por quê

- **Nas 5 skills de `fabrica/skills/`:** o `caminho` é `skills/<id>/SKILL.md` (sem a pasta da versão) e, nas 2 que a fase 1 mudou de propósito, o sha256 do `SKILL.md` é o da cópia. É a decisão da fase 1 (as 5 skills de pesquisa são as do ScaleBrain), e o gancho `leitura-metodo` da máquina depende desse caminho. O resto da linha do `listar_skills` é igual (teste).
- **`consultar_repertorio` sem escopo:** na máquina, `rg.enabled()` era verdadeiro (há `founders.json` e não há `global-repertoire.json`), e a busca ia ao repertório global do DerickAI. Decisão de Derick: o global vem depois (só as transcrições e os anúncios). A busca vai ao pessoal (o repertório do ScaleBrain da conta), e a resposta traz `repertorio_global: "indisponivel"` e um `aviso` de que o global ainda não está disponível. Com `escopo="pessoal"`, a resposta é a da origem.
- **O prazo de cada chamada** (consequência de rodar no servidor): a borda do Railway fecha o pedido da máquina ao central depois de 5 minutos sem nenhum byte, e o central só responde quando o serviço responde.
  - `percorrer_quiz_pesquisa`: na origem, até 420 s numa chamada. Aqui, cada chamada para em `PESQUISA_QUIZ_PRAZO_S` (220 s) com `motivo_parada: "prazo"`, o que já percorreu, `passos_restantes` e o `continuar`; a próxima chamada com o mesmo `sessao_id` segue da mesma tela, na mesma sessão, e devolve o percurso inteiro. `connectors/runtime_modules/research_browser.py` ganhou o `prazo_s` do percurso (3 linhas).
  - `coletar_anuncios_lote`: o acompanhamento para em 200 s e a leitura das buscas prontas em 220 s (`connectors/mineracao_lote.py` ganhou o `leitura_ate_s`); o que faltar ler vem na próxima chamada, do mesmo lote, sem pagar. O `continuar` diz para chamar de novo até `estado=pronto` e não fechar a tabela antes.
  - `medir_sinais_campanhas`: a espera do Similarweb vai até 210 s (era 240), com 30 s de folga para o Trends e a tabela.
  - A rede de segurança (`servidor.py`, `PESQUISA_TETO_RESPOSTA_S`, 250 s): a chamada que passa disso responde "rodando" com o `continuar`; a mesma chamada (mesma conta, execução, ferramenta e parâmetros) recebe o resultado da que já roda, sem rodar nem pagar de novo. Ela pega o que não tem retomada própria: uma coleta da Apify ou uma página que demora além do normal, o `transcrever_youtube` com as duas chamadas da TranscriptAPI, o `inspecionar_funil` com a fila da visibilidade.
- **As mensagens de erro dos provedores quando eles falham** (SerpAPI, TranscriptAPI): na origem, a falha vinha do servidor de acesso ("Serviço respondeu HTTP N; registro …"); aqui vem do próprio programa (por exemplo, "SerpAPI indisponível…"), porque não há servidor de acesso no meio. Só o `buscar_anuncios_meta` refaz as mensagens do servidor, porque as travas dele estão lá.
- **As descrições (T5):** iguais às da origem, por pedido. Onde o comportamento mudou por decisão (Stream e Twelve Labs, navegador local, global, "máximo 480"), a resposta avisa.
- **As outras diferenças "necessárias" da auditoria** continuam, pelos motivos dados nela: a guarda por conversa (T3), a visibilidade só no Chromium do serviço, o `ler_arquivo` sem os resultados de ferramenta do Claude Code, o `buscar_artefatos` por conta, o "rodando" do preparo e da transcrição aos 240 s, a recusa de link de rede interna no download.

## Concorrência

- `PESQUISA_PARALELO` (padrão **64**, era 16): as chamadas ao mesmo tempo no serviço inteiro. Cada chamada ocupa uma thread enquanto roda, e as longas seguram a thread até ~240 s. Com 16, umas 16 chamadas longas de contas diferentes enchiam o serviço, e o resto esperava na fila com o relógio do central correndo. As threads esperam rede quase o tempo todo, então 64 cabem num serviço de 2 GB; o que pesa na memória tem limite próprio.
- Os limites de custo e de memória ficam à parte, cada um na sua variável: os preparos de VSL (`MOTOR_JOBS_SIMULTANEOS`, 3), as sessões do navegador (`PESQUISA_NAVEGADOR_SESSOES`, 6) e a visibilidade (`PESQUISA_NAVEGADOR_VISIBILIDADE`, 2).

## Arquivos novos

| Arquivo | O que é |
|---|---|
| `metodo-derickai/skills/` | As skills do DerickAI que não estão em `fabrica/skills/`, como estão no cache do programa instalado (18 pastas, 250 arquivos) |
| `metodo-derickai/ORIGEM-skills.json` | De onde veio cada pasta, a conferência de cada `SKILL.md` e o sha256 de cada arquivo |
| `metodo-derickai/metodo/` | As 192 peças do método, com o `indice.json` (o índice do servidor mais o arquivo e o sha256 de cada peça) |
| `testes/metodo_derickai.py` | Copia as skills, baixa as peças e gera os instantâneos de hoje |
| `testes/catalogo-origem.json`, `testes/metodo-indice-origem.json` | O que o `listar_skills` e o `consultar_metodo` (sem peça) do programa instalado devolvem hoje |
| `testes/metodo-indice-fase1.json` | O índice das 63 peças da fase 1 (o antigo `metodo-indice.json`) |

---

# Do ScaleBrain: o orgânico do nicho e os anúncios no repertório (30/11/2026)

**Pedido:** a trilha de anúncios de VSL do DerickAI no ScaleBrain (plano em `docs/referencia/migracao-anuncios-derickai-v2.md`; decisões de Derick nas seções 5 e 6 e no arquivo de falas do laboratório). As skills de anúncio (`escrever-anuncios` 1.1.0, `extrair-informacoes-anuncios` 1.3.0) usam ferramentas que já estavam aqui; o que segue é novo, do ScaleBrain, e não está no instantâneo da origem (`testes/esquemas.py`, `SCALEBRAIN`).

**`ferramentas_organico.py`** (novo; testes em `testes/test_organico.py`):
- `buscar_perfis_instagram`: sem os perfis do usuário, o pedido de Derick ao GPT ("Procura N perfis no Instagram de criadores de conteúdo <gentílico> que falam sobre <nicho> e tem vídeos virais"), pela OpenRouter, com a busca na web (`plugins: web`), no `openai/gpt-6.2-sol` (`PESQUISA_PERFIS_MODELO`). Devolve a tabela (criador, link do perfil, país confirmado, seguidores, resumo do conteúdo), tira o repetido e o que não é perfil do Instagram, salva o documento e devolve o `custo_usd` da OpenRouter (o central registra).
- `ranquear_organico_instagram`: lê as coletas do `minerar_instagram` desta conta (página a página, sem rodar o ator de novo) e ranqueia em código: tira o post de outro perfil (colab), o que está fora do período e o que não é vídeo; o múltiplo é as views do vídeo ÷ a mediana das views dos vídeos do próprio perfil no período (sem views, curtidas); entra o múltiplo de 2× ou mais (`multiplo_minimo`). Coleta ainda rodando: responde "aguardando", sem pagar de novo.
- `inicio_do_video`: só o começo de cada vídeo (o ffmpeg lê o link e para em `segundos`, padrão 20), o áudio pelo Whisper da OpenRouter (o mesmo `_whisper` do `transcrever_video`), os 3 primeiros trechos de fala e os tempos dos quadros (abertos com `ver_quadros_video`). Até 20 vídeos por chamada, 6 ao mesmo tempo; o vídeo que falha volta com o erro e os outros seguem; a mesma chamada na mesma conversa reaproveita sem transcrever de novo; endereço de rede privada recusado (`_url_publica`).

**`ferramentas_repertorio.py`, `_sincronizar`:** cada anúncio do funil com transcrição ou ficha vira também um item da peça `ads` do repertório da conta, ao lado da VSL: `<nicho>/<produto>/ads/<id do anúncio>/` com `fonte.md` (anunciante, link da biblioteca, destino, o texto do feed marcado como metadado), `transcricao.md` e `ficha.md`. O vídeo não vai (Derick, 30/11, pergunta 2 do plano). O `funil.json` continua com o registro inteiro. Teste: `testes/test_base.py`, `Repertorio.test_cada_anuncio_transcrito_vira_um_item_da_peca_ads`.

**Testes mudados:** `testes/test_servico.py` (a lista de ferramentas inclui as 3 do ScaleBrain), `testes/test_base.py` (as skills de `fabrica/skills/` no catálogo são 7: as 5 de pesquisa e as 2 de anúncio).

**`ferramentas_anuncios.py`** (novo, 30/11, plano v3 dos anúncios de VSL, seção 9.5; testes em `testes/test_anuncios.py`): `videos_dos_anuncios`, um vídeo por criativo a partir das coletas da biblioteca da Meta desta conta (o `collation_id` e o `collation_count` da coleta; sem eles, o link do vídeo sem a assinatura), com os anúncios ativos que usam cada vídeo, os dias no ar, a operação e o funil, e as listas prontas para `baixar_midia` e `beat_video`. Lê o dataset sem rodar o ator de novo.

**`ferramentas_conferencia.py`** (novo, 04/12, defeitos D-1 a D-3 da execução de 04/12 na conta Julia Devilla, registrados no laboratório em `Desenvolvimento/garybot/materiais/defeitos-execucao-2026-12-04.md`; testes em `testes/test_conferencia.py` e, com o navegador, `testes/conferencia_navegador_teste.py`): `conferir_paginas_vsl(urls)`, a conferência "esta página de destino é VSL?" numa chamada só, no lugar de `inventariar_variantes_vsl` + `medir_duracao_playlist` + `abrir_pagina_pesquisa` + `ver_captura_pesquisa` + `verificar_visibilidade_vsl` por página. Pedido de Derick (04/12): uma ferramenta própria do ScaleBrain com o código e as regras que funcionaram, sem entupir o contexto, sem importar as do DerickAI e sem o navegador da máquina do usuário. Nenhum arquivo da origem mudou:
- usa do DerickAI 2.0.1 o `PublicFetcher`, o `LiteralParser` e o `hls_duration` (`research_inspection.py`), o `DOM_PROBE`, o `public_url` e a regra do estado da compra (`visual_probe.py`, a regra repetida em `estado_da_compra`, com teste de igualdade), e do serviço o Chromium e as 2 vagas da visibilidade (`navegador.py`);
- acrescenta o cabeçalho de navegador (com só "Mozilla/5.0", a Kênia deu 406 e o Dailton 403), o leitor tolerante do player v4 do VTurb (template com crase: 0 players no FCC, no Rafael Bem e no Cresça), o player v1 (`vTurbOriginalPlayer`, Cassim), o player que só aparece com o JavaScript (lido do DOM renderizado: Venda Todo Santo Dia, Canal sem Aparecer) e o Cloudflare Stream;
- aplica em código a régua da Etapa A da mineração validada (`encontrar-qualificar-campanhas` 1.5.0, A4 e A5, e a "Elegibilidade verificável"), sem mudar a régua;
- correção de 04/12 (decisão de Derick, "já fala pra ferramenta então pra ela corrigir essa parada Thaize aí"): na primeira versão, "aula", "evento" e similares no endereço ou no título tiravam a página mesmo com vídeo de venda. Agora segue a ordem da A5: o vídeo decide primeiro; aula, evento e captura só saem sem vídeo de venda (o formulário com vídeo vira pendência); loja e app continuam saindo com ou sem vídeo (página não centrada no vídeo). Caso: Thaize Tavares, "Aula Gratuita Fechamento" com o vídeo de 3416 s, sem botão e sem formulário = VSL longa;
- um Chromium por página, fechado no fim dela (o teste confere que nenhum processo filho fica), dentro das vagas da visibilidade.
Testes mudados: `testes/esquemas.py` e `test/pesquisa-servico.test.ts` (a lista do ScaleBrain ganha `conferir_paginas_vsl`); `test/pesquisa-navegador.test.ts` ganha o teste do navegador da conferência.

# Correções de 04/12/2026 (auditoria dos Founders, 27/11 a 04/12)

**Pedido:** Derick, 04/12: resolver o serviço de pesquisa com portões de qualidade ("audita tudo, confere tudo, coloca gates de qualidade pra ter certeza que o negócio foi resolvido"). As falhas vêm das chamadas `mcp__metodo__*` das contas de 27/11 a 04/12 (consulta só de leitura no banco de produção) e da leitura do container em produção (171 processos `chrome-headless` zumbis, filhos do PID 1, com o Python no PID 1; pico de 622 de 1000 processos). Nomes, descrições e parâmetros das ferramentas não mudam. Testes: `testes/test_estabilidade.py` (43) e `testes/navegador_teste.py`, `test_terceira_sessao_fecha_a_parada_ha_mais_tempo`.

**Processos (A1):**
- `Dockerfile`: o `tini` instalado e como PID 1 (`ENTRYPOINT ["/usr/bin/tini", "-s", "--", "sh", "/app/entrada.sh"]`; o `-s` recolhe os órfãos mesmo se ele não for o PID 1): recolhe os órfãos do Chromium e repassa os sinais. A causa dos "can't start new thread" (mais de 200 falhas no período).
- `processos.py` (novo): lê o teto de processos do cgroup, os zumbis, o Chromium vivo e o PID 1; o vigia fecha os navegadores parados acima de 85% e só encerra o serviço (o Railway sobe outro) acima de 95% sem conseguir abrir uma thread, em 3 leituras seguidas (uso alto com threads abrindo é carga, não pane).
- `servidor.py`: `/saude` com `processos` e 503 perto do teto; o vigia liga na subida (só no Linux).
- `navegador.py`: no máximo `PESQUISA_NAVEGADOR_CHROMIUM` conversas com o Chromium aberto (padrão: o limite de sessões); a que chega com o serviço cheio fecha o Chromium parado há mais tempo (em segundo plano), ou espera; se criar o navegador novo falhar, o parado volta ao mapa, sem vazar.
- `connectors/runtime_modules/research_browser.py`: a terceira sessão da conversa fecha a parada há mais de `PESQUISA_SESSAO_PARADA_S` segundos (padrão 120; `sessoes_fechadas`) no lugar do erro "Feche uma das duas sessões antes de abrir outra" (48 falhas); com as duas em uso (o trabalho avulso de um Brain divide a mesma conversa entre chats), o erro continua, com as sessões abertas listadas.

**Respostas e mensagens:**
- `local_tools.py`, `logged`: a resposta grande do navegador de pesquisa guarda `sessao_id`, captura, as primeiras ações (com as opções dos selects) e o começo do texto (o `resumo_final` do quiz), sempre abaixo do limite; a observação inteira fica no recibo.
- `serpapi_trends.py`: mais duas tentativas no 429, no 5xx e na falha de conexão (`PESQUISA_SERPAPI_ESPERAS`, dentro de `PESQUISA_SERPAPI_ORCAMENTO_S`; tempo de leitura esgotado não repete), o motivo da SerpAPI na mensagem (sem a chave) e, no "hasn't returned any results", o que tentar (80 + 28 falhas).
- `pesquisa_gateway.py`: o erro de parâmetro diz o campo e a faixa (28 falhas do `minerar_instagram`); `pais` "ALL" na Biblioteca de Anúncios.
- `connectors/mineracao_lote.py` e `mineracao_servidor.py`: `pais` "ALL" e espaços em volta (as 5 falhas eram "ALL"; o padrão do ator da Meta é ALL).
- `connectors/runtime_modules/research_inspection.py`: cabeçalhos de um navegador por padrão (os 406 e 403 do `inventariar_variantes_vsl`), IPv4 antes do IPv6, toda resposta fora de 2xx como erro (como o `raise_for_status`), e DNS, conexão e HTTP com o domínio e o que fazer.
- `connectors/project_media.py`: "Mídia não encontrada" com caminho do computador da conversa explica que o serviço não enxerga esse disco e pede a URL pública (90 falhas). O envio do arquivo da máquina ao serviço precisa do central: decisão à parte.
- `connectors/media_download.py`: o vídeo do Instagram vem pela Apify (o mesmo ator do `minerar_instagram`) quando o yt-dlp falha (o Instagram responde 429 ao IP do servidor); o erro do yt-dlp mostra as linhas `ERROR:`.
- `requirements.lock`: yt-dlp 2026.3.17 → 2026.11.23.

**`ferramentas_conferencia.py`, revisão de 04/12** (revisão independente da sessão "Gev nos agentes e skills"; testes em `testes/test_conferencia.py`): o navegador que não conclui (vaga ocupada, tempo esgotado, bloqueio), sem player na leitura do código, deixa a página como "VSL?" com a pendência, em vez de tirá-la como "outro" ou "aula ou evento"; o player montado pelo JavaScript é lido com um leitor novo (o da leitura estática já tinha gastado o prazo de 90 s na espera pela vaga e na página); "frete grátis" só diz loja quando não há vídeo.
