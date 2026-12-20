"""Gera imagens no KieAI (Nano Banana Pro) quando o Higgsfield está lento ou fora.

Uso: python3 imagem_kie.py <saida.png> "<prompt>" [<url-referencia> ...] [--ar 9:16] [--res 2K] [--n 1] [--jobs <arquivo>]
Com --n maior que 1, gera várias versões em paralelo (saida-a.png, saida-b.png...).
Imprime o gasto de créditos do KieAI.
"""
import sys
from concurrent.futures import ThreadPoolExecutor
from pathlib import Path

sys.path.insert(0, str(Path(__file__).parent / "legado"))
from kie import _req, download, run_task  # noqa: E402

args = sys.argv[1:]


def opt(nome, padrao):
    if nome in args:
        i = args.index(nome)
        v = args[i + 1]
        del args[i:i + 2]
        return v
    return padrao


ar, res, n = opt("--ar", "1:1"), opt("--res", "2K"), int(opt("--n", "1"))
jobs = opt("--jobs", None)
saida, prompt, refs = Path(args[0]), args[1], args[2:]


def uma(k):
    alvo = saida if n == 1 else saida.with_name(f"{saida.stem}-{'abcdefgh'[k]}{saida.suffix}")
    r = run_task("nano-banana-pro", {"prompt": prompt, "image_input": refs, "aspect_ratio": ar,
                                      "resolution": res, "output_format": "png"}, poll=4, timeout=900, jobs=jobs, nome=alvo.name)
    download(r["result"]["resultUrls"][0], alvo)
    return alvo


antes = _req("GET", "/chat/credit")["data"]
with ThreadPoolExecutor(n) as ex:
    for f in ex.map(uma, range(n)):
        print("ok", f)
print(f"créditos KieAI gastos: {antes - _req('GET', '/chat/credit')['data']:.1f}")
