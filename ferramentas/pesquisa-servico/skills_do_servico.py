"""As skills do método no serviço de pesquisa (Etapa B): monta a pasta que o catálogo (core.catalog) e o ler_arquivo servem.

A fonte é fabrica/skills/ do ScaleBrain, onde a fase 1 da migração copiou as skills de pesquisa do DerickAI (cada uma com o
ORIGEM.md dela). A montagem faz o mesmo que a instalação das skills de fábrica na máquina (src/skills.ts, installSkillFromDir):
copia a pasta da skill e, se o SKILL.md cita "_comum/", põe dentro dela uma cópia de fabrica/skills/_comum. Assim o caminho que a
skill cita (references/…, metodo/…, _comum/metodo/…) é o mesmo na máquina e no serviço.

De fabrica/skills/ entram só os pacotes do método do DerickAI, os que têm manifest.json (as skills do laboratório o Brain carrega pelo
ScaleBrain).

Correções de 30/11 (docs/referencia/correcoes-pesquisa.md, item 4): entram também as outras skills que o DerickAI serve hoje, copiadas
como estão para metodo-derickai/skills/ (testes/metodo_derickai.py), no mesmo caminho do DerickAI (skills/<id>/<versão>/… e as pastas
pessoal-* oficiais). Uma skill de fabrica/skills/ tem precedência sobre a do DerickAI com o mesmo id: a do DerickAI nem é copiada.
A lista das de fabrica fica em skills/.fabrica.json, para o catálogo (core.catalog) saber quais são.

No Dockerfile: python skills_do_servico.py /tmp/skills /app /app/metodo-derickai/skills   →   /app/skills/...
Nos testes: montar(<repo>/fabrica/skills, <pasta temporária>, <serviço>/metodo-derickai/skills) e PESQUISA_SKILLS_RAIZ=<pasta temporária>.
"""
import json
import shutil
import sys
from pathlib import Path

FORA = shutil.ignore_patterns('.DS_Store', '__MACOSX', '__pycache__')
DERICKAI = Path(__file__).resolve().parent / 'metodo-derickai' / 'skills'


def _id(pasta):
    try:
        return json.loads((pasta / 'manifest.json').read_text(encoding='utf-8')).get('id') or pasta.name
    except (OSError, ValueError):
        return pasta.name


def montar(fonte, raiz, derickai=DERICKAI):
    fonte, destino = Path(fonte), Path(raiz) / 'skills'
    comum = fonte / '_comum'
    destino.mkdir(parents=True, exist_ok=True)
    feitas = []
    for pasta in sorted(p for p in fonte.iterdir() if p.is_dir() and p.name != '_comum'):
        if not (pasta / 'SKILL.md').is_file() or not (pasta / 'manifest.json').is_file():
            continue
        alvo = destino / pasta.name
        shutil.rmtree(alvo, ignore_errors=True)
        shutil.copytree(pasta, alvo, ignore=FORA)
        if comum.is_dir() and '_comum/' in (pasta / 'SKILL.md').read_text(encoding='utf-8'):
            shutil.copytree(comum, alvo / '_comum', ignore=FORA)
        feitas.append(_id(pasta))
    (destino / '.fabrica.json').write_text(json.dumps(sorted(feitas)), encoding='utf-8')
    # As outras skills do DerickAI, no caminho de lá (skills/<id>/<versão>/, skills/pessoal-*/). A de mesmo id de fabrica fica de fora.
    derickai = Path(derickai) if derickai else None
    outras = []
    if derickai and derickai.is_dir():
        for pasta in sorted(p for p in derickai.iterdir() if p.is_dir()):
            if pasta.name in feitas:
                continue
            shutil.copytree(pasta, destino / pasta.name, ignore=FORA, dirs_exist_ok=True)
            outras.append(pasta.name)
    return feitas + outras


if __name__ == '__main__':
    print('skills do método:', ', '.join(montar(sys.argv[1], sys.argv[2], sys.argv[3] if len(sys.argv) > 3 else DERICKAI)))
