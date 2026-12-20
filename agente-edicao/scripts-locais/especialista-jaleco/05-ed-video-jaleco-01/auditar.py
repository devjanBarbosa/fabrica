"""Folha de auditoria (1 quadro a cada 2,5 s, mínimo 6) + quedas do frasco + saltos bruscos por trecho."""
import json, math, subprocess, sys
import numpy as np
from pathlib import Path
pasta = Path(sys.argv[1]).resolve(); so = set(sys.argv[2].split(",")) if len(sys.argv) > 2 else None
p = json.loads((pasta / "planos.json").read_text()); (pasta / "auditoria").mkdir(exist_ok=True)
for t in p["trechos"]:
    nome = f"T{int(t['id'][1:]):02d}"
    if so and nome not in so: continue
    v = pasta / "trechos-videos" / f"{nome}.mp4"; d = t["fim_s"] - t["inicio_s"]
    n = max(6, math.ceil(d / 2.5)); r = math.ceil(n / 8)
    subprocess.run(["ffmpeg", "-v", "error", "-y", "-t", f"{d:.3f}", "-i", str(v), "-vf", f"fps={n}/{d:.3f},scale=200:-2,tile=8x{r}",
                    "-frames:v", "1", str(pasta / "auditoria" / f"{nome}-folha.jpg")])
    w, h = 144, 256
    raw = subprocess.run(["ffmpeg", "-v", "error", "-t", f"{d:.3f}", "-i", str(v), "-vf", f"fps=10,scale={w}:{h}", "-f", "rawvideo", "-pix_fmt", "rgb24", "-"], capture_output=True).stdout
    fr = np.frombuffer(raw, np.uint8).reshape(-1, h, w, 3).astype(int)
    diff = np.abs(np.diff(fr, axis=0)).mean(axis=(1, 2, 3))
    saltos = [round(i / 10, 1) for i, x in enumerate(diff) if x > 10]
    msg = f"{nome}: {n} quadros na folha · saltos {saltos or 'nenhum'}"
    if any(k in t["imagem"] for k in ("frasco", "palma", "I3", "I4")):
        reg = fr[:, int(h * .26):int(h * .46), int(w * .60):int(w * .76)]
        wt = (reg.min(axis=3) > 190).mean(axis=(1, 2))
        fora = [round(i / 10, 1) for i, x in enumerate(wt) if x < 0.12]
        msg += f" · frasco fora da mão em {len(fora)} quadros" + (f" ({fora[0]}–{fora[-1]} s)" if fora else "")
    print(msg)
