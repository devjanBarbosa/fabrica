"""Corrige o texto pequeno dos rótulos com edição no Nano Banana Pro (imagem gerada + fotos reais dos produtos).
Uso: corrigir_texto_rotulos.py B-mesa-a,C-caderno-a,...   -> trechos-imagens/<id>-rot.png"""
import json, sys, uuid, urllib.request
from pathlib import Path
from concurrent.futures import ThreadPoolExecutor
sys.path.insert(0, '/Users/derickcarneiro/Documents/good-herb/ads/agente-edicao/scripts/legado')
from kie import _load_key, run_task, download
P = Path(__file__).resolve().parents[1]; T = P / 'trechos-imagens'
cache = T / 'urls.json'; urls = json.loads(cache.read_text())
def sobe(f):
    if str(f) in urls: return urls[str(f)]
    nome = f"bsdep09-{uuid.uuid4().hex[:8]}-{f.name}"; lim = '----d9' + uuid.uuid4().hex
    tipo = 'image/png' if f.suffix == '.png' else 'image/jpeg'
    corpo = b''.join([f'--{lim}\r\nContent-Disposition: form-data; name="uploadPath"\r\n\r\nagente-edicao/imagens\r\n'.encode(),
        f'--{lim}\r\nContent-Disposition: form-data; name="fileName"\r\n\r\n{nome}\r\n'.encode(),
        f'--{lim}\r\nContent-Disposition: form-data; name="file"; filename="{nome}"\r\nContent-Type: {tipo}\r\n\r\n'.encode(), f.read_bytes(), f'\r\n--{lim}--\r\n'.encode()])
    r = urllib.request.Request('https://kieai.redpandaai.co/api/file-stream-upload', data=corpo, method='POST',
        headers={'Authorization': f'Bearer {_load_key()}', 'Content-Type': f'multipart/form-data; boundary={lim}'})
    u = json.loads(urllib.request.urlopen(r, timeout=180).read())['data']['downloadUrl']
    urls[str(f)] = u; cache.write_text(json.dumps(urls, indent=1)); return u
REF = Path('/Users/derickcarneiro/Documents/good-herb/ads/batch-4/para-edicao/_referencias-produto')
gh = sobe(REF / 'ref-goodherb-frasco.jpg'); cin = sobe(REF / 'ref-metabolae-ceylon.jpg')
PROMPT = ("Edit IMAGE 1 only. Fix only the small printed text on the white supplement bottle so it matches the GoodHerb bottle in IMAGE 2 exactly "
          "('1,200mg per serving', 'Nerve, Energy and Metabolic Support', '60 softgels', 'Dietary Supplement'), and fix only the small printed text on the "
          "Ceylon cinnamon pouch (if visible) so it matches the pouch in IMAGE 3 exactly ('7200mg Equivalent With MCT Oil Bioavailable', 'Gluten Free', 'GMO Free', "
          "'Lab Tested', 'High Potency', '30 SOFTGELS'). Keep everything else identical: same man, face, pose, hands, framing, lighting, objects and positions. "
          "Do not add any other text.")
def um(pid):
    f = T / f'{pid}.png'
    try:
        r = run_task('nano-banana-pro', {'prompt': PROMPT, 'image_input': [sobe(f), gh, cin], 'aspect_ratio': '9:16',
                     'resolution': '2K', 'output_format': 'png'}, poll=5, timeout=900)
        download(r['result']['resultUrls'][0], T / f'{pid}-rot.png'); return pid + ' ok'
    except Exception as e: return pid + ' ERRO ' + str(e)[:200]
with ThreadPoolExecutor(6) as ex:
    for m in ex.map(um, sys.argv[1].split(',')): print(m, flush=True)
