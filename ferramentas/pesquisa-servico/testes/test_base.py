"""Testes das ferramentas de base, do repertório e das outras (Etapa B), sem gastar nada.

- As de base (skills, arquivos, documentos, método) com a guarda da skill, inclusive a leitura feita com o Read na máquina (/leitura).
- Os documentos de volta ao central (/docs e /docs/<id>, que a máquina pede pelo central).
- O repertório: o central é de mentira (POST /api/pesquisa/repertorio, com o repertório da conta num dicionário).
- gerar_imagem pela OpenRouter de mentira; medir_escrita e vocabulario_do_nicho.

Rodar (de fabrica/ferramentas/pesquisa-servico):
  python -m unittest testes.test_base -v
"""
import base64
import hashlib
import json
import os
import sys
import unittest
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
import apoio  # noqa: E402
from apoio import CONTA, DADOS, EXECUCAO, OUTRA, PEDIDOS, SKILLS_RAIZ, TOKEN, URL, cabecalhos, chamar, ok  # noqa: E402

import httpx  # noqa: E402

# ---------------------------------------------------------------- o central de mentira (o repertório da conta)
REPERTORIO = {}   # conta → {caminho: {…, conteudo}}
PEDIDOS_AO_CENTRAL = []


# O apoio passa só (caminho, parâmetros, corpo); a conta vem no cabeçalho, que guardamos pelo último pedido registrado.
_ultimo_cabecalho = {}
_Falso_do_POST = apoio.Falso.do_POST


def _do_post_com_cabecalho(self):
    _ultimo_cabecalho['conta'] = self.headers.get('x-scalebrain-conta'); _ultimo_cabecalho['autorizacao'] = self.headers.get('authorization')
    return _Falso_do_POST(self)
apoio.Falso.do_POST = _do_post_com_cabecalho


def _repertorio(caminho, q, corpo):
    if _ultimo_cabecalho.get('autorizacao') != f'Bearer {TOKEN}':
        return ({'erro': 'sem autorização'}, 401)
    rep = REPERTORIO.setdefault(_ultimo_cabecalho.get('conta'), {})
    op = corpo.get('op')
    if op == 'listar':
        return ({'arquivos': [{k: v for k, v in a.items() if k != 'conteudo'} for c, a in sorted(rep.items())
                              if c.startswith(corpo.get('prefixo') or '') and (not corpo.get('peca') or a['peca'] == corpo['peca'])]}, 200)
    if op == 'ler':
        return ({'arquivos': [rep[c] for c in corpo.get('caminhos', []) if c in rep]}, 200)
    if op == 'salvar':
        partes = corpo['caminho'].split('/')
        if len(partes) != 5:
            return ({'erro': 'O caminho tem cinco partes'}, 400)
        n, p, pe, it, arq = partes
        rep[corpo['caminho']] = {'caminho': corpo['caminho'], 'nicho': n, 'produto': p, 'peca': pe, 'item': it, 'arquivo': arq, 'tipo': 'text/markdown',
                                 'binario': 0, 'tamanho': len(corpo['texto']), 'fonte': corpo.get('fonte'), 'atualizado_em': 1764460800000, 'conteudo': corpo['texto']}
        return ({'ok': True, 'texto': f"Guardado no repertório: {corpo['caminho']}."}, 200)
    return ({'erro': 'op'}, 400)


apoio.ROTAS_POST['/api/pesquisa/repertorio'] = _repertorio
os.environ['PESQUISA_CENTRAL_URL'] = apoio.BASE_FALSA

# ---------------------------------------------------------------- a OpenRouter de mentira para a imagem (antes da rota do motor)
# Uma PNG de 1 pixel. O texto vai em duas partes só para a checagem de segredos não confundir com um token da Meta ("EAAA…").
PNG = base64.b64decode('iVBORw0KGgoAAAANSUhEUgAAAAEAAAAB' + 'CAYAAAAfFcSJAAAADUlEQVR42mP8z8BQDwAEhQGAhKmMIQAAAABJRU5ErkJggg==')


def _imagem(caminho, q, corpo):
    if not isinstance(corpo, dict) or corpo.get('modalities') != ['image', 'text']:
        return None  # é do motor da VSL (test_vsl)
    return ({'choices': [{'message': {'content': '', 'images': [{'image_url': {'url': 'data:image/png;base64,' + base64.b64encode(PNG).decode()}}]}}],
             'usage': {'cost': 0.04}}, 200)


apoio.ROTAS_POST = {'/api/v1/chat': _imagem, **apoio.ROTAS_POST}


EXTRAIR = 'extrair-informacoes-vsl'


def _ler_tudo(test, caminho, **kw):
    inicio = 0
    while inicio is not None:
        r = ok(test, 'ler_arquivo', {'caminho': caminho, 'inicio': inicio, 'limite': 45000}, **kw)
        inicio = r['proximo_inicio']


class Skills(unittest.TestCase):
    def test_listar_skills_com_o_formato_da_origem(self):
        import asyncio
        async def fn(s):
            return [json.loads(c.text) for c in (await s.call_tool('listar_skills', {})).content]
        r = asyncio.run(apoio._sessao(fn))  # a lista vem como um bloco por skill, como no DerickAI
        self.assertEqual(set(r[0]), {'id', 'id_original', 'nome', 'name', 'description', 'descricao', 'version', 'caminho', 'sha256', 'origem', 'recursos_do_metodo'})
        extrair = next(s for s in r if s['id'] == EXTRAIR)
        self.assertEqual((extrair['version'], extrair['caminho']), ('2.2.0', f'skills/{EXTRAIR}/SKILL.md'))

    def test_listar_skills_igual_ao_de_hoje_para_todas_as_skills(self):
        """Correções de 30/11 (item 4): a lista é a que o programa instalado do DerickAI devolve hoje (testes/catalogo-origem.json, gerado
        por testes/metodo_derickai.py instantaneo), na mesma ordem e com os mesmos campos. Nas 5 skills de fabrica/skills/ mudam só o
        caminho (skills/<id>/SKILL.md, sem a pasta da versão) e, nas 2 que a fase 1 mudou de propósito, o sha256 do SKILL.md."""
        import asyncio
        async def fn(s):
            return [json.loads(c.text) for c in (await s.call_tool('listar_skills', {})).content]
        r = asyncio.run(apoio._sessao(fn))
        hoje = json.loads((apoio.AQUI / 'catalogo-origem.json').read_text(encoding='utf-8'))
        self.assertEqual([s['id'] for s in r], [s['id'] for s in hoje], 'as mesmas skills, na mesma ordem')
        fabrica = set(json.loads((Path(SKILLS_RAIZ) / 'skills' / '.fabrica.json').read_text()))
        self.assertEqual(len(fabrica), 7)  # as 5 de pesquisa e as 2 de anúncio (escrever-anuncios, extrair-informacoes-anuncios)
        for servico, origem in zip(r, hoje):
            if servico['id'] in fabrica:
                self.assertEqual(servico['caminho'], f"skills/{servico['id']}/SKILL.md")
                self.assertEqual(origem['caminho'], f"skills/{servico['id']}/{origem['version']}/SKILL.md")
                if servico['sha256'] != origem['sha256']:
                    self.assertIn('mudou (seção 4)', (apoio.FABRICA_SKILLS / servico['id'] / 'ORIGEM.md').read_text(encoding='utf-8'))
                servico = {k: v for k, v in servico.items() if k not in ('caminho', 'sha256')}
                origem = {k: v for k, v in origem.items() if k not in ('caminho', 'sha256')}
            self.assertEqual(servico, origem, origem['id'])

    def test_carregar_skill_do_derickai_que_nao_e_de_pesquisa(self):
        """Uma skill que não é de pesquisa (o briefing) carrega como no DerickAI: o mesmo caminho, o texto e os recursos de lá, e a guarda
        exige as mesmas leituras."""
        hoje = {s['id']: s for s in json.loads((apoio.AQUI / 'catalogo-origem.json').read_text(encoding='utf-8'))}
        r = ok(self, 'carregar_skill_v2', {'skill_id': 'briefing-vsl', 'escopo': 'briefing', 'recursos_necessarios': []}, execucao='exec-briefing')
        self.assertEqual((r['version'], r['caminho'], r['sha256']), (hoje['briefing-vsl']['version'], hoje['briefing-vsl']['caminho'], hoje['briefing-vsl']['sha256']))
        cache = Path.home() / 'Documents' / 'DerickAI-Founders' / 'client'
        if (cache / r['caminho']).is_file():
            self.assertEqual(r['conteudo'], (cache / r['caminho']).read_text(encoding='utf-8'))
            for x in r['recursos']:
                self.assertEqual(x['sha256'], hashlib.sha256((cache / x['caminho']).read_bytes()).hexdigest(), x['caminho'])
        self.assertIn('SKILL.md', r['protocolo_verificacao']['leituras_obrigatorias'])
        lido = ok(self, 'ler_arquivo', {'caminho': r['recursos'][0]['caminho']}, execucao='exec-briefing')
        self.assertTrue(lido['texto'])
        # A de fabrica/skills/ tem precedência sobre a do DerickAI com o mesmo id (que nem é copiada).
        self.assertFalse((Path(SKILLS_RAIZ) / 'skills' / EXTRAIR / '2.2.0').exists())

    def test_carregar_ler_e_salvar_com_a_guarda(self):
        ex = 'exec-guarda'
        r = ok(self, 'carregar_skill_v2', {'skill_id': EXTRAIR, 'escopo': 'transcrever a VSL', 'recursos_necessarios': []}, execucao=ex)
        self.assertEqual(set(r) - {'id', 'id_original', 'nome', 'name', 'description', 'descricao', 'version', 'caminho', 'sha256', 'origem'},
                         {'protocolo_verificacao', 'conteudo', 'recursos', 'observacao'})
        obrigatorias = r['protocolo_verificacao']['leituras_obrigatorias']
        self.assertIn('SKILL.md', obrigatorias)
        self.assertTrue(any(x['caminho'] == f'skills/{EXTRAIR}/_comum/metodo/conceitos/026-culture.md' for x in r['recursos']), 'o _comum entra na skill que o cita')
        # Sem as leituras, a conclusão é recusada (a guarda do DerickAI); o parcial passa.
        erro, msg = chamar('salvar_artefato', {'nome_arquivo': 'ficha.md', 'conteudo': '# Ficha', 'estado': 'concluido', 'skill_id': EXTRAIR}, execucao=ex)
        faltam = [x for x in obrigatorias if x != 'SKILL.md']
        if faltam:
            self.assertTrue(erro); self.assertIn('Leituras integrais pendentes', msg)
        ok(self, 'salvar_artefato', {'nome_arquivo': 'ficha.md', 'conteudo': '# Ficha parcial', 'estado': 'parcial', 'skill_id': EXTRAIR}, execucao=ex)
        # Uma leitura feita com o Read na máquina conta (o gancho manda pelo central), com o mesmo texto; outro texto não conta.
        pasta = Path(SKILLS_RAIZ) / 'skills' / EXTRAIR
        if faltam:
            primeiro = faltam[0]; texto = (pasta / primeiro).read_text(encoding='utf-8')
            h = {**cabecalhos(execucao=ex), 'content-type': 'application/json'}
            errado = httpx.post(f'{URL}/leitura', headers=h, json={'skill_id': EXTRAIR, 'caminho': primeiro, 'sha256': 'x' * 64, 'trechos': [[0, len(texto)]]}).json()
            self.assertFalse(errado['anotada'])
            certo = httpx.post(f'{URL}/leitura', headers=h, json={'skill_id': EXTRAIR, 'caminho': primeiro, 'sha256': hashlib.sha256(texto.encode()).hexdigest(), 'trechos': [[0, len(texto)]]}).json()
            self.assertEqual((certo['anotada'], certo['completo']), (True, True))
            self.assertEqual(httpx.post(f'{URL}/leitura', json={}, headers={'content-type': 'application/json'}).status_code, 401)
            for rel in faltam[1:]:
                _ler_tudo(self, f'skills/{EXTRAIR}/{rel}', execucao=ex)
        d = ok(self, 'salvar_artefato', {'nome_arquivo': 'ficha.md', 'conteudo': '# Ficha completa', 'estado': 'concluido', 'skill_id': EXTRAIR}, execucao=ex)
        self.assertTrue(d['salvo']); self.assertEqual(d['versao'], 2); self.assertEqual(d['conversa_id'], ex)
        # A guarda é da conversa: outra execução começa sem a skill carregada.
        erro, msg = chamar('salvar_artefato', {'nome_arquivo': 'x.md', 'conteudo': 'x', 'estado': 'concluido', 'skill_id': EXTRAIR}, execucao='exec-outra')
        self.assertTrue(erro); self.assertIn('carregar_skill_v2', msg)
        # E continua depois de o serviço "reiniciar" (a guarda volta do disco).
        import guarda
        guarda._GUARDAS.clear()
        ok(self, 'salvar_artefato', {'nome_arquivo': 'ficha.md', 'conteudo': '# Ficha completa v3', 'estado': 'concluido', 'skill_id': EXTRAIR}, execucao=ex)

    def test_ler_arquivo_so_o_autorizado(self):
        r = ok(self, 'ler_arquivo', {'caminho': f'skills/{EXTRAIR}/SKILL.md', 'limite': 1000})
        self.assertEqual(set(r), {'caminho', 'texto', 'inicio', 'fim', 'total', 'completo', 'proximo_inicio'})
        erro, msg = chamar('ler_arquivo', {'caminho': '../../../etc/passwd'})
        self.assertTrue(erro); self.assertIn('Arquivo fora do contexto', msg)
        erro, _ = chamar('ler_arquivo', {'caminho': 'servidor.py'})
        self.assertTrue(erro)


class Metodo(unittest.TestCase):
    def test_indice_e_peca_em_partes_como_o_servidor(self):
        indice = ok(self, 'consultar_metodo')
        self.assertEqual(set(indice), {'versao', 'indice'}); self.assertEqual(indice['versao'], '5e8dba1551b0-f2b5502e')
        nomes = [x['peca'] for x in indice['indice']]
        self.assertIn('conceitos/026-culture', nomes)
        partidas = json.loads((apoio.SERVICO / 'metodo-derickai' / 'metodo' / 'indice.json').read_text(encoding='utf-8'))['pecas']
        parte = next(x for x in partidas if x.get('partes'))
        inteira = parte['peca_inteira']
        p1 = ok(self, 'consultar_metodo', {'peca': inteira})
        self.assertEqual((p1['parte'], p1['partes']), (1, parte['partes'])); self.assertIn('Faltam', p1['partes_lidas'])
        for x in [y for y in partidas if y.get('peca_inteira') == inteira]:
            r = ok(self, 'consultar_metodo', {'peca': f"{inteira}~{x['parte']}"})
            self.assertEqual(hashlib.sha256(r['texto'].encode()).hexdigest(), x['sha256'], 'a parte é a da origem')
        # Em lote: as partes em ordem, até ~45 mil caracteres; o que passa volta em faltam, para pedir de novo.
        lote = ok(self, 'consultar_metodo', {'pecas': [inteira, 'conceitos/026-culture']})
        entregues = [x['peca'] for x in lote['pecas']]
        self.assertEqual(entregues[0], f'{inteira}#1'); self.assertLessEqual(lote['total_caracteres'], 45000)
        self.assertEqual(len(entregues) + len(lote.get('faltam', [])), parte['partes'] + 1)
        erro, msg = chamar('consultar_metodo', {'peca': 'nao/existe'})
        self.assertTrue(erro); self.assertIn('não encontrada', msg); self.assertNotIn('HTTP 404', msg)

    def test_indice_igual_ao_de_hoje_e_todas_as_pecas(self):
        """Correções de 30/11 (item 4): o índice é o que o consultar_metodo devolve hoje (testes/metodo-indice-origem.json, do servidor do
        DerickAI), com as 192 peças, e cada peça vem com o texto que o servidor serve (o sha256 de cada arquivo baixado)."""
        indice = ok(self, 'consultar_metodo')
        self.assertEqual(indice, json.loads((apoio.AQUI / 'metodo-indice-origem.json').read_text(encoding='utf-8')))
        self.assertEqual(len(indice['indice']), 192)
        copia = {x['peca']: x for x in json.loads((apoio.SERVICO / 'metodo-derickai' / 'metodo' / 'indice.json').read_text(encoding='utf-8'))['pecas']}
        for x in indice['indice']:
            r = ok(self, 'consultar_metodo', {'peca': x['peca'].replace('#', '~')})
            self.assertEqual(r['peca'], x['peca'])
            self.assertEqual(hashlib.sha256(r['texto'].encode()).hexdigest(), copia[x['peca']]['sha256'], x['peca'])
        # As 73 partes que a fase 1 copiou para fabrica/skills/ têm o mesmo texto aqui.
        for x in json.loads((apoio.AQUI / 'metodo-indice-fase1.json').read_text(encoding='utf-8'))['pecas']:
            self.assertEqual(copia[x['peca']]['sha256'], x['sha256'], x['peca'])


class Documentos(unittest.TestCase):
    def test_salvar_editar_listar_e_buscar(self):
        ex = 'exec-docs'
        d = ok(self, 'salvar_artefato', {'nome_arquivo': 'Plano da Pesquisa.md', 'conteudo': 'linha um\nlinha dois\n', 'estado': 'parcial'}, execucao=ex)
        self.assertEqual(d['arquivo'], 'plano-da-pesquisa.md'); self.assertEqual(d['url'], f"/#/conversa/{ex}/doc/chat-{ex}/plano-da-pesquisa.md")
        e = ok(self, 'editar_artefato', {'documento_id': d['id'], 'trocas': [{'de': 'linha dois', 'para': 'linha 2'}]}, execucao=ex)
        self.assertEqual(set(e), {'documento_id', 'versao', 'trocas_feitas', 'caracteres'}); self.assertEqual(e['versao'], 2)
        erro, msg = chamar('editar_artefato', {'documento_id': d['id'], 'trocas': [{'de': 'não tem', 'para': 'x'}]}, execucao=ex)
        self.assertTrue(erro); self.assertIn('0 vez', msg)
        lst = ok(self, 'listar_arquivos', {}, execucao=ex)
        self.assertEqual([x['arquivo'] for x in lst['documentos']], ['plano-da-pesquisa.md'])
        t = ok(self, 'atualizar_tarefa', {'etapa': 'plano', 'feito': 'x', 'proximo_passo': 'y'}, execucao=ex)
        self.assertEqual(set(t), {'etapa', 'feito', 'proximo_passo', 'aguardando_aprovacao', 'atualizado_em'})
        m = ok(self, 'salvar_memoria', {'fato': 'o usuário prefere X'}, execucao=ex)
        # Como na máquina do ScaleBrain (DEMO_PID=""): sem projeto no método, a memória fica na conversa (correções de 30/11, T1).
        self.assertEqual((m['escopo'], m['projeto_id']), ('conversa', None))
        # buscar_artefatos: as outras conversas da mesma conta, nunca as de outra conta.
        cat = ok(self, 'buscar_artefatos', {'pedido_do_usuario': 'o plano', 'inicio': 0}, execucao='exec-outra-busca')
        self.assertIn(d['id'], [x['id'] for x in cat['documentos']])
        texto = ok(self, 'buscar_artefatos', {'pedido_do_usuario': 'o plano', 'documento_id': d['id']}, execucao='exec-outra-busca')
        self.assertEqual(texto['texto'], 'linha um\nlinha 2\n')
        alheio = ok(self, 'buscar_artefatos', {'pedido_do_usuario': 'o plano'}, conta=OUTRA)
        self.assertNotIn(d['id'], [x['id'] for x in alheio['documentos']])

    def test_os_documentos_voltam_pelo_central(self):
        ex = 'exec-volta'
        d = ok(self, 'salvar_artefato', {'nome_arquivo': 'ficha-1.md', 'conteudo': '# Ficha 1\n', 'estado': 'parcial'}, execucao=ex)
        lst = httpx.get(f'{URL}/docs', headers=cabecalhos(execucao=ex)).json()['documentos']
        self.assertEqual([(x['id'], x['arquivo'], x['pid'], x['conversa_id'], x['version']) for x in lst], [(d['id'], 'ficha-1.md', f'chat-{ex}', ex, 1)])
        t = httpx.get(f"{URL}/docs/{d['id']}", headers=cabecalhos(execucao=ex)).json()
        self.assertEqual((t['texto'], t['sha256']), ('# Ficha 1\n', hashlib.sha256(b'# Ficha 1\n').hexdigest()))
        # Só a execução e a conta donas veem; sem token, nada.
        self.assertEqual(httpx.get(f'{URL}/docs', headers=cabecalhos(execucao='exec-alheia')).json()['documentos'], [])
        self.assertEqual(httpx.get(f"{URL}/docs/{d['id']}", headers=cabecalhos(execucao=ex, conta=OUTRA)).status_code, 404)
        self.assertEqual(httpx.get(f'{URL}/docs', headers={'x-scalebrain-conta': CONTA, 'x-scalebrain-execucao': ex}).status_code, 401)
        self.assertEqual(httpx.get(f'{URL}/docs/..%2F..%2Fx', headers=cabecalhos(execucao=ex)).status_code, 404)


class Repertorio(unittest.TestCase):
    def setUp(self):
        REPERTORIO.clear()

    def test_cada_anuncio_transcrito_vira_um_item_da_peca_ads(self):
        """Derick, 30/11 (plano da trilha de anúncios de VSL, pergunta 2): cada anúncio dissecado fica legível no repertório, na peça
        ads, ao lado da VSL do funil, com a transcrição, a ficha e a fonte (o link da biblioteca); o vídeo não vai."""
        ex = 'exec-ads'
        anuncios = [{'ad_archive_id': '123456789', 'page_name': 'Dr. Fulano', 'ad_library_url': 'https://www.facebook.com/ads/library/?id=123456789',
                     'primary_text': 'Assista ao vídeo', 'video': 'https://video.test/a.mp4', 'transcricao': 'Se você tem mais de 40…',
                     'dissecacao_markdown': '# Ficha do anúncio\nGancho: …'},
                    {'ad_archive_id': '987', 'page_name': 'Só coletado', 'video': 'https://video.test/b.mp4'}]
        f = ok(self, 'anexar_funil', {'nome': 'Neuro X', 'url': 'https://funil.test/pagina', 'nicho': 'neuropatia', 'anuncios': anuncios}, execucao=ex)
        ads = 'neuropatia/neuro-x/ads/123456789'
        self.assertEqual(sorted(k for k in REPERTORIO[CONTA] if '/ads/' in k), sorted([f'{ads}/fonte.md', f'{ads}/ficha.md', f'{ads}/transcricao.md']))
        self.assertEqual(REPERTORIO[CONTA][f'{ads}/transcricao.md']['conteudo'], 'Se você tem mais de 40…')
        fonte = REPERTORIO[CONTA][f'{ads}/fonte.md']['conteudo']
        self.assertIn('https://www.facebook.com/ads/library/?id=123456789', fonte); self.assertIn('não é a fala', fonte)
        self.assertNotIn('video.test', fonte)
        self.assertEqual(f['sincronizacao_privada']['resultado']['anuncios'], [f'{ads}/fonte.md', f'{ads}/transcricao.md', f'{ads}/ficha.md'])

    def test_anexar_consultar_ler_exportar_e_corrigir_no_repertorio_da_conta(self):
        ex = 'exec-rep'
        ficha = '# 01 - Venda do Conteúdo\n' + ('Texto da ficha. ' * 400) + '\n# 02 - Venda da Confiança\nmais texto 1.500 reais\n'
        f = ok(self, 'anexar_funil', {'nome': 'WeDrop', 'url': 'https://funil.test/pagina', 'nicho': 'renda extra', 'dissecacao_markdown': ficha}, execucao=ex)
        self.assertTrue({'id', 'nome', 'pendencias', 'indexacao_completa', 'sincronizacao_privada', 'escolha_repertorio_pendente', 'lista_anuncios'} <= set(f))
        self.assertFalse(f['indexacao_completa']); self.assertIn('Transcrição organizada pendente', f['pendencias'])
        self.assertEqual(f['sincronizacao_privada']['estado'], 'concluido')
        base = f"renda-extra/wedrop/vsl/{f['id']}"
        self.assertEqual(sorted(REPERTORIO[CONTA]), sorted(f'{base}/{n}' for n in ('ficha.md', 'fonte.md', 'funil.json')))
        self.assertEqual(REPERTORIO[CONTA][f'{base}/ficha.md']['conteudo'], ficha)
        s = ok(self, 'consultar_sincronizacao_pessoal', {'job_id': f['sincronizacao_privada']['id']}, execucao=ex)
        self.assertEqual(s['estado'], 'concluido')
        # Uma VSL guardada pelo ScaleBrain (salvar_no_repertorio) também aparece, com o caminho do item como id.
        for nome, texto in (('transcricao.md', 'Olá, eu sou a Ana. Custa 97 reais.'), ('ficha.md', '# Ficha\nok')):
            _repertorio('/api/pesquisa/repertorio', {}, {'op': 'salvar', 'caminho': f'renda-extra/metodo-y/vsl/vsl-1/{nome}', 'texto': texto})
        # (o salvar acima usa o último cabeçalho, que é o da conta de teste)
        c = ok(self, 'consultar_repertorio', {}, execucao='exec-rep-2')
        # Sem escopo, a origem ia ao global do DerickAI: aqui vai ao pessoal e diz com clareza que o global ainda não está disponível.
        self.assertEqual(set(c), {'itens', 'proximo', 'origem', 'repertorio_global', 'aviso'}); self.assertEqual(c['origem'], 'pessoal')
        self.assertEqual(c['repertorio_global'], 'indisponivel'); self.assertIn('repertório global do DerickAI', c['aviso'])
        self.assertIn('ainda não está disponível', c['aviso'])
        # Com escopo=pessoal, a resposta é a da origem, sem o aviso.
        self.assertEqual(set(ok(self, 'consultar_repertorio', {'escopo': 'pessoal'}, execucao='exec-rep-2')), {'itens', 'proximo', 'origem'})
        ids = {x['id']: x for x in c['itens']}
        self.assertIn(f['id'], ids); self.assertIn('renda-extra/metodo-y/vsl/vsl-1', ids)
        self.assertTrue(ids['renda-extra/metodo-y/vsl/vsl-1']['indexacao_completa'])
        # Outra execução lê o funil salvo noutra (antes, o computador tinha um repertório só).
        lido = ok(self, 'ler_do_repertorio', {'funil_id': f['id']}, execucao='exec-rep-2')
        self.assertEqual(lido['secoes']['dissecacao']['chars_total'], len(ficha)); self.assertTrue(lido['dissecacao_markdown']['omitido'])
        sec = ok(self, 'ler_secao_repertorio', {'funil_id': f['id'], 'secao': 'dissecacao', 'inicio': 0, 'limite': 100}, execucao='exec-rep-2')
        self.assertEqual(set(sec), {'id', 'secao', 'texto', 'chars_total', 'proximo', 'origem'}); self.assertEqual(sec['proximo'], 100)
        nativo = ok(self, 'ler_secao_repertorio', {'funil_id': 'renda-extra/metodo-y/vsl/vsl-1', 'secao': 'transcricao'}, execucao='exec-rep-2')
        self.assertIn('97 reais', nativo['texto'])
        exp = ok(self, 'exportar_secao_repertorio', {'funil_id': f['id'], 'secao': 'dissecacao'}, execucao='exec-rep-2')
        self.assertEqual(set(exp), {'documento', 'fonte', 'nova_analise', 'orientacao'}); self.assertEqual(exp['fonte']['sha256_fonte'], hashlib.sha256(ficha.encode()).hexdigest())
        rv = ok(self, 'revisar_transcricao', {'funil_id': f['id'], 'termos': []}, execucao=ex)
        self.assertEqual(set(rv), {'candidatos', 'total', 'alterado'})
        prev = ok(self, 'corrigir_transcricao', {'funil_id': f['id'], 'substituicoes': [{'de': 'x', 'para': 'y'}]}, execucao=ex)
        self.assertEqual(set(prev), {'previa', 'ocorrencias', 'salvo'})
        # Outra conta não vê o repertório desta.
        self.assertEqual(ok(self, 'consultar_repertorio', {}, conta=OUTRA)['itens'], [])
        self.assertTrue(all(c.get('op') for c in PEDIDOS_AO_CENTRAL))

    def test_o_que_nao_tem_equivalente_responde_com_clareza(self):
        g = ok(self, 'publicar_funil_global', {'funil_id': 'abc'})
        self.assertEqual(g['estado'], 'indisponivel'); self.assertIn('repertório global do DerickAI não está no ScaleBrain', g['erro'])
        erro, msg = chamar('consultar_publicacao_global', {'job_id': 'x'}); self.assertTrue(erro); self.assertIn('não está no ScaleBrain', msg)
        erro, msg = chamar('consultar_repertorio', {'escopo': 'global'}); self.assertTrue(erro); self.assertIn('global', msg)
        self.assertIn('erro', ok(self, 'ler_do_repertorio', {'funil_id': 'g-123'}))
        self.assertIn('catálogo de anúncios do DerickAI', ok(self, 'buscar_catalogo_anuncios', {'consulta': 'x'})['erro'])
        self.assertIn('catálogo de anúncios do DerickAI', ok(self, 'detalhar_item_catalogo', {'id_item': 'x'})['erro'])
        erro, msg = chamar('anexar_funil', {'nome': 'x', 'escopo': 'global'}); self.assertTrue(erro); self.assertIn('global ainda não está ativo', msg)

    def test_sem_o_endereco_do_central_a_ferramenta_explica(self):
        antes = os.environ.pop('PESQUISA_CENTRAL_URL')
        try:
            erro, msg = chamar('consultar_repertorio', {})
            self.assertTrue(erro); self.assertIn('PESQUISA_CENTRAL_URL', msg)
        finally:
            os.environ['PESQUISA_CENTRAL_URL'] = antes


class Outras(unittest.TestCase):
    def test_gerar_imagem_pela_xai_como_a_origem(self):
        """Correções de 30/11: com a XAI_API_KEY no serviço, o mesmo pedido da origem (gateway/research.py, op imagem) e a mesma resposta,
        sem aviso; a mídia fica na conversa e sai pelo /midias e /midia/<arquivo> (o caminho de volta à máquina)."""
        PEDIDOS.clear()
        apoio.ROTAS_POST['/v1/images/generations'] = lambda caminho, q, corpo: ({'data': [{'b64_json': base64.b64encode(PNG).decode()}]}, 200, 'application/json')
        os.environ.update(XAI_API_KEY='chave-xai-do-servico', PESQUISA_SERVICO_XAI_BASE=apoio.BASE_FALSA)
        try:
            r = ok(self, 'gerar_imagem', {'prompt': 'um frasco azul', 'rotulo': 'Frasco', 'proporcao': '2:3'}, execucao='exec-img-xai')
        finally:
            del os.environ['XAI_API_KEY']; del os.environ['PESQUISA_SERVICO_XAI_BASE']; apoio.ROTAS_POST.pop('/v1/images/generations')
        self.assertEqual(set(r), {'salvo', 'tipo', 'media_url', 'url', 'mime', 'markdown', 'artefato', 'orientacao'}, 'as chaves da origem, sem aviso')
        (_, _, autorizacao, corpo), = [p for p in PEDIDOS if p[0] == '/v1/images/generations']
        self.assertEqual(autorizacao, 'Bearer chave-xai-do-servico')
        self.assertEqual(corpo, {'model': 'grok-imagine-image-2.0', 'prompt': 'um frasco azul', 'n': 1, 'aspect_ratio': '2:3', 'response_format': 'b64_json'})
        self.assertFalse([p for p in PEDIDOS if p[0] == '/api/v1/chat/completions'], 'não vai à OpenRouter')
        arquivo = r['media_url'].split('/')[-1]
        h = cabecalhos(execucao='exec-img-xai')
        lista = httpx.get(f'{URL}/midias', headers=h).json()['midias']
        self.assertEqual([m['arquivo'] for m in lista], [arquivo])
        self.assertEqual(lista[0]['sha256'], hashlib.sha256(PNG).hexdigest())
        b = httpx.get(f'{URL}/midia/{arquivo}', headers=h)
        self.assertEqual((b.status_code, b.content, b.headers['content-type']), (200, PNG, 'image/png'))
        self.assertEqual(httpx.get(f'{URL}/midia/{arquivo}', headers=cabecalhos(execucao='outra-exec')).status_code, 404, 'só da execução')
        self.assertEqual(httpx.get(f'{URL}/midia/{arquivo}', headers=cabecalhos(execucao='exec-img-xai', conta=OUTRA)).status_code, 404, 'só da conta')
        self.assertEqual(httpx.get(f'{URL}/midia/..%2Fdocuments', headers=h).status_code, 404)
        self.assertEqual(httpx.get(f'{URL}/midia/{arquivo}').status_code, 401)
        # o documento de mídia continua fora da lista de documentos (que vira entrega da trilha), como antes
        self.assertFalse([d for d in httpx.get(f'{URL}/docs', headers=h).json()['documentos'] if d.get('arquivo') == arquivo])

    def test_gerar_imagem_sem_a_chave_da_xai_vai_pela_openrouter_e_avisa(self):
        PEDIDOS.clear()
        self.assertFalse(os.environ.get('XAI_API_KEY'))
        r = ok(self, 'gerar_imagem', {'prompt': 'um frasco azul', 'rotulo': 'Frasco', 'proporcao': '9:16'}, execucao='exec-img')
        self.assertTrue({'salvo', 'tipo', 'media_url', 'url', 'mime', 'markdown', 'artefato', 'orientacao'} <= set(r))
        self.assertEqual((r['custo_usd'], r['mime'], r['modelo']), (0.04, 'image/png', 'openai/gpt-5.4-image-2'))
        self.assertIn('XAI_API_KEY', r['aviso']); self.assertIn('grok-imagine-image-2.0', r['aviso'])
        (_, _, autorizacao, corpo), = [p for p in PEDIDOS if p[0] == '/api/v1/chat/completions']
        self.assertEqual(autorizacao, 'Bearer chave-openrouter-do-servico'); self.assertEqual(corpo['image_config'], {'aspect_ratio': '9:16'})
        self.assertEqual((Path(DADOS) / CONTA / 'exec-img' / 'media' / r['media_url'].split('/')[-1]).read_bytes(), PNG)
        erro, _ = chamar('gerar_imagem', {'prompt': 'x', 'proporcao': '4:5'}); self.assertTrue(erro)

    def test_medir_escrita_e_vocabulario(self):
        m = ok(self, 'medir_escrita', {'texto': 'Você sabia? Isso muda tudo. E é simples de fazer em casa.'})
        self.assertEqual(m['modo'], 'vsl-pt'); self.assertIn('texto_sha256', m)
        REPERTORIO.clear()
        _ultimo_cabecalho.update(conta=CONTA, autorizacao=f'Bearer {TOKEN}')
        _repertorio('/api/pesquisa/repertorio', {}, {'op': 'salvar', 'caminho': 'emagrecimento/x/vsl/v1/transcricao.md', 'texto': 'Esse chá queima gordura. O chá da manhã queima.'})
        v = ok(self, 'vocabulario_do_nicho', {'nicho': 'emagrecimento', 'termos': ['chá']})
        self.assertEqual(v['contagens'][0]['ocorrencias'] if 'contagens' in v else v, 2)
        self.assertIn('erro', ok(self, 'vocabulario_do_nicho', {'nicho': 'outro-nicho'}))


if __name__ == '__main__':
    unittest.main()
