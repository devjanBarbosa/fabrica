"""Gera as imagens iniciais dos trechos (poses) a partir do frame do gancho, no Nano Banana Pro (KieAI).
Uso: gerar_poses.py <ids separados por vírgula> [--n 2]"""
import json, sys, uuid, urllib.request
from pathlib import Path
from concurrent.futures import ThreadPoolExecutor
sys.path.insert(0, '/Users/derickcarneiro/Documents/good-herb/ads/agente-edicao/scripts/legado')
from kie import _load_key, run_task, download, _req
P = Path(__file__).resolve().parents[1]
args = sys.argv[1:]; n = 2
if '--n' in args: i = args.index('--n'); n = int(args[i+1]); del args[i:i+2]
ids = args[0].split(',')
cache = P / 'trechos-imagens' / 'urls.json'
urls = json.loads(cache.read_text()) if cache.exists() else {}
def sobe(f):
    if str(f) in urls: return urls[str(f)]
    nome = f"bsdep09-{uuid.uuid4().hex[:8]}-{f.name}"; lim = '----d9' + uuid.uuid4().hex
    corpo = b''.join([f'--{lim}\r\nContent-Disposition: form-data; name="uploadPath"\r\n\r\nagente-edicao/imagens\r\n'.encode(),
        f'--{lim}\r\nContent-Disposition: form-data; name="fileName"\r\n\r\n{nome}\r\n'.encode(),
        f'--{lim}\r\nContent-Disposition: form-data; name="file"; filename="{nome}"\r\nContent-Type: image/jpeg\r\n\r\n'.encode(), f.read_bytes(), f'\r\n--{lim}--\r\n'.encode()])
    r = urllib.request.Request('https://kieai.redpandaai.co/api/file-stream-upload', data=corpo, method='POST',
        headers={'Authorization': f'Bearer {_load_key()}', 'Content-Type': f'multipart/form-data; boundary={lim}'})
    u = json.loads(urllib.request.urlopen(r, timeout=180).read())['data']['downloadUrl']
    urls[str(f)] = u; cache.write_text(json.dumps(urls, indent=1)); return u
REF = Path('/Users/derickcarneiro/Documents/good-herb/ads/batch-4/para-edicao/_referencias-produto')
base = sobe(P / 'trechos-imagens' / 'gancho-principal-palma-canela-9x16.jpg')
gh = sobe(REF / 'ref-goodherb-frasco.jpg'); cin = sobe(REF / 'ref-metabolae-ceylon.jpg')
PRE = ("IMAGE 1 is the exact video frame to keep: the same 68-year-old man, same face, same gray stubble, same blue-gray work shirt over a white t-shirt, "
       "same black digital watch, same kitchen, same round wooden table, same camera position, framing and morning light. "
       "IMAGE 2 is the exact GoodHerb bottle (keep its label exactly). IMAGE 3 is the exact Ceylon cinnamon pouch (keep its label exactly; ignore the badges and background around it). "
       "Change only his pose and the objects on the table, as follows: ")
POS = (" Vertical smartphone selfie video still, phone propped on the table at face height, nothing between the camera and him, no phone or tripod visible. "
       "Realistic skin, anatomically correct hands with exactly five fingers each, exactly two hands, normal proportions. "
       "The bottle is a small supplement bottle that fits in one hand. No added text, captions, numbers, handwriting or watermark anywhere; "
       "the only printed text is the original labels of the bottle and the pouch.")
POSES = json.loads((P / 'scripts-locais' / 'poses.json').read_text())
def um(item):
    pid, k = item
    alvo = P / 'trechos-imagens' / f'{pid}-{"abcd"[k]}.png'
    try:
        r = run_task('nano-banana-pro', {'prompt': PRE + POSES[pid] + POS, 'image_input': [base, gh, cin],
                     'aspect_ratio': '9:16', 'resolution': '2K', 'output_format': 'png'}, poll=5, timeout=900)
        download(r['result']['resultUrls'][0], alvo); return f'{alvo.name} ok'
    except Exception as e: return f'{alvo.name} ERRO {str(e)[:200]}'
antes = _req('GET', '/chat/credit')['data']
with ThreadPoolExecutor(8) as ex:
    for m in ex.map(um, [(p, k) for p in ids for k in range(n)]): print(m, flush=True)
print('créditos KieAI gastos', antes - _req('GET', '/chat/credit')['data'])
