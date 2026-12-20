"""Structural checks for Skill06 v1.3+. These do not certify semantic correctness."""
import re

CORE = ['referencias/nucleo.md', 'referencias/checklist-fidelidade.md',
        'templates/ficha-anuncio.md', 'referencias/fontes-persistencia-e-recuperacao.md']
FULL = ['referencias/segmentacao-e-roteiro.md', 'referencias/estruturas-reutilizaveis.md',
        'referencias/formato-avatar-e-comunicacao.md', 'referencias/conceito-angulo-e-exclusoes.md']


def resources(result):
    paths = set(CORE)
    for sheet in result.get('fichas', []):
        if not isinstance(sheet, dict):
            continue
        if sheet.get('tipo_ficha') == 'integral':
            paths.update(FULL)
        else:
            # A recorte always uses the definitions, even when it only has observations.
            paths.update(FULL[2:])
            if sheet.get('blocos') or sheet.get('construcoes_internas'):
                paths.update(FULL[:2])
    return sorted(paths)


def normalized(text):
    return ' '.join(text.split())


def validate(result, markdown):
    """Call after JSON Schema validation. Keep historic schema 1 outputs untouched."""
    if result.get('schema_version') != 2:
        return
    delivery = result['tipo_entrega']
    complete = result['estado'] == 'completa_no_escopo'
    if complete and not result['fichas']:
        raise ValueError('Skill06: conclusão exige ao menos uma ficha no escopo.')
    document = normalized(re.sub(r'^\s*>\s?', '', markdown, flags=re.M))
    keys = set()
    for sheet in result['fichas']:
        if sheet['chave_local'] in keys:
            raise ValueError('Skill06: chave de ficha duplicada.')
        keys.add(sheet['chave_local'])
        if sheet['tipo_ficha'] != delivery:
            raise ValueError('Skill06: tipo_ficha não corresponde ao tipo_entrega; não substituir integral por recorte.')
        expected_state = 'referencia_a_copy_identica' if delivery == 'reuso' else 'completa_no_escopo'
        if complete and sheet.get('estado', expected_state) != expected_state:
            raise ValueError('Skill06: ficha parcial não permite concluir o conjunto.')
        mode = sheet['modalidade']
        if mode['visual'].startswith('disponivel') and not (mode['fonte_visual'] or '').strip():
            raise ValueError('Skill06: visual disponível exige referência à fonte visual.')
        if complete and mode['indexar_repertorio'] and mode['visual'] != 'disponivel_integral':
            raise ValueError('Skill06: anúncio destinado ao repertório exige visual integral; preserve parcial.')
        seen = set()
        for block in sheet.get('blocos', []):
            if block['nome'] in seen:
                raise ValueError('Skill06: bloco duplicado; reunir seus trechos na ordem.')
            seen.add(block['nome'])
            segments = block['microesqueleto_segmentos']
            for field in ('verbatim', 'microesqueleto'):
                joined = normalized(' '.join(s[field] for s in segments))
                if joined != normalized(block[field]):
                    raise ValueError(f"Skill06: {block['nome']} — cobertura integral de {field} divergente dos segmentos.")
            if normalized(block['microesqueleto']) not in document:
                raise ValueError(f"Skill06: microesqueleto integral de {block['nome']} ausente no Markdown; lista/núcleo não substitui o bloco.")

        if sheet['tipo_ficha'] == 'integral':
            absent = [b['nome'] for b in sheet['blocos_ausentes']]
            if len(absent) != len(set(absent)) or seen.intersection(absent) or seen.union(absent) != {'gancho', 'corpo', 'CTA'}:
                raise ValueError('Skill06: todos os blocos devem estar presentes ou ter ausência justificada, sem duplicações.')
