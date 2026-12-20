"""Anima imagem local no KieAI (Kling). Uso: kling.py <saida.mp4> <imagem> "<prompt>" [--dur 5] [--modelo kling-2.6/image-to-video] [--jobs <arquivo>]"""
import sys, json
from pathlib import Path
sys.path.insert(0, str(Path(__file__).parent))
sys.argv_backup = sys.argv
a = sys.argv[1:]
def opt(n, d):
    if n in a:
        i = a.index(n); v = a[i + 1]; del a[i:i + 2]; return v
    return d
dur, modelo, jobs = opt('--dur', '5'), opt('--modelo', 'kling-2.6/image-to-video'), opt('--jobs', None)
saida, img, prompt = Path(a[0]), Path(a[1]), a[2]
sys.path.insert(0, str(Path(__file__).parent / "legado"))
from kie import run_task, download
import importlib.util
spec = importlib.util.spec_from_file_location('img', str(Path(__file__).parent / 'img_up.py')); m = importlib.util.module_from_spec(spec); spec.loader.exec_module(m)
url = m.sobe(img)
inp = {'prompt': prompt, 'image_urls': [url], 'duration': dur, 'sound': False}
if modelo.startswith('kling-3'):
    inp = {'prompt': prompt, 'image_urls': [url], 'duration': dur, 'sound': False, 'mode': 'pro', 'aspect_ratio': '9:16', 'multi_shots': False}
try:
    r = run_task(modelo, inp, poll=8, timeout=1800, jobs=jobs, nome=saida.name)
    download(r['result']['resultUrls'][0], saida); print('ok', saida)
except Exception as e:
    print('ERRO', modelo, e)
