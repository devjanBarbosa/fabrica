"""Servidor MCP "navegador_rapido" (stdio), aberto pela CLI do Brain a cada turno quando a máquina tem o navegador
(src/claude.ts). Uma ferramenta: navegar_rapido. O playwright (servidor "navegador") continua inteiro ao lado.

Variáveis (postas pelo turno no mcp.json; nenhuma é chave):
  NAVEGADOR_RAPIDO_PERFIL    pasta do perfil do navegador do Brain (a mesma do playwright)
  NAVEGADOR_RAPIDO_CHROMIUM  o Chromium da máquina
  DISPLAY                    a tela virtual (:99), onde a janela aparece para o usuário
  NAVEGADOR_RAPIDO_HEADLESS  "1" abre sem janela (testes)
O acesso ao Jev e ao modelo de texto vem do ambiente herdado da CLI (GARYBOT_CENTRAL e GARYBOT_MAQUINA_TOKEN: o
repasse do central), ver tarefa.servicos.
"""

import atexit
import json
import os
import signal
import sys
from functools import partial
from pathlib import Path
from typing import Annotated

sys.path.insert(0, str(Path(__file__).resolve().parent))

import anyio  # noqa: E402
from mcp.server.fastmcp import FastMCP  # noqa: E402
from pydantic import Field  # noqa: E402

import tarefa  # noqa: E402

DESCRICAO = (
    "Navegador rápido: cumpre sozinho um objetivo de vários cliques num site comum (buscar, abrir um resultado, "
    "preencher campos de texto, escolher opções e filtros, avançar páginas), no mesmo navegador e com os mesmos logins "
    "deste Brain. Cada passo leva cerca de 0,2 s e a página não passa por você a cada clique: no fim, volta o status "
    "(done ou blocked), a url e o título finais, o texto visível da página e as ações feitas. "
    "Use para tarefas de vários passos em sites comuns. Use as ferramentas do navegador (playwright, mcp__navegador__) "
    "para upload de arquivo, conteúdo dentro de iframe, abas ou janelas novas, canvas, digitar senha, ou quando "
    "precisar olhar a página passo a passo. 'done' não prova nada: confira no texto devolvido."
)

servidor = FastMCP("navegador_rapido")


def _config():
    return {
        "perfil": os.environ.get("NAVEGADOR_RAPIDO_PERFIL", ""),
        "chromium": os.environ.get("NAVEGADOR_RAPIDO_CHROMIUM", "/usr/bin/chromium"),
        "display": os.environ.get("DISPLAY") or None,
        "headless": os.environ.get("NAVEGADOR_RAPIDO_HEADLESS") == "1",
    }


@servidor.tool(name="navegar_rapido", description=DESCRICAO)
async def navegar_rapido(
    url: Annotated[str, Field(description="Endereço de partida (http/https), o mais perto possível do destino, "
                                          "por exemplo a página de busca do site.")],
    objetivo: Annotated[str, Field(description="Uma tarefa estreita, em linguagem natural, com os valores a digitar "
                                               "e quando parar (por exemplo: 'Busque X e abra o primeiro resultado. "
                                               "Pare quando o artigo estiver aberto.'). Nunca ponha senha aqui.")],
    manter_aberta: Annotated[bool, Field(description="Deixa a aba aberta no fim, para continuar nela com o playwright "
                                                     "(browser_tabs). Só vale se o navegador do playwright já está "
                                                     "aberto neste turno.")] = False,
) -> str:
    feito = await anyio.to_thread.run_sync(partial(tarefa.executar, url, objetivo, manter_aberta, **_config()))
    return json.dumps(feito, ensure_ascii=False, indent=1)


def _sair(*_):
    tarefa.fechar_o_que_abriu()
    os._exit(0)


if __name__ == "__main__":
    atexit.register(tarefa.fechar_o_que_abriu)
    signal.signal(signal.SIGTERM, _sair)
    servidor.run()
