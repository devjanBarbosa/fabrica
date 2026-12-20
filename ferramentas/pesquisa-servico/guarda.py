"""A guarda da skill (client/skill_guard.py do DerickAI) no serviço de pesquisa, uma por conversa (Etapa B).

No DerickAI, cada conversa tinha um processo do programa, e a guarda vivia na memória dele (GUARD em local_tools.py): carregar_skill_v2
anotava a skill e as leituras obrigatórias; ler_arquivo e consultar_metodo anotavam o que foi entregue ao modelo; salvar_resultado_
estruturado, salvar_artefato, editar_artefato e finalizar_dissecacao_vsl conferiam antes de salvar. O código da conferência é o mesmo
(skill_guard.py, cópia sem mudança). O que muda aqui:

1. Um processo atende todas as contas. A guarda é uma por conversa (conta + execução), guardada na memória e no disco da conversa
   (executions/guarda-<conversa>.json), para continuar depois de o serviço reiniciar. No DerickAI ela recomeçava a cada processo
   (na máquina do ScaleBrain, a cada turno); aqui vale para a execução inteira. A trava de "skill carregada nesta sessão" do ScaleBrain
   (o gancho "metodo", src/gancho.ts) continua por sessão.
2. O serviço não vê o Read do Brain. A skill está também na máquina (as skills de fábrica, instaladas pelo ScaleBrain), e o Brain pode
   ler um arquivo dela com o Read em vez do ler_arquivo. O gancho do ScaleBrain manda cada leitura dessas (o arquivo, o sha256 do texto
   e os trechos lidos) pelo central (/api/maquina/pesquisa/leitura → POST /leitura aqui), e a guarda a anota como a do ler_arquivo,
   desde que o texto da máquina seja o mesmo do serviço (o mesmo sha256). Texto diferente não conta.
"""
import json
import threading
from pathlib import Path

import contexto
from core import SKILLS_RAIZ, atomic, catalog, dados, read, safe_part, scope
from skill_guard import SkillGuard, digest, method_pieces

_GUARDAS = {}
_TRAVA = threading.Lock()


class GuardaDaConversa(SkillGuard):
    def __init__(self, arquivo, metodo):
        super().__init__(SKILLS_RAIZ, self._gravar)
        self.arquivo = Path(arquivo)
        # 1.0.50: as peças do método lidas valem para a conversa inteira (no DerickAI, executions/metodo-<CID>.json).
        self.method_store = Path(metodo)
        estado = read(self.arquivo, {}) or {}
        self.reads = estado.get('reads') or {}
        self.outputs = estado.get('outputs') or {}
        self.active = estado.get('active_skill')
        entradas = {s['id']: s for s in catalog()}
        for sid, s in (estado.get('skills') or {}).items():
            entry = entradas.get(sid)
            if not entry or entry.get('version') != s.get('version'):
                continue  # a skill saiu do catálogo ou mudou de versão: precisa ser carregada de novo
            self.skills[sid] = {'entry': entry, 'escopo': s.get('escopo', ''), 'required': s.get('required', [])}
            metodo_da_skill = method_pieces(entry)
            if metodo_da_skill is not None:
                self.skills[sid]['metodo'] = metodo_da_skill

    def _gravar(self, estado):
        atomic(self.arquivo, estado)


def guarda():
    """A guarda da conversa que está chamando (conta + execução)."""
    cid = scope()[0]
    pasta = dados()
    chave = str(pasta)
    with _TRAVA:
        g = _GUARDAS.get(chave)
        if g is None:
            g = _GUARDAS[chave] = GuardaDaConversa(pasta / 'executions' / f'guarda-{safe_part(cid)}.json',
                                                  pasta / 'executions' / f'metodo-{safe_part(cid)}.json')
        return g


def leitura_da_maquina(skill_id, caminho, sha256, trechos):
    """Anota a leitura que o Brain fez com o Read na cópia da skill que está na máquina (ponto 2 acima).

    caminho é relativo à pasta da skill (references/x.md, metodo/..., _comum/...); trechos são [inicio, fim] em caracteres do texto.
    Devolve o que foi anotado, ou o motivo de não anotar."""
    entry = next((s for s in catalog() if s['id'] == skill_id), None)
    if not entry:
        return {'anotada': False, 'motivo': 'skill fora do catálogo do serviço'}
    base = (SKILLS_RAIZ / entry['caminho']).parent.resolve()
    p = (base / str(caminho or '')).resolve()
    if not p.is_relative_to(base) or not p.is_file():
        return {'anotada': False, 'motivo': 'arquivo fora da skill'}
    texto = p.read_text(encoding='utf-8')
    if digest(texto) != str(sha256 or ''):
        return {'anotada': False, 'motivo': 'o texto da máquina não é o do serviço (sha256 diferente)'}
    g = guarda(); n = 0
    for t in trechos if isinstance(trechos, list) else []:
        if isinstance(t, (list, tuple)) and len(t) == 2 and all(type(x) is int for x in t) and 0 <= t[0] <= t[1] <= len(texto):
            g.record_read(p, texto, t[0], t[1]); n += 1
    lido = g.reads.get(str(p), {})
    return {'anotada': n > 0, 'trechos': n, 'completo': lido.get('ranges') == [[0, len(texto)]], 'caminho': str(p.relative_to(SKILLS_RAIZ))}
