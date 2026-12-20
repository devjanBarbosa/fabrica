"""Junta a narração gerada cena por cena num arquivo só, com pausas curtas e velocidade final.

Uso: python3 montar_narracao.py <pasta-do-criativo> [velocidade=1.0] [pausa_entre_cenas_s=0.3] [pausa_max_s=0.3]

Espera narracao/cenas.json (lista de {"cena", "fala"}) e narracao/cenas/cNN.mp3.
1. corta o silêncio do começo e do fim de cada cena e junta com a pausa entre cenas;
2. transcreve (Whisper) e encurta as pausas internas acima de pausa_max_s;
3. aplica a velocidade (atempo) ANTES do lip-sync: a boca já sai no ritmo final e o lip-sync
   fica mais curto (mais barato). Na edição, "velocidade" fica 1.0;
4. transcreve a versão final -> narracao/narracao-final.mp3 + .palavras.json, e grava fala.txt.
"""
import json
import subprocess
import sys
from pathlib import Path

S = Path("/Users/derickcarneiro/Documents/good-herb/ads/agente-edicao/scripts")
pasta = Path(sys.argv[1]).resolve()
vel = float(sys.argv[2]) if len(sys.argv) > 2 else 1.0
gap = float(sys.argv[3]) if len(sys.argv) > 3 else 0.3
pmax = float(sys.argv[4]) if len(sys.argv) > 4 else 0.3
n = pasta / "narracao"
cenas = json.loads((n / "cenas.json").read_text())
tmp = n / "tmp"
tmp.mkdir(exist_ok=True)


def run(c):
    subprocess.run([str(x) for x in c], check=True, capture_output=True)


silencio = tmp / "gap.wav"
run(["ffmpeg", "-y", "-f", "lavfi", "-i", "anullsrc=r=44100:cl=mono", "-t", f"{gap}", silencio])
silencio_longo = tmp / "gap-longo.wav"
run(["ffmpeg", "-y", "-f", "lavfi", "-i", "anullsrc=r=44100:cl=mono", "-t", "0.5", silencio_longo])
lst = []
for c in cenas:
    src = n / "cenas" / f"c{c['cena']:02d}.mp3"
    out = tmp / f"c{c['cena']:02d}.wav"
    tr = "silenceremove=start_periods=1:start_threshold=-45dB:start_silence=0.02"
    run(["ffmpeg", "-y", "-i", src, "-af", f"{tr},areverse,{tr},areverse", "-ar", "44100", "-ac", "1", out])
    lst += [out, silencio_longo if c["cena"] in (3, 4, 6) else silencio]
(tmp / "lista.txt").write_text("".join(f"file '{f}'\n" for f in lst[:-1]))
bruta = n / "narracao-v1.wav"
run(["ffmpeg", "-y", "-f", "concat", "-safe", "0", "-i", tmp / "lista.txt", bruta])
run([sys.executable, S / "transcrever.py", bruta])
curta = n / "narracao-v1-curta.wav"
run([sys.executable, Path(__file__).resolve().parent / "encurtar_pausas_longas.py", bruta, n / "narracao-v1.palavras.json", curta, pmax])
final = n / "narracao-final.mp3"
run(["ffmpeg", "-y", "-i", curta, "-af", f"atempo={vel}" if vel != 1.0 else "anull", "-b:a", "192k", final])
run([sys.executable, S / "transcrever.py", final])
(n / "fala.txt").write_text(" ".join(c["fala"] for c in cenas) + "\n")
print(subprocess.run([sys.executable, S / "conferir_narracao.py", n / "narracao-final.palavras.json", n / "fala.txt"],
                     capture_output=True, text=True).stdout)
