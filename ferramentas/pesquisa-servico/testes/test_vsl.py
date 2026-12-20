"""Testes do grupo da VSL e do vídeo (Etapa B), sem gastar nada.

A OpenRouter e a TypeSafe são servidores de mentira (apoio.ROTAS_POST): respondem como o simulador dos testes do servidor de acesso do
DerickAI (tests/test_motor_job.py), com as respostas reais gravadas na rodada da Soda Slim (fixtures/motor/sodaslim.json.gz, sem chaves).
O vídeo é gerado pelo ffmpeg (lavfi). O serviço roda de verdade e é chamado pelo cliente MCP oficial.

Rodar (de fabrica/ferramentas/pesquisa-servico):
  python -m unittest testes.test_vsl -v
"""
import asyncio
import base64
import gzip
import json
import os
import re
import shutil
import subprocess
import tempfile
import threading
import time
import unittest
from http.server import SimpleHTTPRequestHandler, ThreadingHTTPServer
from pathlib import Path
from unittest import mock

import sys
sys.path.insert(0, str(Path(__file__).resolve().parent))  # o apoio, também com python -m unittest testes.test_vsl
import apoio  # noqa: E402
from apoio import CONTA, DADOS, EXECUCAO, OUTRA, PEDIDOS, _sessao, chamar, ok  # noqa: E402

AQUI = Path(__file__).resolve().parent
FX = json.loads(gzip.decompress((AQUI / 'fixtures' / 'motor' / 'sodaslim.json.gz').read_bytes()))
MIDIA = Path(DADOS) / CONTA / EXECUCAO / 'media'

# A TypeSafe de mentira (o Jev direto) e a chave dela no ambiente do serviço, antes de o motor abrir.
os.environ.update({'TYPESAFE_API_KEY': 'chave-typesafe-do-servico', 'PESQUISA_SERVICO_TYPESAFE_BASE': apoio.BASE_FALSA})
import ferramentas_vsl  # noqa: E402
from motor import blocos, chamadas, conferir as C  # noqa: E402

chamadas.OR_CHAT, chamadas.OR_AUDIO = apoio.BASE_FALSA + '/api/v1/chat/completions', apoio.BASE_FALSA + '/api/v1/audio/transcriptions'
chamadas.OR_DECISOES, chamadas.TS_URL = apoio.BASE_FALSA + '/api/alpha/decisions', apoio.BASE_FALSA + '/v1/systemone'


def palavras_sinteticas(seg):
    ws = seg['text'].split()
    passo = (seg['end'] - seg['start']) / max(1, len(ws))
    return [{'word': w, 'start': round(seg['start'] + k * passo, 2), 'end': round(seg['start'] + (k + 1) * passo, 2)} for k, w in enumerate(ws)]


class Simulado:
    """O simulador do tests/test_motor_job.py da origem (o mesmo conteúdo de resposta), atrás das rotas de mentira."""

    def __init__(self):
        self.chamadas, self.lock = [], threading.Lock()
        self.organizada = FX['organizada_en'].split('\n')

    def __call__(self, tipo, corpo):
        if tipo == 'chat':
            s = corpo['messages'][0]['content']
            tipo = ('falantes' if s.startswith('Você prepara a organização') else 'organizar' if s.startswith('Você organiza transcrições')
                    else 'traduzir' if s.startswith('Você traduz') else 'revisor' if s.startswith('Você divide uma VSL') else 'chat?')
        with self.lock:
            self.chamadas.append(tipo)
        return getattr(self, tipo)(corpo)

    def audio(self, corpo):
        if corpo.get('timestamp_granularities') == ['segment']:  # transcrever_video (o desvio da OpenAI): uma fala por parte
            return {'text': 'Olá, tudo bem? Hoje eu vou mostrar.', 'language': corpo.get('language') or 'portuguese', 'duration': 8.0,
                    'segments': [{'start': 0.0, 'end': 2.5, 'text': ' Olá, tudo bem?'}, {'start': 2.5, 'end': 6.0, 'text': ' Hoje eu vou mostrar.'}],
                    'usage': {'cost': 0.0007}}
        assert corpo['timestamp_granularities'] == ['word', 'segment'] and corpo['response_format'] == 'verbose_json'
        # Cada parte de áudio diferente recebe uma das duas partes gravadas da Soda Slim, na ordem em que chegou.
        with self.lock:
            marca = hash(corpo['input_audio']['data'])
            self.partes = getattr(self, 'partes', {})
            n = self.partes.setdefault(marca, len(self.partes))
        d = json.loads(json.dumps(FX['whisper'][n % 2]))
        d['words'] = [w for s in d['segments'] for w in palavras_sinteticas(s)]
        return d

    def falantes(self, corpo):
        return self._chat({'falantes': [{'id': 'Speaker 1', 'papel': 'Narradora', 'como_identifiquei': 'teste'}],
                           'turnos': [{'frase': 1, 'falante': 'Speaker 1', 'certeza': 'alta', 'motivo': ''}], 'grafia_dos_nomes': []})

    def organizar(self, corpo):
        u = json.loads(corpo['messages'][1]['content'])
        trechos = [{'id': t['id'], 'linhas': [f if re.search(r'[.!?…]$', f) else f + '…' for f in C.frases(t['texto'])]} for t in u['trechos']]
        return self._chat({'trechos': trechos, 'correcoes': []})

    def traduzir(self, corpo):
        linhas = [l.split(': ', 1)[1] if ': ' in l else '' for l in corpo['messages'][1]['content'].split('\n')]
        return self._chat({f'L{j + 1}': ('PT ' + l) for j, l in enumerate(linhas)}, custo=0.001)

    def jev(self, corpo):
        state, qs = corpo['state'], corpo['questions']
        n = len(state['vsl'].split('\n'))
        div = [('lead', 1), ('emotional_story', int(n * .1)), ('marketing_thesis', int(n * .2)), ('product_build_up', int(n * .5)),
               ('big_offer', int(n * .6)), ('close', int(n * .85))]
        out = {}
        for k, q in qs.items():
            ins = q['instructions']
            if q['type'] == 'choice' and set(q['criteria']) == set(blocos.B):
                s = int(re.search(r'linhas \[(\d+)\]', ins).group(1))
                atual = [b for b, ini in div if ini <= s][-1]
                out[k] = {'probabilities': {b: (0.91 if b == atual else 0.01) for b in blocos.B}, 'confidence': 0.9}
            elif q['type'] == 'choice' and set(q['criteria']) == {'problem', 'solution'}:
                out[k] = {'probabilities': {'problem': 0.2, 'solution': 0.8}, 'confidence': 0.8}
            elif q['type'] == 'choice':
                out[k] = {'probabilities': {'pede_compra': 0.0, 'descreve': 0.0, 'outro_cta': 0.0, 'nada': 1.0}, 'confidence': 0.9}
            elif isinstance(ins, dict) and 'trecho_depois' in ins:
                primeira = int(re.match(r'\[(\d+)\]', ins['trecho_depois']).group(1))
                out[k] = {'noul': 0.9 if any(ini == primeira for _, ini in div) else 0.1}
            else:
                out[k] = {'noul': 0.0}
        return {'answers': out, 'usage': {'input_tokens': len(json.dumps(corpo)) // 3}}

    def revisor(self, corpo):
        div = json.loads(corpo['messages'][1]['content'])['divisao_do_classificador']
        return self._chat({'divisao': [{'bloco': x['bloco'], 'inicio': x['inicio'], 'funcao': 'função do trecho', 'motivo': 'teste'} for x in div],
                           'mudancas': 'nenhuma'})

    @staticmethod
    def _chat(obj, custo=0.002):
        return {'choices': [{'message': {'content': json.dumps(obj, ensure_ascii=False)}}],
                'usage': {'cost': custo, 'prompt_tokens': 1000, 'completion_tokens': 500}}


SIM = Simulado()
CHAVES_VISTAS = []


def _rota(tipo):
    def responder(caminho, q, corpo):
        CHAVES_VISTAS.append(tipo)
        return SIM(tipo, corpo), 200, 'application/json'
    return responder


apoio.ROTAS_POST.update({'/api/v1/audio/transcriptions': _rota('audio'), '/api/v1/chat/completions': _rota('chat'),
                         '/api/alpha/decisions': _rota('jev'), '/v1/systemone': _rota('jev')})


def gerar_video(alvo, segundos, cor='black', tamanho='32x32'):
    subprocess.run(['ffmpeg', '-v', 'error', '-y', '-f', 'lavfi', '-i', f'color=c={cor}:s={tamanho}:r=1', '-f', 'lavfi', '-i',
                    'anullsrc=r=16000:cl=mono', '-t', str(segundos), '-c:v', 'libx264', '-preset', 'ultrafast', '-pix_fmt', 'yuv420p',
                    '-c:a', 'aac', '-b:a', '16k', '-shortest', str(alvo)], check=True, timeout=180)
    return alvo


def gerar_cenas(alvo):
    """10 s em duas cenas (vermelho e azul), para o corte de cena da análise."""
    subprocess.run(['ffmpeg', '-v', 'error', '-y', '-f', 'lavfi', '-i', 'color=c=red:s=160x120:r=5:d=5', '-f', 'lavfi', '-i',
                    'color=c=blue:s=160x120:r=5:d=5', '-f', 'lavfi', '-i', 'anullsrc=r=16000:cl=mono', '-filter_complex',
                    '[0:v][1:v]concat=n=2:v=1:a=0[v]', '-map', '[v]', '-map', '2:a', '-t', '10', '-c:v', 'libx264', '-preset', 'ultrafast',
                    '-pix_fmt', 'yuv420p', '-c:a', 'aac', '-b:a', '16k', str(alvo)], check=True, timeout=120)
    return alvo


PASTA_VIDEOS = Path(tempfile.mkdtemp(prefix='pesquisa-videos-'))
VSL = gerar_video(PASTA_VIDEOS / 'vsl.mp4', 596)
CURTO = gerar_video(PASTA_VIDEOS / 'curto.mp4', 12)
CENAS = gerar_cenas(PASTA_VIDEOS / 'cenas.mp4')


class _Arquivos(SimpleHTTPRequestHandler):
    def __init__(self, *a, **k):
        super().__init__(*a, directory=str(PASTA_VIDEOS), **k)

    def log_message(self, *a):
        pass


SITE = ThreadingHTTPServer(('127.0.0.1', 0), _Arquivos)
threading.Thread(target=SITE.serve_forever, daemon=True).start()
SITE_URL = f'http://127.0.0.1:{SITE.server_address[1]}'


def na_conversa(origem, nome, execucao=EXECUCAO):
    midia = Path(DADOS) / CONTA / execucao / 'media'
    midia.mkdir(parents=True, exist_ok=True)
    shutil.copyfile(origem, midia / nome)
    return '/media/' + nome


def conteudo(nome, args):
    """A resposta inteira (texto e imagens), como o Claude Code recebe."""
    async def fn(s):
        r = await s.call_tool(nome, args)
        return r.isError, [(c.type, getattr(c, 'text', None) or getattr(c, 'mimeType', None)) for c in r.content]
    return asyncio.run(_sessao(fn))


def carregar_e_ler(test, skill='extrair-informacoes-vsl'):
    """Carrega a skill e lê com ler_arquivo cada leitura obrigatória, inteira (o que a guarda exige)."""
    r = ok(test, 'carregar_skill_v2', {'skill_id': skill, 'escopo': 'teste', 'recursos_necessarios': []})
    for caminho in r['protocolo_verificacao']['leituras_obrigatorias']:
        inicio = 0
        while inicio is not None:
            p = ok(test, 'ler_arquivo', {'caminho': f'skills/{skill}/{caminho}', 'inicio': inicio})
            inicio = p['proximo_inicio']
    return r


class Preparo(unittest.TestCase):
    def setUp(self):
        SIM.chamadas.clear(); CHAVES_VISTAS.clear()

    def test_preparar_vsl_de_ponta_a_ponta_com_o_motor_no_mesmo_processo(self):
        ref = na_conversa(VSL, 'vsl-teste.mp4')
        with mock.patch.dict(os.environ, {'PESQUISA_ESPERA_S': '0'}):
            r = ok(self, 'preparar_vsl', {'fonte': ref, 'nome': 'Soda Slim'})
        # Passou do tempo de espera: o mesmo "rodando" da origem, com o que repetir para retomar.
        self.assertEqual(r['estado'], 'rodando'); self.assertEqual(set(r), {'estado', 'job_id', 'andamento', 'continuar', 'orientacao'})
        self.assertEqual(r['continuar'], {'ferramenta': 'preparar_vsl', 'fonte': ref, 'idioma_destino': 'pt', 'traduzir': True})
        fim = time.time() + 240
        while True:
            with mock.patch.dict(os.environ, {'PESQUISA_ESPERA_S': '20'}):
                r = ok(self, 'preparar_vsl', {'fonte': ref, 'nome': 'Soda Slim'})
            if r.get('estado') != 'rodando' or time.time() > fim:
                break
        self.assertNotIn('erro', r, r)
        self.assertTrue({'transcricao_documento_id', 'dividida_documento_id', 'esqueleto_documento_id', 'blocos', 'falantes', 'pendencias',
                         'idioma_original', 'tempo_s', 'custo_usd', 'construcoes', 'duracao_video_segundos', 'peca_em_texto', 'proxima_etapa'} <= set(r), r)
        self.assertEqual(r['idioma_original'], 'en'); self.assertGreater(r['custo_usd'], 0); self.assertFalse(r['peca_em_texto'])
        self.assertEqual(r['falantes'], ['Speaker 1: Narradora'])
        self.assertEqual([b['bloco'] for b in r['blocos']][0], 'lead')
        self.assertAlmostEqual(r['duracao_video_segundos'], 596, delta=1)
        # O áudio foi em partes de 300 s ao Whisper, a organização e a tradução ao chat, a divisão ao Jev pela TypeSafe.
        self.assertEqual(SIM.chamadas.count('audio'), 2)
        self.assertIn('organizar', SIM.chamadas); self.assertIn('traduzir', SIM.chamadas); self.assertIn('revisor', SIM.chamadas)
        self.assertIn('jev', SIM.chamadas)
        cabecalhos = {p[0]: p[2] for p in PEDIDOS if p[0] in ('/v1/systemone', '/api/v1/audio/transcriptions')}
        self.assertEqual(cabecalhos['/v1/systemone'], 'Bearer chave-typesafe-do-servico')
        self.assertEqual(cabecalhos['/api/v1/audio/transcriptions'], 'Bearer chave-openrouter-do-servico')
        # Os 3 documentos da conversa (a transcrição fechada, a VSL dividida e o esqueleto).
        docs = {d.name for d in (Path(DADOS) / CONTA / EXECUCAO / 'docs' / f'chat-{EXECUCAO}').glob('*.md')}
        self.assertTrue(any(n.startswith('ficha-motor-') for n in docs)); self.assertTrue(any(n.startswith('vsl-dividida-motor-') for n in docs))
        self.assertTrue(any(n.startswith('esqueleto-motor-') for n in docs))
        esqueleto = ok(self, 'ler_arquivo', {'caminho': r['esqueleto_documento_id']})
        self.assertIn('C001', esqueleto['texto'])
        # Chamar de novo com a mesma fonte não paga de novo.
        antes = len(SIM.chamadas)
        r2 = ok(self, 'preparar_vsl', {'fonte': ref, 'nome': 'Soda Slim'})
        self.assertEqual(r2['transcricao_documento_id'], r['transcricao_documento_id']); self.assertEqual(len(SIM.chamadas), antes)
        # Nenhuma chave nos arquivos do motor.
        for p in (Path(DADOS) / '.motor').rglob('*'):
            if p.is_file():
                for chave in ('chave-openrouter-do-servico', 'chave-typesafe-do-servico'):
                    self.assertNotIn(chave.encode(), p.read_bytes(), p)

    def test_o_job_do_motor_e_da_conta(self):
        import contexto
        import motor
        marca = contexto.definir(contexto.Chamada(CONTA, '', EXECUCAO))
        try:
            parte = Path(tempfile.mkdtemp()) / 'p.mp3'
            subprocess.run(['ffmpeg', '-v', 'error', '-y', '-f', 'lavfi', '-i', 'anullsrc=r=16000:cl=mono', '-t', '2', '-b:a', '32k', str(parte)], check=True)
            jid = motor.iniciar(CONTA, {'partes': [{'indice': 0, 'inicio_s': 0, 'formato': 'mp3', 'caminho': str(parte)}]}, 'chave-a')['job_id']
            self.assertEqual(motor.iniciar(CONTA, {'partes': [{'indice': 0, 'inicio_s': 0, 'formato': 'mp3', 'caminho': str(parte)}]}, 'chave-a')['job_id'], jid,
                             'a mesma chave devolve o mesmo job')
            with self.assertRaises(motor.ErroDoMotor) as e:
                motor.estado(OUTRA, jid)
            self.assertEqual(e.exception.status_code, 404)
            fim = time.time() + 60
            while motor.estado(CONTA, jid)['estado'] == 'rodando' and time.time() < fim:
                time.sleep(0.1)
        finally:
            contexto.voltar(marca)

    def test_preparar_vsl_de_peca_em_texto(self):
        texto = '\n'.join(['Você já se perguntou por que nada funciona para emagrecer? Hoje eu vou mostrar o segredo que ninguém conta.'] * 12)
        fim = time.time() + 120
        while True:
            r = ok(self, 'preparar_vsl', {'fonte': texto, 'nome': 'Texto'})
            if r.get('estado') != 'rodando' or time.time() > fim:
                break
        self.assertNotIn('erro', r, r)
        self.assertTrue(r['peca_em_texto']); self.assertIsNone(r['duracao_video_segundos'])
        self.assertNotIn('audio', SIM.chamadas)


class Video(unittest.TestCase):
    def test_baixar_video_guarda_no_servico_sem_hospedagem(self):
        with mock.patch.object(ferramentas_vsl, '_url_publica', lambda url: None):
            r = ok(self, 'baixar_video', {'url': f'{SITE_URL}/curto.mp4', 'nome': 'Anúncio'})
        self.assertTrue({'url', 'media_url', 'tipo', 'mime', 'artefato', 'caminho', 'nome', 'origem', 'url_midia', 'bytes', 'hospedagem_id', 'estado', 'aviso'} <= set(r), r)
        self.assertEqual(r['estado'], 'concluido'); self.assertTrue(r['media_url'].startswith('/media/')); self.assertIn('Twelve Labs', r['aviso'])
        self.assertTrue((MIDIA / r['media_url'][7:]).is_file())
        h = ok(self, 'consultar_hospedagem_video', {'hospedagem_id': r['hospedagem_id']})
        self.assertEqual(h['media_url'], r['media_url'])
        erro, msg = chamar('consultar_hospedagem_video', {'hospedagem_id': r['hospedagem_id']}, conta=OUTRA)
        self.assertTrue(erro)

    def test_endereco_interno_e_recusado(self):
        for url in ('http://127.0.0.1:9/x.mp4', 'http://pesquisa.railway.internal:8080/x.mp4', 'http://localhost/x.m3u8'):
            erro, msg = chamar('baixar_video', {'url': url})
            self.assertTrue(erro, msg); self.assertIn('Rede privada', msg)

    def test_ver_quadros_video_entrega_imagens(self):
        ref = na_conversa(CURTO, 'curto-quadros.mp4')
        erro, partes = conteudo('ver_quadros_video', {'video': ref, 'inicio': 0, 'intervalo': 2, 'quantidade': 3})
        self.assertFalse(erro, partes)
        self.assertEqual([t for t, _ in partes], ['text', 'image'] * 3)
        self.assertTrue(partes[0][1].startswith('Quadro real em 0.00 segundos'))

    def test_analise_audiovisual_vira_quadros_e_transcricao(self):
        ref = na_conversa(CENAS, 'cenas.mp4')
        r = ok(self, 'iniciar_analise_audiovisual', {'video': ref})
        self.assertEqual(r['estado'], 'concluido'); self.assertIn('Twelve Labs saiu', r['aviso'])
        self.assertTrue({'analise_id', 'estado', 'modelo', 'origem', 'inicio', 'fim', 'documento', 'aviso', 'observacao', 'quadros', 'como_ver', 'fala'} <= set(r))
        self.assertTrue(any(q['corte_de_cena'] for q in r['quadros']), r['quadros'])
        self.assertEqual(r['como_ver']['ferramenta'], 'ver_quadros_video'); self.assertEqual(r['fala']['ferramenta'], 'transcrever_video')
        c = ok(self, 'consultar_analise_audiovisual', {'analise_id': r['analise_id']})
        self.assertEqual(c['documento']['id'], r['documento']['id'])
        erro, _ = chamar('consultar_analise_audiovisual', {'analise_id': r['analise_id']}, execucao='outra-execucao')
        self.assertTrue(erro)
        erro, msg = chamar('iniciar_analise_audiovisual', {'video': ref, 'inicio': 0, 'fim': 2})
        self.assertTrue(erro); self.assertIn('Intervalo inválido', msg)


class Transcricao(unittest.TestCase):
    def setUp(self):
        SIM.chamadas.clear()

    def test_transcrever_video_pelo_whisper_da_openrouter_e_a_base(self):
        ref = na_conversa(CURTO, 'curto-fala.mp4')
        r = ok(self, 'transcrever_video', {'url': ref, 'idioma': 'pt'})
        self.assertTrue({'transcricao_id', 'duracao_video_segundos', 'limites_blocos', 'formato_audio', 'ficha_concluida', 'proxima_etapa', 'texto',
                         'segmentos', 'documento', 'video', 'identificacao_falantes_solicitada', 'visual_analisado', 'completo', 'partes_concluidas',
                         'partes_total', 'continuar', 'orientacao'} <= set(r), r)
        self.assertTrue(r['completo']); self.assertEqual(r['segmentos'][0]['falante'], 'parte-1:A')
        self.assertEqual(SIM.chamadas, ['audio'])
        (caminho, _, autorizacao, corpo), = [p for p in PEDIDOS if p[0] == '/api/v1/audio/transcriptions' and isinstance(p[3], dict) and p[3].get('timestamp_granularities') == ['segment']][-1:]
        self.assertEqual(autorizacao, 'Bearer chave-openrouter-do-servico'); self.assertEqual(corpo['model'], 'openai/whisper-large-v3-turbo')
        self.assertEqual(corpo['input_audio']['format'], 'wav'); self.assertEqual(corpo['language'], 'pt')
        ok(self, 'transcrever_video', {'url': ref, 'idioma': 'pt'})
        self.assertEqual(SIM.chamadas, ['audio'], 'a segunda vez reaproveita as partes prontas')
        b = ok(self, 'consultar_base_transcricao', {'transcricao_id': r['transcricao_id']})
        self.assertTrue({'transcricao_id', 'segmentos', 'revisao_base', 'pendencia', 'ultima_organizacao', 'limites_blocos', 'duracao_video_segundos'} <= set(b))
        erro, msg = chamar('consultar_base_transcricao', {'transcricao_id': r['transcricao_id']}, execucao='outra-execucao')
        self.assertTrue(erro); self.assertIn('outra conversa', msg)

    def test_finalizar_ficha_exige_a_skill_carregada(self):
        ref = na_conversa(CURTO, 'curto-ficha.mp4', 'exec-ficha')
        tid = ok(self, 'transcrever_video', {'url': ref, 'idioma': 'pt'}, execucao='exec-ficha')['transcricao_id']
        erro, msg = chamar('finalizar_ficha_transcricao_vsl', {'transcricao_id': tid, 'blocos': []}, execucao='exec-ficha')
        self.assertTrue(erro); self.assertIn('Carregue a skill', msg)


class Dissecacao(unittest.TestCase):
    def test_finalizar_dissecacao_com_a_guarda_e_a_gramatica(self):
        ex = 'exec-dissecacao'
        erro, msg = chamar('finalizar_dissecacao_vsl', {'ficha_documento_id': 'x'}, execucao=ex)
        self.assertTrue(erro); self.assertIn('Carregue a skill', msg)
        # Carregada e lida, a dissecação confere a ficha contra a gramática (a peça modelos/gramatica das cópias do ScaleBrain).
        async def tudo(s):
            r = json.loads((await s.call_tool('carregar_skill_v2', {'skill_id': 'extrair-informacoes-vsl', 'escopo': 'teste', 'recursos_necessarios': []})).content[0].text)
            for caminho in r['protocolo_verificacao']['leituras_obrigatorias']:
                inicio = 0
                while inicio is not None:
                    p = json.loads((await s.call_tool('ler_arquivo', {'caminho': f'skills/extrair-informacoes-vsl/{caminho}', 'inicio': inicio})).content[0].text)
                    inicio = p['proximo_inicio']
            ficha = '# 01 - Venda do Conteúdo\n\n**Rótulo inventado:** texto\n'
            d = json.loads((await s.call_tool('salvar_artefato', {'nome_arquivo': 'ficha-teste', 'conteudo': ficha, 'estado': 'parcial'})).content[0].text)
            f = await s.call_tool('finalizar_dissecacao_vsl', {'ficha_documento_id': d['id']})
            return f.isError, json.loads(f.content[0].text)
        erro, f = asyncio.run(_sessao(tudo, execucao=ex))
        self.assertFalse(erro, f)
        if 'dissecacao_documento_id' in f:
            self.assertEqual(set(f), {'dissecacao_documento_id', 'avisos', 'blocos_montados_pelo_app', 'proxima_etapa'})
        else:
            self.assertEqual(set(f), {'salvo', 'erro', 'problemas', 'total_problemas', 'avisos', 'ficha_documento_id', 'instrucao'})


class Congruencia(unittest.TestCase):
    def test_conferir_congruencia_pelo_script_da_revisao_vsl(self):
        texto = '# Lead\nVocê vai descobrir o Protocolo X. Lembra que eu falei do Protocolo X?\n# Big Offer\nHoje por R$ 97, mais um bônus.\n'
        r = ok(self, 'conferir_congruencia_vsl', {'texto': texto, 'nomes_chiclete': ['Protocolo X']})
        self.assertIn('texto_sha256', r); self.assertIn('observacao', r)
        erro, msg = chamar('conferir_congruencia_vsl', {})
        self.assertTrue(erro); self.assertIn('um dos dois', msg)


class Esquemas(unittest.TestCase):
    def test_os_esquemas_do_grupo_sao_os_da_origem(self):
        from esquemas import INSTANTANEO
        instantaneo = json.loads(INSTANTANEO.read_text(encoding='utf-8'))
        ferramentas = {t.name: t for t in apoio.listar()}
        for nome in ('preparar_vsl', 'transcrever_video', 'consultar_base_transcricao', 'finalizar_ficha_transcricao_vsl', 'finalizar_dissecacao_vsl',
                     'ver_quadros_video', 'baixar_video', 'consultar_hospedagem_video', 'iniciar_analise_audiovisual', 'consultar_analise_audiovisual',
                     'conferir_congruencia_vsl'):
            self.assertEqual(ferramentas[nome].description, instantaneo[nome]['descricao'], nome)
            self.assertEqual(ferramentas[nome].inputSchema, instantaneo[nome]['parametros'], nome)


if __name__ == '__main__':
    unittest.main()
