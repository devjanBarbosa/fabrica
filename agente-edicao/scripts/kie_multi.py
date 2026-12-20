"""uso: kie_multi.py <saida_base> <prompt_file> <ref_local> [--ar 1:1] [--jobs <arquivo>]
Sobe a referência na KieAI e tenta vários modelos com imagem de referência, em paralelo.
Grava <saida_base>-<modelo>.png para cada um que der certo."""
import sys, json, re, uuid, urllib.request
from pathlib import Path
from concurrent.futures import ThreadPoolExecutor
sys.path.insert(0, str(Path(__file__).parent / "legado"))
from kie import _load_key, run_task, download
a = sys.argv[1:]; ar = '1:1'
if '--ar' in a: i = a.index('--ar'); ar = a[i+1]; del a[i:i+2]
jobs = None
if '--jobs' in a: i = a.index('--jobs'); jobs = a[i+1]; del a[i:i+2]
base, prompt, ref = Path(a[0]), Path(a[1]).read_text(), Path(a[2])
def criativo(f):
    # ScaleBrain (28/11): o prefixo do upload é o nome da pasta do criativo (a <NN-slug> de para-edicao/ ou a <slug> de criativos/), para não misturar os uploads de um criativo com os de outro.
    partes = Path(f).resolve().parts
    for marca in ("para-edicao", "criativos"):
        if marca in partes[:-1]:
            i = len(partes) - 2 - partes[:-1][::-1].index(marca)
            if i + 1 < len(partes) - 1:
                return re.sub(r"[^a-z0-9-]+", "-", partes[i + 1].lower()).strip("-") or "criativo"
    return re.sub(r"[^a-z0-9-]+", "-", Path(f).resolve().parent.name.lower()).strip("-") or "criativo"
PASTA_KIE = criativo(base)
def sobe(f):
    nome = f"{PASTA_KIE}-{uuid.uuid4().hex[:8]}-{f.name}"; lim = '----b4' + uuid.uuid4().hex
    corpo = b''.join([f'--{lim}\r\nContent-Disposition: form-data; name="uploadPath"\r\n\r\n{PASTA_KIE}\r\n'.encode(),
        f'--{lim}\r\nContent-Disposition: form-data; name="fileName"\r\n\r\n{nome}\r\n'.encode(),
        f'--{lim}\r\nContent-Disposition: form-data; name="file"; filename="{nome}"\r\nContent-Type: image/jpeg\r\n\r\n'.encode(), f.read_bytes(), f'\r\n--{lim}--\r\n'.encode()])
    r = urllib.request.Request('https://kieai.redpandaai.co/api/file-stream-upload', data=corpo, method='POST',
        headers={'Authorization': f'Bearer {_load_key()}', 'Content-Type': f'multipart/form-data; boundary={lim}'})
    return json.loads(urllib.request.urlopen(r, timeout=180).read())['data']['downloadUrl']
url = sobe(ref); print('ref', url, flush=True)
SIZE = {'1:1': 'square_hd', '9:16': 'portrait_16_9', '4:5': 'portrait_4_3', '16:9': 'landscape_16_9'}
M = {
 'nano-banana-pro': {'prompt': prompt, 'image_input': [url], 'aspect_ratio': ar, 'resolution': '2K', 'output_format': 'png'},
 'google/nano-banana-edit': {'prompt': prompt, 'image_urls': [url], 'output_format': 'png', 'image_size': ar},
 'bytedance/seedream-v4-edit': {'prompt': prompt, 'image_urls': [url], 'image_size': SIZE.get(ar, 'square_hd'), 'image_resolution': '2K', 'max_images': 1},
 'seedream/4.5-edit': {'prompt': prompt, 'image_urls': [url], 'aspect_ratio': ar, 'quality': 'high'},
 'qwen/image-edit': {'prompt': prompt, 'image_url': url, 'image_size': SIZE.get(ar, 'square_hd'), 'output_format': 'png'},
 'flux-2/pro-image-to-image': {'prompt': prompt, 'input_urls': [url], 'aspect_ratio': ar, 'resolution': '2K'},
 'gpt-image/1.5-image-to-image': {'prompt': prompt, 'input_urls': [url], 'aspect_ratio': ar, 'quality': 'high'},
}
def um(item):
    m, inp = item
    try:
        out = base.with_name(f"{base.stem}-{m.replace('/', '_')}.png")
        r = run_task(m, inp, poll=5, timeout=600, jobs=jobs, nome=out.name)
        res = r.get('result') or {}
        u = (res.get('resultUrls') or [None])[0]
        if not u: return m, 'sem url: ' + str(res)[:150]
        download(u, out); return m, str(out)
    except Exception as e: return m, 'ERRO ' + str(e)[:220]
with ThreadPoolExecutor(len(M)) as ex:
    for m, r in ex.map(um, M.items()): print(m, '|', r, flush=True)
