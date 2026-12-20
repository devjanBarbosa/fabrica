# Origem do jev-ultrafast

Cópia do **jev-ultrafast** (Browser Use × TypeSafe), licença MIT (o texto está em `LICENSE`, sem mudança).

- Repositório: https://github.com/browser-use/jev-ultrafast
- Versão: 0.1.0 (`pyproject.toml` do original), commit `8251e272398011cdef648965204d1c20cd838333` (31/10/2026).
- Copiado em 04/12/2026 da cópia local `~/tools/jev-ultrafast` (árvore limpa nesse commit), para o navegador rápido dos Brains (`fabrica/ferramentas/navegador-rapido`).

## O que veio

| Aqui | Original | Mudou? |
|---|---|---|
| `LICENSE` | `LICENSE` | não |
| `jev_ultrafast/__init__.py`, `agent.py`, `questions.py`, `snapshot.js` | os mesmos | não |
| `jev_ultrafast/browser.py` | o mesmo | sim (1) |
| `jev_ultrafast/model.py` | o mesmo | sim (2) |
| `jev_ultrafast/cdp.py` | (não existe) | novo (1) |
| `testes/test_agent.py` | `tests/test_agent.py` | sim (3) |

Ficaram de fora: o inspetor local (`demo.py`, `static/`), `examples/`, `scripts/`, `docs/`, `pyproject.toml` e `uv.lock`. As dependências que o código usa estão em `scripts/requisitos-python.txt` (`httpx` com `h2`, `hpack` e `hyperframe` para HTTP/2, e `websockets`).

## O que mudou, e por quê

1. **Ligação com o navegador.** O original fala com o Chrome pelo browser-harness 0.1.13: um processo à parte (daemon) que abre o Chrome sozinho, tem telemetria ligada por padrão (PostHog), login e navegador na nuvem da Browser Use, checagem de atualização e as dependências `cdp-use`, `fetch-use` e `pillow`. Do browser-harness, o jev-ultrafast só usa `ensure_daemon()` e `cdp(método, session_id, **params)`. No ScaleBrain o navegador é o Chromium do Brain, aberto com a porta de depuração; por isso o `browser.py` importa essas duas funções de `cdp.py` (um websocket só, no endereço `ws://127.0.0.1:<porta>/devtools/browser/<id>`, com o mesmo contrato: devolve o `result` e levanta `RuntimeError` em erro, prazo vencido ou ligação caída). Nenhuma outra linha do `browser.py` mudou.
2. **Endereço do TypeSafe.** Era fixo em `https://api.typesafe.ai/v1/systemone`. Agora vem de `PESQUISA_JEV_API` (o nome que as outras ferramentas da fábrica já usam), com o oficial como padrão. Na máquina ligada ao central, o navegador rápido aponta para o repasse (`<central>/api/maquina/servico/jev`), com o token da máquina no lugar da chave.
3. **Testes.** Saiu `test_flight_verification_rejects_wrong_trip`, que importa `examples/flights.py` (não copiado). Os outros rodam sem mudança: `python -m pytest testes` nesta pasta.

O modelo de texto não pediu mudança de código: endereço, modelo e raciocínio já vinham de `TEXT_MODEL_BASE_URL`, `TEXT_MODEL` e `TEXT_MODEL_REASONING`. O navegador rápido aponta o endereço para o repasse do central (`<central>/api/maquina/servico/openrouter`) e desliga o raciocínio. O modelo do original, `inception/mercury-2.5`, saiu do OpenRouter (em 04/12/2026 o OpenRouter responde 404, "no longer available"; o Mercury 3 só está na própria Inception). O padrão do navegador rápido passou a `mistralai/mistral-small-2603`, que escreveu o valor certo em cerca de 0,7 s na sonda pelo repasse (`tarefa.py`; troca-se por `NAVEGADOR_RAPIDO_MODELO_TEXTO`).
