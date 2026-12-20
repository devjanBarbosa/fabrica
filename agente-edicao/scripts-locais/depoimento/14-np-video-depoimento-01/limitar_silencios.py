"""Limita os silêncios reais (silencedetect) da narração final a MAX s, exceto perto dos tempos de LONGAS (fica LONGA s).
Uso: python limitar_silencios.py <entrada.mp3> <saida.wav> <max> <longa> t1,t2,..."""
import re, subprocess, sys
src, out, MX, LG = sys.argv[1], sys.argv[2], float(sys.argv[3]), float(sys.argv[4])
longas = [float(x) for x in sys.argv[5].split(",")] if len(sys.argv) > 5 else []
err = subprocess.run(["ffmpeg", "-i", src, "-af", f"silencedetect=n=-40dB:d={MX}", "-f", "null", "-"], capture_output=True, text=True).stderr
ini = [float(x) for x in re.findall(r"silence_start: ([\d.]+)", err)]
fim = [float(x) for x in re.findall(r"silence_end: ([\d.]+)", err)]
dur = float(subprocess.run(["ffprobe", "-v", "error", "-show_entries", "format=duration", "-of", "csv=p=0", src], capture_output=True, text=True).stdout)
cortes = []
for a, b in zip(ini, fim):
    alvo = LG if any(abs(b - t) < 0.8 for t in longas) else MX
    if b - a > alvo:
        m = (a + b) / 2
        cortes.append((m - (b - a - alvo) / 2, m + (b - a - alvo) / 2))
trechos, pos = [], 0.0
for c0, c1 in cortes:
    trechos.append((pos, c0)); pos = c1
trechos.append((pos, dur))
fs = [f"[0:a]atrim={a:.4f}:{b:.4f},asetpts=PTS-STARTPTS[a{i}]" for i, (a, b) in enumerate(trechos)]
fs.append("".join(f"[a{i}]" for i in range(len(trechos))) + f"concat=n={len(trechos)}:v=0:a=1[o]")
subprocess.run(["ffmpeg", "-v", "error", "-y", "-i", src, "-filter_complex", ";".join(fs), "-map", "[o]", "-ar", "48000", out], check=True)
print(len(cortes), "cortes", round(dur, 2), "->", round(sum(b - a for a, b in trechos), 2))
