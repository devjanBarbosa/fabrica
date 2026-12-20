"""Testes do serviço de pesquisa, Etapa B: lote, escala e orgânico (ferramentas_lote.py), sem gastar nada.

A Apify e a SerpAPI são os servidores de mentira de apoio.py, com as rotas do lote e dos mineradores registradas aqui.

Rodar (de fabrica/ferramentas/pesquisa-servico):
  python -m unittest testes.test_lote -v
"""
import json
import time
import unittest
from pathlib import Path
from unittest import mock
from urllib.parse import parse_qs, urlsplit

import apoio
from apoio import ANUNCIOS, CONTA, DADOS, EXECUCAO, OUTRA, PEDIDOS, FetcherDeTeste, chamar, listar, ok
from esquemas import INSTANTANEO

LOTE = ('coletar_anuncios_lote', 'medir_sinais_campanhas', 'ler_reclamacao_pesquisa', 'priorizar_consultas_pesquisa',
        'selecionar_videos_organicos', 'selecionar_comentarios_organicos', 'pesquisar_organico_youtube', 'coletar_comentarios_organicos',
        'coletar_comentarios_youtube', 'minerar_youtube', 'minerar_tiktok', 'minerar_instagram')
META = '/v2/acts/XtaWFhbtfxyzqrFmd/runs'


def _url(q, extra=''):
    return f'https://www.facebook.com/ads/library/?active_status=active&ad_type=all&country=BR&media_type=video&q={q}{extra}&search_type=keyword_unordered'


# ---------------------------------------------------------------- rotas de mentira desta parte
def _q_do_corpo(corpo):
    try:
        return parse_qs(urlsplit(corpo['urls'][0]['url']).query).get('q', [''])[0]
    except (KeyError, IndexError, TypeError):
        return ''


def _runs_meta(caminho, q, corpo):
    """O ator da Meta no lote: cada busca "lote-teste N" vira um run próprio (RUNLOTEN); "lote-recusado" devolve 403."""
    termo = _q_do_corpo(corpo)
    if termo.startswith('lote-recusado'):
        return ({'error': {'type': 'not-enough-credit'}}, 403)
    if termo.startswith('lote-teste'):
        n = int(termo.split()[-1])
        return ({'data': {'id': f'RUNLOTE{n}', 'status': 'RUNNING'}}, 200)
    return None


def _runs_lote(caminho, q, corpo):
    if caminho.startswith('/v2/actor-runs/RUNLOTE'):
        n = caminho.rsplit('RUNLOTE', 1)[1]
        return ({'data': {'status': 'SUCCEEDED', 'defaultDatasetId': f'DSLOTE{n}'}}, 200)
    if caminho.startswith('/v2/datasets/DSLOTE') and not caminho.endswith('/items'):
        return ({'data': {'itemCount': 100}}, 200)
    if caminho.startswith('/v2/datasets/DSLOTE') and caminho.endswith('/items'):
        n = int(caminho.split('DSLOTE')[1].split('/')[0])
        inicio = int(q.get('offset', 0))
        # cada busca acha 100 anúncios, a metade igual à da busca anterior: 3 buscas → 200 únicos, 100 repetidos
        itens = ANUNCIOS[n * 50:n * 50 + 100]
        return (itens[inicio:inicio + int(q.get('limit', 1000))], 200)
    return None


ORGANICOS = {'GdWCkxBtKWOsKjdch': 'RUNTIKTOK', 'VfztCF92saVMldq1A': 'RUNYOUTUBE', 'shu8hvrXbJbY3Eb9W': 'RUNINSTA',
             'streamers~youtube-scraper': 'RUNYTORG', 'mExYO4A2k9976zMfA': 'RUNCOMENT'}
COMENTARIOS = [{'id': f'Ugx{i}', 'text': f'Comentário {i}', 'author': {'id': f'a{i}', 'name': f'Pessoa {i}'},
                'inputSource': 'https://www.youtube.com/watch?v=dQw4w9WgXcQ', 'likeCount': 10 - i} for i in range(12)]


def _runs_organicos(caminho, q, corpo):
    for ator, run in ORGANICOS.items():
        if caminho == f'/v2/acts/{ator}/runs':
            return ({'data': {'id': run, 'status': 'RUNNING'}}, 200)
    return None


def _datasets_organicos(caminho, q, corpo):
    for run in ORGANICOS.values():
        if caminho == f'/v2/actor-runs/{run}':
            return ({'data': {'status': 'SUCCEEDED', 'defaultDatasetId': 'DS' + run}}, 200)
        if caminho == f'/v2/datasets/DS{run}':
            return ({'data': {'itemCount': len(COMENTARIOS) if run == 'RUNCOMENT' else 3}}, 200)
        if caminho == f'/v2/datasets/DS{run}/items':
            itens = COMENTARIOS if run == 'RUNCOMENT' else [{'id': f'{run}-{i}', 'title': f'Vídeo {i}', 'viewCount': 1000 * i} for i in range(3)]
            i = int(q.get('offset', 0)); return (itens[i:i + int(q.get('limit', 100))], 200)
    return None


apoio.ROTAS_POST[META] = _runs_meta
apoio.ROTAS_POST['/v2/acts/'] = _runs_organicos
apoio.ROTAS_GET['/v2/actor-runs/RUNLOTE'] = _runs_lote
apoio.ROTAS_GET['/v2/datasets/DSLOTE'] = _runs_lote
apoio.ROTAS_GET['/v2/'] = _datasets_organicos


def pagos(caminho):
    return [p for p in PEDIDOS if p[0] == caminho]


class MesmosEsquemas(unittest.TestCase):
    def test_nome_descricao_e_parametros_iguais_aos_do_derickai(self):
        instantaneo = json.loads(INSTANTANEO.read_text(encoding='utf-8'))
        ferramentas = {t.name: t for t in listar()}
        for nome in LOTE:
            self.assertIn(nome, ferramentas)
            self.assertEqual(ferramentas[nome].description, instantaneo[nome]['descricao'], nome)
            self.assertEqual(ferramentas[nome].inputSchema, instantaneo[nome]['parametros'], nome)


class Lote(unittest.TestCase):
    def setUp(self):
        PEDIDOS.clear()

    def _consultas(self, n=3, marca='lote-teste'):
        return [{'url': _url(f'{marca} {i}'.replace(' ', '+')), 'pais': 'BR', 'rotulo': f'busca {i}'} for i in range(n)]

    def test_lote_junta_tira_repetidos_e_retoma_sem_pagar(self):
        consultas = self._consultas()
        r = ok(self, 'coletar_anuncios_lote', {'consultas': consultas, 'limite_por_consulta': 100}, execucao='exec-lote-1')
        self.assertEqual(set(r), {'lote_id', 'estado', 'buscas_prontas', 'buscas_total', 'buscas', 'anuncios_unicos', 'repetidos_removidos',
                                  'anunciantes', 'tabela', 'tabela_completa', 'recibo_id', 'recibos_por_busca', 'observacao'})
        self.assertEqual((r['estado'], r['buscas_prontas'], r['buscas_total'], r['anuncios_unicos'], r['repetidos_removidos']), ('pronto', 3, 3, 200, 100))
        self.assertEqual(len(pagos(META)), 3)
        self.assertTrue(all(p[2] == 'Bearer chave-apify-do-servico' for p in pagos(META)))
        self.assertEqual(set(r['tabela'][0]), {'anunciante', 'dominio', 'destino', 'anuncios', 'variacoes', 'ativos', 'inicio', 'buscas', 'exemplo'})
        self.assertEqual(sorted({b for linha in r['tabela'] for b in linha['buscas']}), ['busca 0', 'busca 1', 'busca 2'])
        # cada busca virou um recibo que o consolidar e o agregar leem
        self.assertEqual([x['anuncios'] for x in r['recibos_por_busca']], [100, 100, 100])
        c = ok(self, 'consolidar_anuncios_pesquisa', {'recibos_paginas': [x['recibo_id'] for x in r['recibos_por_busca']]}, execucao='exec-lote-1')
        a = ok(self, 'agregar_recibos_pesquisa', {'recibo_ids': [c['recibo_id']]}, execucao='exec-lote-1')
        self.assertEqual(a['resumo']['anuncios_unicos_lidos'], 200)
        # cada busca ficou como coleta da conta: o coletar_anuncios_meta com coleta_id lê a página dela sem nova coleta paga
        p = ok(self, 'coletar_anuncios_meta', {'url': consultas[0]['url'], 'coleta_id': 'RUNLOTE0'}, execucao='exec-lote-1')
        self.assertEqual(len(p['itens']), 20)
        # o mesmo pedido depois de o lote pronto ter sido entregue: um lote novo, como na origem (correções de 30/11; antes, o serviço
        # devolvia o mesmo lote por 2 horas). O reaproveitamento sem pagar vale enquanto o lote roda (test_servico_reiniciado_no_meio_continua_das_coletas_ja_comecadas).
        PEDIDOS.clear()
        r2 = ok(self, 'coletar_anuncios_lote', {'consultas': consultas, 'limite_por_consulta': 100}, execucao='exec-lote-1')
        self.assertNotEqual(r2['lote_id'], r['lote_id']); self.assertEqual(len(pagos(META)), 3)
        # outra conta não acompanha o lote desta (e paga o dela)
        import contexto, mineracao_servidor, pesquisa_gateway
        marca = contexto.definir(contexto.Chamada(OUTRA, '', 'exec-lote-1'))
        try:
            with self.assertRaises(pesquisa_gateway.ErroDoServico) as e:
                mineracao_servidor.estado(r['lote_id'])
            self.assertEqual(e.exception.status_code, 404)
        finally:
            contexto.voltar(marca)
        PEDIDOS.clear()
        r3 = ok(self, 'coletar_anuncios_lote', {'consultas': consultas, 'limite_por_consulta': 100}, conta=OUTRA, execucao='exec-lote-1')
        self.assertNotEqual(r3['lote_id'], r['lote_id']); self.assertEqual(len(pagos(META)), 3)
        self.assertTrue((Path(DADOS) / CONTA / '.lotes' / r['lote_id'] / 'estado.json').is_file())
        self.assertFalse((Path(DADOS) / OUTRA / '.lotes' / r['lote_id']).exists())

    def test_servico_reiniciado_no_meio_continua_das_coletas_ja_comecadas(self):
        consultas = self._consultas(2)
        r = ok(self, 'coletar_anuncios_lote', {'consultas': consultas}, execucao='exec-lote-2')
        pasta = Path(DADOS) / CONTA / '.lotes' / r['lote_id']
        # como se o serviço tivesse caído com as duas buscas rodando: sem os arquivos das buscas e sem o lote vivo na memória
        e = json.loads((pasta / 'estado.json').read_text())
        e['estado'] = 'rodando'
        for b in e['por_busca']:
            b['estado'] = 'rodando'
        (pasta / 'estado.json').write_text(json.dumps(e)); (pasta / 'resultado.json').unlink()
        for f in (pasta / 'buscas').glob('*.json'):
            f.unlink()
        PEDIDOS.clear()
        r2 = ok(self, 'coletar_anuncios_lote', {'consultas': consultas}, execucao='exec-lote-2')
        self.assertEqual((r2['lote_id'], r2['estado'], r2['anuncios_unicos']), (r['lote_id'], 'pronto', 150))
        self.assertEqual(pagos(META), [], 'nenhuma busca nova disparada')
        self.assertEqual(len(pagos('/v2/actor-runs/RUNLOTE0')), 1)

    def test_acesso_recusado_para_o_lote(self):
        r = ok(self, 'coletar_anuncios_lote', {'consultas': self._consultas(2, 'lote-recusado')}, execucao='exec-lote-3')
        self.assertEqual(r['estado'], 'erro'); self.assertIn('indisponível agora (acesso ou crédito)', r['erro'])

    def test_lote_invalido(self):
        erro, msg = chamar('coletar_anuncios_lote', {'consultas': [{'url': 'https://exemplo.com/x'}]})
        self.assertTrue(erro); self.assertIn('URL da biblioteca', msg)


class Sinais(unittest.TestCase):
    def setUp(self):
        PEDIDOS.clear()

    def test_mede_classifica_e_retoma_pelo_lote_id(self):
        import research_inspection
        from connectors.runtime_modules import research_inspection as pacote
        campanha = {'id': 'oferta1', 'url': 'https://funil.test/pagina', 'dominio': 'oferta1.com.br', 'identidade_atual_confirmada': True,
                    'anuncios': 40, 'fonte_anuncios': 'Meta', 'termos_trends': ['wedrop'],
                    'elegibilidade': {'pais_correto': True, 'mercado_correto': True, 'player_aceito': True, 'compra_oculta': True, 'e_vsl': True, 'pais': 'BR'}}
        with mock.patch.object(research_inspection, 'PublicFetcher', FetcherDeTeste), mock.patch.object(pacote, 'PublicFetcher', FetcherDeTeste):
            r = ok(self, 'medir_sinais_campanhas', {'campanhas': [campanha], 'periodo': '2026-11', 'espera_maxima_segundos': 30}, execucao='exec-sinais')
            self.assertTrue({'lote_id', 'periodo', 'estado', 'classes', 'tabela', 'custo', 'como_seguir', 'aviso', 'recibo_id'} <= set(r), r)
            self.assertEqual(r['lote_id'], r['recibo_id'])
            linha = r['tabela'][0]
            self.assertEqual((linha['campanha'], linha['classe']), ('oferta1', 'Escalado'))
            self.assertEqual([s['tipo'] for s in linha['sinais']], ['anuncios', 'similarweb'])
            self.assertEqual(linha['duracao']['segundos'], 1534.5)
            self.assertEqual(r['custo']['coletas_similarweb'], 1)
            self.assertTrue(any(p[2] == 'Bearer chave-apify-do-servico' for p in pagos('/v2/acts/tri_angle~similarweb-scraper/runs')))
            self.assertTrue(any(p[1].get('api_key') == 'chave-serp-do-servico' and p[1].get('engine') == 'google_trends' for p in pagos('/search.json')))
            # de novo com o lote_id: nada medido é pago de novo
            PEDIDOS.clear()
            r2 = ok(self, 'medir_sinais_campanhas', {'campanhas': [campanha], 'periodo': '2026-11', 'lote_id': r['lote_id']}, execucao='exec-sinais')
            self.assertEqual(r2['lote_id'], r['lote_id'])
            self.assertEqual(pagos('/v2/acts/tri_angle~similarweb-scraper/runs'), [])
            erro, msg = chamar('medir_sinais_campanhas', {'campanhas': [campanha], 'periodo': '2026-11', 'lote_id': r['lote_id']}, execucao='outra-exec')
            self.assertTrue(erro); self.assertIn('lote_id ausente ou de outra conversa', msg)

    def test_espera_fica_abaixo_do_corte_do_central(self):
        import ferramentas_lote
        from connectors import sinais_lote
        visto = {}
        original = sinais_lote.medir
        def medir(*a, **k):
            visto['espera'] = k['espera_s']; return original(*a, **k)
        with mock.patch.object(sinais_lote, 'medir', medir):
            ok(self, 'medir_sinais_campanhas', {'campanhas': [{'id': 'x', 'dominio': 'oferta1.com.br', 'elegibilidade': {'pais': 'BR'}}],
                                                'periodo': '2026-11', 'espera_maxima_segundos': 480}, execucao='exec-sinais-2')
        # Correções de 30/11: 30 s de folga para o Trends e a tabela, abaixo do teto da chamada.
        self.assertEqual(visto['espera'], ferramentas_lote.ESPERA_MAXIMA_S - 30); self.assertLess(ferramentas_lote.ESPERA_MAXIMA_S, 300)


class LeituraDentroDoPrazo(unittest.TestCase):
    def test_buscas_prontas_alem_do_prazo_ficam_para_a_proxima_chamada(self):
        """Correções de 30/11: perto do teto, as buscas prontas que faltam ler não são lidas agora (a leitura de várias buscas de 100
        anúncios podia passar do corte); o lote volta "rodando", e a próxima chamada lê o resto."""
        from connectors import mineracao_lote as lote
        relogio = [0.0]
        def ler(coleta_id):
            relogio[0] += 15  # cada busca lida leva 15 s
            return [{'ad_archive_id': coleta_id}]
        estado = {'lote_id': 'L1', 'estado': 'rodando', 'por_busca': [{'estado': 'pronta', 'coleta_id': f'C{i}'} for i in range(4)]}
        consultas = [{'url': f'u{i}', 'pais': 'BR'} for i in range(4)]
        with mock.patch.object(lote, 'iniciar', lambda c, l: estado), mock.patch.object(lote, 'estado', lambda i: estado), \
                mock.patch.object(lote, 'itens_da_coleta', ler):
            final, itens = lote.coletar(consultas, 100, dormir=lambda s: None, prazo_s=25, relogio=lambda: relogio[0], leitura_ate_s=20)
        self.assertEqual(final['estado'], 'rodando')
        self.assertEqual(sorted(itens), [0, 1], 'leu até passar de 20 s; as outras ficam para a próxima chamada')
        self.assertLessEqual(relogio[0], 20 + 15)


class Organico(unittest.TestCase):
    def setUp(self):
        PEDIDOS.clear()

    def _coleta(self, nome, args, caminho, run):
        r = ok(self, nome, args)
        self.assertEqual(set(r), {'coleta_id', 'estado', 'proximo_passo'}); self.assertEqual(r['coleta_id'], run)
        (_, _, autorizacao, corpo), = pagos(caminho)
        self.assertEqual(autorizacao, 'Bearer chave-apify-do-servico')
        r2 = ok(self, nome, {**args, 'coleta_id': run})
        self.assertTrue({'estado', 'total', 'amostra', 'documento', 'observacao'} <= set(r2))
        self.assertEqual(r2['documento']['conversa_id'], EXECUCAO)
        erro, msg = chamar(nome, {**args, 'coleta_id': run}, conta=OUTRA)
        self.assertTrue(erro); self.assertIn('Coleta não pertence a este acesso', msg)
        return corpo, r2

    def test_tiktok(self):
        corpo, _ = self._coleta('minerar_tiktok', {'keywords': ['detox']}, '/v2/acts/GdWCkxBtKWOsKjdch/runs', 'RUNTIKTOK')
        self.assertEqual(corpo['searchQueries'], ['detox']); self.assertEqual(corpo['proxyCountryCode'], 'BR')

    def test_youtube(self):
        corpo, _ = self._coleta('minerar_youtube', {'canais': ['@canal'], 'keywords': ['detox']}, '/v2/acts/VfztCF92saVMldq1A/runs', 'RUNYOUTUBE')
        self.assertEqual(corpo['channelUrls'], ['https://www.youtube.com/@canal']); self.assertEqual(corpo['language'], 'pt')

    def test_instagram(self):
        corpo, _ = self._coleta('minerar_instagram', {'perfis': ['@perfil']}, '/v2/acts/shu8hvrXbJbY3Eb9W/runs', 'RUNINSTA')
        self.assertEqual(corpo['onlyPostsNewerThan'], '7 days')

    def test_organico_youtube(self):
        corpo, _ = self._coleta('pesquisar_organico_youtube', {'keywords': ['detox', 'chá']}, '/v2/acts/streamers~youtube-scraper/runs', 'RUNYTORG')
        self.assertEqual(corpo['sortingOrder'], 'views')
        (_, q, _, _), = pagos('/v2/acts/streamers~youtube-scraper/runs')
        self.assertEqual(q['maxItems'], ['60'])

    def test_comentarios_organicos_com_documento_legivel(self):
        corpo, r2 = self._coleta('coletar_comentarios_organicos', {'video_urls': ['https://www.youtube.com/watch?v=dQw4w9WgXcQ']}, '/v2/acts/mExYO4A2k9976zMfA/runs', 'RUNCOMENT')
        self.assertEqual(len(r2['amostra']), 12); self.assertEqual(r2['documento']['titulo'], 'Comentários do YouTube')
        doc = Path(DADOS) / CONTA / EXECUCAO / 'docs' / f'chat-{EXECUCAO}' / r2['documento']['arquivo']
        self.assertIn('# Comentários do YouTube', doc.read_text(encoding='utf-8'))
        s = ok(self, 'selecionar_comentarios_organicos', {'comentarios': COMENTARIOS, 'revisoes': {c['id']: {'util': True, 'motivo': 'fala do avatar'} for c in COMENTARIOS}})
        self.assertIn('comentarios', s); self.assertIn('grupos', s)

    def test_comentarios_youtube(self):
        corpo, _ = self._coleta('coletar_comentarios_youtube', {'video_urls': ['https://youtu.be/dQw4w9WgXcQ']}, '/v2/acts/VfztCF92saVMldq1A/runs', 'RUNYOUTUBE')
        self.assertEqual(corpo['videoUrls'], ['https://youtu.be/dQw4w9WgXcQ']); self.assertEqual(corpo['maxComments'], 5)

    def test_regras_sem_servico_pago(self):
        erro, msg = chamar('selecionar_videos_organicos', {'buscas': [{'keyword': 'a', 'estado': 'SUCCEEDED', 'videos': []}]})
        self.assertTrue(erro); self.assertIn('20 keywords distintas', msg)
        p = ok(self, 'priorizar_consultas_pesquisa', {'cobertura': [{'keyword': 'a', 'coleta_id': 'c1', 'estado': 'SUCCEEDED', 'destinos_novos': 3, 'total_retornado': 100, 'limite_solicitado': 100}]})
        self.assertEqual(set(p), {'leitura_pendente', 'aprofundar', 'pendentes', 'restante_estimado', 'observacao'})
        self.assertEqual(PEDIDOS, [])


class ReclameAqui(unittest.TestCase):
    def test_leitura_da_pagina_responde_que_precisa_do_navegador(self):
        PEDIDOS.clear()
        r = ok(self, 'ler_reclamacao_pesquisa', {'url': 'https://www.reclameaqui.com.br/wedrop/nao-recebi_AbC123/', 'identificadores': ['WeDrop']})
        # Correções de 30/11: a mensagem diz a decisão (o Reclame Aqui pela busca na web), não mais "o navegador da Etapa C".
        self.assertIn('busca na web', r['erro']); self.assertIn("buscar_web('site:www.reclameaqui.com.br", r['erro']); self.assertNotIn('Etapa C', r['erro'])
        self.assertEqual(PEDIDOS, [], 'nada foi aberto nem cobrado')


if __name__ == '__main__':
    unittest.main()
