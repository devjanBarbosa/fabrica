"""Acha "dissolve" de mão no vídeo do OmniHuman: quadros que são mistura do quadro de antes e do de depois
(mão semitransparente). Uso: dissolve.py <video> [k=3] [limiar=0.55]"""
import cv2, numpy as np, sys
v = sys.argv[1]; K = int(sys.argv[2]) if len(sys.argv) > 2 else 3; LIM = float(sys.argv[3]) if len(sys.argv) > 3 else 0.55
cap = cv2.VideoCapture(v); fps = cap.get(cv2.CAP_PROP_FPS); fr = []
while True:
    ok, f = cap.read()
    if not ok: break
    g = cv2.resize(f, (180, 320), interpolation=cv2.INTER_AREA).astype(np.float32)
    fr.append(g[100:])  # do peito para baixo (onde ficam as mãos)
res = []
for t in range(K, len(fr) - K):
    a, b, c = fr[t - K], fr[t], fr[t + K]
    mud = np.abs(a - c).sum(2) > 60  # pixels que mudaram entre antes e depois
    if mud.sum() < 150: continue
    A, B, C = a[mud], b[mud], c[mud]
    d = (C - A).ravel(); y = (B - A).ravel()
    al = float(np.clip((d * y).sum() / max((d * d).sum(), 1), 0, 1))
    eb = np.abs(B - (A + al * (C - A))).mean()
    en = min(np.abs(B - A).mean(), np.abs(B - C).mean())
    r = eb / max(en, 1e-3)
    if 0.15 < al < 0.85 and r < LIM:
        res.append((t / fps, r, al, int(mud.sum())))
# agrupa
grupos = []
for t, r, al, n in res:
    if grupos and t - grupos[-1][1] < 0.2: grupos[-1][1] = t; grupos[-1][2] = min(grupos[-1][2], r); grupos[-1][3] = max(grupos[-1][3], n)
    else: grupos.append([t, t, r, n])
for g in grupos:
    print(f'{g[0]:6.2f}-{g[1]:6.2f} s · razão {g[2]:.2f} · área {g[3]}')
print(len(grupos), 'suspeitas em', v)
