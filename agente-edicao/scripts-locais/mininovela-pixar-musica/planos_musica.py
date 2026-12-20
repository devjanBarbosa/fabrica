"""Planos da versão em música: corta a intro, acha linhas e batidas, encaixa os vídeos já animados."""
import json, re, subprocess, difflib, os
from pathlib import Path
import numpy as np
V = "musica/musica-v1-2"
w = json.load(open(V + ".palavras.json"))["palavras"]
CORTE = round(max(0.0, w[0]["inicio"] - 0.12), 3)
fim_audio = float(subprocess.run(["ffprobe","-v","error","-show_entries","format=duration","-of","csv=p=0",V+".mp3"],capture_output=True,text=True).stdout)
subprocess.run(["ffmpeg","-v","error","-y","-ss",str(CORTE),"-i",V+".mp3","-af","afade=t=in:d=0.05","-ar","48000","musica/musica-final.wav"],check=True)
for x in w:
    x["inicio"] = round(x["inicio"] - CORTE, 3); x["fim"] = round(x["fim"] - CORTE, 3)
json.dump({"palavras": w}, open("musica/musica-final.palavras.json", "w"), ensure_ascii=False)
DUR = fim_audio - CORTE
# batidas: fluxo espectral + autocorrelação
sr = 22050
a = np.frombuffer(subprocess.run(["ffmpeg","-v","error","-i","musica/musica-final.wav","-ac","1","-ar",str(sr),"-f","f32le","-"],capture_output=True).stdout, np.float32)
hop, n = 512, 2048
fr = np.lib.stride_tricks.sliding_window_view(a, n)[::hop] * np.hanning(n)
S = np.log1p(np.abs(np.fft.rfft(fr, axis=1)))
on = np.maximum(0, np.diff(S, axis=0)).sum(1); on = (on - on.mean()) / on.std()
fps = sr / hop
ac = np.correlate(on, on, "full")[len(on)-1:]
lags = np.arange(len(ac)); bpm = 60 * fps / np.maximum(lags, 1)
ok = (bpm > 65) & (bpm < 140); L = lags[ok][np.argmax(ac[ok])]
fase = max(range(L), key=lambda f: on[f::L].sum())
batidas = [round((fase + k * L) / fps, 3) for k in range((len(on) - fase) // L + 1)]
# linhas da letra -> tempo da 1ª palavra
norm = lambda s: re.sub(r"[^a-z0-9]", "", s.lower())
linhas = []
for l in open("musica/letra-v1-mapa.txt"):
    if l.startswith("#") or not l.strip(): continue
    s, t, pl = [x.strip() for x in l.split("|")]
    linhas.append({"secao": s, "linha": t, "planos": [int(i) for i in pl.split(",")]})
lw = [(k, norm(x)) for k, li in enumerate(linhas) for x in li["linha"].split() if norm(x)]
hw = [norm(x["palavra"]) for x in w]
sm = difflib.SequenceMatcher(None, [x for _, x in lw], hw, autojunk=False)
pos = {}
for b in sm.get_matching_blocks():
    for j in range(b.size): pos.setdefault(lw[b.a + j][0], []).append(w[b.b + j]["inicio"])
for k, li in enumerate(linhas):
    li["inicio"] = min(pos[k]) if k in pos else None
for k, li in enumerate(linhas):  # interpola linhas não achadas
    if li["inicio"] is None:
        a0 = next(linhas[j]["inicio"] for j in range(k - 1, -1, -1) if linhas[j]["inicio"] is not None)
        b0 = next((linhas[j]["inicio"] for j in range(k + 1, len(linhas)) if linhas[j]["inicio"] is not None), DUR)
        li["inicio"] = (a0 + b0) / 2; li["interpolada"] = True
linhas[0]["inicio"] = 0.0
snap = lambda t: min(batidas, key=lambda b: abs(b - t)) if min(abs(b - t) for b in batidas) <= 0.3 else t
planos = []
for k, li in enumerate(linhas):
    t0 = li["inicio"]; t1 = linhas[k + 1]["inicio"] if k + 1 < len(linhas) else DUR
    pls = li["planos"]
    while len(pls) > 1 and (t1 - t0) / len(pls) < 1.4:  # plano curto demais: tira o último vídeo da linha
        pls = pls[:-1]
    n = len(pls)
    for j, pid in enumerate(pls):
        t = t0 + (t1 - t0) * j / n
        planos.append({"id": len(planos) + 1, "origem": pid, "linha": k, "fala": li["linha"],
                       "inicio_s": round(0.0 if not planos else snap(t - 0.08) if j == 0 else snap(t), 3), "tipo": "broll"})
        if len(planos) > 1 and planos[-1]["inicio_s"] - planos[-2]["inicio_s"] < 1.0:
            planos[-1]["inicio_s"] = round(t - (0.08 if j == 0 else 0), 3)  # a batida juntou demais: sem encaixe
os.makedirs("planos-videos-musica", exist_ok=True)
for p in planos:
    d = Path(f"planos-videos-musica/plano-{p['id']:02d}.mp4")
    if d.exists() or d.is_symlink(): d.unlink()
    d.symlink_to(Path(f"../planos-videos/plano-{p['origem']:02d}.mp4"))
json.dump({"tempo_bpm": round(60 * fps / L, 2), "corte_intro_s": CORTE, "batidas": batidas, "linhas": linhas},
          open("musica/linhas-tempos.json", "w"), indent=1, ensure_ascii=False)
json.dump({"narracao": "musica/musica-final.wav", "palavras": "musica/musica-final.palavras.json", "trechos": [],
           "obs": "Novela em MÚSICA (pedido do Derick, 14/11/2026: 'essa aí devia ser música'), como a mininovela do batch 1. "
                  "Suno V6 (KieAI), versão 2 de 2. Vídeos reaproveitados da versão narrada (campo origem = plano da narrada).",
           "planos": planos}, open("planos.json", "w"), indent=1, ensure_ascii=False)
ds = [(planos[i + 1]["inicio_s"] if i + 1 < len(planos) else DUR) - p["inicio_s"] for i, p in enumerate(planos)]
print(f"corte {CORTE}s · {DUR:.1f}s · bpm {60*fps/L:.1f} · {len(planos)} planos · menor {min(ds):.2f} maior {max(ds):.2f} · interpoladas {[k for k,l in enumerate(linhas) if l.get('interpolada')]}")
for i, d in enumerate(ds):
    if d < 1.0 or d > 6: print("  plano", planos[i]["id"], round(d, 2), planos[i]["fala"][:50])
