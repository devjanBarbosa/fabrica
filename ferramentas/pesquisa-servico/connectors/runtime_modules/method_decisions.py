"""Cross-field checks for current public-selection and mechanism deliveries.

Checks consistency of submitted data, not truth of sources or editorial quality.
Older schema versions retain their original behavior.
"""

def _fail(message):
    raise ValueError('Decisão metodológica inconsistente: ' + message)


def validate_method_decisions(skill_id, result):
    if skill_id == 'encontrar-qualificar-campanhas' and result.get('schema_version') == 1:
        _validate_campaign_catalog(result)
        return
    if skill_id == 'extrair-informacoes-vsl' and result.get('schema_version') == 1:
        _validate_vsl_links(result)
        return
    if skill_id == 'pesquisar-e-consolidar-avatar' and result.get('schema_version') == 3:
        _validate_avatar_links(result)
        decision = result['decisao_publico']
        clusters = {c['chave'] for c in result['clusters']}
        campaigns = {c['campanha_id'] for c in result['campanhas']}
        mapping = result['mapa_vsl_clusters']
        for row in mapping:
            if row['campanha_id'] not in campaigns or not set(row['clusters']) <= clusters:
                _fail('mapa VSL-clusters referencia campanha ou cluster ausente.')
        if decision['status'] == 'definida':
            selected = set(decision['clusters'])
            if not selected <= clusters:
                _fail('público escolhido referencia cluster ausente.')
            if decision['origem'] == 'delegada':
                priority = [r for r in mapping if r['papel_na_decisao'] == 'prioritaria']
                covered = {c for r in priority for c in r['clusters']}
                references = {r['campanha_id'] for r in priority}
                if not priority or selected != covered or not references <= set(decision['referencias']):
                    _fail('seleção delegada deve preservar os clusters das VSLs prioritárias e referenciá-las.')
                qualified = {c['campanha_id'] for c in result['campanhas'] if c['qualificacao'] in
                             ('escala_documentada', 'escala_informada_usuario', 'qualificada_por_sinais')}
                if not references <= qualified:
                    _fail('seleção delegada definida requer VSLs prioritárias comercialmente qualificadas.')
        return
    if skill_id != 'mecanismo' or result.get('schema_version') != 2:
        return
    proposals = result['propostas']
    by_id = {p['id']: p for p in proposals}
    if len(by_id) != len(proposals):
        _fail('IDs de propostas duplicados.')
    for p in proposals:
        for pole in ('mp', 'ms'):
            values = [c[pole]['ponto'] for c in p['criterios'].values()]
            total = None if None in values else sum(values)
            if p['score_' + pole] != total:
                _fail(f"{p['id']}: nota {pole} não corresponde aos sete critérios (pendência mantém total null).")
        if result['publico']['tipo_desejo'] == 'resolucao' and not p['tipo_tese'].startswith('causa_raiz'):
            _fail(f"{p['id']}: desejo de resolução requer base Causa Raiz.")
        # mecanismo 1.4.0 (1.0.50): a cadeia declara a base. Realização pode usar o Mecanismo do Problema
        # (R-OPPORTUNITYMECHANISM-03): com a cadeia na base problema, causa_raiz é aceito. Sem cadeia (1.3.0), a regra antiga continua.
        base = p['cadeia'].get('base') if isinstance(p.get('cadeia'), dict) else None
        realizacao_pelo_problema = base == 'problema' and p['tipo_tese'].startswith('causa_raiz')
        if result['publico']['tipo_desejo'] == 'realizacao' and not p['tipo_tese'].startswith('nova_oportunidade') and not realizacao_pelo_problema:
            _fail(f"{p['id']}: desejo de realização requer base Nova Oportunidade (ou a cadeia com base problema).")
    for comparison in result['comparacao']:
        ids = set(comparison['propostas'])
        if not ids <= by_id.keys() or (comparison['preferida'] and comparison['preferida'] not in ids):
            _fail('comparação aponta para proposta ausente ou preferida fora do par/grupo.')
    for f in result['funcoes_exploradas']:
        if not set(f['propostas']) <= by_id.keys():
            _fail('função explorada aponta para proposta ausente.')
    recommended = result['recomendacao']['proposta_id']
    chosen = result['decisao']['proposta_id']
    for label, pid in [('recomendação', recommended), ('escolha', chosen)]:
        if pid is not None and pid not in by_id:
            _fail(f'{label} aponta para proposta ausente.')
    if recommended is not None:
        p = by_id[recommended]
        scores = [p['score_mp'], p['score_ms']]
        if p['situacao'] != 'candidata' or None in scores or max(scores) < 4:
            _fail('recomendação exige candidata com notas completas e pelo menos um polo consistente; dois polos fracos precisam desenvolver.')


def _validate_campaign_catalog(result):
    """Validate references and stated eligibility, not unobserved sales or facts."""
    sources = {row['chave'] for row in result.get('fontes', [])}
    if len(sources) != len(result.get('fontes', [])):
        _fail('catálogo: fontes com chaves duplicadas.')
    campaigns = result.get('campanhas', [])
    if len({row['chave'] for row in campaigns}) != len(campaigns):
        _fail('catálogo: campanhas com chaves duplicadas.')

    def source(key):
        if key not in sources:
            _fail(f'catálogo: fonte {key!r} não existe na ficha.')

    def references(node):
        if isinstance(node, dict):
            # Local source keys are explicit in these schema fields. Keep
            # free-form strings in raw variant metadata out of this traversal.
            for key in node.get('fontes', []):
                source(key)
            if {'fonte', 'localizador', 'verbatim', 'nota'} <= node.keys():
                source(node['fonte'])
            for key, child in node.items():
                if key not in ('fontes', 'dados', 'vinculos_coleta'):
                    references(child)
        elif isinstance(node, list):
            for child in node:
                references(child)

    for key, child in result.items():
        if key not in ('fontes', 'vinculos_coleta'):
            references(child)
    counts = dict.fromkeys(('passado', 'recente', 'atual', 'nao_classificado'), 0)
    for campaign in campaigns:
        label = campaign['chave']
        counts[campaign['temporalidade']['categoria']] += 1
        construction = campaign['construcao']
        if campaign['qualificacao']['categoria'] in ('Escalado', 'Potencialmente Escalado', 'Sem Performance Confirmada'):
            duration = construction['duracao_segundos']
            if (construction['cta'] != 'compra_oculta'
                    or construction['long_form'] != 'longa'
                    or construction['player'] not in ('vturb_converteai', 'wistia', 'vidalytics')
                    or construction['percurso'] == 'nao_identificado'
                    or duration is None or duration < 900):
                _fail(f'{label}: elegibilidade incompleta ou incompatível; corrigir a ficha ou manter Pendente/Rejeitado.')
        names = campaign.get('nomes_chicletes', [])
        poles = [row['mecanismo'] for row in names]
        if len(poles) != len(set(poles)) or sum(row['principal'] is True for row in names) > 1:
            _fail(f'{label}: no máximo um nome por mecanismo e um nome principal.')
    for period, total in result.get('composicao_temporal', {}).items():
        if total is not None and total != counts[period]:
            _fail(f'catálogo: composição {period} não corresponde às campanhas da ficha.')


def _validate_avatar_links(result):
    """Check explicitly documented local IDs, leaving descriptive strings intact."""
    tables = {}
    for name in ('fontes', 'achados', 'falas', 'campanhas', 'clusters', 'ocorrencias',
                 'nichos_primos', 'pontos_de_contato', 'relacoes_vida_problema'):
        key = 'campanha_id' if name == 'campanhas' else 'chave'
        rows = result.get(name, [])
        tables[name] = {row[key]: row for row in rows}
        if len(tables[name]) != len(rows):
            _fail(f'{name}: chaves locais duplicadas.')

    def ref(value, table, label):
        if value is not None and value not in tables[table]:
            _fail(f'{label}: referência {value!r} não existe em {table}.')

    def refs(values, table, label):
        for value in values:
            ref(value, table, label)

    for name in ('achados', 'campanhas', 'clusters', 'nichos_primos',
                 'pontos_de_contato', 'relacoes_vida_problema'):
        for row in tables[name].values():
            refs(row['fontes'], 'fontes', name)
    for row in result.get('compatibilidades', []):
        refs(row['clusters'], 'clusters', 'compatibilidade')
        refs(row['fontes'], 'fontes', 'compatibilidade')
    for name in ('achados', 'clusters'):
        for row in tables[name].values():
            refs(row['verbatims'], 'falas', name)
    for row in tables['falas'].values():
        ref(row['fonte'], 'fontes', 'fala')
    for row in tables['ocorrencias'].values():
        ref(row['achado'], 'achados', 'ocorrência')
        ref(row['fonte'], 'fontes', 'ocorrência')
        ref(row['campanha_id'], 'campanhas', 'ocorrência')
    for row in result.get('evolucao', []):
        ref(row['achado'], 'achados', 'evolução')
        refs(row['ocorrencias'], 'ocorrencias', 'evolução')
    for row in result.get('cobertura', []):
        refs(row['fontes_consultadas'], 'fontes', 'cobertura')
    for row in result.get('alteracoes_propostas', []):
        refs(row['fontes'], 'fontes', 'alteração proposta')
    avatar = result.get('avatar')
    if avatar:
        refs(avatar['fontes_da_base'], 'fontes', 'base do avatar')
    fronts = set()
    for row in result.get('vida_cotidiana', []):
        if row['frente'] in fronts:
            _fail('vida cotidiana: frente duplicada.')
        fronts.add(row['frente'])
        refs(row['achados'], 'achados', 'vida cotidiana')
    for row in tables['relacoes_vida_problema'].values():
        refs(row['achados_vida'], 'achados', 'relação vida-problema')
        refs(row['achados_problema_desejo'], 'achados', 'relação vida-problema')
    mapped = [row['campanha_id'] for row in result.get('mapa_vsl_clusters', [])]
    if len(mapped) != len(set(mapped)):
        _fail('mapa VSL-clusters: campanha duplicada; reunir seus clusters na mesma entrada.')


def _validate_vsl_links(result):
    """Validate local relationships; this does not verify external sources or claims."""
    def index(rows, label):
        keyed = {row['chave']: row for row in rows}
        if len(keyed) != len(rows):
            _fail(f'{label}: chaves locais duplicadas.')
        return keyed

    tables = {name: index(result.get(name, []), name) for name in
              ('fontes','blocos','mecanismos','nomes_chiclete','loops','personagens','historias','conceitos','fascinations','audiovisual')}
    thesis = result.get('tese') or {}
    for name in ('premissas','argumentos','pontos_logicos'):
        tables[name] = index(thesis.get(name, []), name)

    def reference(value, table, label):
        if value is not None and value not in tables[table]:
            _fail(f'{label}: referência {value!r} não existe em {table}.')

    def references(values, table, label):
        for value in values:
            reference(value, table, label)

    orders=[block['ordem'] for block in tables['blocos'].values()]
    if len(orders) != len(set(orders)):
        _fail('blocos: ordem duplicada.')
    for name in tables['nomes_chiclete'].values():
        reference(name['mecanismo_chave'], 'mecanismos', 'nome chiclete')
        if tables['mecanismos'][name['mecanismo_chave']]['tipo'] == 'funcao':
            _fail('nome chiclete se refere ao mecanismo do problema ou da solução, não à função.')
    for loop in tables['loops'].values():
        reference(loop.get('mecanismo_chave'), 'mecanismos', 'loop')
        reference(loop.get('nome_chiclete_chave'), 'nomes_chiclete', 'loop')
    for story in tables['historias'].values():
        references(story['blocos_chaves'], 'blocos', 'história')
        references(story['personagens_chaves'], 'personagens', 'história')
    if result.get('product_build_up'):
        references(result['product_build_up']['blocos_chaves'], 'blocos', 'product build-up')
    for argument in tables['argumentos'].values():
        references(argument['premissas_chaves'], 'premissas', 'argumento')
        references(argument['mecanismos_chaves'], 'mecanismos', 'argumento')
    for point in tables['pontos_logicos'].values():
        references(point['argumentos_chaves'], 'argumentos', 'ponto lógico')
    for item in result.get('cobertura', []) + result.get('pendencias', []) + result.get('secoes', []):
        references(item['fontes'], 'fontes', 'cobertura/seção/pendência')
    transcript = result.get('transcricao_segmentada')
    if transcript:
        reference(transcript['fonte'], 'fontes', 'transcrição')
        for segment in transcript['segmentos']:
            reference(segment['fonte'], 'fontes', 'segmento')
            reference(segment['bloco_chave'], 'blocos', 'segmento')
    for item in result.get('construcoes_reutilizaveis', []):
        for source in item['fontes']:
            reference(source['fonte_chave'], 'fontes', 'construção reutilizável')

    def citations(node):
        if isinstance(node, dict):
            if {'fonte','localizador','verbatim','nota'} <= node.keys():
                reference(node['fonte'], 'fontes', 'citação')
            for child in node.values():
                citations(child)
        elif isinstance(node, list):
            for child in node:
                citations(child)
    citations(result)
