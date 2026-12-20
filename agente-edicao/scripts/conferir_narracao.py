"""Confere a narração transcrita contra o texto do roteiro.

Uso: python3 conferir_narracao.py <audio.palavras.json> <fala-do-roteiro.txt>

Mostra as diferenças palavra por palavra (ignorando pontuação, maiúsculas e hífen),
a velocidade e as pausas acima de 0,4 s. Diferenças só de escrita do Whisper
(números em algarismo, "mg", palavras separadas) não são erro de fala.
"""
import difflib
import json
import re
import sys
from pathlib import Path


def norm(s):
    return re.sub(r"[^a-z0-9' ]", " ", s.lower().replace("-", " ")).split()


d = json.loads(Path(sys.argv[1]).read_text())
roteiro = norm(Path(sys.argv[2]).read_text())
w = d["palavras"]
ouvido = norm(" ".join(x["palavra"] for x in w))

print(f"roteiro: {len(roteiro)} palavras · transcrição: {len(ouvido)} palavras")
dif = [op for op in difflib.SequenceMatcher(None, roteiro, ouvido, autojunk=False).get_opcodes() if op[0] != "equal"]
for op, i1, i2, j1, j2 in dif:
    print(f"  {op:8s} roteiro: {' '.join(roteiro[i1:i2]) or '—':30s} ouvido: {' '.join(ouvido[j1:j2]) or '—'}")
if not dif:
    print("  nenhuma diferença")
fala = w[-1]["fim"] - w[0]["inicio"]
gaps = [(round(b["inicio"] - a["fim"], 2), a["palavra"], b["palavra"]) for a, b in zip(w, w[1:])]
print(f"duração {d.get('duracao_s')} s · {len(w) / fala:.2f} palavras/s · "
      f"pausas acima de 0,4 s: {sum(g[0] > 0.4 for g in gaps)} · maiores: {sorted(gaps, reverse=True)[:3]}")
