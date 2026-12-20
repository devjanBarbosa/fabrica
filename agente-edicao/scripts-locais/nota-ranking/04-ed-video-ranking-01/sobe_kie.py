"""Sobe arquivos na KieAI com nome único e imprime as URLs. Uso: sobe_kie.py arq1 [arq2 ...]"""
import sys, json, uuid, urllib.request, mimetypes
from pathlib import Path
sys.path.insert(0,'/Users/derickcarneiro/Documents/good-herb/ads/agente-edicao/scripts/legado')
from kie import _load_key
def sobe(f):
    f=Path(f); nome=f"ed-video-ranking-01-{uuid.uuid4().hex[:8]}-{f.name}"; lim='----a'+uuid.uuid4().hex
    tipo=mimetypes.guess_type(f.name)[0] or 'application/octet-stream'
    corpo=b''.join([f'--{lim}\r\nContent-Disposition: form-data; name="uploadPath"\r\n\r\nagente-edicao/imagens\r\n'.encode(),
      f'--{lim}\r\nContent-Disposition: form-data; name="fileName"\r\n\r\n{nome}\r\n'.encode(),
      f'--{lim}\r\nContent-Disposition: form-data; name="file"; filename="{nome}"\r\nContent-Type: {tipo}\r\n\r\n'.encode(), f.read_bytes(), f'\r\n--{lim}--\r\n'.encode()])
    r=urllib.request.Request('https://kieai.redpandaai.co/api/file-stream-upload',data=corpo,method='POST',headers={'Authorization':f'Bearer {_load_key()}','Content-Type':f'multipart/form-data; boundary={lim}'})
    return json.loads(urllib.request.urlopen(r,timeout=180).read())['data']['downloadUrl']
if __name__=='__main__':
    out={Path(a).name: sobe(a) for a in sys.argv[1:]}
    print(json.dumps(out,indent=1))
