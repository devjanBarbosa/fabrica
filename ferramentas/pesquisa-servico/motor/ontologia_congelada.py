"""A cópia congelada dos 13 documentos de ontologia que a divisão em blocos (V3j) lê.

Os arquivos ficam em `gateway/motor/ontologia/` (mesmos caminhos relativos de `system/ontology/concepts/` do vault), com
`origem.json` (o commit do vault de onde vieram). O servidor não tem PyYAML: o que a V3j tira do YAML (a `definition` de cada
ficha e o documento que o revisor lê) é calculado uma vez, na cópia, e fica em `derivado.json`. O teste confere que o
`derivado.json` é exatamente o que o código da V3j produziria a partir dos `.md` congelados.

Atualizar a cópia: `.venv/bin/python scripts/exportar_metodo.py --ontologia-do-motor` (depois, rode os testes do motor).
"""
import json, re
from pathlib import Path

PASTA = Path(__file__).resolve().parent / 'ontologia'
DOCUMENTOS = ('06-vsl/001-vsl.md',) + tuple(f'03-copywriting/{n}.md' for n in (
    '016-cta', '017-lead', '018-microlead', '019-background-story', '020-emotional-story', '021-discovery-story',
    '022-marketing-thesis', '023-product-build-up', '024-big-offer', '025-close', '047-price', '056-qa'))
DOC_CAMPOS = ('label', 'aliases', 'definition', 'distinct_from', 'properties', 'rules', 'relations')
DOC_FORA = re.compile(r'^(Exemplo|Outras instâncias|Pendências)')  # exemplos do corpus e pendências não descrevem o conceito


def frontmatter_de_texto(t, yaml):
    m = re.match(r'^---\n(.*?)\n---\n', t, re.S)
    return yaml.safe_load(m.group(1)) if m else {}


def doc_de_texto(t, yaml, campos=DOC_CAMPOS):
    """Igual a `doc()` da V3j: os campos do YAML que descrevem o conceito e o corpo, sem as seções de exemplos e pendências.
    `campos` muda só quais campos do YAML entram (o exportador do método usa definition, properties e rules)."""
    _, fm, body = t.split('---', 2)
    y = yaml.safe_load(fm)
    y = {k: y[k] for k in campos if k in y}
    out, pula = [], None
    for l in body.strip().split('\n'):
        m = re.match(r'^(#+) (.*)', l)
        if m:
            n = len(m.group(1))
            if pula is not None and n <= pula:
                pula = None
            if pula is None and DOC_FORA.match(m.group(2)):
                pula = n
        if pula is None:
            out.append(l)
    corpo = re.sub(r'\[\[([^\]|\\]+)(?:\\?\|([^\]]+))?\]\]', lambda m: m.group(2) or m.group(1), '\n'.join(out)).strip()
    return yaml.safe_dump(y, allow_unicode=True, sort_keys=False, width=1000).strip() + '\n\n' + corpo


def gerar_derivado(pasta=PASTA):
    """Calcula o derivado a partir dos .md congelados (precisa do PyYAML; roda só na cópia e nos testes)."""
    import yaml
    out = {}
    for rel in DOCUMENTOS:
        t = (Path(pasta) / rel).read_text(encoding='utf-8')
        out[rel] = {'definition': frontmatter_de_texto(t, yaml)['definition'], 'doc': doc_de_texto(t, yaml)}
    return out


_CACHE = {}


def carregar():
    if 'd' not in _CACHE:
        _CACHE['d'] = json.loads((PASTA / 'derivado.json').read_text(encoding='utf-8'))
    return _CACHE['d']


def definicao(rel):
    return carregar()[rel]['definition']


def documento(rel):
    return carregar()[rel]['doc']


def origem():
    try:
        return json.loads((PASTA / 'origem.json').read_text(encoding='utf-8'))
    except (OSError, ValueError):
        return {}
