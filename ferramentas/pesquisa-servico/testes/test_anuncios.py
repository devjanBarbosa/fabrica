"""Testes de videos_dos_anuncios (ferramentas_anuncios.py): um vídeo por criativo, a contagem e os dias no ar."""
import unittest
from datetime import datetime, timedelta, timezone

import apoio
from apoio import CONTA, OUTRA, chamar, ok

import ferramentas_anuncios as fa

AGORA = datetime(2026, 11, 30, tzinfo=timezone.utc)


def _ad(aid, page, colecao, n, dias, url='https://video.test/a.mp4?x=1', ativo=True, video=True):
    return {'ad_archive_id': aid, 'page_id': page, 'page_name': f'Operação {page}', 'is_active': ativo, 'collation_id': colecao,
            'collation_count': n, 'start_date': int((AGORA - timedelta(days=dias)).timestamp()),
            'snapshot': {'videos': [{'video_hd_url': url}] if video else [], 'link_url': 'https://www.oferta.com.br/vsl?utm=1',
                         'body': {'text': 'Assista ao vídeo'}}}


class VideosUnicos(unittest.TestCase):
    def test_um_video_por_criativo_com_a_contagem_e_os_dias(self):
        itens = [_ad('1', 'P1', 'C1', 20, 30), _ad('2', 'P1', 'C1', 20, 12), _ad('3', 'P1', 'C2', 1, 3, url='https://video.test/b.mp4'),
                 _ad('4', 'P2', None, None, 9, url='https://video.test/c.mp4?sig=1'), _ad('5', 'P2', None, None, 4, url='https://video.test/c.mp4?sig=2'),
                 _ad('6', 'P2', 'C9', 1, 9, ativo=False), _ad('7', 'P2', 'C8', 1, 9, video=False)]
        videos, ops = fa.videos_unicos(itens, AGORA)
        por = {v['video_id']: v for v in videos}
        self.assertEqual(por['C1']['anuncios_ativos'], 20); self.assertEqual(por['C1']['dias_no_ar'], 30)
        self.assertEqual(por['C1']['ad_ids'], ['1', '2']); self.assertEqual(por['C1']['funil'], 'oferta.com.br')
        sem_colecao = [v for v in videos if v['page_id'] == 'P2']
        self.assertEqual(len(sem_colecao), 1, 'o mesmo vídeo (o link sem a assinatura) é um criativo só')
        self.assertEqual(sem_colecao[0]['anuncios_ativos'], 2); self.assertEqual(sem_colecao[0]['dias_no_ar'], 9)
        self.assertEqual([v['video_id'] for v in videos][0], 'C1', 'o mais usado primeiro')
        o = {x['page_id']: x for x in ops}
        self.assertEqual((o['P1']['anuncios_ativos'], o['P1']['videos_unicos']), (3, 2))
        self.assertEqual((o['P2']['anuncios_ativos'], o['P2']['com_video'], o['P2']['videos_unicos']), (3, 2, 1))

    def test_pela_coleta_da_conta(self):
        r = ok(self, 'coletar_anuncios_meta', {'url': 'https://www.facebook.com/ads/library/?active_status=active&q=detox', 'pais': 'BR'})
        cid = r['coleta_id']
        v = ok(self, 'videos_dos_anuncios', {'coleta_ids': [cid]})
        self.assertGreaterEqual(v['anuncios_lidos'], 1); self.assertEqual(len(v['lista_baixar_midia']), v['total_videos'])
        self.assertEqual(v['lista_beat_video'][0]['video'], f"{v['videos'][0]['video_id']}/video.mp4")
        # As três listas também ficam como documentos da conversa, com o JSON exato (04/12: o modelo não regrava 900 mil caracteres).
        import json
        self.assertEqual(set(v['arquivos_json']), {'videos-unicos.json', 'baixar.json', 'beat-video-lista.json'})
        for alvo, esperado in (('videos-unicos.json', v['videos']), ('baixar.json', v['lista_baixar_midia']), ('beat-video-lista.json', v['lista_beat_video'])):
            ref = v['arquivos_json'][alvo]
            self.assertTrue(ref.endswith('.md'), 'a sincronização com a máquina só aceita .md')
            lido = ok(self, 'ler_arquivo', {'caminho': ref})
            self.assertTrue(lido['completo']); self.assertEqual(json.loads(lido['texto']), esperado)
        erro, msg = chamar('videos_dos_anuncios', {'coleta_ids': [cid]}, conta=OUTRA)
        self.assertTrue(erro); self.assertIn('Coleta não pertence a este acesso', msg)


if __name__ == '__main__':
    unittest.main()
