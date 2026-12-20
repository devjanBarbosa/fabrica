import sys, json, re, uuid, hashlib, urllib.request
from pathlib import Path
sys.path.insert(0, str(Path(__file__).parent / "legado"))
from kie import _load_key
CACHE = Path.cwd() / "coletas" / "urls-kie.json"  # ScaleBrain (28/11): o cache fica na pasta de trabalho; a cópia do método é só leitura
cache = json.loads(CACHE.read_text()) if CACHE.exists() else {}
def criativo(f):
    # ScaleBrain (28/11): o prefixo do upload é o nome da pasta do criativo (a <NN-slug> de para-edicao/ ou a <slug> de criativos/), para não misturar os uploads de um criativo com os de outro.
    partes = Path(f).resolve().parts
    for marca in ("para-edicao", "criativos"):
        if marca in partes[:-1]:
            i = len(partes) - 2 - partes[:-1][::-1].index(marca)
            if i + 1 < len(partes) - 1:
                return re.sub(r"[^a-z0-9-]+", "-", partes[i + 1].lower()).strip("-") or "criativo"
    return re.sub(r"[^a-z0-9-]+", "-", Path(f).resolve().parent.name.lower()).strip("-") or "criativo"
def sobe(f):
    # ScaleBrain (28/11): a chave do cache é o caminho mais o sha256 do arquivo, porque a skill grava a peça refeita com o mesmo nome; com a chave só pelo caminho, o kling animaria a URL da imagem reprovada.
    k = f"{f.resolve()}:{hashlib.sha256(f.read_bytes()).hexdigest()}"
    if k in cache: return cache[k]
    nome = f"{criativo(f)}-{uuid.uuid4().hex[:8]}-{f.name}"; lim = '----a13' + uuid.uuid4().hex
    tipo = 'image/png' if f.suffix == '.png' else 'image/jpeg'
    corpo = b''.join([f'--{lim}\r\nContent-Disposition: form-data; name="uploadPath"\r\n\r\nbatch4/np13\r\n'.encode(),
        f'--{lim}\r\nContent-Disposition: form-data; name="fileName"\r\n\r\n{nome}\r\n'.encode(),
        f'--{lim}\r\nContent-Disposition: form-data; name="file"; filename="{nome}"\r\nContent-Type: {tipo}\r\n\r\n'.encode(), f.read_bytes(), f'\r\n--{lim}--\r\n'.encode()])
    r = urllib.request.Request('https://kieai.redpandaai.co/api/file-stream-upload', data=corpo, method='POST',
        headers={'Authorization': f'Bearer {_load_key()}', 'Content-Type': f'multipart/form-data; boundary={lim}'})
    u = json.loads(urllib.request.urlopen(r, timeout=180).read())['data']['downloadUrl']
    cache[k] = u; CACHE.parent.mkdir(parents=True, exist_ok=True); CACHE.write_text(json.dumps(cache, indent=1)); return u
