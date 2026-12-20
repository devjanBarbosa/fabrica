"""Cola o texto pequeno do rótulo real do frasco GoodHerb sobre o frasco gerado por IA.

Uso: .venv/bin/python colar_rotulo_real.py <imagem.png> <x0,y0,x1,y1 da região do frasco em fração> <saida.png> [faixas] --real <foto>

O modelo de imagem acerta "GoodHerb / Prickly Pear + R-Alpha Lipoic Acid", mas erra o texto pequeno
("Niano", "40 caitegels"). O script acha o frasco na região (template matching em várias escalas com a
foto real, passada em --real) e cola só as faixas de texto pequeno, com borda suave.
faixas (opcional): lista "y0-y1:x0-x1;..." em fração do frasco real. Padrão: a faixa de 1,200mg até
Metabolic Support e a faixa de 60 softgels / Dietary Supplement.
Confira o resultado: se um dedo cobre uma faixa, passe faixas menores.
"""
import sys
from pathlib import Path

import cv2
import numpy as np

# ScaleBrain (28/11): a foto real vem por --real <foto>, no lugar do caminho fixo da pasta product/imagens/ do validado (fabrica/ORIGEM.md, troca 2).
argv = sys.argv[1:]
if "--real" not in argv or argv.index("--real") + 1 >= len(argv):
    sys.exit("Falta --real <foto>: o caminho da foto real do produto.")
i = argv.index("--real")
REAL = Path(argv[i + 1])
del argv[i:i + 2]
if not REAL.exists():
    sys.exit(f"A foto real {REAL} não existe.")
img_p, reg, out = argv[0], [float(v) for v in argv[1].split(",")], argv[2]
faixas = [(0.585, 0.745, 0.27, 0.74), (0.855, 0.925, 0.27, 0.56)]
if len(argv) > 3:
    faixas = []
    for f in argv[3].split(";"):
        a, b = f.split(":")
        y0, y1 = map(float, a.split("-"))
        x0, x1 = map(float, b.split("-"))
        faixas.append((y0, y1, x0, x1))

T = cv2.imread(img_p)
H, W = T.shape[:2]
X0, Y0, X1, Y1 = int(reg[0] * W), int(reg[1] * H), int(reg[2] * W), int(reg[3] * H)
area = T[Y0:Y1, X0:X1]
R = cv2.imread(str(REAL), cv2.IMREAD_UNCHANGED)
if R.shape[2] == 4:
    a = R[:, :, 3:] / 255.0
    R = (R[:, :, :3] * a + 255 * (1 - a)).astype(np.uint8)
g = cv2.cvtColor(R, cv2.COLOR_BGR2GRAY)
ys, xs = np.where(g < 245)
R = R[ys.min():ys.max() + 1, xs.min():xs.max() + 1]  # frasco recortado justo
ga = cv2.cvtColor(area, cv2.COLOR_BGR2GRAY)
TIT = (0.30, 0.56)  # faixa do título (GoodHerb ... Lipoic Acid), que o modelo reproduz bem: é a âncora
melhor = None
for larg in range(int(area.shape[1] * 0.15), int(area.shape[1] * 0.98), 2):
    s = larg / R.shape[1]
    t = cv2.resize(R, (larg, int(R.shape[0] * s)), interpolation=cv2.INTER_AREA)
    a0, a1 = int(TIT[0] * t.shape[0]), int(TIT[1] * t.shape[0])
    b0, b1 = int(0.18 * larg), int(0.82 * larg)
    tt = cv2.cvtColor(t[a0:a1, b0:b1], cv2.COLOR_BGR2GRAY)
    if tt.shape[0] >= ga.shape[0] or tt.shape[1] >= ga.shape[1]:
        continue
    r = cv2.matchTemplate(ga, tt, cv2.TM_CCOEFF_NORMED)
    _, v, _, loc = cv2.minMaxLoc(r)
    if melhor is None or v > melhor[0]:
        melhor = (v, (loc[0] - b0, loc[1] - a0), t)
v, (lx, ly), t = melhor
print(f"frasco achado: {t.shape[1]}x{t.shape[0]} em ({X0 + lx},{Y0 + ly}), confiança {v:.2f}")
th, tw = t.shape[:2]
res = T.copy().astype(float)
for y0, y1, x0, x1 in faixas:
    a0, a1, b0, b1 = int(y0 * th), int(y1 * th), int(x0 * tw), int(x1 * tw)
    pedaco = t[a0:a1, b0:b1].astype(float)
    m = np.zeros(pedaco.shape[:2], np.float32)
    bd = max(2, int(min(pedaco.shape[:2]) * 0.12))
    m[bd:-bd, bd:-bd] = 1
    m = cv2.GaussianBlur(m, (0, 0), bd / 2)[:, :, None]
    # ajusta o brilho do pedaço ao do frasco gerado (luz da cena)
    alvo = res[Y0 + ly + a0:Y0 + ly + a1, X0 + lx + b0:X0 + lx + b1]
    pedaco = pedaco * (np.median(alvo, axis=(0, 1)) / np.maximum(np.median(pedaco, axis=(0, 1)), 1))
    res[Y0 + ly + a0:Y0 + ly + a1, X0 + lx + b0:X0 + lx + b1] = alvo * (1 - m) + np.clip(pedaco, 0, 255) * m
cv2.imwrite(out, res.astype(np.uint8))
