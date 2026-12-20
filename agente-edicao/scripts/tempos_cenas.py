"""Acha o início de cada cena (e de cada palavra do roteiro) na narração final.

Uso: python3 tempos_cenas.py <pasta-do-criativo>
Lê narracao/cenas.json + narracao/narracao-final.palavras.json e grava narracao/tempos.json:
{"cenas":[{"cena","inicio_s","fim_s"}], "palavras":[{"palavra","inicio","fim","cena"}]} (palavras do roteiro).
"""
import difflib, json, re, sys
from pathlib import Path
p = Path(sys.argv[1]).resolve() / "narracao"
cenas = json.loads((p / "cenas.json").read_text())
w = json.loads((p / "narracao-final.palavras.json").read_text())
ouv, dur = w["palavras"], w["duracao_s"]
norm = lambda s: re.sub(r"[^a-z0-9]", "", s.lower())
rot = []
for c in cenas:
    for x in c["fala"].split():
        if norm(x):
            rot.append({"palavra": x, "cena": c["cena"]})
sm = difflib.SequenceMatcher(None, [norm(r["palavra"]) for r in rot], [norm(o["palavra"]) for o in ouv], autojunk=False)
for a, b, s in sm.get_matching_blocks():
    for k in range(s):
        rot[a + k]["inicio"], rot[a + k]["fim"] = ouv[b + k]["inicio"], ouv[b + k]["fim"]
conh = [i for i, r in enumerate(rot) if "inicio" in r]
for i, r in enumerate(rot):
    if "inicio" not in r:
        ant = max([k for k in conh if k < i], default=None); pro = min([k for k in conh if k > i], default=None)
        a = rot[ant]["fim"] if ant is not None else 0.0; b = rot[pro]["inicio"] if pro is not None else dur
        ka = ant if ant is not None else -1; kb = pro if pro is not None else len(rot)
        r["inicio"] = a + (b - a) * (i - ka) / (kb - ka); r["fim"] = r["inicio"] + 0.15
out = []
for c in cenas:
    ws = [r for r in rot if r["cena"] == c["cena"]]
    out.append({"cena": c["cena"], "inicio_s": round(ws[0]["inicio"], 3), "fim_fala_s": round(ws[-1]["fim"], 3)})
for i, o in enumerate(out):
    o["fim_s"] = out[i + 1]["inicio_s"] if i + 1 < len(out) else round(dur, 3)
(p / "tempos.json").write_text(json.dumps({"duracao_s": dur, "cenas": out, "palavras": rot}, indent=1, ensure_ascii=False))
for o in out:
    print(o["cena"], o["inicio_s"], o["fim_s"], round(o["fim_s"] - o["inicio_s"], 2))
