"""Testes de conferir_paginas_vsl (ferramentas_conferencia.py): o leitor do player (v4 com crase, v1, teste A/B, Cloudflare Stream),
a duração pela régua (o maior entre a duração real e o pitchTime; a prévia do vídeo protegido não conta), o momento do botão e a
classe de cada página pela régua A5 da mineração validada. Sem navegador e sem rede: as páginas vêm de um leitor de mentira e o estado
do navegador é montado no teste. A parte do navegador de verdade fica em conferencia_navegador_teste.py."""
import unittest
from unittest import mock

import apoio
from apoio import chamar, ok
from research_inspection import PublicFetcher, player_configs

import ferramentas_conferencia as fc

ACCT = 'cde4e4d9-49ea-4202-93af-e634d4b80118'
P1, V1 = '6ad59b80ea39dd30a9d45d83', '6ad59a518bfab0b5d0c6756c'
P2, V2 = '6af3603ca831da582568f0f3', '6af35fe365d0f88b356bc470'
P3, V3 = '648b7647580477000a8474bf', '648b7434898cc800097a2b9c'

# O formato do player v4 do VTurb visto em 04/12 (Rafael Bem): template com crase e uma função no meio da configuração.
V4 = ('(function(t){})(document),function(){var e={elementId:"vid-' + P1 + '",config:{id:"' + P1 + '",step:5,config:{callActions:{active:!0,'
      'items:[{active:!0,content:"ACESSO IMEDIATO",range:{start:1348,finish:null},type:"outside_video",'
      'customHtml:`PHNjcmlwdD4KZmJxKCd0cmFja0N1c3RvbScpOwo8L3NjcmlwdD4=`}]},pitchTime:1346,secure:!1,'
      'video:{id:"' + V1 + '",aspectRatio:1.25},headlines:{active:!0,items:[{type:"image",urlDesktop:"https://images.converteai.net/h.png",urlMobile:""}]},'
      'onReady:function(){return window.x}}}}}();')
# Vídeo protegido: a playlist só entrega a prévia de 10 s; o pitch diz o tamanho mínimo.
PROTEGIDO = ('var e={config:{id:"' + P2 + '",config:{pitchTime:520,secure:!0,video:{id:"' + V2 + '"},'
             'customHtml:`x`,callActions:{active:!0,items:[]}}}};')
# O player antigo (v1, Cassim).
V1_ANTIGO = ('function vTurbChangePlayer(){}var vTurbOriginalPlayer={"id":"' + P3 + '","org_id":"' + ACCT + '","version":"v1",'
             '"video_id":"' + V3 + '","options":{"secure":!1,"callAction":[{"btnText":"EU QUERO","link":"https://pay.hotmart.com/W",'
             '"range":{"start":1127,"finish":1555}}]}};')
LONGA = '#EXTM3U\n#EXTINF:600.0,\na.ts\n#EXTINF:600.0,\nb.ts\n#EXTINF:334.5,\nc.ts\n#EXT-X-ENDLIST\n'
MINI = '#EXTM3U\n#EXTINF:520.8,\na.ts\n#EXT-X-ENDLIST\n'
PREVIA = '#EXTM3U\n#EXTINF:10.0,\na.ts\n#EXT-X-ENDLIST\n'


def script(acct, player):
    return f'https://scripts.converteai.net/{acct}/players/{player}/v4/player.js'


PAGINAS = {
    'https://vsl.test/longa': f'<html><head><title>Oferta</title></head><body><script src="{script(ACCT, P1)}"></script></body></html>',
    'https://vsl.test/protegida': f'<html><title>Desafio dos Formatos</title><script src="//scripts.converteai.net/{ACCT}/players/{P2}/v4/player.js"></script></html>',
    'https://vsl.test/antiga': f'<html><script src="https://scripts.converteai.net/{ACCT}/players/{P3}/player.js"></script></html>',
    'https://aula.test/aula-gratuita-fechamento': f'<html><script src="{script(ACCT, P1)}"></script></html>',
    script(ACCT, P1): V4,
    f'https://scripts.converteai.net/{ACCT}/players/{P2}/v4/player.js': PROTEGIDO,
    f'https://scripts.converteai.net/{ACCT}/players/{P3}/player.js': V1_ANTIGO,
    f'https://cdn.converteai.net/{ACCT}/{V1}/main.m3u8': LONGA,
    f'https://cdn.converteai.net/{ACCT}/{V2}/main.m3u8': PREVIA,
    f'https://cdn.converteai.net/{ACCT}/{V3}/main.m3u8': '#EXTM3U\n#EXTINF:1555.2,\na.ts\n#EXT-X-ENDLIST\n',
    'https://customer-abc123.cloudflarestream.com/f9eefd9d3db7ce551ab85a7fb64ef94e/manifest/video.m3u8': '#EXTM3U\n#EXTINF:80.0,\na.ts\n#EXT-X-ENDLIST\n',
}
CABECALHOS_RECEBIDOS = []


class LeitorDeMentira(PublicFetcher):
    """O PublicFetcher com os mesmos limites, lendo as páginas do dicionário (sem rede)."""
    def get(self, url, headers=None):
        self.count += 1
        CABECALHOS_RECEBIDOS.append(dict(headers or {}))
        if url not in PAGINAS:
            raise ValueError(f"Client error '404 Not Found' for url '{url}'")
        return PAGINAS[url], url


def nav(estado='compra_oculta', players=None, altura=1300, texto=900, entradas=0, escolhas=(), titulo='', h1=(), ctas=(), erro=None, scripts=()):
    """O que observar() devolve, montado para o teste."""
    if erro:
        return {'estado': 'inconclusivo', 'erro': erro}
    return {'estado': estado, 'altura': altura, 'captura': '/dados/research-captures/run/conferencia-x.png', 'ctas': list(ctas),
            'players_dom': len(players or []), 'player_visivel': bool(players), 'texto_visivel_inicio': '',
            'extra': {'titulo': titulo, 'h1': list(h1), 'scripts': list(scripts), 'players': list(players or []), 'entradas': entradas,
                      'escolhas': list(escolhas), 'texto_chars': texto, 'altura': altura, 'tela': 900}}


def player_na_tela(pid):
    return {'tag': 'vturb-smartplayer', 'id': f'vid-{pid}', 'src': None, 'duracao': None, 'visivel': True, 'topo': 300, 'largura': 900, 'altura': 500}


def estatico(url):
    with mock.patch.object(fc, 'PublicFetcher', LeitorDeMentira):
        e = fc.leitura_estatica(url)
    e.pop('fetcher', None)
    return e


class LeitorDoPlayer(unittest.TestCase):
    def test_o_v4_com_crase_que_a_origem_recusava(self):
        with self.assertRaises(ValueError):
            player_configs(V4)  # o leitor da origem (D-3: 0 players no FCC, no Rafael Bem e no Cresça)
        ps = [p for c in fc.configuracoes(V4) for p in fc.players_da_config(c, script(ACCT, P1))]
        self.assertEqual(len(ps), 1)
        p = ps[0]
        self.assertEqual((p['player_id'], p['video_id'], p['conta_vturb']), (P1, V1, ACCT))
        self.assertEqual((p['pitch_s'], p['protegido']), (1346, False))
        self.assertEqual(p['botoes'], [{'onde': 'callActions', 'inicio_s': 1348, 'texto': 'ACESSO IMEDIATO'}])
        self.assertEqual(p['headline_imagens'], ['https://images.converteai.net/h.png'])
        self.assertEqual(p['playlist'], f'https://cdn.converteai.net/{ACCT}/{V1}/main.m3u8')

    def test_o_leitor_tolerante_nao_inventa_valor(self):
        v = fc.LeitorTolerante('{a:1,b:function(){return {x:2}},c:`t${x}`,d:`ok`,e:[1,f(2)],g:!0}').value()
        self.assertEqual(v, {'a': 1, 'b': None, 'c': None, 'd': 'ok', 'e': [1, None], 'g': True})

    def test_o_player_antigo_v1(self):
        ps = fc.players_v1(V1_ANTIGO, 'x')
        self.assertEqual([(p['player_id'], p['video_id'], p['conta_vturb']) for p in ps], [(P3, V3, ACCT)])
        self.assertEqual(ps[0]['botoes'][0]['inicio_s'], 1127)

    def test_cabecalho_de_navegador_na_leitura(self):
        CABECALHOS_RECEBIDOS.clear()
        estatico('https://vsl.test/longa')
        self.assertIn('Chrome', CABECALHOS_RECEBIDOS[0]['User-Agent'], 'com só "Mozilla/5.0", a Kênia deu 406 e o Dailton 403 (04/12)')
        self.assertIn('text/html', CABECALHOS_RECEBIDOS[0]['Accept'])

    def test_cloudflare_stream_pela_playlist(self):
        f = LeitorDeMentira()
        ps, falhas = fc.ler_players(f, [], ['https://customer-abc123.cloudflarestream.com/f9eefd9d3db7ce551ab85a7fb64ef94e/iframe?preload=true'])
        self.assertEqual(falhas, [])
        self.assertEqual((ps[0]['fornecedor'], ps[0]['medida']['segundos']), ('cloudflare_stream', 80.0))


class Duracao(unittest.TestCase):
    def test_o_maior_entre_a_real_e_o_pitch(self):
        self.assertEqual(fc.duracao_do_player({'medida': {'segundos': 1534.5, 'metodo': 'soma_EXTINF_com_ENDLIST'}, 'pitch_s': 1346})[:2],
                         (1534.5, 'playlist HLS (soma dos EXTINF, ENDLIST)'))
        self.assertEqual(fc.duracao_do_player({'medida': {'segundos': 800.0}, 'pitch_s': 950})[:2], (950, 'pitchTime do player'))

    def test_a_previa_do_video_protegido_nao_conta(self):
        tam, fonte, real, previa = fc.duracao_do_player({'medida': {'segundos': 10.0}, 'pitch_s': 520, 'protegido': True})
        self.assertEqual((tam, fonte, real, previa), (520, 'pitchTime do player', 10.0, True))
        self.assertEqual(fc.duracao_do_player({'medida': {'segundos': 10.0}, 'pitch_s': None, 'protegido': True})[0], None,
                         'só a prévia e sem pitch: sem duração')

    def test_sem_playlist_e_sem_pitch_nao_tem_duracao(self):
        self.assertEqual(fc.duracao_do_player({'medida': {'estado': 'pendente', 'erro': 'x'}, 'pitch_s': None})[0], None)

    def test_momento_do_botao(self):
        self.assertEqual(fc.momento_do_botao({'botoes': [{'inicio_s': 1400}, {'inicio_s': 1348}], 'pitch_s': 1346}), (1348, 'botões do player'))
        self.assertEqual(fc.momento_do_botao({'botoes': [], 'pitch_s': 500}), (500, 'pitchTime do player'))
        self.assertEqual(fc.momento_do_botao({'botoes': [], 'pitch_s': None}), (None, None))


class Regua(unittest.TestCase):
    """A classe de cada página pela régua A5 (e pela elegibilidade verificável)."""

    def conferir(self, url, navegador):
        return fc.classificar({'url': url, 'estatico': estatico(url), 'navegador': navegador})

    def test_vsl_longa(self):
        r = self.conferir('https://vsl.test/longa', nav(players=[player_na_tela(P1)]))
        self.assertEqual((r['classe'], r['fica']), ('VSL longa', True))
        p = r['provas']
        self.assertEqual((p['duracao_s'], p['fonte_duracao'], p['momento_botao_s'], p['fonte_botao']),
                         (1534.5, 'playlist HLS (soma dos EXTINF, ENDLIST)', 1348, 'botões do player'))
        self.assertEqual((p['compra'], p['player_visto_no_navegador']), ('compra_oculta', True))
        self.assertTrue(p['captura'].endswith('.png'))

    def test_mini_vsl_com_o_pitch_do_video_protegido(self):
        # "Desafio" no título não é evento: o Dailton (Desafio dos Formatos) é mini-VSL de 520 s.
        r = self.conferir('https://vsl.test/protegida', nav(players=[player_na_tela(P2)], titulo='Desafio dos Formatos'))
        self.assertEqual((r['classe'], r['fica'], r['provas']['duracao_s'], r['provas']['previa_descartada']), ('mini-VSL', True, 520, True))
        self.assertEqual(fc.classificar({'url': 'https://x.test/', 'estatico': {'players': [{'video_id': 'v', 'medida': {'segundos': 899.9}}]},
                                         'navegador': nav()})['classe'], 'mini-VSL')
        self.assertEqual(fc.classificar({'url': 'https://x.test/', 'estatico': {'players': [{'video_id': 'v', 'medida': {'segundos': 900.0}}]},
                                         'navegador': nav()})['classe'], 'VSL longa', '900 s ou mais = VSL longa')

    def test_player_v1(self):
        r = self.conferir('https://vsl.test/antiga', nav(players=[{'tag': 'video', 'duracao': 1555.2, 'visivel': True}]))
        self.assertEqual((r['classe'], r['provas']['duracao_s'], r['provas']['momento_botao_s']), ('VSL longa', 1555.2, 1127))

    def test_aula_no_endereco_e_no_titulo_com_video_de_venda_e_vsl(self):
        # Thaize Tavares (04/12, decisão de Derick): "Aula Gratuita Fechamento" no endereço e no título, só o vídeo vertical do VTurb de
        # 56min56 (3416 s), a faixa "ESSE VÍDEO SAI DO AR HOJE", nenhum botão à vista e nenhum formulário = VSL longa.
        est = {'players': [{'video_id': V1, 'player_id': P1, 'medida': {'segundos': 3416.0}}]}
        r = fc.classificar({'url': 'https://thaize.test/aula-gratuita-fechamento', 'estatico': est,
                            'navegador': nav('compra_nao_localizada', players=[player_na_tela(P1)], titulo='Aula Gratuita Fechamento',
                                             h1=['ESSE VÍDEO SAI DO AR HOJE, 04/12'], texto=120)})
        self.assertEqual((r['classe'], r['fica'], r['provas']['duracao_s']), ('VSL longa', True, 3416.0), r)
        for titulo in ('Masterclass gratuita', 'Webinário ao vivo', 'Aulão de quinta', 'Evento de lançamento'):
            self.assertEqual(self.conferir('https://vsl.test/longa', nav(players=[player_na_tela(P1)], titulo=titulo))['classe'], 'VSL longa', titulo)
        self.assertEqual(self.conferir('https://aula.test/aula-gratuita-fechamento', nav(players=[player_na_tela(P1)]))['classe'], 'VSL longa')

    def test_aula_com_formulario_e_sem_video_de_venda_sai(self):
        sem_video = {'players': []}
        r = fc.classificar({'url': 'https://thaize.test/aula-gratuita', 'estatico': sem_video,
                            'navegador': nav('compra_nao_localizada', titulo='Aula Gratuita', entradas=1, texto=400)})
        self.assertEqual((r['classe'], r['fica']), ('aula ou evento', False), r)
        r = fc.classificar({'url': 'https://funil.test/inscricao', 'estatico': sem_video, 'navegador': nav('compra_nao_localizada', entradas=1, texto=400)})
        self.assertEqual((r['classe'], r['fica']), ('captura', False), r)
        # sem vídeo e sem formulário, o rótulo de aula só decide quando a página não se lê como VSL
        r = fc.classificar({'url': 'https://funil.test/masterclass', 'estatico': sem_video, 'navegador': nav('inconclusivo', altura=9000, texto=9000)})
        self.assertEqual(r['classe'], 'aula ou evento')

    def test_compra_visivel_e_rejeitada(self):
        r = self.conferir('https://vsl.test/longa', nav('compra_visivel', players=[player_na_tela(P1)],
                                                      ctas=[{'texto': 'Comprar agora', 'url': 'https://pay.hotmart.com/X', 'visivel': True}]))
        self.assertEqual((r['classe'], r['fica']), ('compra visível', False))
        self.assertIn('Comprar agora', r['motivo'])

    def test_pagina_longa_nao_e_centrada_no_video(self):
        r = self.conferir('https://vsl.test/longa', nav('inconclusivo', players=[player_na_tela(P1)], altura=900 * 17, texto=12237))
        self.assertEqual((r['classe'], r['fica']), ('página longa', False))
        # comentários abaixo do vídeo não fazem a página longa: altura sem o texto, ou texto sem a altura
        self.assertEqual(self.conferir('https://vsl.test/longa', nav(players=[player_na_tela(P1)], altura=900 * 10, texto=3000))['classe'], 'VSL longa')

    def test_video_sem_duracao_sai(self):
        r = fc.classificar({'url': 'https://x.test/', 'estatico': {'players': [{'video_id': 'v', 'medida': {'estado': 'pendente', 'erro': 'Playlist sem duração total comprovável'}}]},
                            'navegador': nav()})
        self.assertEqual((r['classe'], r['fica']), ('vídeo sem duração', False))
        self.assertIn('Playlist sem duração', r['motivo'])
        r = fc.classificar({'url': 'https://x.test/', 'estatico': {'players': []},
                            'navegador': nav(players=[{'tag': 'iframe', 'src': 'https://www.youtube.com/embed/x', 'visivel': True}])})
        self.assertEqual(r['classe'], 'vídeo sem duração')

    def test_captura_quiz_loja_app(self):
        # Formulário com vídeo de venda: o vídeo decide (A5), e o formulário fica como pendência.
        r = self.conferir('https://vsl.test/longa', nav(players=[player_na_tela(P1)], entradas=1))
        self.assertEqual(r['classe'], 'VSL longa')
        self.assertTrue(any('e-mail' in x for x in r['pendencias']))
        sem_video = {'players': []}
        self.assertEqual(fc.classificar({'url': 'https://funil.test/q/123', 'estatico': sem_video, 'navegador': nav()})['classe'], 'quiz')
        self.assertEqual(fc.classificar({'url': 'https://funil.test/inicio', 'estatico': sem_video,
                                         'navegador': nav(escolhas=['30-39', '40-49', '50+'], texto=300)})['classe'], 'quiz')
        self.assertEqual(fc.classificar({'url': 'https://loja.test/products/creme', 'estatico': sem_video, 'navegador': nav()})['classe'], 'loja')
        self.assertEqual(fc.classificar({'url': 'https://apps.apple.com/br/app/x/id1', 'estatico': sem_video, 'navegador': nav()})['classe'], 'app')

    def test_navegador_que_nao_conclui_vira_pendencia_e_nao_descarte(self):
        sem_video = {'players': [], 'titulo': 'Aula Gratuita'}
        for erro in ('Navegador do serviço ocupado', 'TimeoutError: ', 'HTTP 403'):
            r = fc.classificar({'url': 'https://funil.test/aula-gratuita', 'estatico': sem_video, 'navegador': nav(erro=erro)})
            self.assertEqual((r['classe'], r['fica']), ('VSL?', True), (erro, r))
            self.assertTrue(any(erro.split(':')[0] in x for x in r['pendencias']), r['pendencias'])
        r = fc.classificar({'url': 'https://funil.test/vsl', 'estatico': {'players': [], 'converteai_no_html': True}, 'navegador': nav(erro='Navegador do serviço ocupado')})
        self.assertEqual(r['classe'], 'VSL?')
        r = fc.classificar({'url': 'https://funil.test/q/123', 'estatico': {'players': []}, 'navegador': nav(erro='Navegador do serviço ocupado')})
        self.assertEqual(r['classe'], 'quiz')

    def test_frete_gratis_com_video_nao_e_loja(self):
        n = nav(players=[player_na_tela(P1)]); n['texto_visivel_inicio'] = 'FRETE GRÁTIS para todo o Brasil hoje'
        self.assertEqual(self.conferir('https://vsl.test/longa', n)['classe'], 'VSL longa')
        n = nav(); n['texto_visivel_inicio'] = 'Frete grátis em todos os produtos'
        self.assertEqual(fc.classificar({'url': 'https://loja.test/inicio', 'estatico': {'players': []}, 'navegador': n})['classe'], 'loja')

    def test_player_do_javascript_lido_com_prazo_novo(self):
        vencido = PublicFetcher(deadline=0)
        prazos = []

        def ler(f, scripts, iframes):
            prazos.append(f.until - __import__('time').monotonic())
            return [], []
        script = 'https://scripts.converteai.net/' + ACCT + '/players/' + P1 + '/v4/player.js'
        with mock.patch.object(fc, 'leitura_estatica', return_value={'players': [], 'scripts': [], 'fetcher': vencido}), \
                mock.patch.object(fc, 'observar', return_value=nav(scripts=[script])), mock.patch.object(fc, 'ler_players', ler):
            fc.conferir_uma('https://vsl.test/js', __import__('pathlib').Path('/tmp'))
        self.assertEqual(len(prazos), 1); self.assertGreater(prazos[0], 60, 'o leitor depois do navegador tem prazo próprio')

    def test_vsl_duvida_quando_o_player_nao_aparece(self):
        r = fc.classificar({'url': 'https://funil.test/vsl', 'estatico': {'players': [], 'converteai_no_html': True},
                            'navegador': nav('inconclusivo', altura=1200, texto=400)})
        self.assertEqual((r['classe'], r['fica']), ('VSL?', True))
        self.assertTrue(any('captura' in x for x in r['pendencias']))
        r = fc.classificar({'url': 'https://funil.test/blog', 'estatico': {'players': []}, 'navegador': nav('inconclusivo', altura=9000, texto=9000)})
        self.assertEqual((r['classe'], r['fica']), ('outro', False))

    def test_erro_ao_abrir(self):
        r = fc.classificar({'url': 'https://fora.test/', 'estatico': {'erro': 'HTTPStatusError: 406'}, 'navegador': nav(erro='HTTP 406')})
        self.assertEqual((r['classe'], r['fica']), ('erro ao abrir', False))

    def test_visibilidade_nao_concluida_vira_pendencia(self):
        r = self.conferir('https://vsl.test/longa', nav('inconclusivo', players=[player_na_tela(P1)]))
        self.assertEqual(r['classe'], 'VSL longa')
        self.assertTrue(any('visibilidade' in x for x in r['pendencias']))

    def test_vale_o_player_que_o_navegador_mostrou(self):
        # A página troca pelo JavaScript o player do HTML (Canal sem Aparecer, 04/12): vale o que aparece, mesmo mais curto.
        est = {'players': [{'video_id': V1, 'player_id': P1, 'medida': {'segundos': 1374.2}},
                           {'video_id': V2, 'player_id': P2, 'medida': {'segundos': 737.9}}]}
        r = fc.classificar({'url': 'https://x.test/', 'estatico': est, 'navegador': nav(players=[player_na_tela(P2)])})
        self.assertEqual((r['classe'], r['provas']['duracao_s'], r['pendencias']), ('mini-VSL', 737.9, []))
        r = fc.classificar({'url': 'https://x.test/', 'estatico': est, 'navegador': nav(players=[])})
        self.assertEqual(r['classe'], 'VSL longa')
        self.assertTrue(any('A/B' in x for x in r['pendencias']))

    def test_a_regua_compra_e_a_mesma_do_visual_probe(self):
        cta = {'texto': 'Comprar', 'url': 'https://pay.hotmart.com/X', 'visivel': False}
        base = {'player_visivel': True, 'ctas': [], 'altura': 1000}
        self.assertEqual(fc.estado_da_compra({**base, 'ctas': [{**cta, 'visivel': True}]}, base, [], False, False)[0], 'compra_visivel')
        self.assertEqual(fc.estado_da_compra({**base, 'ctas': [cta]}, base, [], False, False)[0], 'compra_oculta')
        self.assertEqual(fc.estado_da_compra(base, base, [], False, False)[0], 'compra_nao_localizada')
        self.assertEqual(fc.estado_da_compra(base, {**base, 'altura': 9000}, [], False, False)[0], 'inconclusivo')
        self.assertEqual(fc.estado_da_compra(base, base, [], False, True)[0], 'inconclusivo', 'página de bloqueio')


class PelaFerramenta(unittest.TestCase):
    """A ferramenta pelo MCP, com o leitor de mentira e o navegador montado no teste."""

    def test_uma_chamada_para_a_lista(self):
        def observar(url, destino):
            if 'protegida' in url:
                return nav(players=[player_na_tela(P2)], titulo='Desafio dos Formatos')
            return nav(players=[player_na_tela(P1)])
        with mock.patch.object(fc, 'PublicFetcher', LeitorDeMentira), mock.patch.object(fc, 'observar', observar):
            r = ok(self, 'conferir_paginas_vsl', {'urls': ['https://vsl.test/longa', 'https://vsl.test/protegida',
                                                            'https://aula.test/aula-gratuita-fechamento', 'https://vsl.test/longa']})
        self.assertEqual((r['total'], r['ficam'], r['total_desclassificados']), (3, 3, 0), 'a URL repetida conta uma vez')
        self.assertEqual([(p['classe'], p['provas']['duracao_s']) for p in r['paginas']], [('VSL longa', 1534.5), ('mini-VSL', 520), ('VSL longa', 1534.5)])
        self.assertEqual(r['desclassificadas'], [], 'a página de "aula" com vídeo de venda fica')
        self.assertEqual(r['por_classe'], {'VSL longa': 2, 'mini-VSL': 1})
        self.assertIn('diga só quantas', r['instrucao'])

    def test_url_invalida(self):
        erro, msg = chamar('conferir_paginas_vsl', {'urls': ['formatocriativodeconteudo.com.br']})
        self.assertTrue(erro)
        self.assertIn('URL inválida', str(msg))
        erro, msg = chamar('conferir_paginas_vsl', {'urls': []})
        self.assertTrue(erro)


if __name__ == '__main__':
    unittest.main()
