"""Calcula os tempos dos planos a partir das palavras da narração, confere as regras de ritmo
e gera a tabela em Markdown para aprovação.

Uso: python3 lista_de_planos.py <pasta-do-criativo>
Lê <pasta>/planos.json e escreve <pasta>/lista-de-planos.md e atualiza planos.json com os tempos.
"""
import json
import statistics as st
import subprocess
import sys
from pathlib import Path

MIN_S, MAX_S = 0.8, 4.5

pasta = Path(sys.argv[1])
p = json.loads((pasta / "planos.json").read_text())
palavras = json.loads((pasta / p["palavras"]).read_text())["palavras"]
dur = float(subprocess.run(["ffprobe", "-v", "error", "-show_entries", "format=duration", "-of",
                            "csv=p=0", str(pasta / p["narracao"])],
                           capture_output=True, text=True).stdout)

planos = p["planos"]
for i, pl in enumerate(planos):
    ini = 0.0 if i == 0 else palavras[pl["inicio_palavra"]]["inicio"]
    fim_idx = planos[i + 1]["inicio_palavra"] if i + 1 < len(planos) else len(palavras)
    fim = palavras[fim_idx]["inicio"] if fim_idx < len(palavras) else dur
    pl["inicio_s"], pl["fim_s"], pl["duracao_s"] = round(ini, 2), round(fim, 2), round(fim - ini, 2)
    pl["fala"] = " ".join(w["palavra"] for w in palavras[pl["inicio_palavra"]:fim_idx])

(pasta / "planos.json").write_text(json.dumps(p, indent=2, ensure_ascii=False))

durs = [pl["duracao_s"] for pl in planos]
fora = [pl for pl in planos if not MIN_S <= pl["duracao_s"] <= MAX_S]
risco = {"alto": "🔴 alto", "medio": "🟡 médio", "baixo": "baixo"}

linhas = [
    f"# Lista de planos · {p['anuncio']}",
    "",
    f"**Narração:** [{Path(p['narracao']).name}]({p['narracao']}) · **duração:** {dur:.1f} s · "
    f"**planos:** {len(planos)} · **duração de um plano:** mediana {st.median(durs):.2f} s, "
    f"mínimo {min(durs):.2f} s, máximo {max(durs):.2f} s · "
    f"**cortes a cada 10 s:** {len(planos) / dur * 10:.1f}",
    "",
    f"**Regras de ritmo** (planos entre {MIN_S} e {MAX_S} s): "
    + ("todos os planos dentro ✅" if not fora else
       "fora da regra: " + ", ".join(f"plano {x['id']} ({x['duracao_s']} s)" for x in fora)),
    "",
    "Risco = chance de o modelo de vídeo recusar ou deformar o plano. Os de risco alto são testados primeiro.",
    "",
]
tipos = {"fala": "ela em tela cheia", "close": "close no rosto", "broll": "b-roll em tela cheia",
         "broll_recorte": "b-roll + ela recortada"}
if "trechos" in p:  # formato com personagem falando (lip-sync)
    tr = p["trechos"]
    for i, t in enumerate(tr):
        ini = 0.0 if i == 0 else palavras[t["inicio_palavra"]]["inicio"]
        fim = palavras[tr[i + 1]["inicio_palavra"]]["inicio"] if i + 1 < len(tr) else dur
        t["inicio_s"], t["fim_s"], t["duracao_s"] = round(ini, 2), round(fim, 2), round(fim - ini, 2)
    (pasta / "planos.json").write_text(json.dumps(p, indent=2, ensure_ascii=False))
    curtos = [t["id"] for t in tr if t["duracao_s"] < 4]
    linhas += ["## Trechos de lip-sync", "",
               f"{len(tr)} vídeos da personagem falando, somando {dur:.1f} s."
               + (f" **Abaixo de 4 s (mínimo do OmniHuman):** {', '.join(curtos)}." if curtos else ""), "",
               "| Trecho | Tempo | Dura | Imagem inicial | Recortada no b-roll |", "|---|---|---:|---|---|"]
    for t in tr:
        linhas.append(f"| {t['id']} | {t['inicio_s']:.2f}–{t['fim_s']:.2f} | {t['duracao_s']:.2f} s | {t['imagem']} | "
                      f"{'sim' if t.get('recorte') else '—'} |")
    linhas += ["", "## Planos", ""]
    conta = {k: sum(1 for x in planos if x.get("tipo") == k) for k in tipos}
    linhas += ["Tipos: " + " · ".join(f"{tipos[k]}: {v}" for k, v in conta.items() if v), ""]
    linhas += ["| # | Tempo | Dura | Tipo | Trecho | Fala | Imagem | Texto na tela |", "|---:|---|---:|---|---|---|---|---|"]
    for pl in planos:
        linhas.append(f"| {pl['id']} | {pl['inicio_s']:.2f}–{pl['fim_s']:.2f} | {pl['duracao_s']:.2f} s | "
                      f"{tipos.get(pl.get('tipo'), '')} | {pl.get('trecho', '')} | {pl['fala']} | {pl['imagem']} | "
                      f"{pl['texto_cena'] or '—'} |")
else:
    linhas += ["| # | Tempo | Dura | Fala | Imagem inicial | Movimento | Texto na cena | Risco |",
               "|---:|---|---:|---|---|---|---|---|"]
    for pl in planos:
        linhas.append(
            f"| {pl['id']} | {pl['inicio_s']:.2f}–{pl['fim_s']:.2f} | {pl['duracao_s']:.2f} s | "
            f"{pl['fala']} | {pl['imagem']} | {pl['movimento']} | {pl['texto_cena'] or '—'} | "
            f"{risco[pl['risco']]} |")
(pasta / "lista-de-planos.md").write_text("\n".join(linhas) + "\n")
print(f"{len(planos)} planos, mediana {st.median(durs):.2f} s, min {min(durs):.2f}, max {max(durs):.2f}, "
      f"fora da regra: {[x['id'] for x in fora]}")
