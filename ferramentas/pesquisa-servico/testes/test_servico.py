"""Testes do serviço de pesquisa, Etapa A (as 21 ferramentas pequenas) e a lista inteira de ferramentas.

Rodar (de fabrica/ferramentas/pesquisa-servico, com um Python que tenha o requirements.lock):
  python -m unittest discover -s testes -v
"""
import json
import os
import unittest
from pathlib import Path

import httpx

import apoio  # noqa: E402
from apoio import *  # noqa: F401,F403
from apoio import (ACCT, CONTA, DADOS, EXECUCAO, OUTRA, PEDIDOS, URL, VIDEO, FetcherDeTeste, cabecalhos, chamar, listar, ok,
                   media_extract, research_inspection, research_inspection_pacote)
from esquemas import ETAPA_A, ETAPA_C, INSTANTANEO, ORIGEM_PADRAO, SCALEBRAIN, TODAS, esquemas_da_origem


class Porta(unittest.TestCase):
    def test_saude_sem_token_e_com_as_chaves_so_como_sim_ou_nao(self):
        r = httpx.get(f'{URL}/saude').json()
        self.assertTrue(r['ok']); self.assertEqual(sorted(r['ferramentas']), sorted(TODAS + ETAPA_C + SCALEBRAIN))
        self.assertEqual(r['chaves']['APIFY_TOKEN'], True); self.assertNotIn('chave-apify-do-servico', json.dumps(r))

    def test_mcp_recusa_sem_token_com_token_errado_e_sem_conta(self):
        pedido = {'jsonrpc': '2.0', 'id': 1, 'method': 'tools/list'}
        cab = {'content-type': 'application/json', 'accept': 'application/json, text/event-stream'}
        self.assertEqual(httpx.post(f'{URL}/mcp', json=pedido, headers=cab).status_code, 401)
        self.assertEqual(httpx.post(f'{URL}/mcp', json=pedido, headers={**cab, **cabecalhos(token='errado')}).status_code, 401)
        self.assertEqual(httpx.post(f'{URL}/mcp', json=pedido, headers={**cab, **cabecalhos(conta='')}).status_code, 400)
        self.assertEqual(httpx.post(f'{URL}/mcp', json=pedido, headers={**cab, **cabecalhos(execucao='../fora')}).status_code, 400)
        self.assertEqual(httpx.post(f'{URL}/mcp', json=pedido, headers={**cab, **cabecalhos()}).status_code, 200)


class MesmasFerramentas(unittest.TestCase):
    def test_nome_descricao_e_parametros_iguais_aos_do_derickai(self):
        instantaneo = json.loads(INSTANTANEO.read_text(encoding='utf-8'))
        if ORIGEM_PADRAO.is_file():
            self.assertEqual(esquemas_da_origem(ORIGEM_PADRAO), instantaneo, 'a origem mudou: gere o instantâneo de novo')
        ferramentas = {t.name: t for t in listar()}
        self.assertEqual(sorted(ferramentas), sorted([*instantaneo, *ETAPA_C, *SCALEBRAIN]))
        for nome, esperado in instantaneo.items():
            self.assertEqual(ferramentas[nome].description, esperado['descricao'], nome)
            self.assertEqual(ferramentas[nome].inputSchema, esperado['parametros'], nome)


class Ferramentas(unittest.TestCase):
    def setUp(self):
        PEDIDOS.clear()

    def pagos(self, caminho):
        return [p for p in PEDIDOS if p[0] == caminho]

    def test_buscar_web_vai_a_serpapi_com_a_chave_do_servico_e_guarda_o_recibo(self):
        r = ok(self, 'buscar_web', {'consulta': 'site:www.reclameaqui.com.br "WeDrop"'})
        self.assertEqual(set(r), {'id', 'consulta', 'pais', 'em', 'resultados', 'conversa_id'})
        self.assertEqual(r['conversa_id'], EXECUCAO)
        (caminho, q, _, _), = self.pagos('/search.json')
        self.assertEqual(q['api_key'], 'chave-serp-do-servico'); self.assertEqual(q['engine'], 'google')
        self.assertTrue((Path(DADOS) / CONTA / EXECUCAO / 'receipts' / f"{r['id']}.json").is_file())

    def test_trends_picos_e_tendencias(self):
        r = ok(self, 'consultar_google_trends', {'consulta': 'wedrop', 'periodo': 'today 12-m'})
        self.assertTrue({'id', 'fonte', 'em', 'conversa_id', 'execucao_id', 'dados', 'metadados_fonte', 'parametros_retornados', 'consulta', 'cobertura'} <= set(r))
        self.assertNotIn('api_key', json.dumps(r['parametros_retornados']))
        p = ok(self, 'detectar_picos_trends', {'recibo_id': r['id'], 'inicio': '2026-10-01', 'fim': '2026-11-30'})
        self.assertEqual(p['estado'], 'pico_candidato'); self.assertFalse(p['sinal_automatico'])
        t = ok(self, 'listar_tendencias_google', {'limite': 50})
        self.assertEqual((t['total'], t['proximo_inicio'], len(t['dados'])), (60, 50, 50))
        antes = len(PEDIDOS)
        t2 = ok(self, 'listar_tendencias_google', {'recibo_id': t['recibo_id'], 'inicio': 50})
        self.assertEqual((len(t2['dados']), t2['completo']), (10, True)); self.assertEqual(len(PEDIDOS), antes, 'a página seguinte não paga de novo')

    def test_noticias(self):
        r = ok(self, 'buscar_noticias', {'consulta': 'wedrop'})
        self.assertEqual(set(r), {'estado', 'total', 'amostra', 'documento', 'observacao'})
        self.assertEqual(r['amostra'][0]['title'], 'Notícia'); self.assertEqual(r['documento']['conversa_id'], EXECUCAO)
        (_, q, _, _), = self.pagos('/search.json')
        self.assertEqual((q['engine'], q['hl'], q['api_key']), ('google_news', 'pt-br', 'chave-serp-do-servico'))

    def test_coleta_meta_paginas_consolidar_e_agregar(self):
        url = 'https://www.facebook.com/ads/library/?active_status=active&ad_type=all&country=BR&media_type=video&q=renda+extra&search_type=keyword_unordered'
        r = ok(self, 'coletar_anuncios_meta', {'url': url, 'limite': 300})
        self.assertEqual(set(r), {'coleta_id', 'estado', 'recibo_pagina'}); self.assertEqual(r['coleta_id'], 'RUNMETA1')
        (_, _, autorizacao, corpo), = self.pagos('/v2/acts/XtaWFhbtfxyzqrFmd/runs')
        self.assertEqual(autorizacao, 'Bearer chave-apify-do-servico'); self.assertEqual(corpo['count'], 300)
        # outra conta não retoma a coleta desta
        # Como na origem (signed() levanta o GatewayError ≥ 400): é erro da ferramenta, com a mensagem do servidor, e não um sucesso
        # {"detail": …} com recibo (correções de 30/11, auditoria 5.1).
        erro, msg = chamar('coletar_anuncios_meta', {'url': url, 'coleta_id': 'RUNMETA1'}, conta=OUTRA)
        self.assertTrue(erro); self.assertIn('Coleta não pertence a este acesso', msg); self.assertNotIn('recibo_pagina', msg)
        erro, msg = chamar('coletar_anuncios_meta', {'url': 'https://www.facebook.com/ads/biblioteca?q=x'})
        self.assertTrue(erro); self.assertIn('Parâmetros da ferramenta inválidos', msg)
        antes = os.environ.pop('APIFY_TOKEN')
        try:
            erro, msg = chamar('coletar_anuncios_meta', {'url': url})
            self.assertTrue(erro); self.assertIn('Ferramenta não configurada', msg)
        finally:
            os.environ['APIFY_TOKEN'] = antes
        recibos = []; inicio = 0
        while inicio is not None:
            p = ok(self, 'coletar_anuncios_meta', {'url': url, 'coleta_id': 'RUNMETA1', 'inicio': inicio})
            self.assertEqual(set(p), {'coleta_id', 'estado', 'itens', 'inicio', 'total_coletado', 'completo', 'proximo_inicio', 'observacao', 'recibo_pagina'})
            recibos.append(p['recibo_pagina']); inicio = p['proximo_inicio']
        self.assertEqual(len(recibos), 15); self.assertTrue(p['completo'])
        c = ok(self, 'consolidar_anuncios_pesquisa', {'recibos_paginas': recibos})
        # 300 anúncios passam do tamanho da resposta: viram recibo, e o recibo de anúncios se agrega em código
        self.assertEqual((c['tipo'], c['completo']), ('anuncios', False))
        a = ok(self, 'agregar_recibos_pesquisa', {'recibo_ids': [c['recibo_id']]})
        self.assertEqual(set(a), {'tipo', 'resumo', 'linhas', 'total_linhas', 'inicio', 'proximo_inicio', 'recibos'})
        self.assertEqual((a['resumo']['anuncios_unicos_lidos'], a['total_linhas']), (300, 30))
        self.assertEqual(a['linhas'][0]['anuncios'], 10)
        parte = ok(self, 'ler_resultado_ferramenta', {'recibo_id': c['recibo_id']})
        self.assertEqual(set(parte), {'recibo_id', 'texto', 'inicio', 'fim', 'total', 'completo', 'proximo_inicio'})
        # o recibo é da conversa: outra execução (ou outra conta) não lê
        erro, msg = chamar('ler_resultado_ferramenta', {'recibo_id': c['recibo_id']}, execucao='outra-execucao')
        self.assertTrue(erro); self.assertIn('não pertence a esta conversa', msg)
        erro, _ = chamar('ler_resultado_ferramenta', {'recibo_id': c['recibo_id']}, conta=OUTRA)
        self.assertTrue(erro)

    def test_trafego(self):
        r = ok(self, 'medir_trafego', {'dominios': ['oferta1.com.br']})
        self.assertEqual(set(r), {'coleta_id', 'estado', 'proximo_passo'})
        r2 = ok(self, 'medir_trafego', {'coleta_id': r['coleta_id']})
        self.assertEqual(r2['amostra'][0]['totalVisits'], 123456); self.assertTrue(r2['completo'])
        erro, msg = chamar('medir_trafego', {'dominios': ['servico.railway.internal']})
        # Como o GatewayError da origem: só a mensagem do servidor, sem o "HTTP 400:" (correções de 30/11, T2).
        self.assertTrue(erro); self.assertIn('Parâmetros da ferramenta inválidos', msg); self.assertNotIn('HTTP 400', msg)

    def test_buscar_anuncios_meta_sincrono(self):
        r = ok(self, 'buscar_anuncios_meta', {'consulta': 'renda extra', 'limite': 12})
        self.assertEqual(r['coletados'], 12); self.assertEqual(r['cobertura'], 'parcial')
        (_, q, autorizacao, corpo), = self.pagos('/v2/acts/XtaWFhbtfxyzqrFmd/run-sync-get-dataset-items')
        self.assertEqual(autorizacao, 'Bearer chave-apify-do-servico')
        self.assertEqual(q, {'maxItems': ['12']}); self.assertEqual(corpo['count'], 12)
        self.assertTrue(corpo['urls'][0]['url'].startswith('https://www.facebook.com/ads/library/?'))

    def test_nenhuma_chamada_passa_do_teto_sem_responder(self):
        """Correções de 30/11 (o corte de 5 minutos do Railway): a chamada que passa do teto responde "rodando" com o que fazer; a mesma
        chamada de novo recebe o resultado daquela execução, sem chamar o serviço pago outra vez."""
        import time as _t
        import servidor
        PEDIDOS.clear()
        apoio.ROTAS_GET['/search.json'] = lambda c, q, b: (_t.sleep(1.5), None)[1]  # só atrasa; a resposta é a de sempre
        antes = servidor.TETO_S; servidor.TETO_S = 0.3
        try:
            r = ok(self, 'buscar_web', {'consulta': 'teto lento'})
            self.assertEqual((r['estado'], r['ferramenta']), ('rodando', 'buscar_web'))
            self.assertIn('exatamente os mesmos parâmetros', r['continuar'])
            _t.sleep(1.6)
            r2 = ok(self, 'buscar_web', {'consulta': 'teto lento'})
            self.assertEqual(r2['consulta'], 'teto lento'); self.assertIn('resultados', r2)
            self.assertEqual(len(self.pagos('/search.json')), 1, 'a segunda chamada recebeu a primeira, sem pagar de novo')
            # entregue, a próxima chamada igual roda de novo, como sempre
            servidor.TETO_S = 10
            ok(self, 'buscar_web', {'consulta': 'teto lento'})
            self.assertEqual(len(self.pagos('/search.json')), 2)
            # outra execução não pega o resultado desta
            self.assertFalse(servidor._PENDENTES)
        finally:
            servidor.TETO_S = antes; apoio.ROTAS_GET.pop('/search.json')

    def test_buscar_anuncios_meta_com_as_travas_do_servidor_do_derickai(self):
        """Correções de 30/11 (auditoria 5.1): as travas que o servidor de acesso punha (gateway/main.py, route('apify')): no máximo 100
        anúncios e o link da Biblioteca com a barra (https://www.facebook.com/ads/library/?…). Fora disso, erro, sem chamada paga."""
        PEDIDOS.clear()
        erro, msg = chamar('buscar_anuncios_meta', {'consulta': 'renda extra', 'limite': 500})
        self.assertTrue(erro); self.assertIn('Consulta inválida', msg)
        erro, msg = chamar('buscar_anuncios_meta', {'consulta': 'https://www.facebook.com/ads/library?q=renda&country=BR'})
        self.assertTrue(erro); self.assertIn('Consulta inválida', msg)
        self.assertEqual(self.pagos('/v2/acts/XtaWFhbtfxyzqrFmd/run-sync-get-dataset-items'), [], 'nada foi cobrado')
        r = ok(self, 'buscar_anuncios_meta', {'consulta': 'https://www.facebook.com/ads/library/?q=renda&country=BR', 'limite': 100})
        self.assertEqual(r['coletados'], 100)
        # a resposta da Apify com erro vira erro da ferramenta, com a mensagem do servidor de acesso
        apoio.ROTAS_POST['/v2/acts/XtaWFhbtfxyzqrFmd/run-sync'] = lambda c, q, b: ({'error': 'x'}, 402, 'application/json')
        try:
            erro, msg = chamar('buscar_anuncios_meta', {'consulta': 'renda extra'})
        finally:
            apoio.ROTAS_POST.pop('/v2/acts/XtaWFhbtfxyzqrFmd/run-sync')
        self.assertTrue(erro); self.assertIn('Serviço respondeu HTTP 402; registro', msg)

    def test_regras_sem_servico_pago(self):
        amplas = [f'ampla {i}' for i in range(15)] + []
        especificas = ['detox renda', 'b', 'c', 'd', 'e']
        r = ok(self, 'planejar_buscas_vsl', {'amplas': amplas, 'especificas': especificas, 'pais': 'BR', 'solucoes_populares': ['detox']})
        self.assertEqual(len(r['consultas']), 20); self.assertEqual(set(r['consultas'][0]), {'keyword', 'grupo', 'url', 'limite_inicial'})
        erro, msg = chamar('planejar_buscas_vsl', {'amplas': amplas[:3], 'especificas': especificas, 'pais': 'BR', 'solucoes_populares': ['x']})
        self.assertTrue(erro); self.assertIn('15 amplas', msg)
        i = ok(self, 'planejar_identificacao_trends', {'especialista': 'Ana Souza', 'produto': 'Detox'})
        self.assertEqual(set(i), {'consultas', 'regra'})
        elegivel = {'pais_correto': True, 'mercado_correto': True, 'player_aceito': True, 'compra_oculta': True, 'e_vsl': True, 'duracao_segundos': 1800, 'pais': 'BR'}
        sinais = [{'tipo': 'anuncios', 'fonte': 'Meta', 'periodo': '2026-11', 'confirmado': True, 'valor': 40},
                  {'tipo': 'similarweb', 'fonte': 'Similarweb', 'periodo': '2026-11', 'confirmado': True, 'valor': 50000}]
        c = ok(self, 'classificar_campanha_pesquisa', {'elegibilidade': elegivel, 'sinais': sinais, 'periodo': '2026-11'})
        self.assertEqual(c['classificacao'], 'Escalado')
        reg = [{'id': f'r{i}', 'url': f'https://www.reclameaqui.com.br/x/y_{i}/', 'vinculo_confirmado': True, 'trecho_vinculo': 'WeDrop', 'data_publicacao': '2026-11-10'} for i in range(4)]
        n = ok(self, 'contar_reclamacoes_pesquisa', {'registros': reg, 'ano': 2026})
        self.assertEqual((n['quantidade'], n['sinal']), (4, True))
        self.assertEqual(PEDIDOS, [], 'as regras não chamam serviço pago')

    def test_reclame_aqui_pela_busca_do_google(self):
        r = ok(self, 'pesquisar_reclamacoes', {'consulta': 'WeDrop', 'ano': 2026})
        self.assertEqual([x['url'] for x in r['resultados']], ['https://www.reclameaqui.com.br/wedrop/nao-recebi-o-produto_AbC123xYz/'])
        self.assertEqual(len(r['descartados']), 3); self.assertEqual(r['proximo_inicio'], 10)
        (_, q, _, _), = self.pagos('/search.json')
        self.assertEqual(q['q'], 'site:www.reclameaqui.com.br "WeDrop"'); self.assertEqual(q['tbs'], 'cdr:1,cd_min:1/1/2026,cd_max:12/31/2026')
        # o id é o mesmo que o contar_reclamacoes_pesquisa usa para tirar repetidas
        from research_rules import complaint_record
        self.assertEqual(r['resultados'][0]['id'], complaint_record(r['resultados'][0]['url'], '<html></html>', None, None, [])['id'])

    def test_youtube(self):
        i = ok(self, 'consultar_video_youtube', {'video_url': 'https://www.youtube.com/watch?v=dQw4w9WgXcQ'})
        self.assertEqual(i['title'], 'Vídeo')
        t = ok(self, 'transcrever_youtube', {'video_url': 'https://youtu.be/dQw4w9WgXcQ'})
        self.assertEqual(set(t), {'salvo', 'documento', 'video_id', 'idioma_retornado', 'total_segmentos', 'visual_analisado', 'recibo_id', 'observacao'})
        self.assertEqual(t['total_segmentos'], 2)
        self.assertEqual(self.pagos('/api/v2/youtube/transcript')[0][2], 'Bearer chave-transcript-do-servico')
        doc = Path(DADOS) / CONTA / EXECUCAO / 'docs' / f'chat-{EXECUCAO}' / t['documento']['arquivo']
        self.assertIn('[0.00–2.50] Olá, tudo bem?', doc.read_text(encoding='utf-8'))
        ok(self, 'transcrever_youtube', {'video_url': 'https://youtu.be/dQw4w9WgXcQ'})
        self.assertEqual(len(self.pagos('/api/v2/youtube/transcript')), 1, 'a segunda vez reaproveita a resposta salva')

    def test_pagina_do_funil_variantes_e_duracao(self):
        from unittest import mock
        with mock.patch.object(research_inspection, 'PublicFetcher', FetcherDeTeste), mock.patch.object(media_extract, 'PublicFetcher', FetcherDeTeste), \
                mock.patch.object(research_inspection_pacote, 'PublicFetcher', FetcherDeTeste):
            f = ok(self, 'inspecionar_funil', {'url': 'https://funil.test/pagina'})
            self.assertEqual(set(f), {'url_solicitada', 'url_final', 'verificacao_visual', 'vsl_links', 'variantes', 'ab_test', 'aviso_visibilidade', 'texto_pagina', 'links_pagina'})
            self.assertEqual(f['vsl_links'], [f'https://cdn.converteai.net/{ACCT}/{VIDEO}/main.m3u8'])
            self.assertEqual(f['verificacao_visual']['estado'], 'inconclusivo')
            self.assertIn({'texto': 'Comprar agora', 'url': 'https://funil.test/checkout'}, f['links_pagina'])
            v = ok(self, 'inventariar_variantes_vsl', {'url': 'https://funil.test/pagina'})
            self.assertEqual(set(v), {'url_original', 'url_final', 'scripts', 'variantes', 'configuracoes', 'duracoes', 'falhas', 'bytes_lidos', 'requisicoes', 'observacao'})
            self.assertEqual(v['duracoes'][0]['formato'], 'longa'); self.assertEqual(v['duracoes'][0]['segundos'], 1534.5)
            d = ok(self, 'medir_duracao_playlist', {'url_m3u8': f'https://cdn.converteai.net/{ACCT}/{VIDEO}/main.m3u8'})
            self.assertEqual((d['segundos'], d['formato']), (1534.5, 'longa'))

    def test_pagina_em_rede_privada_e_recusada(self):
        # O fetcher de verdade (sem o desvio dos testes) não abre endereço interno: nem o Railway, nem o próprio serviço.
        f = ok(self, 'inspecionar_funil', {'url': 'http://localhost/admin'})
        self.assertIn('Rede privada não permitida', f['erro_html'])
        erro, msg = chamar('medir_duracao_playlist', {'url_m3u8': f'{URL}/saude'})
        self.assertTrue(erro); self.assertIn('Destino público', msg)

    def test_sem_execucao_a_ferramenta_explica(self):
        erro, msg = chamar('buscar_web', {'consulta': 'x'}, execucao='')
        self.assertTrue(erro); self.assertIn('Execução não informada', msg)

    def test_contas_ao_mesmo_tempo_nao_se_misturam(self):
        from concurrent.futures import ThreadPoolExecutor
        def um(conta):
            r = ok(self, 'buscar_web', {'consulta': f'consulta da {conta}'}, conta=conta, execucao=f'exec-{conta}')
            return conta, r
        with ThreadPoolExecutor(6) as ex:
            saidas = list(ex.map(um, [f'conta{i}' for i in range(6)]))
        for conta, r in saidas:
            self.assertEqual(r['conversa_id'], f'exec-{conta}'); self.assertEqual(r['consulta'], f'consulta da {conta}')
            self.assertTrue((Path(DADOS) / conta / f'exec-{conta}' / 'receipts' / f"{r['id']}.json").is_file())

    def test_erro_do_servico_pago_nao_mostra_a_chave(self):
        from unittest import mock
        import serpapi_trends
        def quebra(*a, **k):
            raise ValueError('falhou com chave-serp-do-servico no texto')
        with mock.patch.object(serpapi_trends, 'fetch', quebra):
            erro, msg = chamar('consultar_google_trends', {'consulta': 'x'})
        self.assertTrue(erro); self.assertNotIn('chave-serp-do-servico', msg); self.assertIn('[redigido]', msg)


if __name__ == '__main__':
    unittest.main()
