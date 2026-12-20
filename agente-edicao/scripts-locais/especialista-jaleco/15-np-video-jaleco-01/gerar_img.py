"""uso: gerar_img.py <saida.png> <prompt.txt> <ref1> [ref2 ...] [--n 2] [--ar 9:16]
Sobe as referências locais na KieAI e gera com nano-banana-pro (n versões em paralelo)."""
import sys, json, uuid, urllib.request
from pathlib import Path
from concurrent.futures import ThreadPoolExecutor
sys.path.insert(0, '/Users/derickcarneiro/Documents/good-herb/ads/agente-edicao/scripts/legado')
from kie import _load_key, run_task, download
a = sys.argv[1:]
def opt(k, d):
    if k in a:
        i = a.index(k); v = a[i+1]; del a[i:i+2]; return v
    return d
n = int(opt('--n', '2')); ar = opt('--ar', '9:16')
saida, prompt, refs = Path(a[0]), Path(a[1]).read_text(), [Path(x) for x in a[2:]]
def sobe(f):
    nome = f"np15-{uuid.uuid4().hex[:8]}-{f.name}"; lim = '----np' + uuid.uuid4().hex
    tipo = 'image/png' if f.suffix == '.png' else 'image/jpeg'
    corpo = b''.join([f'--{lim}\r\nContent-Disposition: form-data; name="uploadPath"\r\n\r\nbatch4/np15\r\n'.encode(),
        f'--{lim}\r\nContent-Disposition: form-data; name="fileName"\r\n\r\n{nome}\r\n'.encode(),
        f'--{lim}\r\nContent-Disposition: form-data; name="file"; filename="{nome}"\r\nContent-Type: {tipo}\r\n\r\n'.encode(), f.read_bytes(), f'\r\n--{lim}--\r\n'.encode()])
    r = urllib.request.Request('https://kieai.redpandaai.co/api/file-stream-upload', data=corpo, method='POST',
        headers={'Authorization': f'Bearer {_load_key()}', 'Content-Type': f'multipart/form-data; boundary={lim}'})
    return json.loads(urllib.request.urlopen(r, timeout=180).read())['data']['downloadUrl']
urls = [sobe(f) for f in refs]
print('refs', urls, flush=True)
def uma(k):
    try:
        r = run_task('nano-banana-pro', {'prompt': prompt, 'image_input': urls, 'aspect_ratio': ar, 'resolution': '2K', 'output_format': 'png'}, poll=5, timeout=900)
        alvo = saida.with_name(f"{saida.stem}-{'abcdef'[k]}.png")
        download(r['result']['resultUrls'][0], alvo)
        return f'ok {alvo}'
    except Exception as e:
        return f'ERRO {k}: {str(e)[:300]}'
with ThreadPoolExecutor(n) as ex:
    for m in ex.map(uma, range(n)): print(m, flush=True)
