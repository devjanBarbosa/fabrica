"""Escreve os planos no planos.json a partir de âncoras de fala (o plano começa na palavra indicada).

Uso: python3 planos_por_ancora.py <pasta> <planos.txt>
Cada linha de planos.txt: <cena> | <começo da frase> | <tipo> | <broll ou -> | <obs>
O começo da frase é procurado entre as palavras da cena (narracao/tempos.json). O trecho é T<cena>
(ou o trecho anterior, se a cena não tiver trecho). Imprime a lista com durações e o ritmo.
"""
import json, re, sys
from pathlib import Path
pasta = Path(sys.argv[1]); linhas = Path(sys.argv[2]).read_text().splitlines()
pl = json.loads((pasta / "planos.json").read_text()); tp = json.loads((pasta / "narracao" / "tempos.json").read_text())
norm = lambda s: re.sub(r"[^a-z0-9]", "", s.lower())
pal = tp["palavras"]; trs = {t["cena"]: t["id"] for t in pl["trechos"]}
planos = []
for ln in linhas:
    if not ln.strip() or ln.startswith("#"): continue
    c, frase, tipo, br, obs = [x.strip() for x in (ln.split("|") + ["", ""])[:5]]
    c = int(c); alvo = [norm(x) for x in frase.split() if norm(x)]
    idx = [i for i, w in enumerate(pal) if w["cena"] == c]
    achou = None
    for i in idx:
        if [norm(pal[j]["palavra"]) for j in range(i, min(i + len(alvo), len(pal)))] == alvo:
            achou = i; break
    if achou is None: sys.exit(f"não achei: cena {c} '{frase}'")
    t = trs.get(c) or trs[max(k for k in trs if k < c)]
    p = {"id": len(planos) + 1, "cena": c, "inicio_s": round(pal[achou]["inicio"] - (0.0 if achou == 0 or pal[achou - 1]["cena"] != c else 0.04), 3),
         "tipo": tipo, "trecho": t, "fala_inicio": frase}
    if br and br != "-":
        for k in br.split(","):
            k = k.strip()
            if k == "parada": p["parada"] = True
            elif k.startswith("zoom="): p["zoom"] = float(k[5:])
            else: p["broll"] = k
    if obs: p["obs"] = obs
    planos.append(p)
planos[0]["inicio_s"] = 0.0
cen = {c["cena"]: c["inicio_s"] for c in tp["cenas"]}
for p in planos:
    if p["inicio_s"] < cen[p["cena"]]:
        p["inicio_s"] = cen[p["cena"]]
pl["planos"] = planos
(pasta / "planos.json").write_text(json.dumps(pl, indent=1, ensure_ascii=False))
D = tp["duracao_s"]; ds = []
for i, p in enumerate(planos):
    f = planos[i + 1]["inicio_s"] if i + 1 < len(planos) else D; ds.append(f - p["inicio_s"])
    print(f"{p['id']:3d} c{p['cena']:<2d} {p['inicio_s']:7.2f} {f - p['inicio_s']:5.2f}s {p['tipo']:6s} {p.get('broll','')}{' (parada)' if p.get('parada') else ''}  {p['fala_inicio'][:40]}")
print(f"{len(planos)} planos em {D:.1f} s · cortes por 10 s: {10 * len(planos) / D:.2f} · menor {min(ds):.2f} s · maior {max(ds):.2f} s")
