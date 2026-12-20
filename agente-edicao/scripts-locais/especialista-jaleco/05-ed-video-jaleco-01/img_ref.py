"""Gera imagem no KieAI (nano-banana-pro por padrão) com referências LOCAIS (sobe cada uma com nome único).
Uso: img_ref.py <saida.png> <prompt.txt> <ref1> [<ref2> ...] [--n 2] [--modelo nano-banana-pro] [--ar 9:16]
"""
import sys, json, uuid, urllib.request
from pathlib import Path
from concurrent.futures import ThreadPoolExecutor
sys.path.insert(0, '/Users/derickcarneiro/Documents/good-herb/ads/agente-edicao/scripts/legado')
from kie import _load_key, run_task, download
a = sys.argv[1:]
def opt(k, d):
    if k in a:
        i = a.index(k); v = a[i + 1]; del a[i:i + 2]; return v
    return d
n, modelo, ar = int(opt('--n', '2')), opt('--modelo', 'nano-banana-pro'), opt('--ar', '9:16')
saida, prompt, refs = Path(a[0]), Path(a[1]).read_text(), [Path(x) for x in a[2:]]
def sobe(f):
    nome = f"j05-{uuid.uuid4().hex[:8]}-{f.name}"; lim = '----j05' + uuid.uuid4().hex
    ct = 'image/png' if f.suffix == '.png' else 'image/jpeg'
    corpo = b''.join([f'--{lim}\r\nContent-Disposition: form-data; name="uploadPath"\r\n\r\nbatch4/j05\r\n'.encode(),
        f'--{lim}\r\nContent-Disposition: form-data; name="fileName"\r\n\r\n{nome}\r\n'.encode(),
        f'--{lim}\r\nContent-Disposition: form-data; name="file"; filename="{nome}"\r\nContent-Type: {ct}\r\n\r\n'.encode(), f.read_bytes(), f'\r\n--{lim}--\r\n'.encode()])
    r = urllib.request.Request('https://kieai.redpandaai.co/api/file-stream-upload', data=corpo, method='POST',
        headers={'Authorization': f'Bearer {_load_key()}', 'Content-Type': f'multipart/form-data; boundary={lim}'})
    return json.loads(urllib.request.urlopen(r, timeout=180).read())['data']['downloadUrl']
urls = [sobe(r) for r in refs]
def inp():
    if modelo == 'nano-banana-pro':
        return {'prompt': prompt, 'image_input': urls, 'aspect_ratio': ar, 'resolution': '2K', 'output_format': 'png'}
    if modelo == 'google/nano-banana-edit':
        return {'prompt': prompt, 'image_urls': urls, 'output_format': 'png', 'image_size': ar}
    if modelo == 'seedream/4.5-edit':
        return {'prompt': prompt, 'image_urls': urls, 'aspect_ratio': ar, 'quality': 'high'}
    if modelo == 'gpt-image/1.5-image-to-image':
        return {'prompt': prompt, 'input_urls': urls, 'aspect_ratio': '2:3', 'quality': 'high'}
    raise SystemExit('modelo?')
def um(k):
    try:
        r = run_task(modelo, inp(), poll=5, timeout=900)
        u = (r.get('result') or {}).get('resultUrls', [None])[0]
        alvo = saida if n == 1 else saida.with_name(f"{saida.stem}-{'abcdefgh'[k]}{saida.suffix}")
        download(u, alvo); return f'ok {alvo}'
    except Exception as e:
        return f'ERRO {k}: {str(e)[:300]}'
with ThreadPoolExecutor(n) as ex:
    for m in ex.map(um, range(n)): print(m, flush=True)
