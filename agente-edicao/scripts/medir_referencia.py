"""Mede o ritmo de edição de um anúncio de referência.

Uso: python3 medir_referencia.py <video.mp4> [<pasta beat-video/data>]

Com a pasta de dados do beat-video (shots.json, transcript.json), usa os cortes e as palavras
já analisados. Sem ela, detecta os cortes com o ffmpeg (mudança de cena) e não mede a fala.
A detecção do ffmpeg é só uma estimativa: na Lumeo contou 21 planos, e o real é 25.
Imprime: duração, resolução, planos, duração dos planos, cortes a cada 10 s,
palavras por segundo, pausas acima de 0,4 s e loudness (LUFS).
"""
import json
import re
import statistics as st
import subprocess
import sys
from pathlib import Path


def sh(cmd):
    return subprocess.run(cmd, capture_output=True, text=True)


video = Path(sys.argv[1])
dados = Path(sys.argv[2]) if len(sys.argv) > 2 else None

info = json.loads(sh(["ffprobe", "-v", "error", "-show_entries", "format=duration:stream=width,height",
                      "-of", "json", str(video)]).stdout)
dur = float(info["format"]["duration"])
v = next(s for s in info["streams"] if "width" in s)

if dados and (dados / "shots.json").exists():
    shots = json.loads((dados / "shots.json").read_text())
    planos = [(s["end_ms"] - s["start_ms"]) / 1000 for s in shots]
else:
    err = sh(["ffmpeg", "-hide_banner", "-i", str(video), "-vf", "select='gt(scene,0.3)',showinfo",
              "-an", "-f", "null", "-"]).stderr
    cortes = [float(x) for x in re.findall(r"pts_time:([\d.]+)", err)]
    marcos = [0.0] + cortes + [dur]
    planos = [b - a for a, b in zip(marcos, marcos[1:]) if b - a > 0.2]

print(f"duração: {dur:.1f} s · resolução: {v['width']}x{v['height']}")
print(f"planos: {len(planos)} · mediana {st.median(planos):.2f} s · mín {min(planos):.2f} · máx {max(planos):.2f}"
      f" · cortes a cada 10 s: {len(planos) / dur * 10:.1f}")

if dados and (dados / "transcript.json").exists():
    w = json.loads((dados / "transcript.json").read_text())["words"]
    s_key = "start_ms" if "start_ms" in w[0] else "start"
    e_key = "end_ms" if "end_ms" in w[0] else "end"
    k = 1000 if s_key.endswith("_ms") else 1
    fala = (w[-1][e_key] - w[0][s_key]) / k
    pausas = sum(1 for a, b in zip(w, w[1:]) if (b[s_key] - a[e_key]) / k > 0.4)
    print(f"palavras: {len(w)} · {len(w) / fala:.2f} palavras/s · pausas acima de 0,4 s: {pausas}")

err = sh(["ffmpeg", "-hide_banner", "-i", str(video), "-af", "ebur128=peak=true", "-f", "null", "-"]).stderr
I = [l for l in err.splitlines() if l.strip().startswith("I:")]
P = [l for l in err.splitlines() if l.strip().startswith("Peak:")]
print(f"loudness: {I[-1].split()[1] if I else '?'} LUFS · pico {P[-1].split()[1] if P else '?'} dBFS")
