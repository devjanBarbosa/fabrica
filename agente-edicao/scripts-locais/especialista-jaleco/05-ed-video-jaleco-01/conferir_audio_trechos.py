"""Correlação da envoltória do áudio de cada vídeo de lip-sync com o áudio enviado (1,0 = áudio certo)."""
import json, subprocess, sys
import numpy as np
from pathlib import Path
pasta = Path(sys.argv[1]).resolve()
p = json.loads((pasta / "planos.json").read_text())
def env(f):
    a = subprocess.run(["ffmpeg", "-v", "error", "-i", str(f), "-vn", "-ac", "1", "-ar", "8000", "-f", "f32le", "-"], capture_output=True).stdout
    x = np.abs(np.frombuffer(a, np.float32)); n = len(x) // 80
    return x[:n * 80].reshape(n, 80).mean(1)
for t in p["trechos"]:
    nome = f"T{int(t['id'][1:]):02d}"
    v, a = pasta / "trechos-videos" / f"{nome}.mp4", pasta / "trechos-videos" / "audios" / f"{nome}.mp3"
    if not v.exists():
        print(nome, "sem vídeo"); continue
    ev, ea = env(v), env(a); n = min(len(ev), len(ea), int((t["fim_s"] - t["inicio_s"]) * 100))
    c = np.corrcoef(ev[:n], ea[:n])[0, 1]
    dv = float(subprocess.run(["ffprobe", "-v", "error", "-show_entries", "format=duration", "-of", "csv=p=0", str(v)], capture_output=True, text=True).stdout)
    print(nome, f"corr {c:.3f}", f"vídeo {dv:.2f} s", f"trecho {t['fim_s'] - t['inicio_s']:.2f} s")
