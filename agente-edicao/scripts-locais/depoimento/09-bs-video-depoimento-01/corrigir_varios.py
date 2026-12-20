"""Aplica o corrigir_rotulo.py do agente a vários rótulos por trecho (frasco + pouch).
Uso: corrigir_varios.py <pasta> T1,T2,...   (campo "rotulos": [{"caixa":[x0,y0,x1,y1],"oclusao":"pele","min_ecc":0.75}])
O original fica em trechos-videos/originais/."""
import importlib.util, json, shutil, sys
from pathlib import Path
spec = importlib.util.spec_from_file_location('cr', '/Users/derickcarneiro/Documents/good-herb/ads/agente-edicao/scripts/corrigir_rotulo.py')
cr = importlib.util.module_from_spec(spec); spec.loader.exec_module(cr)
pasta = Path(sys.argv[1]).resolve(); so = set(sys.argv[2].split(','))
p = json.loads((pasta / 'planos.json').read_text())
orig = pasta / 'trechos-videos' / 'originais'; orig.mkdir(exist_ok=True)
for t in p['trechos']:
    if t['id'] not in so or not t.get('rotulos'): continue
    nome = f"T{int(t['id'][1:]):02d}"
    fonte = orig / f'{nome}.mp4'
    if not fonte.exists(): shutil.copy(pasta / 'trechos-videos' / f'{nome}.mp4', fonte)
    atual = fonte
    for k, r in enumerate(t['rotulos']):
        cr.OCLUSAO = r.get('oclusao', 'pele'); cr.MIN_ECC = r.get('min_ecc', 0.75); cr.RAZAO = r.get('razao', 1.1)
        cr.ESCALA = r.get('escala', [0.85, 1.2])
        saida = pasta / 'trechos-videos' / f'{nome}-r{k}.mp4'
        print(nome, k, cr.corrige(atual, pasta / t['imagem'], r['caixa'], saida), flush=True)
        if atual != fonte: atual.unlink()
        atual = saida
    shutil.move(atual, pasta / 'trechos-videos' / f'{nome}.mp4')
