"""Encurta as pausas entre frases e acelera o vídeo inteiro (vídeo + áudio juntos).

Uso: acelerar.py <entrada-1x.mp4> <narracao.mp3> <saida.mp4> [vel=1.2] [pausa_max=0.22]
1. acha os silêncios da narração (< -42 dB por mais de pausa_max) e tira o miolo de cada um,
   deixando pausa_max (metade antes, metade depois): corta vídeo e áudio no mesmo ponto, então a boca
   continua sincronizada e legenda/insertos (já queimados) acompanham;
2. acelera 1,2x (setpts + atempo, sem mudar o tom);
3. ajusta o áudio final para -14 LUFS (mede o arquivo pronto e corrige com limitador em -1 dBTP).
"""
import subprocess, sys, numpy as np
ent, narr, sai = sys.argv[1:4]
vel = float(sys.argv[4]) if len(sys.argv) > 4 else 1.2
pmax = float(sys.argv[5]) if len(sys.argv) > 5 else 0.22
SR, JAN = 16000, 160  # janelas de 10 ms
raw = subprocess.run(["ffmpeg", "-v", "error", "-i", narr, "-ac", "1", "-ar", str(SR), "-f", "s16le", "-"], capture_output=True).stdout
x = np.frombuffer(raw, np.int16).astype(float) / 32768
n = len(x) // JAN
db = 20 * np.log10(np.sqrt((x[:n * JAN].reshape(n, JAN) ** 2).mean(1)) + 1e-9)
sil = db < -42
dur = n * JAN / SR
fala = np.nonzero(~sil)[0]
ini_fala, fim_fala = fala[0] * 0.01, (fala[-1] + 1) * 0.01
cortes, k = [], 0
while k < n:
    if sil[k]:
        j = k
        while j < n and sil[j]:
            j += 1
        a, b = k * 0.01, j * 0.01
        if a > ini_fala and b < fim_fala and b - a > pmax + 0.03:
            meio = (a + b) / 2
            cortes.append((round(a + pmax / 2, 3), round(b - pmax / 2, 3)))
        k = j
    else:
        k += 1
manter, t = [], 0.0
for a, b in cortes:
    manter.append((t, a)); t = b
manter.append((t, 999))
tirado = sum(b - a for a, b in cortes)
print(f"{len(cortes)} pausas encurtadas, {tirado:.2f} s tirados; maior pausa original {max(b - a for a, b in cortes) + pmax:.2f} s")
expr = "+".join(f"between(t,{a:.3f},{b:.3f})" for a, b in manter)
fc = (f"[0:v]select='{expr}',setpts=N/30/TB,setpts=PTS/{vel},fps=30[v];"
      f"[0:a]aselect='{expr}',asetpts=N/SR/TB,atempo={vel}[a]")
tmp = sai.replace(".mp4", "-tmp.mp4")
subprocess.run(["ffmpeg", "-v", "error", "-y", "-i", ent, "-filter_complex", fc, "-map", "[v]", "-map", "[a]",
                "-c:v", "libx264", "-crf", "18", "-preset", "fast", "-pix_fmt", "yuv420p", "-c:a", "pcm_s16le", tmp.replace(".mp4", ".mov")], check=True)
tmp = tmp.replace(".mp4", ".mov")


def lufs(p):
    o = subprocess.run(["ffmpeg", "-hide_banner", "-i", p, "-af", "ebur128", "-f", "null", "-"], capture_output=True, text=True).stderr
    return float([l for l in o.splitlines() if l.strip().startswith("I:")][-1].split()[1])


g = -14 - lufs(tmp)
for _ in range(2):
    subprocess.run(["ffmpeg", "-v", "error", "-y", "-i", tmp, "-map", "0:v", "-map", "0:a", "-c:v", "copy",
                    "-af", f"volume={g:.2f}dB,alimiter=limit=0.891:level=disabled", "-c:a", "aac", "-b:a", "192k", "-ar", "48000",
                    "-movflags", "+faststart", sai], check=True)
    l = lufs(sai)
    if abs(l + 14) <= 0.1:
        break
    g += -14 - l
import os; os.remove(tmp)
d = float(subprocess.run(["ffprobe", "-v", "error", "-show_entries", "format=duration", "-of", "csv=p=0", sai], capture_output=True, text=True).stdout)
print(f"pronto: {sai} {d:.2f} s, {lufs(sai):.1f} LUFS")
