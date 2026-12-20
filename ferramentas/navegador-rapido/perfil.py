"""Qual Chromium o navegador rápido usa: o do Brain, com o mesmo perfil (os logins dele) que o playwright usa.

Um perfil do Chromium só abre num processo de cada vez (a trava SingletonLock da pasta). Por isso o navegador rápido
nunca abre um segundo Chromium no perfil que já está aberto. A regra:

1. Se o navegador do Brain já está aberto com a porta de depuração (o playwright abre assim: o turno passa a ele
   `--remote-debugging-port=0` pela configuração, src/claude.ts), o Chromium escreve a porta em DevToolsActivePort,
   na pasta do perfil, e o navegador rápido se liga nele por CDP. Os dois trabalham no mesmo navegador: a aba do
   navegador rápido aparece na lista de abas do playwright.
2. Se o perfil está aberto por outro programa sem a porta (a janela que o usuário abriu, por exemplo), não abre nada:
   devolve o aviso para usar o playwright ou esperar.
3. Se ninguém está com o perfil, abre o Chromium do Brain com a porta, faz o trabalho e fecha no fim (o perfil fica
   livre para o playwright abrir quando for chamado; os logins ficam gravados no perfil).

O arquivo DevToolsActivePort fica na pasta depois que o Chromium sai. Ele só vale se o endereço que a porta responde
agora (/json/version) for o mesmo que está no arquivo: o id da sessão de depuração muda a cada abertura.
"""

import json
import os
import re
import signal
import socket
import subprocess
import sys
import time
import urllib.request
from pathlib import Path

ARQUIVO_PORTA = "DevToolsActivePort"
TRAVA = "SingletonLock"
# Sem proxy: o endereço é sempre o desta máquina (127.0.0.1).
_SEM_PROXY = urllib.request.build_opener(urllib.request.ProxyHandler({}))


class PerfilOcupado(RuntimeError):
    """O perfil do Brain está aberto por outro programa, sem a porta de controle."""


def ler_porta(perfil):
    try:
        linhas = (Path(perfil) / ARQUIVO_PORTA).read_text(encoding="utf-8").split("\n")
    except OSError:
        return None
    porta = linhas[0].strip()
    caminho = linhas[1].strip() if len(linhas) > 1 else ""
    if not porta.isdigit() or not caminho.startswith("/devtools/browser/"):
        return None
    return int(porta), caminho


def navegador_vivo(perfil, prazo=2.0):
    """O endereço ws:// do Chromium que está com este perfil aberto agora, ou None."""
    lido = ler_porta(perfil)
    if not lido:
        return None
    porta, caminho = lido
    try:
        with _SEM_PROXY.open(f"http://127.0.0.1:{porta}/json/version", timeout=prazo) as r:
            info = json.load(r)
    except (OSError, ValueError):
        return None
    ws = str(info.get("webSocketDebuggerUrl") or "")
    return ws if ws.endswith(caminho) and ws.startswith("ws://127.0.0.1:") else None


def travado_por_outro(perfil):
    """True se um processo vivo desta máquina está com o perfil (a trava do Chromium aponta para "<máquina>-<pid>")."""
    try:
        alvo = os.readlink(Path(perfil) / TRAVA)
    except OSError:
        return False
    maquina, _, pid = alvo.rpartition("-")
    if not pid.isdigit() or (maquina and maquina != socket.gethostname()):
        return False
    try:
        os.kill(int(pid), 0)
    except ProcessLookupError:
        return False
    except PermissionError:
        return True
    return True


def argumentos(perfil, chromium, headless=False):
    return [
        chromium,
        f"--user-data-dir={perfil}",
        "--remote-debugging-port=0",
        "--remote-debugging-address=127.0.0.1",
        "--no-sandbox",
        "--no-first-run",
        "--no-default-browser-check",
        "--disable-session-crashed-bubble",
        "--window-position=0,0",
        "--window-size=1280,800",
        *(["--headless=new"] if headless else []),
        "about:blank",
    ]


def _morrer_com_o_pai():
    """No Linux, o Chromium recebe SIGTERM se o servidor morrer (até por SIGKILL): não sobra navegador órfão com o perfil."""
    import ctypes

    ctypes.CDLL("libc.so.6", use_errno=True).prctl(1, signal.SIGTERM)  # PR_SET_PDEATHSIG


def ambiente(display=None, base=None):
    """O ambiente do Chromium: o do servidor, sem chave nem token (o Chromium não precisa deles)."""
    env = {k: v for k, v in (os.environ if base is None else base).items() if not re.search(r"KEY|TOKEN|SECRET|SENHA", k, re.I)}
    if display:
        env["DISPLAY"] = display
    return env


def abrir(perfil, chromium, display=None, headless=False, prazo=20.0, ao_abrir=None):
    """Abre o Chromium do Brain com a porta de depuração. Devolve (endereço ws, processo).
    ao_abrir(processo) é chamado logo depois de o processo nascer (para fechá-lo se o servidor sair no meio)."""
    if not chromium or not Path(chromium).exists():
        raise RuntimeError("Esta máquina não tem o Chromium do Brain.")
    Path(perfil).mkdir(parents=True, exist_ok=True)
    # O arquivo que está na pasta é de uma abertura que já acabou (navegador_vivo já disse que não responde).
    (Path(perfil) / ARQUIVO_PORTA).unlink(missing_ok=True)
    processo = subprocess.Popen(
        argumentos(perfil, chromium, headless),
        env=ambiente(display),
        stdin=subprocess.DEVNULL,
        stdout=subprocess.DEVNULL,
        stderr=subprocess.DEVNULL,
        start_new_session=True,
        preexec_fn=_morrer_com_o_pai if sys.platform.startswith("linux") else None,
    )
    if ao_abrir:
        ao_abrir(processo)
    limite = time.monotonic() + prazo
    while time.monotonic() < limite:
        ws = navegador_vivo(perfil, prazo=1.0)
        if ws:
            return ws, processo
        if processo.poll() is not None:
            # O Chromium passa o pedido para o processo que já tem o perfil e sai: o perfil estava em uso.
            if travado_por_outro(perfil):
                raise PerfilOcupado("O perfil do navegador deste Brain está aberto em outro lugar.")
            raise RuntimeError(f"O Chromium do Brain fechou logo ao abrir (código {processo.returncode}).")
        time.sleep(0.1)
    encerrar(processo)
    raise RuntimeError("O navegador do Brain não abriu a porta de controle a tempo.")


def encerrar(processo, prazo=5.0):
    """Fecha o Chromium que o navegador rápido abriu (e os processos filhos dele)."""
    if processo is None or processo.poll() is not None:
        return
    try:
        processo.wait(timeout=prazo)
        return
    except subprocess.TimeoutExpired:
        pass
    for sinal in (signal.SIGTERM, signal.SIGKILL):
        try:
            os.killpg(processo.pid, sinal)
        except (ProcessLookupError, PermissionError):
            return
        try:
            processo.wait(timeout=3)
            return
        except subprocess.TimeoutExpired:
            continue
