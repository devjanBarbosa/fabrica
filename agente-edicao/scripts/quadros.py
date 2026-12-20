"""Tira quadros de cada vídeo para revisão rápida.

Uso: python3 quadros.py <pasta-com-videos> <pasta-saida> [quadros_por_video=4]

Gera uma tira por vídeo (quadros espalhados do início ao fim) e folhas com 9 tiras
empilhadas (folha-1.jpg, folha-2.jpg...), na ordem dos nomes dos arquivos.
Também confere se algum vídeo está corrompido.
"""
import subprocess
import sys
from pathlib import Path

pasta, saida = Path(sys.argv[1]), Path(sys.argv[2])
n = int(sys.argv[3]) if len(sys.argv) > 3 else 4
saida.mkdir(parents=True, exist_ok=True)
tiras, ruins = [], []
for v in sorted(pasta.glob("*.mp4")):
    r = subprocess.run(["ffprobe", "-v", "error", "-show_entries", "format=duration", "-of", "csv=p=0", str(v)],
                       capture_output=True, text=True)
    try:
        d = float(r.stdout)
    except ValueError:
        ruins.append(v.name)
        continue
    t = saida / f"tira-{v.stem}.jpg"
    subprocess.run(["ffmpeg", "-hide_banner", "-loglevel", "error", "-y", "-i", str(v), "-vf",
                    f"fps={n}/{d},scale=180:-2,tile={n}x1", "-frames:v", "1", str(t)])
    tiras.append(t)
for k in range(0, len(tiras), 9):
    grupo = tiras[k:k + 9]
    args = sum((["-i", str(t)] for t in grupo), [])
    subprocess.run(["ffmpeg", "-hide_banner", "-loglevel", "error", "-y", *args, "-filter_complex",
                    f"vstack=inputs={len(grupo)}" if len(grupo) > 1 else "null",
                    str(saida / f"folha-{k // 9 + 1}.jpg")])
    print(f"folha-{k // 9 + 1}.jpg: {', '.join(t.stem.replace('tira-', '') for t in grupo)}")
print(f"{len(tiras)} vídeos" + (f" · CORROMPIDOS: {', '.join(ruins)}" if ruins else " · nenhum corrompido"))
