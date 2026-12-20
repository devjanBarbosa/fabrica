# beat-video

Recebe um vídeo (arquivo ou URL) e entrega uma tabela com a copy dividida em beats narrativos, a tradução para pt-BR de cada beat e as cenas correspondentes. Implementa a especificação v0.2 (`../../materiais/Especificacao_Ferramenta_Video_por_Beats-v0.2.md`), com uma mudança decidida por Derick: o ASR é o Whisper large-v3-turbo **pelo OpenRouter**, não o faster-whisper local.

## Instalação

```bash
cd Desenvolvimento/CMP-018/implementacao/beat-video
python3 -m venv .venv
.venv/bin/pip install -r requirements.lock
.venv/bin/pip install -e ".[test]"
```

Requer FFmpeg e FFprobe no PATH. As chaves vêm das variáveis `OPENROUTER_API_KEY` e `INCEPTION_API_KEY` ou, se elas não existirem, do Keychain do macOS (serviços `openrouter-api` e `inception-api`). Nenhuma chave é gravada em arquivo, manifesto ou ZIP.

## Uso

```bash
.venv/bin/beat-video doctor            # ferramentas, dependências e presença das chaves
.venv/bin/beat-video doctor --online   # também faz uma requisição autenticada a cada provedor
.venv/bin/beat-video process VIDEO_OU_URL --output PASTA
.venv/bin/beat-video process VIDEO_OU_URL --output PASTA --language en
.venv/bin/beat-video batch entradas.txt --output-root PASTA
.venv/bin/beat-video resume PASTA_DO_JOB
.venv/bin/beat-video render PASTA_DO_JOB
```

`--config ajustes.toml` (antes do comando) sobrescreve qualquer valor de `src/beat_video/config.py`. Exemplo:

```toml
[llm]
reasoning_effort = "medium"

[scenes]
adaptive_threshold = 2.5
```

Códigos de saída: 0 `completed`, 3 `needs_review`, 1 `failed`, 2 erro de argumentos.

## O que sai em cada job

`report.md`, `assets/frames/` (screenshots), `assets/beats/` (grade de miniaturas por beat), `data/` (`asr_raw.json`, `transcript.json`, `beats.json`, `shots.json`, `visual_spans.json`, `frames.json`, além de `source.json`, `media.json`, `audio.json`, `llm_raw.json`, `shots_meta.json` e os alertas por etapa), `manifest.json`, `review.json` e `report_bundle.zip`. O ZIP não leva `tmp/` (áudio), o vídeo original (só com `--include-video`) nem o próprio ZIP.

## Como funciona

1. **Entrada:** arquivo local (não é copiado nem alterado) ou URL pelo yt-dlp, só o vídeo pedido (`--no-playlist`), com o menor lado o mais próximo possível de 720 (`-S res:720`) e sem recodificar. SHA256 do conteúdo.
2. **Inspeção e relógio:** FFprobe. O tempo zero é o início da faixa de vídeo; o deslocamento do áudio é guardado em `media.json` e somado aos tempos do ASR.
3. **Ramos em paralelo:** áudio → ASR → Mercury, ao mesmo tempo que a detecção de cortes.
4. **Áudio:** FLAC mono 16 kHz, contínuo (as pausas não são removidas). Acima de 480 s, o áudio é dividido perto de silêncios, porque o OpenRouter tem limite de cerca de 60 s de processamento por chamada; os tempos de cada pedaço são remapeados ao vídeo.
5. **ASR:** `POST /api/v1/audio/transcriptions`, `verbose_json`, tempos por palavra. As palavras já vêm com espaço e pontuação; o texto canônico é a concatenação delas. Diferenças em relação ao texto bruto ficam em `review.json`.
6. **Mercury 3, em duas etapas** (`llm.flow = "two_step"`, decisão de Derick em 2026-10-30): primeiro só os finais dos beats (`prompts/beats_long_segment_v1.md`, com a definição de beat da especificação; faixas de até 800 palavras com 150 de contexto, em paralelo), depois a tradução do texto exato de cada beat (`prompts/translate_v2.md`, lotes de até 300 palavras, até 4 em paralelo). A tradução usa o **Claude Sonnet 5.5 pelo OpenRouter** (`llm.translate_with`), escolhido por Derick depois de comparar 4 opções (VID-E002); com `translate_with = None`, volta a traduzir com o Mercury. Se só a tradução muda (prompt, modelo, lotes), a divisão em beats já aceita é reaproveitada (`data/beat_ends.json`). Recebe IDs e palavras, sem tempos. Validação local completa, um reparo com o erro concreto e, se persistir, falha recuperável; nunca há divisão por frases no lugar. Resposta cortada pelo limite de tokens divide a faixa ou o lote ao meio. O fluxo de chamada única da especificação (`prompts/beats_v1.md`) continua disponível com `llm.flow = "single"`.
7. **Cenas:** AdaptiveDetector do PySceneDetect sobre frames decodificados pelo PyAV, reduzidos a até 640 px de largura, sem pular frames. Os cortes usam o timestamp de apresentação de cada frame (funciona com FPS variável).
8. **Interseções e capturas:** cada par beat × cena vira um intervalo; o screenshot é o frame exibido no centro (depois 25% e 75% se for preto ou ilegível), sempre com `início <= capturado < fim`. Sem frame no intervalo, fica o alerta e nenhuma imagem de outro momento. Rotação e pixel não quadrado são corrigidos.
9. **Apresentação:** grade de até 4 miniaturas por linha, 180 px, com o intervalo de cada uma; links para os screenshots em resolução maior.

Cache: cada etapa guarda um fingerprint das entradas e da configuração. Mudar layout refaz só `render` e `export`; mudar a detecção de cenas refaz cenas e derivados; mudar prompt ou modelo refaz beats e o que depende deles; nova transcrição invalida tudo que depende das palavras. Um lock por job impede duas execuções simultâneas.

## Testes

```bash
.venv/bin/python -m pytest              # 51 testes, com mocks e mídia gerada pelo FFmpeg
.venv/bin/python -m pytest -m integration   # chamadas reais (exige chaves e tests/fixtures/gerados/tres_cenas.mp4)
tests/fixtures/gerar_fixtures.sh        # regenera as mídias sintéticas (usa o `say` do macOS)
```

Os testes com mocks verificam estrutura, tempos, cache e erros. Eles **não** validam a qualidade do Whisper nem do Mercury.

## Diferenças em relação à especificação

| Item | Especificação | Implementado | Motivo |
|---|---|---|---|
| ASR | faster-whisper local, GPU | OpenRouter, `openai/whisper-large-v3-turbo` | decisão de Derick |
| Opção `--device cpu` | prevista | não existe | o ASR é remoto; não há modelo local |
| Modelo único em memória no lote | previsto | o lote reaproveita os clientes HTTP | não há modelo local para carregar |
| VAD | `vad_filter: true` | não configurável | o endpoint não expõe VAD; o áudio é enviado inteiro, então não há remapeamento de pausas |
| Configuração | YAML | TOML (`tomllib`, sem dependência extra) | — |
| `language_probability` | campo do Transcript | sempre `null` | o endpoint não devolve probabilidade |
| Beats e tradução | uma chamada estruturada no fluxo normal | duas etapas: finais, depois tradução | decisão de Derick, depois de a tradução invadir o beat vizinho na chamada única (v002 e v004) |
| Modelo da tradução | Mercury 3 | Claude Sonnet 5.5 pelo OpenRouter | decisão de Derick: as traduções do Mercury ficaram literais ("Isso é BBL em uma garrafa", "Apoie o açúcar saudável no sangue"), mesmo com o prompt v2 |
| Prompts do modo longo | só descritos | `beats_long_segment_v1.md` e `translate_v1.md`, com a mesma definição de beat | a especificação não traz o texto |
| Alerta de fronteira | — | `boundary_near_sentence_end` | defeito observado na amostra (ver abaixo) |

## Limitações observadas

- **Resultados do Mercury variam entre execuções.** No mesmo vídeo sintético de 77,5 s, uma execução deu 18 beats e outra deu 10. As duas passaram em todas as validações estruturais. A especificação já avisa que não há garantia de repetição; o cache evita mudanças em reprocessamentos do mesmo job.
- **Fronteira deslocada em uma palavra.** Numa das execuções, um beat terminou em "...at the hospital. I" e o seguinte começou em "laughed.". A validação estrutural não pega isso; o alerta `boundary_near_sentence_end` passou a sinalizar o padrão para revisão.
- **O OpenRouter alterna entre dois provedores (DeepInfra e Groq) e não deixa escolher.** Eles diferem no formato do idioma ("en" × "English"), nos espaços do texto bruto, na latência (de 1 a 20 s para o mesmo áudio) e no preço. Num pedaço de 0,8 s só de silêncio, uma resposta trouxe 2 palavras inventadas e outra veio vazia.
- **Um dos provedores (pelo preço, a Groq) devolve as palavras sem o espaço anterior.** O texto saía colado ("ThisisBBLinabottle"). Quando a maioria das palavras de uma resposta vem sem espaço, as superfícies são tiradas do texto completo da mesma resposta (`surface_from_raw_text`).
- **Respostas do ASR são reaproveitadas.** Se o pedido ao provedor é o mesmo (áudio, modelo, idioma), um `resume` remonta a transcrição a partir de `data/asr_raw.json`, sem nova chamada nem custo.
- **Sem fala, o provedor omite o campo de palavras.** A ferramenta trata isso como "nenhuma fala" quando o texto vem vazio; com texto e sem palavras, é erro.
- **Aviso do macOS ao iniciar:** o OpenCV e o PyAV trazem cada um sua cópia da libavdevice, e o sistema imprime `Class AVFFrameReceiver is implemented in both...`. Nos testes, isso não afetou o resultado.
- **O Whisper pula fala em áudio longo com música por baixo.** No anúncio real de 5 min 45 s (amostra v002), uma única chamada deixou de fora pelo menos 4 trechos falados (cerca de 28 s). Transcritos sozinhos, esses trechos voltaram completos. Agora esses intervalos (sem palavras e com no máximo 50% de silêncio) são retranscritos sozinhos, com 1,5 s de margem (`asr.gap_retry`), e as palavras recuperadas são encaixadas pelo centro. Repetições de margem são descartadas. Palavras da primeira passagem com tempo colado (várias com duração zero no mesmo instante) são substituídas quando a nova transcrição traz as mesmas palavras. Na v004, 59 palavras foram recuperadas em 5 trechos. O que não for recuperado continua como alerta `asr_gap_with_audio`; tempos colados que sobrarem geram `asr_collapsed_timestamps`.
- **O Whisper também inventa.** Na v004, a primeira passagem trouxe uma "palavra" de 195 caracteres ("*Mmmm…"). A ferramenta preserva o que o ASR devolveu e marca a diferença com o texto bruto (`raw_text_mismatch`).
- **A tradução invadia o beat vizinho na chamada única** (v002, beats 10 e 11; v004, beat 28). Com as duas etapas (v005), os mesmos trechos saíram traduzidos dentro do próprio beat. Continua sem alerta automático para esse tipo de erro.
- **A quantidade de beats varia muito.** Com a mesma transcrição de 796 palavras, a segmentação deu 70 beats numa execução (v005) e 20 em outra (teste de lotes). As duas passaram em todas as validações estruturais.
- **Orçamento de saída do Mercury:** com 755 palavras, a chamada única usou 26.634 dos 32.768 tokens de saída (91% em raciocínio, mesmo com `low`). Com 808 palavras (v003), foi cortada; com 796 (v004), coube. Acima de cerca de 800 palavras, a chamada única pode ser cortada e cair no modo longo depois de gastar essa chamada. O limite padrão de 6.000 palavras para a chamada única está alto demais.

## Medições (Mac M3, 8 GB, CPU)

| Caso | Total | ASR | Mercury | Cenas (paralelo) | Capturas | Custo ASR |
|---|---|---|---|---|---|---|
| 10,5 s, 1280×720, 3 cenas | 5,0 s (com cache das 4 primeiras etapas) | 2,5 s | 2,1 s | 0,6 s | 0,1 s | — |
| 77,5 s, 720×1280, 8 cenas, execução A | 28,5 s | 20,5 s (1 chamada) | 6,1 s | 9,8 s | 1,2 s | US$ 0,000258 |
| 77,5 s, execução B (amostra v001) | 12,9 s | 5,4 s (1 chamada) | 5,5 s (2.228 tokens de saída) | 9,5 s | 1,3 s | US$ 0,000258 |
| 77,5 s, modo forçado: 5 pedaços de áudio, modo longo | 35,3 s | 9,3 s (5 chamadas) | 24,1 s (7 chamadas) | 9,6 s | 1,5 s | US$ 0,000258 |
| **Real (v002):** anúncio de 5 min 45 s, 720×1280, por URL (download de 6,0 s) | 86,5 s | 18,2 s (1 chamada) | 52,3 s (26.634 tokens de saída) | 66,4 s | 6,9 s | US$ 0,00115 |
| **Real (v003):** mesmo vídeo, com retranscrição dos buracos | 138,9 s | 32,3 s (1 + 6 chamadas) | 100,3 s (chamada única cortada em 54,0 s, depois modo longo) | 48,5 s | 3,4 s | US$ 0,00133 |
| **Real (v004):** mesmo vídeo, com a correção das palavras coladas | 75,2 s | 32,7 s (1 + 7 chamadas) | 36,3 s (24.531 tokens de saída) | 45,8 s | 3,6 s | US$ 0,00135 |
| **Real (v005):** transcrição da v004, duas etapas, tradução num lote | só a etapa de beats foi refeita | (cache) | 62,9 s (33,5 s + 29,3 s; 36.812 tokens) | (cache) | 4,1 s | — |
| Teste de lotes (não preservado): transcrição da v004, tradução em 4 lotes paralelos | só a etapa de beats foi refeita | (cache) | cerca de 29 s de relógio (17,5 s + 4 lotes de 4,5 a 11,1 s) | (cache) | — | — |

Lote real (VID-E002): 11 anúncios, 24,5 min de vídeo, 414 s de processamento um por vez (de 15,6 s para 1,3 min de vídeo a 83,3 s para 7 min).

O caminho crítico foi o ramo de áudio (ASR + Mercury). A detecção de cenas ficou em cerca de 245 frames por segundo nesta máquina.
