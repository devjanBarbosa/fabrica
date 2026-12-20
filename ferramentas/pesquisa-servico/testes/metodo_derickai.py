"""Monta metodo-derickai/: as skills e as peças do método que o DerickAI serve hoje e que não estão em fabrica/skills/ (correções de
30/11, docs/referencia/correcoes-pesquisa.md, item 4). O serviço junta isso às 5 skills de pesquisa de fabrica/skills/ (que têm
precedência), para o listar_skills, o carregar_skill_v2 e o consultar_metodo responderem como hoje para todos os Brains.

Três passos, cada um rodado à parte (só quando o DerickAI mudar):

  skills       copia de <client>/skills/ (o cache das skills do programa instalado) a versão atual de cada skill do catálogo (a que o
               core.catalog() escolhe), menos as 5 de fabrica/skills/, e as 5 pastas "pessoal-*" que o DerickAI trata como oficiais
               (connectors/skill_origins.py: OFFICIAL_LEGACY_ROOTS), inteiras, como estão: o catálogo da origem lê todas elas, e é
               delas que vêm duas skills do catálogo e a ordem da lista. Confere cada arquivo: o sha256 do SKILL.md e de cada recurso
               é o que o manifest.json publicado pelo servidor declara (package_contract.verify_files, o mesmo da guarda), e a cópia
               é byte a byte igual ao cache. Grava metodo-derickai/skills/ e metodo-derickai/ORIGEM-skills.json.

  metodo       baixa do servidor do DerickAI (o mesmo GET /metodo do consultar_metodo do programa) o índice e as peças, e grava
               metodo-derickai/metodo/<arquivo> e metodo-derickai/metodo/indice.json. As 73 partes que a fase 1 já baixou e conferiu
               com o servidor (metodo-indice.json antigo, com o sha256 de cada parte) não são pedidas de novo: vêm da cópia do
               servidor de acesso (gateway/metodo/), conferidas por esse sha256. Assim a cota diária de leituras do método do
               membro (300 por dia) não é gasta à toa. Se o servidor responder 429, para e diz onde parou.
               Precisa do Python do DerickAI e roda de dentro da pasta client (a licença do programa instalado).

  instantaneo  grava testes/catalogo-origem.json (o que o listar_skills do programa instalado devolve hoje) e
               testes/metodo-indice-origem.json (o índice que o consultar_metodo devolve hoje, do servidor). O teste compara o
               serviço com esses dois arquivos.

Uso (de dentro de ~/Documents/DerickAI-Founders/client, com o Python dele):
  PY=$(/usr/bin/python3 -c "import json;print(json.load(open('runtime/python.json'))['path'])")
  $PY <serviço>/testes/metodo_derickai.py skills --client .
  $PY <serviço>/testes/metodo_derickai.py metodo --client . --gateway ~/Documents/DerickAI-Founders-Distribution-2.0.1-internacional/gateway/metodo
  $PY <serviço>/testes/metodo_derickai.py instantaneo --client .
"""
import argparse
import hashlib
import json
import shutil
import sys
from pathlib import Path

AQUI = Path(__file__).resolve().parent
SERVICO = AQUI.parent
DESTINO = SERVICO / 'metodo-derickai'
FABRICA = SERVICO.parents[1] / 'skills'
FORA = shutil.ignore_patterns('.DS_Store', '__MACOSX', '__pycache__')


def sha(b):
    return hashlib.sha256(b).hexdigest()


def ids_da_fabrica():
    """As skills do método que estão em fabrica/skills/ (as que têm manifest.json): essas têm precedência e não são copiadas."""
    return sorted(json.loads(p.read_text(encoding='utf-8')).get('id') or p.parent.name for p in FABRICA.glob('*/manifest.json'))


def _programa(client):
    client = Path(client).resolve()
    sys.path.insert(0, str(client))
    import core  # noqa: F401  o core do programa instalado (ROOT = client)
    return client, core


def arquivos(pasta):
    return sorted(p for p in Path(pasta).rglob('*') if p.is_file() and p.name != '.DS_Store' and '__pycache__' not in p.parts)


def copiar_skills(client):
    client, core = _programa(client)
    from package_contract import metadata, verify_files
    from connectors.skill_origins import OFFICIAL_LEGACY_ROOTS
    fabrica = set(ids_da_fabrica())
    catalogo = core.catalog()
    pastas = []
    for s in catalogo:
        if s['id'] in fabrica:
            continue
        partes = Path(s['caminho']).parts  # skills/<id>/<versão>/SKILL.md ou skills/pessoal-*/…/SKILL.md
        if partes[1] in OFFICIAL_LEGACY_ROOTS:
            continue  # entra inteira abaixo
        pastas.append(Path(*partes[:-1]))
    pastas += [Path('skills') / r for r in sorted(OFFICIAL_LEGACY_ROOTS) if (client / 'skills' / r).is_dir()]
    destino = DESTINO / 'skills'
    if destino.exists():
        shutil.rmtree(destino)
    registro, erros = [], []
    for rel in sorted(set(pastas)):
        origem, alvo = client / rel, DESTINO / rel
        shutil.copytree(origem, alvo, ignore=FORA)
        # Cada SKILL.md da pasta: o sha256 que o manifest.json publicado declara (procedimento e recursos), na cópia.
        for skill in sorted(alvo.rglob('SKILL.md')):
            try:
                _, manifest, _ = metadata(skill)
                verify_files(skill, manifest)
                if manifest.get('procedure', {}).get('sha256') and manifest['procedure']['sha256'] != sha(skill.read_bytes()):
                    raise ValueError('SKILL.md diferente do manifest')
                conferido = 'manifest' if manifest else 'sem manifest.json (o DerickAI também não confere)'
            except ValueError as e:
                erros.append(f'{skill.relative_to(DESTINO)}: {e}')
                conferido = f'ERRO: {e}'
            registro.append({'skill': str(skill.relative_to(DESTINO)), 'conferido': conferido})
        for f in arquivos(alvo):
            if sha(f.read_bytes()) != sha((origem / f.relative_to(alvo)).read_bytes()):
                erros.append(f'{f.relative_to(DESTINO)}: a cópia não é igual ao cache')
    copiados = {str(f.relative_to(DESTINO)): sha(f.read_bytes()) for f in arquivos(destino)}
    (DESTINO / 'ORIGEM-skills.json').write_text(json.dumps({
        'origem': str(client / 'skills'), 'versao_do_programa': json.loads((client / 'runtime' / 'version.json').read_text())['version'],
        'fora_por_estar_em_fabrica_skills': sorted(fabrica), 'pastas': [str(p) for p in sorted(set(pastas))], 'skills': registro,
        'arquivos': copiados}, ensure_ascii=False, indent=1) + '\n', encoding='utf-8')
    print(f'{len(set(pastas))} pastas, {len(copiados)} arquivos, {len(registro)} SKILL.md conferidos')
    for e in erros:
        print('ERRO', e)
    return not erros


def baixar_metodo(client, gateway):
    client, _ = _programa(client)
    from connectors import motor_client as motor
    gateway = Path(gateway).resolve()
    local = json.loads((gateway / 'indice.json').read_text(encoding='utf-8'))
    por_peca = {x['peca']: x for x in local['pecas']}
    ja_conferidas = {x['peca']: x['sha256'] for x in json.loads((SERVICO / 'testes' / 'metodo-indice-fase1.json').read_text(encoding='utf-8'))['pecas']}
    indice = motor.metodo('')
    if isinstance(indice, list):
        indice = {'indice': indice}
    nomes = [x['peca'] for x in indice['indice']]
    if indice.get('versao') != local.get('versao') or set(nomes) != set(por_peca):
        sys.exit(f"O índice do servidor ({indice.get('versao')}, {len(nomes)} peças) não é o da cópia local ({local.get('versao')}, {len(por_peca)}).")
    pasta = DESTINO / 'metodo'
    pasta.mkdir(parents=True, exist_ok=True)
    saida, baixadas, da_fase1 = [], 0, 0
    for x in indice['indice']:
        l = por_peca[x['peca']]
        alvo = pasta / l['arquivo']
        if x['peca'] in ja_conferidas:
            texto = (gateway / l['arquivo']).read_text(encoding='utf-8')
            if sha(texto.encode()) != ja_conferidas[x['peca']] or sha(texto.encode()) != l['sha256']:
                sys.exit(f"{x['peca']}: a cópia local não é a que a fase 1 conferiu com o servidor.")
            da_fase1 += 1
        elif alvo.is_file() and sha(alvo.read_bytes()) == l['sha256']:
            texto = alvo.read_text(encoding='utf-8')  # já baixada numa rodada anterior
            baixadas += 1
        else:
            try:
                d = motor.metodo(motor.nome_da_peca(x['peca']))
            except Exception as e:
                sys.exit(f"Parou em {x['peca']} ({len(saida)} de {len(nomes)}): {e}. Rode de novo depois; o que já veio fica.")
            texto = d['texto']
            if d.get('peca') != x['peca'] or sha(texto.encode()) != l['sha256']:
                sys.exit(f"{x['peca']}: o servidor devolveu um texto diferente da cópia local do servidor de acesso.")
            baixadas += 1
        alvo.parent.mkdir(parents=True, exist_ok=True)
        alvo.write_text(texto, encoding='utf-8')
        item = {'peca': x['peca'], 'descricao': x.get('descricao', ''), 'tamanho': x.get('tamanho', 0), 'arquivo': l['arquivo'],
                'sha256': sha(texto.encode())}
        if l.get('partes'):
            item.update(peca_inteira=l['peca_inteira'], parte=l['parte'], partes=l['partes'])
        saida.append(item)
    (pasta / 'indice.json').write_text(json.dumps({'versao': indice.get('versao'), 'pecas': saida}, ensure_ascii=False, indent=1) + '\n', encoding='utf-8')
    print(f'{len(saida)} peças: {baixadas} do servidor agora, {da_fase1} da fase 1 (já conferidas com o servidor)')


def instantaneo(client):
    client, core = _programa(client)
    from connectors import motor_client as motor
    lista = [{**{k: v for k, v in s.items() if k != 'manifest'}, 'recursos_do_metodo': [{'path': r.get('path'), 'required': r.get('required', False)} for r in s.get('manifest', {}).get('resources', []) if r.get('required') or r.get('on_unavailable') == 'block']} for s in core.catalog()]
    (AQUI / 'catalogo-origem.json').write_text(json.dumps(lista, ensure_ascii=False, indent=1) + '\n', encoding='utf-8')
    indice = motor.metodo('')
    (AQUI / 'metodo-indice-origem.json').write_text(json.dumps(indice, ensure_ascii=False, indent=1) + '\n', encoding='utf-8')
    print(f'{len(lista)} skills; {len(indice["indice"])} peças no índice')


if __name__ == '__main__':
    ap = argparse.ArgumentParser()
    ap.add_argument('passo', choices=('skills', 'metodo', 'instantaneo'))
    ap.add_argument('--client', required=True)
    ap.add_argument('--gateway')
    a = ap.parse_args()
    if a.passo == 'skills':
        sys.exit(0 if copiar_skills(a.client) else 1)
    if a.passo == 'metodo':
        baixar_metodo(a.client, a.gateway)
    else:
        instantaneo(a.client)
