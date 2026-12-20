"""Grade com um quadro (60% do plano) de cada plano do vídeo final. conferir_planos.py <video> <pasta_saida>"""
import json, subprocess, sys
V, P = sys.argv[1], sys.argv[2]
pl = json.load(open("planos.json"))["planos"]
for i, p in enumerate(pl):
    fim = pl[i + 1]["inicio_s"] if i + 1 < len(pl) else 96.6
    t = p["inicio_s"] + (fim - p["inicio_s"]) * 0.6
    subprocess.run(["ffmpeg", "-v", "error", "-y", "-ss", f"{t:.2f}", "-i", V, "-frames:v", "1", "-vf", "scale=216:384", f"{P}/{p['id']:02d}.jpg"], check=True)
rows = []
for r in range(0, len(pl), 7):
    ids = list(range(r + 1, min(r + 8, len(pl) + 1)))
    args = sum([["-i", f"{P}/{k:02d}.jpg"] for k in ids], [])
    n = len(ids)
    filt = (f"hstack={n}," if n > 1 else "") + f"pad={216*7}:384"
    subprocess.run(["ffmpeg", "-v", "error", "-y", *args, "-filter_complex", filt, f"{P}/r{r}.jpg"], check=True)
    rows.append(f"{P}/r{r}.jpg")
for k in range(0, len(rows), 3):
    grp = rows[k:k + 3]
    args = sum([["-i", x] for x in grp], [])
    subprocess.run(["ffmpeg", "-v", "error", "-y", *args, "-filter_complex", f"vstack={len(grp)}" if len(grp) > 1 else "null", f"{P}/grade{k//3}.jpg"], check=True)
