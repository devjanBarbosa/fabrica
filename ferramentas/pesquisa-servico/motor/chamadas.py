"""Chamadas pagas do preparo de VSL (transcrição, organização, tradução e blocos).

Regras (gasto sem resultado nunca mais):
- cada resposta paga vai para o disco assim que chega (`<job>/respostas/NNNN-<etapa>.json`), antes de ser usada;
- o custo é somado por job e conferido contra o teto antes de cada chamada (com reserva da estimativa, porque as chamadas
  correm em paralelo) e depois de cada resposta;
- erro 401, 402 ou 403 (chave ou crédito) para o job na hora e bloqueia novos preparos no servidor por um tempo;
- a chave nunca vai para disco, log ou mensagem.
"""
import json, os, threading, time, urllib.error, urllib.request
from pathlib import Path

# Serviço de pesquisa (Etapa B): os mesmos endereços, trocáveis por PESQUISA_SERVICO_OPENROUTER_BASE e PESQUISA_SERVICO_TYPESAFE_BASE
# (enderecos.py), para os testes falarem com serviços de mentira. No servidor de acesso do DerickAI eram fixos.
import enderecos
OR_CHAT = enderecos.url('openrouter', '/api/v1/chat/completions')
OR_AUDIO = enderecos.url('openrouter', '/api/v1/audio/transcriptions')
OR_DECISOES = enderecos.url('openrouter', '/api/alpha/decisions')
TS_URL = enderecos.url('typesafe', '/v1/systemone')
JEV_USD_POR_TOKEN = 0.042 / 1e6  # a TypeSafe não devolve o custo; ele é estimado pelos tokens de entrada (como na V3j)
CHAT_USD_ENTRADA, CHAT_USD_SAIDA = 0.15 / 1e6, 0.6 / 1e6  # só para a reserva antes da chamada; o custo real vem da resposta
AUDIO_USD_POR_PARTE = 0.003  # reserva por parte de até 300 s (a medida da Soda Slim foi US$ 0,001 por parte)

_VAGAS_CHAT = threading.BoundedSemaphore(int(os.getenv('MOTOR_CHAT_SIMULTANEAS', '6')))  # acima de 6, o serviço devolve 429
_BLOQUEIO = {'ate': 0.0}
_lock_global = threading.Lock()


class Parar(Exception):
    """Para o job inteiro. `mensagem` é o texto para o membro (sem citar fornecedores)."""
    mensagem = 'O preparo foi interrompido.'

    def __init__(self, mensagem=None, detalhe=''):
        super().__init__(detalhe or mensagem or self.mensagem)
        if mensagem:
            self.mensagem = mensagem
        self.detalhe = detalhe


class ErroDeChave(Parar):
    mensagem = ('O preparo de VSL está indisponível agora (acesso ou crédito do serviço de análise). '
                'Avise o suporte e tente de novo mais tarde.')


class TetoExcedido(Parar):
    def __init__(self, teto, detalhe=''):
        super().__init__(f'O preparo passou do limite de custo por VSL (US$ {teto:.2f}) e foi interrompido. '
                         'Para uma VSL muito longa, fale com o suporte.', detalhe)


class FalhaDeChamada(Exception):
    """A etapa falhou depois de todas as tentativas (erro de rede, 429, 5xx, resposta inválida)."""

    def __init__(self, etapa, erro=None):
        super().__init__(f'{etapa}: falhou ({str(erro)[:200]})')
        self.etapa = etapa


class ErroHttp(Exception):
    def __init__(self, codigo, corpo=''):
        super().__init__(f'HTTP {codigo}')
        self.code = codigo
        self.corpo = corpo


def dormir(segundos):
    """Espera entre tentativas (os testes trocam por uma função que não espera)."""
    time.sleep(segundos)


def enviar(url, chave, corpo, timeout, prazo):
    """POST JSON com prazo total (o timeout do urllib vale por leitura, e a conexão pode ficar viva sem resposta).
    Devolve o JSON da resposta; erro HTTP vira ErroHttp. É o único ponto que fala com a rede (os testes o substituem)."""
    req = urllib.request.Request(url, data=json.dumps(corpo).encode(),
                                 headers={'Authorization': 'Bearer ' + chave, 'Content-Type': 'application/json'})
    res = {}

    def alvo():
        try:
            with urllib.request.urlopen(req, timeout=timeout) as r:
                res['d'] = json.loads(r.read())
        except urllib.error.HTTPError as e:
            try:
                texto = e.read()[:400].decode(errors='replace')
            except Exception:
                texto = ''
            res['e'] = ErroHttp(e.code, texto)
        except Exception as e:  # rede, tempo, JSON inválido
            res['e'] = e
    th = threading.Thread(target=alvo, daemon=True)
    th.start()
    th.join(prazo)
    if th.is_alive():
        raise TimeoutError(f'prazo total de {prazo:.0f} s excedido')
    if 'e' in res:
        raise res['e']
    return res['d']


# ---------------- bloqueio do servidor em erro de chave ou crédito ----------------
def _arquivo_bloqueio(home):
    return Path(home) / '_bloqueio.json'


def bloquear(home, motivo):
    ate = time.time() + float(os.getenv('MOTOR_BLOQUEIO_S', '900'))
    with _lock_global:
        _BLOQUEIO['ate'] = ate
    try:
        Path(home).mkdir(parents=True, exist_ok=True)
        _arquivo_bloqueio(home).write_text(json.dumps({'ate': ate, 'motivo': motivo}), encoding='utf-8')
    except OSError:
        pass


def bloqueado(home):
    """Outro job (ou outro processo do servidor) recebeu 401/402/403 há pouco: nenhum preparo novo começa."""
    agora = time.time()
    if _BLOQUEIO['ate'] > agora:
        return True
    try:
        return float(json.loads(_arquivo_bloqueio(home).read_text(encoding='utf-8')).get('ate', 0)) > agora
    except (OSError, ValueError, TypeError, AttributeError):
        return False


def desbloquear(home):
    with _lock_global:
        _BLOQUEIO['ate'] = 0.0
    try:
        p = _arquivo_bloqueio(home)
        if p.exists():
            p.write_text(json.dumps({'ate': 0}), encoding='utf-8')
    except OSError:
        pass


# ---------------- estimativas para a reserva ----------------
def estimar_chat(corpo):
    return len(json.dumps(corpo.get('messages', []), ensure_ascii=False)) / 3.5 * CHAT_USD_ENTRADA + 8000 * CHAT_USD_SAIDA


def estimar_jev(corpo):
    return len(json.dumps(corpo, ensure_ascii=False)) / 3.0 * JEV_USD_POR_TOKEN


class Contexto:
    """O estado das chamadas pagas de um job: chaves, custo, teto, pasta das respostas e a ordem de parar."""

    def __init__(self, pasta, chaves, teto_usd=1.0, home=None):
        self.pasta = Path(pasta)
        (self.pasta / 'respostas').mkdir(parents=True, exist_ok=True)
        self.home = Path(home) if home else self.pasta.parent
        self.chaves = dict(chaves)
        self.teto = float(teto_usd)
        self.custo = 0.0
        self.reservado = 0.0
        self.custos = {}
        self.grupo = 'geral'
        self.parar = None
        self.seq = 0
        self.lock = threading.Lock()

    # -- ordem de parar --
    def conferir(self):
        if self.parar is not None:
            raise self.parar
        if bloqueado(self.home):
            self._parar(ErroDeChave(detalhe='bloqueio ativo por erro de chave ou crédito em outro preparo'))
            raise self.parar

    def _parar(self, exc):
        with self.lock:
            if self.parar is None:
                self.parar = exc

    def _reservar(self, valor):
        with self.lock:
            if self.parar is None and self.custo + self.reservado + valor > self.teto:
                self.parar = TetoExcedido(self.teto, f'custo {self.custo:.4f} + reservado {self.reservado:.4f} + {valor:.4f}')
            if self.parar is not None:
                raise self.parar
            self.reservado += valor

    def _liberar(self, valor):
        with self.lock:
            self.reservado = max(0.0, self.reservado - valor)

    # -- disco --
    def _gravar_resposta(self, etapa, d):
        with self.lock:
            self.seq += 1
            n = self.seq
        nome = f"{n:04d}-{''.join(ch if ch.isalnum() else '-' for ch in etapa)[:60]}.json"
        tmp = self.pasta / 'respostas' / (nome + '.tmp')
        tmp.write_text(json.dumps(d, ensure_ascii=False), encoding='utf-8')
        os.replace(tmp, self.pasta / 'respostas' / nome)
        return nome

    def _registrar(self, linha):
        linha = {'hora': time.strftime('%Y-%m-%dT%H:%M:%S'), 'grupo': self.grupo, **linha}
        with self.lock:
            with open(self.pasta / 'chamadas.jsonl', 'a', encoding='utf-8') as f:
                f.write(json.dumps(linha, ensure_ascii=False) + '\n')

    # -- destino --
    def _destino(self, tipo, corpo):
        """tipo 'audio' e 'chat': OpenRouter; 'jev': direto na TypeSafe (jev-latest) ou, sem a chave dela, pelo OpenRouter."""
        if tipo == 'jev' and self.chaves.get('TYPESAFE_API_KEY'):
            return TS_URL, self.chaves['TYPESAFE_API_KEY'], {**corpo, 'model': 'jev-latest'}, 8, 30
        if tipo == 'jev':
            return OR_DECISOES, self.chaves['OPENROUTER_API_KEY'], {**corpo, 'model': 'typesafe/jev-1.13'}, 120, 180
        if tipo == 'audio':
            return OR_AUDIO, self.chaves['OPENROUTER_API_KEY'], corpo, 120, 180
        return OR_CHAT, self.chaves['OPENROUTER_API_KEY'], corpo, 300, 180

    def chamar(self, tipo, corpo, etapa, tentativas=1, estimativa=0.0, espera=None):
        """Uma chamada paga com até `tentativas` tentativas. Devolve o JSON da resposta, já gravado em disco."""
        ultimo = None
        for t in range(tentativas):
            self.conferir()
            url, chave, enviado, timeout, prazo = self._destino(tipo, corpo)
            self._reservar(estimativa)
            t0 = time.time()
            try:
                if tipo == 'chat':
                    with _VAGAS_CHAT:
                        self.conferir()
                        d = enviar(url, chave, enviado, timeout, prazo)
                else:
                    d = enviar(url, chave, enviado, timeout, prazo)
            except ErroHttp as e:
                self._liberar(estimativa)
                self._registrar({'etapa': etapa, 'modelo': enviado.get('model'), 'latencia_s': round(time.time() - t0, 2),
                                 'erro': f'HTTP {e.code}', 'detalhe': (e.corpo or '')[:300]})
                if e.code in (401, 402, 403):
                    bloquear(self.home, f'HTTP {e.code} em {etapa}')
                    self._parar(ErroDeChave(detalhe=f'HTTP {e.code} em {etapa}'))
                    raise self.parar
                ultimo = e
            except Exception as e:
                self._liberar(estimativa)
                self._registrar({'etapa': etapa, 'modelo': enviado.get('model'), 'latencia_s': round(time.time() - t0, 2),
                                 'erro': str(e)[:300]})
                ultimo = e
            else:
                arquivo = self._gravar_resposta(etapa, d)  # no disco antes de qualquer uso
                u = (d.get('usage') or {}) if isinstance(d, dict) else {}
                if url == TS_URL:
                    custo = (u.get('input_tokens') or 0) * JEV_USD_POR_TOKEN
                else:
                    custo = u.get('cost')
                    custo = float(custo) if isinstance(custo, (int, float)) else float(estimativa)
                with self.lock:
                    self.reservado = max(0.0, self.reservado - estimativa)
                    self.custo += custo
                    self.custos[self.grupo] = self.custos.get(self.grupo, 0.0) + custo
                    if self.custo > self.teto and self.parar is None:
                        self.parar = TetoExcedido(self.teto, f'custo {self.custo:.4f} depois de {etapa}')
                self._registrar({'etapa': etapa, 'modelo': enviado.get('model'), 'latencia_s': round(time.time() - t0, 2),
                                 'custo_usd': round(custo, 6), 'tokens_entrada': u.get('prompt_tokens', u.get('input_tokens')),
                                 'tokens_saida': u.get('completion_tokens'), 'arquivo': arquivo})
                return d
            if t + 1 < tentativas:
                dormir(espera(t, ultimo) if espera else 1 + 2 * t)
        raise FalhaDeChamada(etapa, ultimo)
