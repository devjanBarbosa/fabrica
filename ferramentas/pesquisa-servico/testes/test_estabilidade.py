"""Testes das correções de 04/12 no serviço de pesquisa (auditoria dos Founders, 27/11 a 04/12): cada teste falha sem a correção, menos
os que guardam o que não podia mudar (a resposta pequena igual, o uso alto com threads abrindo que não reinicia).

- A1, processos: o tini como PID 1 (Dockerfile), a leitura do teto de processos, dos zumbis e do Chromium (processos.py), a saúde que
  responde 503 perto do teto, o vigia (fecha os navegadores parados e, no limite, reinicia) e o teto de conversas com o Chromium aberto.
- A10, a resposta curta do navegador de pesquisa guarda o sessao_id, a captura e as ações.
- Mensagens: o Trends (novas tentativas no 503, o motivo, o "sem dados"), os parâmetros do gateway (o campo e a faixa), o país ALL na
  Biblioteca de Anúncios, o inventário de variantes (cabeçalhos de navegador, IPv4 primeiro, DNS e HTTP com o domínio), a mídia com
  caminho do computador da conversa e o vídeo do Instagram pela Apify quando o yt-dlp falha.

Rodar (de fabrica/ferramentas/pesquisa-servico): python -m unittest discover -s testes -p test_estabilidade.py -v
"""
import asyncio
import json
import os
import socket
import tempfile
import threading
import time
import unittest
from pathlib import Path
from unittest import mock

import httpx

import apoio  # noqa: F401  (sobe o serviço e os serviços pagos de mentira)
from apoio import CONTA, EXECUCAO, ROTAS_GET, ROTAS_POST, PEDIDOS, URL, research_inspection, research_inspection_pacote

import contexto
import processos
import navegador
import pesquisa_gateway
import serpapi_trends
import local_tools
from connectors import media_download, mineracao_lote, project_media
import mineracao_servidor

SERVICO = Path(__file__).resolve().parent.parent


def _esperar(cond, segundos=3):
    fim = time.monotonic() + segundos
    while time.monotonic() < fim:
        if cond():
            return True
        time.sleep(0.02)
    return cond()


def _na_conversa(fn, conta=CONTA, execucao=EXECUCAO):
    marca = contexto.definir(contexto.Chamada(conta, '', execucao, ''))
    try:
        return fn()
    finally:
        contexto.voltar(marca)


# ---------------------------------------------------------------- A1: processos
class Imagem(unittest.TestCase):
    def test_o_tini_e_o_pid_1_da_imagem(self):
        d = (SERVICO / 'Dockerfile').read_text()
        self.assertRegex(d, r'apt-get install[^\n]*\btini\b')
        entrada = [l for l in d.splitlines() if l.startswith('ENTRYPOINT')]
        self.assertEqual(len(entrada), 1)
        args = json.loads(entrada[0][len('ENTRYPOINT'):].strip())
        self.assertEqual(args[0], '/usr/bin/tini'); self.assertIn('--', args)
        self.assertIn('-s', args[:args.index('--')], 'subreaper: recolhe os órfãos mesmo se o tini não for o PID 1')

    def test_requirements_tem_o_yt_dlp_novo(self):
        self.assertIn('yt-dlp==2026.11.23', (SERVICO / 'requirements.lock').read_text().splitlines())


def _proc_falso(raiz, processos_falsos, pid1='tini'):
    """Um /proc de mentira: {pid: (estado, nome)}; o PID 1 com o nome dado."""
    for pid, (estado, nome) in processos_falsos.items():
        d = raiz / str(pid); d.mkdir(parents=True)
        (d / 'stat').write_text(f'{pid} ({nome}) {estado} 1 1 1 0 -1')
        (d / 'comm').write_text(nome + '\n')
    d = raiz / '1'; d.mkdir(exist_ok=True)
    (d / 'stat').write_text(f'1 ({pid1}) S 0 1 1 0 -1'); (d / 'comm').write_text(pid1 + '\n')


class Processos(unittest.TestCase):
    def setUp(self):
        self.tmp = Path(tempfile.mkdtemp(prefix='proc-'))
        self.cg = self.tmp / 'cgroup'; self.cg.mkdir()
        self.proc = self.tmp / 'proc'; self.proc.mkdir()
        self.p = mock.patch.multiple(processos, CGROUP=self.cg, PROC=self.proc)
        self.p.start()

    def tearDown(self):
        self.p.stop()

    def test_le_o_teto_os_zumbis_o_chromium_e_o_pid_1(self):
        (self.cg / 'pids.current').write_text('186\n'); (self.cg / 'pids.max').write_text('1000\n')
        _proc_falso(self.proc, {**{10 + i: ('Z', 'chrome-headless') for i in range(171)}, 300: ('S', 'chrome-headless'),
                                301: ('S', 'python (x)')}, pid1='python')
        e = processos.estado()
        self.assertEqual((e['pids'], e['pids_max'], e['uso']), (186, 1000, 0.186))
        self.assertEqual((e['zumbis'], e['chromium'], e['pid1']), (171, 1, 'python'))
        self.assertTrue(e['ok'])
        self.assertTrue(any('não o tini' in a for a in e['avisos'])); self.assertTrue(any('171 processos zumbis' in a for a in e['avisos']))

    def test_perto_do_teto_a_saude_fica_ruim(self):
        (self.cg / 'pids.current').write_text('900'); (self.cg / 'pids.max').write_text('1000')
        _proc_falso(self.proc, {})
        e = processos.estado()
        self.assertFalse(e['ok']); self.assertEqual(e['pid1'], 'tini'); self.assertEqual(e['zumbis'], 0)

    def test_cgroup_v1_e_sem_teto(self):
        (self.cg / 'pids').mkdir(); (self.cg / 'pids' / 'pids.current').write_text('50'); (self.cg / 'pids' / 'pids.max').write_text('max')
        self.assertEqual(processos.pids(), (50, None))
        self.assertTrue(processos.estado()['ok'])

    def test_fora_do_linux_nada_e_cobrado(self):
        with mock.patch.multiple(processos, CGROUP=self.tmp / 'nada', PROC=self.tmp / 'nada'):
            e = processos.estado()
        self.assertEqual((e['pids'], e['uso'], e['zumbis'], e['pid1']), (None, None, None, None)); self.assertTrue(e['ok'])


class Vigia(unittest.TestCase):
    def test_perto_do_teto_fecha_os_parados_e_no_limite_reinicia(self):
        leituras = iter([(100, 1000), (900, 1000), (960, 1000), (960, 1000), (960, 1000)])
        faxinas, saidas = [], []
        v = processos.Vigia(lambda: faxinas.append(1) or 2, sair=saidas.append, ler=lambda: next(leituras), abre_thread=lambda: False)
        self.assertEqual(v.olhar(), 'nada'); self.assertEqual(faxinas, [])
        self.assertEqual(v.olhar(), 'faxina'); self.assertEqual(len(faxinas), 1); self.assertEqual(saidas, [])
        self.assertEqual(v.olhar(), 'faxina'); self.assertEqual(v.olhar(), 'faxina'); self.assertEqual(saidas, [])
        self.assertEqual(v.olhar(), 'reinicio'); self.assertEqual(saidas, [1])

    def test_uma_leitura_boa_zera_a_contagem(self):
        leituras = iter([(960, 1000), (960, 1000), (500, 1000), (960, 1000), (960, 1000)])
        saidas = []
        v = processos.Vigia(lambda: 0, sair=saidas.append, ler=lambda: next(leituras), abre_thread=lambda: False)
        for _ in range(5):
            v.olhar()
        self.assertEqual(saidas, [])

    def test_uso_alto_com_threads_abrindo_e_carga_e_nao_reinicia(self):
        saidas, faxinas = [], []
        v = processos.Vigia(lambda: faxinas.append(1) or 0, sair=saidas.append, ler=lambda: (990, 1000), abre_thread=lambda: True)
        for _ in range(10):
            self.assertEqual(v.olhar(), 'faxina')
        self.assertEqual(saidas, []); self.assertEqual(len(faxinas), 10)

    def test_o_teste_de_thread_de_verdade(self):
        self.assertTrue(processos.abre_thread_agora())
        with mock.patch.object(processos.threading.Thread, 'start', side_effect=RuntimeError("can't start new thread")):
            self.assertFalse(processos.abre_thread_agora())

    def test_a_faxina_do_vigia_e_a_dos_navegadores(self):
        import servidor
        with mock.patch.object(navegador.NAVEGADORES, 'faxina', return_value=3) as f:
            self.assertEqual(servidor._faxina_agora(), 3)
        f.assert_called_once_with(ocioso=0)

    def test_sem_cgroup_o_vigia_nao_liga(self):
        self.assertFalse(processos.Vigia(lambda: 0, ler=lambda: (None, None)).iniciar())


class Saude(unittest.TestCase):
    def test_saude_mostra_os_processos(self):
        r = httpx.get(f'{URL}/saude')
        self.assertEqual(r.status_code, 200)
        self.assertIn('processos', r.json()); self.assertTrue(r.json()['ok'])

    def test_saude_503_perto_do_teto(self):
        ruim = {'pids': 900, 'pids_max': 1000, 'uso': 0.9, 'zumbis': 0, 'chromium': 3, 'pid1': 'tini', 'avisos': ['x'], 'ok': False}
        with mock.patch.object(processos, 'estado', return_value=ruim):
            r = httpx.get(f'{URL}/saude')
        self.assertEqual(r.status_code, 503); self.assertFalse(r.json()['ok']); self.assertEqual(r.json()['processos']['pids'], 900)


class NavegadorFalso:
    def __init__(self):
        self.sessions = {}
        self.fechado = False

    def call(self, op, **_):
        if op == 'close_all':
            self.fechado = True
        return {}


class TetoDeChromium(unittest.TestCase):
    def test_o_parado_ha_mais_tempo_sai_para_a_conversa_nova(self):
        n = navegador.Navegadores(limite=2)
        a = n._entrada(('c', 'a'), NavegadorFalso); time.sleep(0.01)
        b = n._entrada(('c', 'b'), NavegadorFalso)
        for e in (a, b):
            e['em_uso'] -= 1
        a['ultimo'] -= 10  # a: parada há mais tempo
        c = n._entrada(('c', 'c'), NavegadorFalso)
        self.assertTrue(_esperar(lambda: a['navegador'].fechado)); self.assertFalse(b['navegador'].fechado)
        self.assertEqual(set(n._por), {('c', 'b'), ('c', 'c')}); self.assertEqual(c['em_uso'], 1)

    def test_conversa_com_sessao_aberta_nao_sai_e_a_nova_espera_e_desiste(self):
        n = navegador.Navegadores(limite=1)
        a = n._entrada(('c', 'a'), NavegadorFalso); a['em_uso'] -= 1
        a['navegador'].sessions['s1'] = {}
        with mock.patch.object(navegador, 'ESPERA', 0.3):
            t0 = time.monotonic()
            with self.assertRaises(ValueError) as erro:
                n._entrada(('c', 'b'), NavegadorFalso)
        self.assertGreaterEqual(time.monotonic() - t0, 0.25)
        self.assertIn('Nada foi aberto', str(erro.exception)); self.assertFalse(a['navegador'].fechado)

    def test_quem_espera_entra_quando_a_vaga_abre(self):
        n = navegador.Navegadores(limite=1)
        a = n._entrada(('c', 'a'), NavegadorFalso)  # em uso
        def soltar():
            time.sleep(0.2)
            with n._cond:
                a['em_uso'] -= 1; n._cond.notify_all()
        threading.Thread(target=soltar).start()
        with mock.patch.object(navegador, 'ESPERA', 3):
            b = n._entrada(('c', 'b'), NavegadorFalso)
        self.assertTrue(_esperar(lambda: a['navegador'].fechado)); self.assertEqual(list(n._por), [('c', 'b')]); self.assertEqual(b['em_uso'], 1)

    def test_criar_que_falha_nao_vaza_o_chromium_que_ia_sair(self):
        n = navegador.Navegadores(limite=1)
        a = n._entrada(('c', 'a'), NavegadorFalso); a['em_uso'] -= 1

        def falha():
            raise RuntimeError("can't start new thread")
        with self.assertRaises(RuntimeError):
            n._entrada(('c', 'b'), falha)
        self.assertIs(n._por.get(('c', 'a')), a, 'o parado volta ao mapa')
        time.sleep(0.1); self.assertFalse(a['navegador'].fechado)
        self.assertEqual(n.faxina(0), 1); self.assertTrue(a['navegador'].fechado)

    def test_a_mesma_conversa_reaproveita_o_seu(self):
        n = navegador.Navegadores(limite=1)
        a = n._entrada(('c', 'a'), NavegadorFalso)
        self.assertIs(n._entrada(('c', 'a'), NavegadorFalso), a); self.assertEqual(a['em_uso'], 2)


# ---------------------------------------------------------------- A10: a resposta curta do navegador
class RespostaCurtaDoNavegador(unittest.TestCase):
    def _grande(self):
        acoes = [{'id': f'a{i:03d}', 'tag': 'button', 'tipo': 'button', 'texto': f'Opção {i} ' + 'x' * 80, 'href': '', 'restrita': False} for i in range(300)]
        frames = [{'url': f'https://site.test/{i}', 'texto': 'texto ' * 2400, 'texto_truncado': False, 'players': [], 'imagens': [], 'videos': []} for i in range(8)]
        return {'observado_em': 'agora', 'sessao_id': 'sess123', 'url_atual': 'https://site.test/quiz', 'http_inicial': 200, 'aviso_navegacao': None,
                'historico': ['https://site.test/quiz'], 'acoes': acoes, 'frames': frames, 'captura': '/data/x/cap.png', 'captura_parcial': False,
                'sessoes_fechadas': [{'sessao_id': 'velha', 'url': 'https://a.test'}]}

    def test_pagina_grande_guarda_a_sessao_a_captura_e_as_acoes(self):
        r = _na_conversa(lambda: local_tools.logged('abrir_pagina_pesquisa', {'url': 'https://site.test/quiz'}, self._grande))
        self.assertEqual(r['sessao_id'], 'sess123'); self.assertEqual(r['captura'], '/data/x/cap.png')
        self.assertEqual(r['url_atual'], 'https://site.test/quiz'); self.assertTrue(r['acoes']); self.assertEqual(r['acoes'][0]['id'], 'a000')
        self.assertEqual(r['acoes_total'], 300); self.assertIn('recibo_id', r); self.assertFalse(r['conteudo_integral_na_resposta'])
        self.assertEqual(r['sessoes_fechadas'][0]['sessao_id'], 'velha')
        self.assertLessEqual(len(json.dumps(r, ensure_ascii=False)), local_tools._LIMITE_RESPOSTA)
        # o recibo tem a observação inteira
        lido = _na_conversa(lambda: local_tools.ler_resultado_ferramenta(r['recibo_id'], 0, 200000))
        self.assertEqual(lido['total'], r['total_caracteres'])

    def test_percurso_grande_guarda_o_estado_final_e_os_passos_recentes(self):
        passos = [{'n': i, 'tipo': 'resposta', 'escolha': 'x' * 900, 'url': f'https://site.test/{i}'} for i in range(60)]
        final = {'sessao_id': 'sess9', 'url_atual': 'https://site.test/vsl', 'captura': '/c.png', 'acoes': []}
        r = _na_conversa(lambda: local_tools.logged('percorrer_quiz_pesquisa', {}, lambda: {
            'sessao_id': 'sess9', 'motivo_parada': 'vsl_encontrada', 'passos': passos, 'total_passos': 60, 'estado_final': final}))
        self.assertEqual((r['sessao_id'], r['motivo_parada'], r['estado_final']['captura']), ('sess9', 'vsl_encontrada', '/c.png'))
        self.assertEqual(r['passos'][-1]['n'], 59); self.assertGreater(r['passos_omitidos'], 0); self.assertIn('recibo_id', r)

    def test_select_leva_as_opcoes_e_cabe_no_limite_menor(self):
        g = self._grande()
        g['acoes'][0] = {'id': 'sel1', 'tag': 'select', 'tipo': 'select-one', 'texto': 'Idade', 'opcoes': [{'valor': str(i), 'texto': f'{i} anos'} for i in range(80)], 'restrita': False}
        curto = local_tools._resposta_curta_da_sessao(g, 18000)
        self.assertLessEqual(len(json.dumps(curto, ensure_ascii=False)), 18000)
        sel = next(a for a in curto['acoes'] if a['id'] == 'sel1'); self.assertEqual(len(sel['opcoes']), 30)
        self.assertEqual(curto['sessao_id'], 'sess123')

    def test_resposta_pequena_continua_igual(self):
        pequeno = {'sessao_id': 's', 'url_atual': 'https://a.test', 'acoes': [], 'frames': []}
        self.assertEqual(_na_conversa(lambda: local_tools.logged('abrir_pagina_pesquisa', {}, lambda: dict(pequeno))), pequeno)


# ---------------------------------------------------------------- mensagens
class Trends(unittest.TestCase):
    def setUp(self):
        self.vezes = {}

        def rota(caminho, q, corpo):
            termo = q.get('q', '')
            if q.get('engine') != 'google_trends' or not termo.startswith('teste-'):
                return None
            self.vezes[termo] = self.vezes.get(termo, 0) + 1
            if termo == 'teste-503-uma' and self.vezes[termo] == 1:
                return ({'error': 'throttled'}, 503)
            if termo == 'teste-503-sempre':
                return ({'error': 'Your searches are being throttled for key ' + q.get('api_key', '')}, 503)
            if termo == 'teste-sem-dados':
                return ({'search_metadata': {'status': 'Success'}, 'error': "Google Trends hasn't returned any results for this query."}, 200)
            return ({'search_metadata': {'status': 'Success'}, 'interest_over_time': {'timeline_data': []}}, 200)
        ROTAS_GET['/search.json'] = rota
        self.p = mock.patch.object(serpapi_trends, 'ESPERAS', [0.01, 0.01])
        self.p.start()

    def tearDown(self):
        self.p.stop(); ROTAS_GET.pop('/search.json', None)

    def test_503_passageiro_tenta_de_novo_e_responde(self):
        r = serpapi_trends.query('chave', 'teste-503-uma')
        self.assertIn('dados', r); self.assertEqual(self.vezes['teste-503-uma'], 2)

    def test_503_que_nao_passa_diz_as_tentativas_e_o_motivo_sem_a_chave(self):
        with self.assertRaises(ValueError) as e:
            serpapi_trends.query('chave-secreta-trends', 'teste-503-sempre')
        m = str(e.exception)
        self.assertIn('SerpAPI respondeu HTTP 503 depois de 3 tentativas', m); self.assertIn('being throttled', m)
        self.assertNotIn('chave-secreta-trends', m); self.assertIn('[redigido]', m)
        self.assertEqual(self.vezes['teste-503-sempre'], 3)

    def test_orcamento_de_tempo_corta_as_novas_tentativas(self):
        with mock.patch.object(serpapi_trends, 'ORCAMENTO_S', 0.001):
            with self.assertRaises(ValueError) as e:
                serpapi_trends.query('chave', 'teste-503-uma')
        self.assertIn('HTTP 503', str(e.exception)); self.assertEqual(self.vezes['teste-503-uma'], 1)

    def test_tempo_de_leitura_esgotado_nao_repete(self):
        with mock.patch.object(serpapi_trends.httpx, 'get', side_effect=httpx.ReadTimeout('lento')) as g:
            with self.assertRaises(ValueError):
                serpapi_trends.query('chave', 'qualquer')
        self.assertEqual(g.call_count, 1)

    def test_sem_dados_diz_o_que_tentar(self):
        with self.assertRaises(ValueError) as e:
            serpapi_trends.query('chave', 'teste-sem-dados')
        self.assertIn("hasn't returned any results", str(e.exception)); self.assertIn('Não é interesse zero', str(e.exception))
        self.assertIn('today 3-m', str(e.exception))


class ParametrosDoGateway(unittest.TestCase):
    def _erro(self, op, b):
        with self.assertRaises(pesquisa_gateway.ErroDoServico) as e:
            _na_conversa(lambda: asyncio.run(pesquisa_gateway._pesquisar(op, b)))
        return e.exception

    def test_instagram_diz_o_campo_e_a_faixa_e_nao_chama_a_apify(self):
        antes = len(PEDIDOS)
        e = self._erro('instagram', {'perfis': ['https://www.instagram.com/a/'], 'janela_dias': 365})
        self.assertEqual(e.status_code, 400)
        self.assertIn('Parâmetros da ferramenta inválidos: janela_dias aceita um número inteiro de 1 a 90 (veio 365)', str(e))
        self.assertIn('até 90 dias', str(e)); self.assertIn('Nada foi cobrado', str(e))
        e = self._erro('instagram', {'perfis': ['https://www.instagram.com/a/'], 'limite': 300})
        self.assertIn('limite aceita um número inteiro de 1 a 30 (veio 300)', str(e))
        e = self._erro('instagram', {'perfis': [f'https://www.instagram.com/p{i}/' for i in range(8)]})
        self.assertIn('perfis aceita de 1 a 5 itens de texto por chamada (vieram 8)', str(e))
        self.assertEqual(len(PEDIDOS), antes)

    def test_marca_curta_vira_frase(self):
        e = self._erro('meta', {'url': 'https://exemplo.com/', 'limite': 10})
        self.assertIn('link da Biblioteca de Anúncios', str(e))

    def test_pais_all_so_na_biblioteca_de_anuncios(self):
        url = 'https://www.facebook.com/ads/library/?active_status=active&country=ALL&q=x'
        self.assertEqual(pesquisa_gateway.inputs('meta', {'url': url, 'pais': ' all '})['scrapePageAds.countryCode'], 'ALL')
        with self.assertRaises(ValueError) as e:
            pesquisa_gateway.inputs('tiktok', {'keywords': ['x'], 'pais': 'ALL'})
        self.assertIn('pais aceita o código de 2 letras', str(e.exception))

    def test_lote_aceita_all_e_espacos(self):
        url = 'https://www.facebook.com/ads/library/?active_status=active&country=ALL&q=sciatica'
        r = mineracao_lote.validar([{'url': url, 'pais': 'ALL'}, {'consulta': 'first aid', 'pais': ' us '}], 100)
        self.assertEqual([c['pais'] for c in r], ['ALL', 'US'])
        with self.assertRaises(ValueError) as e:
            mineracao_lote.validar([{'consulta': 'x', 'pais': 'BRA'}], 100)
        self.assertIn('ALL para todos os países', str(e.exception))
        saida, _ = mineracao_servidor.validar({'consultas': [{'q': 'first aid', 'pais': 'ALL'}]})
        self.assertEqual(saida[0]['pais'], 'ALL'); self.assertIn('country=ALL', saida[0]['payload']['urls'][0]['url'])


class InspecaoDePagina(unittest.TestCase):
    def test_cabecalhos_de_navegador_e_ipv4_primeiro(self):
        for mod in (research_inspection, research_inspection_pacote):
            vistos = []

            class Resposta:
                is_redirect = False; status_code = 200; is_success = True; headers = {}
                def iter_bytes(self): yield b'<html>ok</html>'
            from contextlib import contextmanager

            @contextmanager
            def stream(_cliente, metodo, url, headers=None, **kw):
                vistos.append((str(url), headers)); yield Resposta()
            enderecos = [(socket.AF_INET6, 1, 6, '', ('2606:4700::1', 443, 0, 0)), (socket.AF_INET, 1, 6, '', ('93.184.216.34', 443))]
            with mock.patch.object(mod.socket, 'getaddrinfo', return_value=enderecos), mock.patch.object(mod.httpx.Client, 'stream', stream):
                texto, _ = mod.PublicFetcher().get('https://site-de-teste.com/vsl')
            self.assertEqual(texto, '<html>ok</html>')
            url, h = vistos[0]
            self.assertIn('93.184.216.34', url, 'o IPv4 vem antes do IPv6')
            self.assertIn('text/html', h['Accept']); self.assertIn('Chrome/', h['User-Agent']); self.assertEqual(h['Host'], 'site-de-teste.com')

    def test_resposta_fora_de_2xx_sem_location_e_erro(self):
        mod = research_inspection
        from contextlib import contextmanager

        class R304:
            is_redirect = False; status_code = 304; is_success = False; headers = {}
            def iter_bytes(self): yield b''

        @contextmanager
        def stream(_c, m, u, headers=None, **kw):
            yield R304()
        with mock.patch.object(mod.socket, 'getaddrinfo', return_value=[(socket.AF_INET, 1, 6, '', ('93.184.216.34', 443))]), \
                mock.patch.object(mod.httpx.Client, 'stream', stream):
            with self.assertRaises(ValueError) as e:
                mod.PublicFetcher().get('https://site-de-teste.com/')
        self.assertIn('respondeu HTTP 304', str(e.exception))

    def test_dns_e_http_com_o_dominio_e_o_que_fazer(self):
        mod = research_inspection
        with mock.patch.object(mod.socket, 'getaddrinfo', side_effect=socket.gaierror(-2, 'Name or service not known')):
            with self.assertRaises(ValueError) as e:
                mod.PublicFetcher().get('https://nao-existe-xyz.com.br/')
        self.assertIn('O domínio nao-existe-xyz.com.br não existe', str(e.exception))
        m = str(mod._erro_http('https://site.com.br/vsl', 406))
        self.assertIn('site.com.br respondeu HTTP 406', m); self.assertIn('abrir_pagina_pesquisa', m); self.assertIn('não prova', m)
        self.assertIn('não existe nesse endereço', str(mod._erro_http('https://a.com/', 404)))


class MidiaDoComputador(unittest.TestCase):
    def test_caminho_do_computador_diz_o_que_fazer(self):
        for ref in ('/home/node/garybot/data/bots/x/anexos/1-video.mp4', 'file:///tmp/a.mp4', 'coletas/abc/video.mp4', 'anexos/1-a.mp4'):
            m = project_media.nao_encontrada(ref)
            self.assertIn('Mídia não encontrada nesta conversa ou projeto.', m); self.assertIn('caminho do computador da conversa', m)
            self.assertIn('URL pública', m)
        self.assertNotIn('computador', project_media.nao_encontrada('/media/abc.mp4'))
        self.assertNotIn('computador', project_media.nao_encontrada('upl_123'))

    def test_resolve_media_usa_a_mensagem_nova(self):
        d = Path(tempfile.mkdtemp())
        with self.assertRaises(ValueError) as e:
            project_media.resolve_media(d, d, '/home/node/garybot/data/bots/b/v.mp4', 'c', '', [])
        self.assertIn('caminho do computador da conversa', str(e.exception))


class VideoDoInstagram(unittest.TestCase):
    def test_reconhece_post_reel_e_tv(self):
        for u in ('https://www.instagram.com/reel/ABC123/', 'https://instagram.com/p/X_y-1', 'https://www.instagram.com/fulano/reel/ABC/', 'https://www.instagram.com/tv/Z9/?igsh=1'):
            self.assertTrue(media_download.instagram_post(u), u)
        for u in ('https://www.instagram.com/fulano/', 'https://evil.com/reel/ABC/', 'http://www.instagram.com/reel/A/'):
            self.assertFalse(media_download.instagram_post(u), u)

    def test_link_direto_vem_da_apify(self):
        pedidos = []
        ROTAS_POST['/v2/acts/shu8hvrXbJbY3Eb9W/run-sync-get-dataset-items'] = lambda c, q, corpo: pedidos.append(corpo) or ([{'videoUrl': 'https://cdn.test/v.mp4'}], 200)
        try:
            self.assertEqual(media_download.video_do_instagram('https://www.instagram.com/reel/ABC/?igsh=x'), 'https://cdn.test/v.mp4')
        finally:
            ROTAS_POST.pop('/v2/acts/shu8hvrXbJbY3Eb9W/run-sync-get-dataset-items')
        self.assertEqual(pedidos[0]['directUrls'], ['https://www.instagram.com/reel/ABC/']); self.assertEqual(pedidos[0]['resultsLimit'], 1)

    def test_yt_dlp_falha_e_o_video_vem_pela_apify(self):
        chamadas = []

        def baixar(url, alvo, progresso):
            chamadas.append(url)
            if 'instagram.com' in url:
                raise ValueError('Não foi possível baixar o vídeo: ERROR: [Instagram] ABC: HTTP Error 429: Too Many Requests')
            return Path(alvo)
        with mock.patch.object(media_download, '_download_local', baixar), \
                mock.patch.object(media_download, 'video_do_instagram', return_value='https://cdn.test/v.mp4'):
            media_download.download_local('https://www.instagram.com/reel/ABC/', '/tmp/x.mp4')
        self.assertEqual(chamadas, ['https://www.instagram.com/reel/ABC/', 'https://cdn.test/v.mp4'])

    def test_sem_video_pela_apify_o_erro_diz_os_dois_caminhos(self):
        def baixar(url, alvo, progresso):
            raise ValueError('Não foi possível baixar o vídeo: ERROR: 429')
        with mock.patch.object(media_download, '_download_local', baixar), mock.patch.object(media_download, 'video_do_instagram', return_value=None):
            with self.assertRaises(ValueError) as e:
                media_download.download_local('https://www.instagram.com/p/ABC/', '/tmp/x.mp4')
        self.assertIn('ERROR: 429', str(e.exception)); self.assertIn('Apify também não trouxe', str(e.exception))

    def test_outro_site_nao_passa_pela_apify(self):
        with mock.patch.object(media_download, '_download_local', side_effect=ValueError('falhou')), \
                mock.patch.object(media_download, 'video_do_instagram') as apify:
            with self.assertRaises(ValueError):
                media_download.download_local('https://www.youtube.com/watch?v=x', '/tmp/x.mp4')
        apify.assert_not_called()

    def test_so_as_linhas_error_do_yt_dlp(self):
        saida = 'WARNING: algo\n[info] baixando\nERROR: [Instagram] ABC: HTTP Error 429\n' + 'x' * 3000
        self.assertEqual(media_download._erros_do_ytdlp(saida), 'ERROR: [Instagram] ABC: HTTP Error 429')


if __name__ == '__main__':
    unittest.main()
