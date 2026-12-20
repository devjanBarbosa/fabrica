"""Uma navegação rápida: o jev-ultrafast cumpre o objetivo no navegador do Brain e devolve o resultado.

O Jev (TypeSafe) escolhe a operação e o elemento de cada passo numa chamada só; um modelo pequeno, sem raciocínio, escreve
só o texto dos campos. O Claude do Brain não recebe a página a cada passo: recebe o resultado no fim.
"""

import os
import sys
import threading
import time
from pathlib import Path
from urllib.parse import urlparse

import perfil as perfis

RAIZ_JEV = Path(__file__).resolve().parent.parent / "jev-ultrafast"
if str(RAIZ_JEV) not in sys.path:
    sys.path.insert(0, str(RAIZ_JEV))

# O modelo de texto do original (inception/mercury-2.5) saiu do OpenRouter (04/12/2026: HTTP 404, "no longer available").
# O Mistral Small 2603 escreveu o valor certo em 0,7 s pelo repasse na sonda de 04/12 (o Gemini 3.1 Flash Lite levou 1,8 s).
# Troca-se por NAVEGADOR_RAPIDO_MODELO_TEXTO, com qualquer modelo do OpenRouter.
MODELO_TEXTO = "mistralai/mistral-small-2603"
OPENROUTER = "https://openrouter.ai/api/v1"
PRAZO_S = 180
MAX_TEXTO = 6000

_trava = threading.Lock()
# Ligado quando o servidor está saindo (a CLI fechou ou mandou parar): a navegação em curso para no próximo passo.
_parar = threading.Event()
# O Chromium que esta navegação abriu (para fechar na saída do servidor, se a navegação for interrompida).
_aberto = {"processo": None}


def servicos(env=None):
    """As variáveis que o jev-ultrafast lê. Ligada ao central, a máquina não tem chave: o Jev e o modelo de texto vão
    pelo repasse (src/servicos.ts), com o token da máquina no lugar da chave. Sem o central, as chaves do ambiente."""
    env = os.environ if env is None else env
    central = (env.get("GARYBOT_CENTRAL") or "").strip().rstrip("/")
    token = (env.get("GARYBOT_MAQUINA_TOKEN") or "").strip()
    saida = {
        "TYPESAFE_MODEL": env.get("NAVEGADOR_RAPIDO_MODELO_JEV") or "jev-latest",
        "TEXT_MODEL": env.get("NAVEGADOR_RAPIDO_MODELO_TEXTO") or MODELO_TEXTO,
        "TEXT_MODEL_REASONING": "none",
    }
    if central and token:
        base = f"{central}/api/maquina/servico"
        saida.update(
            PESQUISA_JEV_API=f"{base}/jev",
            TYPESAFE_API_KEY=token,
            TEXT_MODEL_BASE_URL=f"{base}/openrouter",
            TEXT_MODEL_API_KEY=token,
        )
        return saida
    saida.update(
        PESQUISA_JEV_API=env.get("PESQUISA_JEV_API") or "https://api.typesafe.ai/v1/systemone",
        TYPESAFE_API_KEY=env.get("TYPESAFE_API_KEY") or "",
        TEXT_MODEL_BASE_URL=env.get("TEXT_MODEL_BASE_URL") or OPENROUTER,
        TEXT_MODEL_API_KEY=env.get("TEXT_MODEL_API_KEY") or env.get("OPENROUTER_API_KEY") or "",
    )
    return saida


def url_valida(url):
    try:
        u = urlparse(str(url or "").strip())
    except ValueError:
        return False
    return u.scheme in {"http", "https"} and bool(u.netloc)


def _erro(mensagem, inicio):
    return {"status": "erro", "erro": mensagem, "tempo_ms": round((time.perf_counter() - inicio) * 1000)}


def resultado(estado, *, status=None, erro=None, inicio, max_texto=MAX_TEXTO, navegador="", aba_aberta=False):
    """O que volta para o Brain: só o necessário para ele seguir (sem a página a cada passo)."""
    estado = estado or {}
    pagina = estado.get("page") or {}
    texto = pagina.get("text") or ""
    if not isinstance(texto, str):
        texto = str(texto)
    historico = estado.get("history") or []
    decisoes = estado.get("decisions") or []
    textos = estado.get("text_calls") or []

    def soma(itens, *chaves):
        total = 0
        for item in itens:
            uso = item.get("usage") or {}
            for chave in chaves:
                valor = uso.get(chave)
                if isinstance(valor, (int, float)):
                    total += valor
                    break
        return int(total)

    saida = {
        "status": status or estado.get("status") or "erro",
        "url": pagina.get("url"),
        "titulo": pagina.get("title"),
        "texto_da_pagina": texto[:max_texto],
        "texto_cortado": len(texto) > max_texto,
        "acoes": [
            {
                "passo": h.get("step"),
                "operacao": h.get("operation"),
                "elemento": h.get("action"),
                "texto_digitado": h.get("text"),
                "url": h.get("url"),
                "mudou_a_pagina": h.get("page_changed"),
            }
            for h in historico
        ],
        "passos": len(historico),
        "chamadas_jev": len(decisoes),
        "chamadas_texto": len(textos),
        "tokens": {
            "jev_entrada": soma(decisoes, "input_tokens", "prompt_tokens"),
            "jev_saida": soma(decisoes, "output_tokens", "completion_tokens"),
            "texto": soma(textos, "total_tokens"),
        },
        "tempo_do_agente_ms": estado.get("elapsed_ms"),
        "tempo_ms": round((time.perf_counter() - inicio) * 1000),
        "navegador": navegador,
        "aba_aberta": aba_aberta,
    }
    if erro:
        saida["erro"] = erro
    return saida


def executar(url, objetivo, manter_aberta=False, *, perfil, chromium, display=None, headless=False,
             prazo_s=PRAZO_S, max_texto=MAX_TEXTO):
    inicio = time.perf_counter()
    if not url_valida(url):
        return _erro("A url precisa começar com http:// ou https://.", inicio)
    objetivo = str(objetivo or "").strip()
    if not objetivo:
        return _erro("Falta o objetivo.", inicio)
    if len(objetivo) > 4000:
        return _erro("Objetivo longo demais: divida em tarefas menores.", inicio)
    if not perfil:
        return _erro("Falta a pasta do perfil do navegador do Brain.", inicio)
    if not _trava.acquire(blocking=False):
        return _erro("Já há uma navegação rápida em andamento neste Brain: espere ela terminar.", inicio)
    try:
        return _executar(url.strip(), objetivo, manter_aberta, perfil, chromium, display, headless, prazo_s, max_texto, inicio)
    finally:
        _trava.release()


def _executar(url, objetivo, manter_aberta, perfil, chromium, display, headless, prazo_s, max_texto, inicio):
    os.environ.update(servicos())
    if not os.environ.get("TYPESAFE_API_KEY"):
        return _erro("Sem acesso ao Jev nesta máquina (nem o repasse do central, nem a chave do TypeSafe).", inicio)
    try:
        from jev_ultrafast import cdp
        from jev_ultrafast.agent import Agent
    except ImportError as e:
        return _erro(f"Falta uma dependência do navegador rápido ({e.name or e}). A máquina instala ao atualizar o Python das ferramentas.", inicio)

    processo = None
    agente = None
    estado = None
    status = None
    erro = None
    dono = False
    try:
        ws = perfis.navegador_vivo(perfil)
        if not ws:
            if perfis.travado_por_outro(perfil):
                raise perfis.PerfilOcupado("O perfil do navegador deste Brain está aberto em outro lugar.")
            dono = True
            ws, processo = perfis.abrir(perfil, chromium, display=display, headless=headless,
                                        ao_abrir=lambda p: _aberto.__setitem__("processo", p))
        cdp.ligar(ws)
        agente = Agent(url, objetivo)
        # A aba do jev nasce em segundo plano; na frente, o usuário vê o trabalho na tela do computador dos Brains (:99).
        try:
            cdp.cdp("Target.activateTarget", targetId=agente.browser.target)
        except Exception:
            pass
        estado = agente.snapshot()
        for estado in agente.run():
            if _parar.is_set():
                status, erro = "erro", "Navegação interrompida: o turno do Brain terminou."
                break
            if time.perf_counter() - inicio > prazo_s:
                status = "limite"
                erro = f"Parou no limite de {prazo_s} s. Divida o objetivo ou continue a partir da url final."
                break
    except perfis.PerfilOcupado:
        erro = ("O perfil do navegador deste Brain está aberto por outro programa sem a porta de controle (por exemplo, "
                "a janela que o usuário abriu). Use as ferramentas do navegador (playwright) ou tente de novo depois.")
        status = "erro"
    except Exception as e:  # o erro volta no resultado, para o Brain decidir
        mensagem = str(e) or type(e).__name__
        status = "limite" if "budget" in mensagem else "erro"
        erro = f"{type(e).__name__}: {mensagem}"
        if agente is not None:
            try:
                estado = agente.snapshot()
            except Exception:
                pass
    finally:
        aba_aberta = bool(agente is not None and manter_aberta and not dono)
        if agente is not None and not aba_aberta:
            try:
                agente.close()
            except Exception:
                pass
        if dono:
            try:
                cdp.cdp("Browser.close")
            except Exception:
                pass
        try:
            cdp.desligar()
        except Exception:
            pass
        processo = processo or _aberto.get("processo")
        if processo is not None:
            perfis.encerrar(processo)
            _aberto["processo"] = None

    if dono:
        navegador = "aberto pelo navegador rápido e fechado no fim (o perfil fica livre para o playwright)"
    elif estado is not None:
        navegador = "o mesmo do playwright, já aberto neste turno"
    else:
        navegador = ""
    return resultado(estado, status=status, erro=erro, inicio=inicio, max_texto=max_texto, navegador=navegador,
                     aba_aberta=aba_aberta)


def fechar_o_que_abriu():
    """Na saída do servidor: o Chromium que uma navegação interrompida deixou aberto."""
    _parar.set()
    processo = _aberto.get("processo")
    if processo is not None:
        perfis.encerrar(processo, prazo=0)
        _aberto["processo"] = None
