"""Ligação CDP direta com o Chromium do Brain (troca o browser-harness do original; ver ORIGEM.md).

O original falava com o Chrome por um processo à parte do browser-harness (daemon, telemetria, nuvem da Browser Use).
Aqui há um websocket só, aberto no endereço de depuração do navegador do Brain, e o mesmo contrato que o
browser.py usa: cdp(metodo, session_id=None, **params) devolve o "result" e levanta RuntimeError se o navegador
responder com erro, sem resposta no prazo ou com a ligação caída.
"""

import itertools
import json
import threading
import time

from websockets.exceptions import ConnectionClosed
from websockets.sync.client import connect

PRAZO_PADRAO = 30.0


class ConexaoCDP:
    def __init__(self, ws_url, prazo=PRAZO_PADRAO):
        # Sem limite de tamanho prático: a leitura da página (snapshot.js) pode passar de 1 MB num site grande.
        self.ws = connect(ws_url, max_size=64 * 1024 * 1024, open_timeout=10, ping_interval=None)
        self.prazo = prazo
        self.ids = itertools.count(1)
        self.trava = threading.Lock()

    def chamar(self, method, session_id=None, prazo=None, **params):
        with self.trava:
            i = next(self.ids)
            pedido = {"id": i, "method": method, "params": params}
            if session_id:
                pedido["sessionId"] = session_id
            limite = time.monotonic() + (prazo or self.prazo)
            try:
                self.ws.send(json.dumps(pedido))
                while True:
                    resta = limite - time.monotonic()
                    if resta <= 0:
                        raise TimeoutError
                    m = json.loads(self.ws.recv(timeout=resta))
                    # Eventos (sem id) e respostas de outros pedidos ficam de fora.
                    if m.get("id") != i:
                        continue
                    if "error" in m:
                        raise RuntimeError(f"{method}: {m['error'].get('message', 'erro do navegador')}")
                    return m.get("result", {})
            except TimeoutError:
                raise RuntimeError(f"{method}: o navegador não respondeu em {prazo or self.prazo:g} s") from None
            except ConnectionClosed:
                raise RuntimeError(f"{method}: a ligação com o navegador caiu") from None

    def fechar(self):
        try:
            self.ws.close()
        except Exception:
            pass


_atual = None


def ligar(ws_url, prazo=PRAZO_PADRAO):
    """Abre a ligação com o navegador (endereço ws://…/devtools/browser/<id>). Troca a anterior, se houver."""
    global _atual
    desligar()
    _atual = ConexaoCDP(ws_url, prazo)
    return _atual


def desligar():
    global _atual
    if _atual is not None:
        _atual.fechar()
        _atual = None


def ensure_daemon():
    """Mesmo nome do original (browser-harness): aqui só confere que a ligação foi aberta antes."""
    if _atual is None:
        raise RuntimeError("Navegador não ligado: chame jev_ultrafast.cdp.ligar(ws_url) antes de abrir o Agent.")


def cdp(method, session_id=None, **params):
    ensure_daemon()
    return _atual.chamar(method, session_id=session_id, **params)
