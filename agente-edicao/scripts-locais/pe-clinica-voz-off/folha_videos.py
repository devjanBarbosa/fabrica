"""Folha de conferência: 5 quadros por vídeo (linhas). folha_videos.py saida.jpg v1.mp4 v2.mp4 ..."""
import subprocess, sys, tempfile, os
out, vids = sys.argv[1], sys.argv[2:]
tmp = tempfile.mkdtemp()
linhas = []
for k, v in enumerate(vids):
    d = float(subprocess.run(["ffprobe", "-v", "error", "-show_entries", "format=duration", "-of", "csv=p=0", v], capture_output=True, text=True).stdout)
    ts = [0.05, d * 0.25, d * 0.5, d * 0.75, d - 0.1]
    fr = []
    for j, t in enumerate(ts):
        p = f"{tmp}/{k}_{j}.jpg"
        subprocess.run(["ffmpeg", "-v", "error", "-y", "-ss", f"{t:.2f}", "-i", v, "-frames:v", "1", "-vf", "scale=180:320", p], check=True)
        fr.append(p)
    lp = f"{tmp}/l{k}.jpg"
    args = sum([["-i", p] for p in fr], [])
    subprocess.run(["ffmpeg", "-v", "error", "-y", *args, "-filter_complex", f"hstack={len(fr)}", lp], check=True)
    linhas.append(lp)
args = sum([["-i", p] for p in linhas], [])
subprocess.run(["ffmpeg", "-v", "error", "-y", *args, "-filter_complex", f"vstack={len(linhas)}" if len(linhas) > 1 else "null", out], check=True)
