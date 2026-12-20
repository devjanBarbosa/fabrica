"""Corrige o texto de objetos (rótulo, caixa) que o lip-sync deformou.

Uso: .venv/bin/python corrigir_rotulo.py <pasta-do-criativo> T4,T11,... [--teste <saida-dir>]

O OmniHuman mantém a cena, mas borra letras pequenas. A imagem inicial do trecho tem o texto certo.
Para cada trecho com o campo "rotulo": [x0, y0, x1, y1] (caixa do rótulo em pixels do vídeo 716x1284):
1. alinha a imagem inicial com o 1º quadro do vídeo (SIFT + homografia);
2. segue o objeto quadro a quadro (ECC afim, usando o rótulo certo como modelo);
3. nas falhas curtas do rastreamento (até 20 quadros) interpola a posição; nas longas deixa o quadro original;
4. cola o rótulo certo por cima, só onde não há luva preta na frente, com borda suave
   e ajuste de brilho para acompanhar a luz do quadro.
O original fica em trechos-videos/originais/. Imprime a qualidade do rastreamento (ECC) por trecho.
"""
import json
import subprocess
import sys
from pathlib import Path

import cv2
import numpy as np

MARGEM = 24
MIN_ECC = float(__import__("os").environ.get("MIN_ECC", 0.8))  # limiar do rastreamento (MIN_ECC=0.65 para objetos que giram um pouco)
RAZAO = float(__import__('os').environ.get('RAZAO', 1.08))
ESCALA = [float(v) for v in __import__('os').environ.get('ESCALA', '0.85,1.2').split(',')]  # faixa de escala aceita (frasco que se aproxima: ESCALA=0.7,1.4)
MAX_INTERP = 20  # quadros


def faixas(idx, fps):
    if not idx:
        return ""
    fx, ini, ant = [], idx[0], idx[0]
    for k in idx[1:] + [None]:
        if k is None or k != ant + 1:
            fx.append(f"{ini / fps:.2f}-{(ant + 1) / fps:.2f}s")
            if k is not None:
                ini = k
        if k is not None:
            ant = k
    return "em " + ", ".join(fx)


def pele(img):
    b, g, r = [img[..., i].astype(np.int16) for i in range(3)]
    m = ((r > 95) & (r - b > 28) & (r - g > 8) & (r > g) & (g > b)).astype(np.uint8)
    m = cv2.morphologyEx(m, cv2.MORPH_OPEN, np.ones((5, 5), np.uint8))
    return cv2.dilate(m, np.ones((3, 3), np.uint8))


OCLUSAO = "luva"


def luva(img):
    if OCLUSAO == "pele":
        return pele(img)
    b, g, r = [img[..., i].astype(np.int16) for i in range(3)]
    mx = np.maximum(np.maximum(b, g), r)
    m = ((mx < 80) & ((g - (r + b) // 2) < 12)).astype(np.uint8)
    m = cv2.morphologyEx(m, cv2.MORPH_OPEN, np.ones((5, 5), np.uint8))
    return cv2.dilate(m, np.ones((3, 3), np.uint8))


def alinha_inicial(R, f0):
    sift = cv2.SIFT_create(4000)
    g1, g2 = cv2.cvtColor(R, cv2.COLOR_BGR2GRAY), cv2.cvtColor(f0, cv2.COLOR_BGR2GRAY)
    k1, d1 = sift.detectAndCompute(g1, None)
    k2, d2 = sift.detectAndCompute(g2, None)
    m = cv2.BFMatcher().knnMatch(d1, d2, k=2)
    bons = [a for a, b in m if a.distance < 0.7 * b.distance]
    H, _ = cv2.findHomography(np.float32([k1[a.queryIdx].pt for a in bons]),
                              np.float32([k2[a.trainIdx].pt for a in bons]), cv2.RANSAC, 3)
    return cv2.warpPerspective(R, H, (f0.shape[1], f0.shape[0]))


def corrige(video, imagem, caixa, saida, teste_dir=None):
    cap = cv2.VideoCapture(str(video))
    fps = cap.get(cv2.CAP_PROP_FPS)
    ok, f0 = cap.read()
    h, w = f0.shape[:2]
    Rw = alinha_inicial(cv2.imread(str(imagem)), f0)
    x0, y0, x1, y1 = caixa
    X0, Y0, X1, Y1 = max(0, x0 - MARGEM), max(0, y0 - MARGEM), min(w, x1 + MARGEM), min(h, y1 + MARGEM)
    mold = Rw[Y0:Y1, X0:X1].copy()
    mold_g = cv2.GaussianBlur(cv2.cvtColor(mold, cv2.COLOR_BGR2GRAY), (5, 5), 0).astype(np.float32)
    luva_mold = luva(mold)
    # região colada: a caixa do rótulo (sem a margem), menos a luva da imagem inicial
    cola = np.zeros(mold.shape[:2], np.uint8)
    cola[y0 - Y0:y1 - Y0, x0 - X0:x1 - X0] = 1
    cola[luva_mold > 0] = 0
    W = np.float32([[1, 0, X0], [0, 1, Y0]])
    crit = (cv2.TERM_CRITERIA_EPS | cv2.TERM_CRITERIA_COUNT, 80, 1e-5)
    ff = subprocess.Popen(["ffmpeg", "-hide_banner", "-loglevel", "error", "-y", "-f", "rawvideo", "-pix_fmt", "bgr24",
                           "-s", f"{w}x{h}", "-r", f"{fps}", "-i", "-", "-i", str(video), "-map", "0:v", "-map", "1:a?",
                           "-c:v", "libx264", "-crf", "14", "-preset", "medium", "-pix_fmt", "yuv420p", "-c:a", "copy",
                           str(saida)], stdin=subprocess.PIPE)
    # 1ª passada: rastreia e marca os quadros confiáveis
    notas, Ws, bons, frame = [], [], [], f0
    while ok:
        g = cv2.GaussianBlur(cv2.cvtColor(frame, cv2.COLOR_BGR2GRAY), (5, 5), 0).astype(np.float32)
        try:
            cc, W2 = cv2.findTransformECC(mold_g, g, W.copy(), cv2.MOTION_AFFINE, crit, None, 1)
        except cv2.error:
            cc, W2 = 0.0, W.copy()
        # confiável: ECC alto e o rótulo sem esticar/entortar (borrão de movimento, objeto girando de lado)
        sv = np.linalg.svd(W2[:, :2], compute_uv=False)
        bom = cc >= MIN_ECC and ESCALA[0] < sv.min() and sv.max() < ESCALA[1] and sv.max() / sv.min() < RAZAO
        if bom:
            W = W2  # quadro ruim: o próximo recomeça do último bom
        notas.append(cc)
        Ws.append(W2 if bom else None)
        bons.append(bom)
        ok, frame = cap.read()
    n_q = len(Ws)
    # falhas curtas: interpola a posição entre o quadro bom de antes e o de depois
    ruins = [k for k in range(n_q) if not bons[k]]
    k = 0
    while k < n_q:
        if Ws[k] is None:
            fim = k
            while fim < n_q and Ws[fim] is None:
                fim += 1
            antes = Ws[k - 1] if k > 0 else None
            depois = Ws[fim] if fim < n_q else None
            if fim - k <= MAX_INTERP and (antes is not None or depois is not None):
                for j in range(k, fim):
                    if antes is None or depois is None:
                        Ws[j] = (antes if antes is not None else depois).copy()
                    else:
                        t = (j - k + 1) / (fim - k + 1)
                        Ws[j] = (antes * (1 - t) + depois * t).astype(np.float32)
            k = fim
        else:
            k += 1
    sem = [j for j in range(n_q) if Ws[j] is None]
    # 2ª passada: cola o rótulo certo (quadros sem posição ficam como estão)
    cap = cv2.VideoCapture(str(video))
    for i in range(n_q):
        ok, frame = cap.read()
        if not ok:
            break
        out = frame
        if Ws[i] is not None:
            W = Ws[i]
            patch = cv2.warpAffine(mold, W, (w, h), flags=cv2.INTER_LINEAR, borderMode=cv2.BORDER_REPLICATE)
            m = cv2.warpAffine(cola.astype(np.float32), W, (w, h), flags=cv2.INTER_LINEAR)
            m[luva(frame) > 0] = 0
            m = cv2.GaussianBlur(m, (5, 5), 0)[..., None]
            sel = m[..., 0] > 0.9
            if sel.sum() > 50:
                ganho = np.clip(frame[sel].mean(0) / np.maximum(patch[sel].mean(0), 1), 0.85, 1.15)
                patch = np.clip(patch * ganho, 0, 255)
            out = (frame * (1 - m) + patch * m).astype(np.uint8)
        if teste_dir and (i % 24 == 0 or i in ruins):
            cv2.imwrite(str(Path(teste_dir) / f"{Path(saida).stem}_{i:04d}.jpg"),
                        np.hstack([frame[Y0 - 40:Y1 + 40, X0 - 40:X1 + 40], out[Y0 - 40:Y1 + 40, X0 - 40:X1 + 40]]))
        ff.stdin.write(out.tobytes())
    ff.stdin.close()
    ff.wait()
    n = np.array(notas)
    return f"{n_q} quadros · ECC médio {n.mean():.2f} · mínimo {n.min():.2f} · interpolados: {len(ruins) - len(sem)} · sem correção: {len(sem)} {faixas(sem, fps)}"


if __name__ == "__main__":
    args = sys.argv[1:]
    teste = None
    if "--teste" in args:
        k = args.index("--teste")
        teste = args[k + 1]
        del args[k:k + 2]
        Path(teste).mkdir(parents=True, exist_ok=True)
    pasta = Path(args[0]).resolve()
    so = set(args[1].split(","))
    p = json.loads((pasta / "planos.json").read_text())
    orig = pasta / "trechos-videos" / "originais"
    orig.mkdir(exist_ok=True)
    for t in p["trechos"]:
        if t["id"] not in so or not t.get("rotulo"):
            continue
        nome = f"T{int(t['id'][1:]):02d}"
        fonte = orig / f"{nome}.mp4"
        if not fonte.exists():
            if teste:
                fonte = pasta / "trechos-videos" / f"{nome}.mp4"
            else:
                (pasta / "trechos-videos" / f"{nome}.mp4").rename(fonte)
        saida = Path(teste) / f"{nome}.mp4" if teste else pasta / "trechos-videos" / f"{nome}.mp4"
        OCLUSAO = t.get("rotulo_oclusao", "luva")
        MIN_ECC = t.get("rotulo_min_ecc", 0.8)
        RAZAO = t.get("rotulo_razao", 1.08)  # "luva" (luva preta) ou "pele" (mão sem luva)
        img = pasta / t["imagem"] if t.get("imagem") else pasta / "trechos-imagens" / f"{nome}.png"
        print(nome, corrige(fonte, img, t["rotulo"], saida, teste), flush=True)
