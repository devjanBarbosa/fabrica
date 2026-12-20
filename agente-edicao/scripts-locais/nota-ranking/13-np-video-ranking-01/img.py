"""Gera imagens no KieAI (nano-banana-pro) com referências LOCAIS (sobe cada uma com nome único).
Uso: img.py <saida.png> <prompt.txt> <ref1> [ref2 ...] [--ar 9:16] [--n 2] [--modelo nano-banana-pro]
"""
import sys, json, uuid, urllib.request
from pathlib import Path
from concurrent.futures import ThreadPoolExecutor
sys.path.insert(0, '/Users/derickcarneiro/Documents/good-herb/ads/agente-edicao/scripts/legado')
from kie import _load_key, run_task, download, _req
a = sys.argv[1:]
def opt(n, d):
    if n in a:
        i = a.index(n); v = a[i + 1]; del a[i:i + 2]; return v
    return d
ar, n, modelo = opt('--ar', '9:16'), int(opt('--n', '1')), opt('--modelo', 'nano-banana-pro')
saida, prompt, refs = Path(a[0]), Path(a[1]).read_text(), [Path(x) for x in a[2:]]
CACHE = Path(__file__).parent / 'urls.json'
cache = json.loads(CACHE.read_text()) if CACHE.exists() else {}
def sobe(f):
    k = str(f.resolve())
    if k in cache: return cache[k]
    nome = f"np-ranking13-{uuid.uuid4().hex[:8]}-{f.name}"; lim = '----a13' + uuid.uuid4().hex
    tipo = 'image/png' if f.suffix == '.png' else 'image/jpeg'
    corpo = b''.join([f'--{lim}\r\nContent-Disposition: form-data; name="uploadPath"\r\n\r\nbatch4/np13\r\n'.encode(),
        f'--{lim}\r\nContent-Disposition: form-data; name="fileName"\r\n\r\n{nome}\r\n'.encode(),
        f'--{lim}\r\nContent-Disposition: form-data; name="file"; filename="{nome}"\r\nContent-Type: {tipo}\r\n\r\n'.encode(), f.read_bytes(), f'\r\n--{lim}--\r\n'.encode()])
    r = urllib.request.Request('https://kieai.redpandaai.co/api/file-stream-upload', data=corpo, method='POST',
        headers={'Authorization': f'Bearer {_load_key()}', 'Content-Type': f'multipart/form-data; boundary={lim}'})
    u = json.loads(urllib.request.urlopen(r, timeout=180).read())['data']['downloadUrl']
    cache[k] = u; CACHE.write_text(json.dumps(cache, indent=1)); return u
urls = [sobe(f) for f in refs]
def uma(k):
    try:
        if modelo == 'nano-banana-pro':
            inp = {'prompt': prompt, 'image_input': urls, 'aspect_ratio': ar, 'resolution': '2K', 'output_format': 'png'}
        elif modelo == 'seedream/4.5-edit':
            inp = {'prompt': prompt, 'image_urls': urls, 'aspect_ratio': ar, 'quality': 'high'}
        elif modelo == 'gpt-image/1.5-image-to-image':
            inp = {'prompt': prompt, 'input_urls': urls, 'aspect_ratio': '2:3' if ar == '9:16' else ar, 'quality': 'high'}
        elif modelo == 'flux-2/pro-image-to-image':
            inp = {'prompt': prompt, 'input_urls': urls, 'aspect_ratio': ar, 'resolution': '2K'}
        r = run_task(modelo, inp, poll=5, timeout=900)
        alvo = saida if n == 1 else saida.with_name(f"{saida.stem}-{'abcdefgh'[k]}{saida.suffix}")
        download(r['result']['resultUrls'][0], alvo); return f'ok {alvo}'
    except Exception as e:
        return f'ERRO {e}'
with ThreadPoolExecutor(n) as ex:
    for m in ex.map(uma, range(n)): print(m, flush=True)
