"""Testes do orgânico do nicho no Instagram (ferramentas_organico.py): buscar_perfis_instagram, ranquear_organico_instagram e
inicio_do_video. A OpenRouter e a Apify são de mentira (apoio.py); o vídeo é gerado pelo ffmpeg. O serviço roda de verdade."""
import json
import subprocess
import tempfile
import unittest
from datetime import datetime, timedelta, timezone
from pathlib import Path

import apoio
from apoio import CONTA, EXECUCAO, OUTRA, PEDIDOS, chamar, ok

import ferramentas_organico as fo
import ferramentas_vsl

AGORA = datetime.now(timezone.utc)
URL_PUBLICA_DE_VERDADE = ferramentas_vsl._url_publica


def _post(dono, views, dias=3, likes=10, video=True, n=0):
    return {'ownerUsername': dono, 'videoViewCount': views, 'likesCount': likes, 'commentsCount': 1, 'timestamp': (AGORA - timedelta(days=dias)).isoformat().replace('+00:00', 'Z'),
            'url': f'https://www.instagram.com/reel/{dono}{n}/', 'videoUrl': f'https://cdn.test/{dono}{n}.mp4' if video else None,
            'type': 'Video' if video else 'Image', 'caption': f'legenda {dono} {n}', 'videoDuration': 30}


POSTS = ([_post('drfulano', v, n=i) for i, v in enumerate([10_000, 12_000, 9_000, 11_000, 3_000_000, 80_000])]
         + [_post('drfulano', 999_999, dias=60, n=90)]           # fora do período
         + [_post('colab', 500_000, n=1)]                        # outro perfil
         + [_post('drabeltrana', None, likes=v, n=i) for i, v in enumerate([100, 120, 90, 400])]   # sem views: curtidas
         + [_post('drabeltrana', 5, video=False, n=9)])          # foto


class Ranking(unittest.TestCase):
    def test_mediana_do_perfil_periodo_colab_e_curtidas(self):
        cand, por_perfil, fora = fo.ranquear(POSTS, ['@drfulano', 'https://www.instagram.com/drabeltrana/', 'naoexiste'], 30, 2.0, AGORA)
        self.assertEqual(fora, {'outro_perfil': 1, 'fora_do_periodo': 1, 'sem_video': 1, 'sem_data': 0})
        # drfulano: mediana de 10k, 12k, 9k, 11k, 3M, 80k = 11.500; o de 80 mil é 6,96×; o de 3 milhões, 260×.
        self.assertEqual(por_perfil['drfulano']['mediana'], 11_500); self.assertEqual(por_perfil['drfulano']['metrica'], 'views')
        f = [c for c in cand if c['perfil'] == 'drfulano']
        self.assertEqual([c['valor'] for c in f], [3_000_000, 80_000]); self.assertEqual(f[1]['multiplo'], round(80_000 / 11_500, 2))
        # drabeltrana: sem views, vale curtidas (mediana 110; 400 = 3,64×).
        b = [c for c in cand if c['perfil'] == 'drabeltrana']
        self.assertEqual(por_perfil['drabeltrana']['metrica'], 'curtidas'); self.assertEqual([c['valor'] for c in b], [400])
        self.assertEqual(por_perfil['naoexiste']['videos_no_periodo'], 0); self.assertIn('aviso', por_perfil['naoexiste'])
        self.assertEqual(cand, sorted(cand, key=lambda c: -c['multiplo']))

    def test_usuario_instagram(self):
        self.assertEqual(fo.usuario_instagram('https://www.instagram.com/Dr.Fulano_1/?hl=en'), 'dr.fulano_1')
        self.assertEqual(fo.usuario_instagram('@drfulano'), 'drfulano')
        self.assertEqual(fo.usuario_instagram('https://www.instagram.com/reel/abc/'), '')


class PerfisPeloGPT(unittest.TestCase):
    RESPOSTA = {'perfis': [
        {'criador': 'Dr. Fulano', 'perfil_url': 'https://www.instagram.com/drfulano/', 'pais_confirmado': 'EUA', 'como_confirmou': 'bio', 'seguidores': '1,2 mi', 'resumo_conteudo': 'urologia; reels virais sobre ED'},
        {'criador': 'Repetido', 'perfil_url': 'instagram.com/DrFulano', 'pais_confirmado': 'EUA'},
        {'criador': 'Sem link', 'perfil_url': 'https://tiktok.com/@x'}]}

    @classmethod
    def setUpClass(cls):
        cls.antes = dict(apoio.ROTAS_POST)
        def chat(caminho, q, corpo):
            return {'model': 'openai/gpt-6.2-sol', 'choices': [{'message': {'content': '```json\n' + json.dumps(cls.RESPOSTA) + '\n```'}}],
                    'usage': {'cost': 0.042}}, 200, 'application/json'
        apoio.ROTAS_POST['/api/v1/chat/completions'] = chat

    @classmethod
    def tearDownClass(cls):
        apoio.ROTAS_POST.clear(); apoio.ROTAS_POST.update(cls.antes)

    def test_pede_com_a_frase_de_derick_busca_na_web_e_salva_a_tabela(self):
        PEDIDOS.clear()
        r = ok(self, 'buscar_perfis_instagram', {'nicho': 'disfunção erétil', 'pais': 'US', 'quantidade': 20})
        (_, _, autorizacao, corpo), = [p for p in PEDIDOS if p[0] == '/api/v1/chat/completions']
        self.assertEqual(autorizacao, 'Bearer chave-openrouter-do-servico')
        self.assertEqual(corpo['model'], 'openai/gpt-6.2-sol'); self.assertEqual(corpo['plugins'][0]['id'], 'web')
        self.assertTrue(corpo['messages'][0]['content'].startswith(
            'Procura 20 perfis no Instagram de criadores de conteúdo americanos que falam sobre disfunção erétil e tem vídeos virais.'))
        self.assertEqual([p['usuario'] for p in r['perfis']], ['drfulano'])
        self.assertEqual(r['perfis'][0]['perfil_url'], 'https://www.instagram.com/drfulano/')
        self.assertEqual(len(r['descartados']), 1); self.assertEqual(r['custo_usd'], 0.042)
        doc = Path(apoio.DADOS) / CONTA / EXECUCAO / 'docs' / f'chat-{EXECUCAO}' / r['documento']['arquivo']
        texto = doc.read_text(encoding='utf-8')
        self.assertIn('| 1 | Dr. Fulano | https://www.instagram.com/drfulano/ | EUA | 1,2 mi |', texto)

    def test_entrada_invalida_nao_paga(self):
        PEDIDOS.clear()
        erro, _ = chamar('buscar_perfis_instagram', {'nicho': 'x', 'pais': 'EUA'})
        self.assertTrue(erro); self.assertFalse(PEDIDOS)


class RankingPelaColeta(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.antes = dict(apoio.ROTAS_GET)
        def apify(caminho, q, corpo):
            if caminho == '/v2/actor-runs/RUNINSTA':
                return {'data': {'status': 'SUCCEEDED', 'defaultDatasetId': 'DSINSTA'}}, 200, 'application/json'
            if caminho == '/v2/actor-runs/RUNINSTA2':
                return {'data': {'status': 'RUNNING', 'defaultDatasetId': 'DSINSTA2'}}, 200, 'application/json'
            if caminho == '/v2/datasets/DSINSTA':
                return {'data': {'itemCount': len(POSTS)}}, 200, 'application/json'
            if caminho == '/v2/datasets/DSINSTA/items':
                i = int(q.get('offset', 0)); return POSTS[i:i + int(q.get('limit', 500))], 200, 'application/json'
            return None
        apoio.ROTAS_GET['/v2/'] = apify

    @classmethod
    def tearDownClass(cls):
        apoio.ROTAS_GET.clear(); apoio.ROTAS_GET.update(cls.antes)

    def _coletar(self, run):
        # A coleta precisa ser desta conta: minerar_instagram registra o run (o servidor de mentira responde RUNINSTA/RUNMETA1).
        antes = dict(apoio.ROTAS_POST)
        # Só a rota desta coleta: outro arquivo de teste pode ter uma rota da Apify que responde antes.
        apoio.ROTAS_POST.clear()
        apoio.ROTAS_POST['/v2/acts/shu8hvrXbJbY3Eb9W/runs'] = lambda c, q, corpo: ({'data': {'id': run, 'status': 'RUNNING'}}, 200, 'application/json')
        try:
            # Perfis próprios de cada coleta: a mesma chamada repetida pode receber o resultado da anterior (a rede de segurança do servidor.py).
            ok(self, 'minerar_instagram', {'perfis': ['@drfulano', '@drabeltrana', '@' + run.lower()], 'janela_dias': 30, 'limite': 30})
        finally:
            apoio.ROTAS_POST.clear(); apoio.ROTAS_POST.update(antes)

    def test_le_a_coleta_ranqueia_e_salva_o_documento(self):
        self._coletar('RUNINSTA')
        r = ok(self, 'ranquear_organico_instagram', {'coleta_ids': ['RUNINSTA'], 'perfis': ['drfulano', 'drabeltrana']})
        self.assertEqual(r['posts_lidos'], len(POSTS)); self.assertEqual(r['total_candidatos'], 3)
        self.assertEqual(r['candidatos'][0]['video_url'], 'https://cdn.test/drfulano4.mp4')
        self.assertEqual(r['regua']['multiplo_minimo'], 2.0)
        erro, msg = chamar('ranquear_organico_instagram', {'coleta_ids': ['RUNINSTA']}, conta=OUTRA)
        self.assertTrue(erro); self.assertIn('Coleta não pertence a este acesso', msg)

    def test_coleta_rodando_responde_aguardando(self):
        self._coletar('RUNINSTA2')
        r = ok(self, 'ranquear_organico_instagram', {'coleta_ids': ['RUNINSTA2']})
        self.assertEqual(r['estado'], 'aguardando'); self.assertEqual(r['pendentes'][0]['estado'], 'RUNNING')


class InicioDoVideo(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.pasta = Path(tempfile.mkdtemp(prefix='organico-video-'))
        cls.video = cls.pasta / 'reel.mp4'
        subprocess.run(['ffmpeg', '-v', 'error', '-y', '-f', 'lavfi', '-i', 'color=c=red:s=64x64:r=5', '-f', 'lavfi', '-i', 'sine=f=440:r=16000',
                        '-t', '40', '-c:v', 'libx264', '-preset', 'ultrafast', '-pix_fmt', 'yuv420p', '-c:a', 'aac', '-b:a', '32k', str(cls.video)], check=True, timeout=120)
        cls.antes_post = dict(apoio.ROTAS_POST); cls.audios = []
        def audio(caminho, q, corpo):
            cls.audios.append(corpo)
            segs = [{'start': 0.0, 'end': 2.0, 'text': ' If you are over 40,'}, {'start': 2.0, 'end': 4.5, 'text': ' things in the bedroom change.'},
                    {'start': 4.5, 'end': 7.0, 'text': ' Here is why.'}, {'start': 7.0, 'end': 9.0, 'text': ' Quarto trecho.'}]
            return {'text': ' '.join(s['text'] for s in segs), 'segments': segs, 'language': 'en', 'duration': 20}, 200, 'application/json'
        apoio.ROTAS_POST['/api/v1/audio/transcriptions'] = audio
        ferramentas_vsl._url_publica = lambda url: None  # o vídeo de teste é um arquivo local; a trava de rede privada tem teste próprio

    @classmethod
    def tearDownClass(cls):
        apoio.ROTAS_POST.clear(); apoio.ROTAS_POST.update(cls.antes_post)
        ferramentas_vsl._url_publica = URL_PUBLICA_DE_VERDADE

    def test_so_o_comeco_tres_trechos_e_os_quadros(self):
        r = ok(self, 'inicio_do_video', {'videos': [{'video_url': str(self.video), 'post_url': 'https://www.instagram.com/reel/x/', 'perfil': 'drfulano'}], 'idioma': 'en'})
        v, = r['videos']
        self.assertNotIn('erro', v)
        self.assertEqual([t['texto'] for t in v['fala']], ['If you are over 40,', 'things in the bedroom change.', 'Here is why.'])
        self.assertEqual([q['tempo'] for q in v['quadros']], [0.0, 2.0, 4.5])
        self.assertEqual(v['quadros'][1]['como_ver']['ferramenta'], 'ver_quadros_video')
        clipe = Path(apoio.DADOS) / CONTA / EXECUCAO / 'media' / v['inicio_ref'].split('/')[-1]
        dur = float(subprocess.run(['ffprobe', '-v', 'error', '-show_entries', 'format=duration', '-of', 'csv=p=0', str(clipe)], capture_output=True, text=True).stdout)
        self.assertLessEqual(dur, 21, 'só o começo: não baixou o vídeo inteiro (40 s)')
        self.assertEqual(self.audios[-1]['language'], 'en')
        # A mesma chamada reaproveita, sem transcrever de novo.
        n = len(self.audios)
        r2 = ok(self, 'inicio_do_video', {'videos': [{'video_url': str(self.video)}], 'idioma': 'en'})
        self.assertTrue(r2['videos'][0]['reaproveitado']); self.assertEqual(len(self.audios), n)

    def test_um_video_que_falha_nao_derruba_os_outros(self):
        r = ok(self, 'inicio_do_video', {'videos': [{'video_url': str(self.pasta / 'nao-existe.mp4')}, {'video_url': str(self.video)}], 'idioma': 'en'})
        self.assertIn('erro', r['videos'][0]); self.assertNotIn('erro', r['videos'][1]); self.assertEqual(r['com_erro'], 1)

    def test_recusa_rede_privada(self):
        ferramentas_vsl._url_publica = URL_PUBLICA_DE_VERDADE
        try:
            r = ok(self, 'inicio_do_video', {'videos': [{'video_url': 'http://127.0.0.1:9/v.mp4'}]})
            self.assertIn('Rede privada', r['videos'][0]['erro'])
        finally:
            ferramentas_vsl._url_publica = lambda url: None


if __name__ == '__main__':
    unittest.main()
