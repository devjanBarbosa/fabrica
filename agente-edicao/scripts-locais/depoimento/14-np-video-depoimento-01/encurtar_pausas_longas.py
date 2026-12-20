"""Encurta as pausas da narração para um tamanho máximo, usando o tempo de cada palavra.

Uso: python3 encurtar_pausas.py <audio.mp3> <audio.palavras.json> <saida.wav> [pausa_max_s=0.3]

Cada pausa maior que pausa_max_s vira pausa_max_s. O corte é feito no meio da pausa,
com um fade de 15 ms em cada ponta para não estalar. Gera também <saida>.palavras.json
com os tempos das palavras já ajustados.
"""
import json
import subprocess
import sys
from pathlib import Path

audio, palavras_json, saida = Path(sys.argv[1]), Path(sys.argv[2]), Path(sys.argv[3])
PAUSA = float(sys.argv[4]) if len(sys.argv) > 4 else 0.3
FADE = 0.015

d = json.loads(palavras_json.read_text())
w = d["palavras"]
dur = float(subprocess.run(["ffprobe", "-v", "error", "-show_entries", "format=duration",
                            "-of", "csv=p=0", str(audio)], capture_output=True, text=True).stdout)

# trechos a manter: [ini, fim]
cortes = []  # (inicio_do_corte, fim_do_corte)
for a, b in zip(w, w[1:]):
    gap = b["inicio"] - a["fim"]
    import re as _re, os as _os
    P = PAUSA
    if _re.sub(r"[^a-z]", "", a["palavra"].lower()) in ("count", "anyway", "laughing") and gap > 0.45:
        P = float(_os.environ.get("PAUSA_LONGA", "0.5"))  # pausas de 0,5 s pedidas no roteiro
    if gap > P:
        cortes.append((a["fim"] + P / 2, b["inicio"] - P / 2))

trechos, pos = [], 0.0
for c0, c1 in cortes:
    trechos.append((pos, c0))
    pos = c1
trechos.append((pos, dur))

# ffmpeg: recorta cada trecho, faz fade nas pontas e junta
filtros, nomes = [], []
for i, (t0, t1) in enumerate(trechos):
    L = t1 - t0
    f = f"[0:a]atrim={t0:.4f}:{t1:.4f},asetpts=PTS-STARTPTS"
    if i > 0:
        f += f",afade=t=in:d={FADE}"
    if i < len(trechos) - 1:
        f += f",afade=t=out:st={max(0, L - FADE):.4f}:d={FADE}"
    filtros.append(f + f"[a{i}]")
    nomes.append(f"[a{i}]")
filtros.append("".join(nomes) + f"concat=n={len(nomes)}:v=0:a=1[out]")
saida.parent.mkdir(parents=True, exist_ok=True)
fc = saida.with_suffix(".filtro.txt")
fc.write_text(";\n".join(filtros))
subprocess.run(["ffmpeg", "-hide_banner", "-loglevel", "error", "-y", "-i", str(audio),
                "-filter_complex_script", str(fc), "-map", "[out]", "-ar", "48000", str(saida)],
               check=True)
fc.unlink()


def novo_tempo(t):
    tirado = sum(c1 - c0 for c0, c1 in cortes if c1 <= t)
    return round(t - tirado, 3)


novas = [{**p, "inicio": novo_tempo(p["inicio"]), "fim": novo_tempo(p["fim"])} for p in w]
nova_dur = sum(t1 - t0 for t0, t1 in trechos)
fala = novas[-1]["fim"] - novas[0]["inicio"]
res = {**d, "duracao_s": round(nova_dur, 2), "palavras_por_s": round(len(novas) / fala, 2),
       "palavras": novas, "origem": {"audio": audio.name, "pausa_max_s": PAUSA,
                                     "pausas_encurtadas": len(cortes)}}
saida.with_suffix(".palavras.json").write_text(json.dumps(res, indent=2, ensure_ascii=False))
print(f"{len(cortes)} pausas encurtadas: {dur:.2f} s -> {nova_dur:.2f} s, "
      f"{res['palavras_por_s']} palavras/s")
