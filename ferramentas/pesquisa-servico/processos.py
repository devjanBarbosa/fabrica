"""Os processos do container do serviço de pesquisa (correções de 04/12, auditoria dos Founders, A1).

O que aconteceu: o Python era o PID 1 do container e não recolhia os processos órfãos. Cada Chromium fechado deixava processos
"chrome-headless" zumbis (171 em 18 horas, 04/12), e o container tem um teto de 1000 processos e threads (pids.max do cgroup).
Perto do teto, toda ferramenta que abre uma thread falhava com "can't start new thread" (transcrever_video, minerar_instagram,
coletar_anuncios_meta, medir_trafego, coletar_anuncios_lote, gerar_imagem: mais de 200 falhas de 27/11 a 04/12).

A correção de raiz é o tini como PID 1 (Dockerfile), que recolhe os órfãos. Este módulo mede, para a saúde (/saude) e o vigia:
- pids: o uso do teto do container (pids.current e pids.max do cgroup v2; no v1, a pasta pids/);
- zumbis: os processos no estado Z;
- chromium: os processos do Chromium vivos;
- pid1: o nome do PID 1 (tini quando a imagem está certa).
Fora do Linux (os testes deste Mac), tudo volta None e nada é cobrado.

O vigia (uma thread) olha a cada PESQUISA_VIGIA_S segundos (padrão 30):
- uso acima de PESQUISA_PIDS_ALERTA (padrão 0,85): fecha na hora os navegadores parados (a faxina sem esperar o ocioso);
- uso acima de PESQUISA_PIDS_REINICIO (padrão 0,95) e, ao mesmo tempo, o serviço sem conseguir abrir uma thread (o vigia testa
  abrindo uma), em PESQUISA_VIGIA_VEZES leituras seguidas (padrão 3): o serviço sai com código 1, e o Railway sobe outro (a política
  de reinício). Uso alto com threads ainda abrindo é carga de verdade, não pane: só fecha os navegadores parados. Sem abrir thread,
  cada chamada de todas as contas falha: reiniciar é o que devolve o serviço. O motivo vai para o registro antes de sair.
"""
import logging
import os
import threading
import time
from pathlib import Path

ALERTA = float(os.environ.get('PESQUISA_PIDS_ALERTA', '0.85'))
REINICIO = float(os.environ.get('PESQUISA_PIDS_REINICIO', '0.95'))
INTERVALO = float(os.environ.get('PESQUISA_VIGIA_S', '30'))
VEZES = int(os.environ.get('PESQUISA_VIGIA_VEZES', '3'))
CGROUP = Path(os.environ.get('PESQUISA_CGROUP', '/sys/fs/cgroup'))
PROC = Path(os.environ.get('PESQUISA_PROC', '/proc'))
_log = logging.getLogger('pesquisa.processos')


def _ler_int(p):
    try:
        t = p.read_text().strip()
    except OSError:
        return None
    if t == 'max':
        return None
    try:
        return int(t)
    except ValueError:
        return None


def pids():
    """(em uso, teto) do cgroup do container; None no que não der para ler."""
    for pasta in (CGROUP, CGROUP / 'pids'):
        atual = _ler_int(pasta / 'pids.current')
        if atual is not None:
            return atual, _ler_int(pasta / 'pids.max')
    return None, None


def _processos():
    """(estado, nome) de cada processo visível em /proc."""
    try:
        entradas = [e for e in PROC.iterdir() if e.name.isdigit()]
    except OSError:
        return None
    saida = []
    for e in entradas:
        try:
            stat = (e / 'stat').read_text()
        except OSError:
            continue
        # pid (nome) estado ...: o nome pode ter espaço e parênteses; o estado vem depois do último ")".
        fim = stat.rfind(')')
        if fim < 0:
            continue
        nome = stat[stat.find('(') + 1:fim]
        estado = stat[fim + 2:fim + 3]
        saida.append((estado, nome))
    return saida


def _pid1():
    try:
        return (PROC / '1' / 'comm').read_text().strip() or None
    except OSError:
        return None


def estado():
    """O que a saúde mostra e o vigia lê."""
    atual, teto = pids()
    lista = _processos()
    uso = round(atual / teto, 3) if atual is not None and teto else None
    zumbis = None if lista is None else sum(1 for s, _ in lista if s == 'Z')
    chromium = None if lista is None else sum(1 for s, n in lista if s != 'Z' and ('chrome' in n.lower() or 'chromium' in n.lower()))
    pid1 = _pid1()
    e = {'pids': atual, 'pids_max': teto, 'uso': uso, 'zumbis': zumbis, 'chromium': chromium, 'pid1': pid1,
         'alerta': ALERTA, 'reinicio': REINICIO}
    avisos = []
    if uso is not None and uso >= ALERTA:
        avisos.append(f'processos em {uso:.0%} do teto do container')
    if pid1 is not None and pid1 not in ('tini', 'tini-static', 'docker-init'):
        avisos.append(f'o PID 1 é {pid1}, não o tini: os processos órfãos não são recolhidos')
    if zumbis:
        avisos.append(f'{zumbis} processos zumbis')
    e['avisos'] = avisos
    e['ok'] = not (uso is not None and uso >= ALERTA)
    return e


def abre_thread_agora():
    """O serviço ainda abre uma thread? É o que falha perto do teto ("can't start new thread")."""
    try:
        t = threading.Thread(target=lambda: None, daemon=True, name='vigia-teste')
        t.start()
        t.join(5)
        return True
    except RuntimeError:
        return False


class Vigia:
    """A thread que olha o teto de processos (ver o começo do arquivo). faxina: fecha os navegadores parados; sair: encerra o
    processo (os testes trocam as duas)."""
    def __init__(self, faxina, sair=None, ler=None, abre_thread=None):
        self.faxina = faxina
        self.sair = sair or (lambda codigo: os._exit(codigo))
        self.ler = ler or pids
        self.abre_thread = abre_thread or abre_thread_agora
        self.seguidas = 0
        self._thread = None

    def olhar(self):
        """Uma leitura. Devolve o que fez: nada, faxina ou reinicio."""
        atual, teto = self.ler()
        if atual is None or not teto:
            return 'nada'
        uso = atual / teto
        if uso < ALERTA:
            self.seguidas = 0
            return 'nada'
        try:
            fechados = self.faxina()
        except Exception:
            fechados = 0
        if uso < REINICIO:
            self.seguidas = 0
            _log.warning('processos em %.0f%% do teto (%s de %s): %s navegadores parados fechados', uso * 100, atual, teto, fechados)
            return 'faxina'
        if self.abre_thread():
            self.seguidas = 0
            _log.warning('processos em %.0f%% do teto (%s de %s), threads ainda abrindo: %s navegadores parados fechados',
                         uso * 100, atual, teto, fechados)
            return 'faxina'
        self.seguidas += 1
        _log.error('processos em %.0f%% do teto (%s de %s) e sem abrir thread, leitura %s de %s', uso * 100, atual, teto, self.seguidas, VEZES)
        if self.seguidas >= VEZES:
            print(f'REINÍCIO: o serviço de pesquisa está em {atual} de {teto} processos e não abre threads há {self.seguidas} leituras '
                  'seguidas; saindo para o Railway subir outro.', flush=True)
            self.sair(1)
            return 'reinicio'
        return 'faxina'

    def iniciar(self):
        """Liga o vigia (uma vez), só onde o teto de processos se lê (o container no Linux)."""
        if self._thread is not None or self.ler()[0] is None:
            return False

        def laco():
            while True:
                time.sleep(INTERVALO)
                try:
                    self.olhar()
                except Exception:
                    pass
        self._thread = threading.Thread(target=laco, daemon=True, name='vigia-de-processos')
        self._thread.start()
        return True
