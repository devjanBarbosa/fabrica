"""Monta o anúncio de especialista de jaleco no padrão GLOV 169281790.

Uso: .venv/bin/python editar_jaleco.py <pasta> [--leve]
- base: segmentos (fala = lip-sync em tela cheia; broll = clipe; oferta = imagem + selo animado .mov)
- camada: tarja 0-5 s, insertos colados no topo com pop curto, legenda em caixa branca com texto preto
  (Arial), composta quadro a quadro em Python (sem concat de PNG no overlay, que já perdeu camadas)
- áudio: só a voz, -14 LUFS em 2 passadas + limitador.
"""
import json, re, subprocess, sys, shutil, difflib
from pathlib import Path
import numpy as np
from PIL import Image, ImageDraw, ImageFont

W, H, FPS = 1080, 1920, 30
P = Path(sys.argv[1]).resolve()
TMP = P / "edicao-tmp"
cfg = json.loads((P / "edicao.json").read_text())
pl = json.loads((P / "planos.json").read_text())
tp = json.loads((P / "narracao/tempos.json").read_text())
NARR = P / pl["narracao"]
FD = "/System/Library/Fonts/Supplemental/"


def run(c):
    r = subprocess.run([str(x) for x in c], capture_output=True, text=True)
    if r.returncode:
        sys.exit(f"falhou {' '.join(map(str, c[:8]))}\n{r.stderr[-2000:]}")
    return r.stdout


def dur(f):
    return float(run(["ffprobe", "-v", "error", "-show_entries", "format=duration", "-of", "csv=p=0", f]))


DUR = dur(NARR)
NQ = round(DUR * FPS)
norm = lambda s: re.sub(r"[^a-z0-9]", "", s.lower())  # noqa
PAL = tp["palavras"]


def t_ancora(cena, frase):
    alvo = [norm(x) for x in frase.split() if norm(x)]
    for i, w in enumerate(PAL):
        if w["cena"] != cena:
            continue
        if [norm(PAL[j]["palavra"]) for j in range(i, min(i + len(alvo), len(PAL)))] == alvo:
            return w["inicio"]
    sys.exit(f"âncora não achada: {cena} {frase}")


def t_de(d, k="ancora", kc="cena"):
    if k not in d:
        return None
    if d[k] == "fim":
        return DUR
    if d[k] == "inicio_cena":
        return next(c["inicio_s"] for c in tp["cenas"] if c["cena"] == d[kc])
    return t_ancora(d[kc], d[k])


# ------------------------------------------------------------ 1. base
segs = cfg["segmentos"]
for s in segs:
    s["t0"] = 0.0 if s is segs[0] else t_de(s) - 0.04
for i, s in enumerate(segs):
    s["t1"] = segs[i + 1]["t0"] if i + 1 < len(segs) else DUR
REUSA = "--reusar-base" in sys.argv and (TMP / "base.mp4").exists()
if TMP.exists() and not REUSA:
    shutil.rmtree(TMP)
(TMP / "clipes").mkdir(parents=True, exist_ok=True)
trechos = {t["id"]: t for t in pl["trechos"]}
clipes = []
for k, s in enumerate(segs if not REUSA else []):
    n = round(s["t1"] * FPS) - round(s["t0"] * FPS)
    out = TMP / "clipes" / f"{k:02d}.mp4"
    enc = ["-frames:v", str(n), "-an", "-c:v", "libx264", "-crf", "15", "-preset", "fast", "-pix_fmt", "yuv420p", out]
    if s["tipo"] == "fala":
        t = trechos[s.get("trecho", f"T{s['cena']}")]
        v = P / "trechos-videos" / f"T{int(t['id'][1:]):02d}.mp4"
        ss = max(0.0, s["t0"] - t["inicio_s"])
        run(["ffmpeg", "-y", "-ss", f"{ss:.3f}", "-i", v, "-vf",
             f"scale={W}:{H}:force_original_aspect_ratio=increase,crop={W}:{H},setsar=1,fps={FPS},tpad=stop_mode=clone:stop_duration=3,format=yuv420p", *enc])
    elif s["tipo"] == "broll":
        vel = s.get("vel", 1.0)
        run(["ffmpeg", "-y", "-ss", f"{s.get('ss', 0):.3f}", "-i", P / s["video"], "-vf",
             f"scale={W}:{H}:force_original_aspect_ratio=increase,crop={W}:{H},setsar=1,setpts=PTS/{vel},fps={FPS},tpad=stop_mode=clone:stop_duration=3,format=yuv420p", *enc])
    elif s["tipo"] == "oferta":
        lw = s["selo_larg"]
        cx, cy = s["selo_centro"]
        z = s.get("zoom", 0.04)
        fc = (f"[0:v]scale={W * 2}:{H * 2}:force_original_aspect_ratio=increase,crop={W * 2}:{H * 2},setsar=1,"
              f"zoompan=z='1+{z}*on/{n}':x='iw/2-(iw/zoom/2)':y='ih/2-(ih/zoom/2)':d=1:s={W}x{H}:fps={FPS}[b];"
              f"[1:v]fps={FPS},scale={lw}:{lw},format=rgba[s];"
              f"[b][s]overlay={cx - lw // 2}:{cy - lw // 2}:format=auto,format=yuv420p")
        run(["ffmpeg", "-y", "-loop", "1", "-framerate", str(FPS), "-i", Path(s["imagem"]).expanduser(),
             "-i", Path(s["selo"]).expanduser(), "-filter_complex", fc, *enc])
    clipes.append(out)
    print(f"seg {k:2d} {s['tipo']:6s} {s['t0']:7.2f}-{s['t1']:7.2f}", flush=True)
if not REUSA: (TMP / "lista.txt").write_text("".join(f"file '{c}'\n" for c in clipes))
BASE = TMP / "base.mp4"
if not REUSA:
    run(["ffmpeg", "-y", "-f", "concat", "-safe", "0", "-i", TMP / "lista.txt", "-c", "copy", BASE])
shutil.rmtree(TMP / "clipes")

# ------------------------------------------------------------ 2. legenda
lg = cfg["legenda"]
blocos = [l.strip() for l in (P / lg["blocos"]).read_text().splitlines() if l.strip()]
roteiro, idx = [], []
for b, l in enumerate(blocos):
    for w in l.split():
        roteiro.append(w); idx.append(b)
ouv = json.loads((P / pl["palavras"]).read_text())["palavras"]
sm = difflib.SequenceMatcher(None, [norm(w) for w in roteiro], [norm(w["palavra"]) for w in ouv], autojunk=False)
ini = [None] * len(roteiro)
for a, b, n in sm.get_matching_blocks():
    for k in range(n):
        ini[a + k] = ouv[b + k]["inicio"]
# palavras do roteiro que o Whisper ouviu diferente: usa o tempo do tempos.json (mesma lista de palavras)
for i in range(len(ini)):
    if ini[i] is None:
        ini[i] = PAL[i]["inicio"]
leg = []
for b in range(len(blocos)):
    i0 = idx.index(b)
    t0 = ini[i0] - 0.05
    nb = idx.index(b + 1) if b + 1 < len(blocos) else None
    t1 = ini[nb] - 0.05 if nb is not None else DUR
    txt = blocos[b]
    for a, z in lg.get("trocas", []):
        txt = re.sub(a, z, txt)
    txt = re.sub(r"[.]$", "", txt) if not txt.endswith("a.m.") else txt
    leg.append((max(0, t0), t1, txt))
FL = ImageFont.truetype(lg.get("fonte", FD + "Arial.ttf"), lg["tamanho"])


def quebra(txt, f, maxw):
    ws = txt.split()
    if f.getlength(txt) <= maxw:
        return [txt]
    melhor = None
    for k in range(1, len(ws)):  # 2 linhas equilibradas
        a, b = " ".join(ws[:k]), " ".join(ws[k:])
        m = max(f.getlength(a), f.getlength(b))
        if melhor is None or m < melhor[0]:
            melhor = (m, [a, b])
    return melhor[1]


def desenha_legenda(cam, txt, cy):
    d = ImageDraw.Draw(cam)
    linhas = quebra(txt, FL, lg["largura_max"])
    lh = lg["altura_linha"]
    y0 = cy - lh * len(linhas) / 2
    asc = FL.getbbox("Hg")
    for k, l in enumerate(linhas):
        lw = FL.getlength(l)
        x0 = W / 2 - lw / 2
        d.rounded_rectangle([x0 - lg["pad_x"], y0 + k * lh, x0 + lw + lg["pad_x"], y0 + (k + 1) * lh], lg["raio"],
                            fill=(255, 255, 255, lg.get("alfa", 240)))
    for k, l in enumerate(linhas):
        lw = FL.getlength(l)
        d.text((W / 2 - lw / 2, y0 + k * lh + (lh - (asc[3] - asc[1])) / 2 - asc[1]), l, font=FL, fill=(15, 15, 15, 255))


def cy_em(t):
    for a in cfg.get("legenda_y_por_intervalo", []):
        t0 = t_de(a, "de", "cena_de") - 0.045; t1 = t_de(a, "ate", "cena_ate") - 0.045
        if t0 <= t < t1:
            return a["y"]
    return lg["centro_y"]


# ------------------------------------------------------------ 3. tarja e insertos
tj = cfg["tarja"]
FT = ImageFont.truetype(tj.get("fonte", FD + "Arial Bold.ttf"), tj["tamanho"])
FS = ImageFont.truetype(tj.get("fonte_sub", FD + "Arial.ttf"), tj["tamanho_sub"])


def desenha_tarja(cam):
    d = ImageDraw.Draw(cam)
    y = tj["y"]
    lh = round(tj["tamanho"] * 1.18)
    for l in tj["linhas"]:
        lw = FT.getlength(l); x0 = W / 2 - lw / 2
        d.rounded_rectangle([x0 - 22, y, x0 + lw + 22, y + lh + 10], 14, fill=(214, 32, 32, 255))
        bb = FT.getbbox("Hg")
        d.text((x0, y + (lh + 10 - (bb[3] - bb[1])) / 2 - bb[1]), l, font=FT, fill=(255, 255, 255, 255))
        y += lh + 10
    y += 10
    s = tj["sub"]; sw = FS.getlength(s); x0 = W / 2 - sw / 2; sh = round(tj["tamanho_sub"] * 1.45)
    d.rounded_rectangle([x0 - 18, y, x0 + sw + 18, y + sh], 10, fill=(255, 255, 255, 245))
    bb = FS.getbbox("Hg")
    d.text((x0, y + (sh - (bb[3] - bb[1])) / 2 - bb[1]), s, font=FS, fill=(15, 15, 15, 255))


INS = []
for k, it in enumerate(cfg["insertos"]):
    im = Image.open(P / it["img"]).convert("RGBA")
    esc = min(it.get("larg", 620) / im.width, it.get("alt_max", 380) / im.height)
    im = im.resize((round(im.width * esc), round(im.height * esc)), Image.LANCZOS)
    if not it.get("alfa_proprio"):  # cartão: cantos arredondados; recorte (crachá inclinado): alfa da própria imagem
        m = Image.new("L", im.size, 0)
        ImageDraw.Draw(m).rounded_rectangle([0, 0, im.width - 1, im.height - 1], it.get("raio", 8), fill=255)
        im.putalpha(m)
    t0 = t_de(it) - 0.05
    t1 = t_de(it, "ate", "cena_ate") - 0.05
    x = it.get("x", "centro")
    cx = W / 2 if x == "centro" else x + im.width / 2
    cyy = it.get("y", 40) + im.height / 2
    INS.append(dict(im=im, t0=t0, t1=t1, cx=cx, cy=cyy, pop=it.get("pop", True)))
POP = [0.82, 0.95, 1.05, 1.02, 1.0]

# ------------------------------------------------------------ 4. composição quadro a quadro
saida = P / cfg["saida"]
saida.parent.mkdir(parents=True, exist_ok=True)
VID = TMP / "video.mp4"
dec = subprocess.Popen(["ffmpeg", "-v", "error", "-i", str(BASE), "-f", "rawvideo", "-pix_fmt", "rgb24", "-"],
                       stdout=subprocess.PIPE)
encp = subprocess.Popen(["ffmpeg", "-v", "error", "-y", "-f", "rawvideo", "-pix_fmt", "rgb24", "-s", f"{W}x{H}", "-r", str(FPS),
                         "-i", "-", "-c:v", "libx264", "-crf", "18", "-preset", "fast", "-pix_fmt", "yuv420p", str(VID)],
                        stdin=subprocess.PIPE)
ult_chave, ult = None, []
for f in range(NQ):
    raw = dec.stdout.read(W * H * 3)
    if len(raw) < W * H * 3:
        print("base acabou no quadro", f); break
    t = (f + 0.5) / FPS
    estado = []
    if t < tj["t1"]:
        estado.append(("tarja",))
    for k, it in enumerate(INS):
        if it["t0"] <= t < it["t1"]:
            pf = int((t - it["t0"]) * FPS)
            estado.append(("ins", k, pf if (it["pop"] and pf < len(POP)) else len(POP) - 1))
    lg_on = [l for l in leg if l[0] <= t < l[1]]
    cy = cy_em(t)
    if lg_on:
        estado.append(("leg", lg_on[-1][2], cy))
    chave = tuple(estado)
    if chave != ult_chave:
        cam = Image.new("RGBA", (W, H), (0, 0, 0, 0))
        for e in estado:
            if e[0] == "tarja":
                desenha_tarja(cam)
            elif e[0] == "ins":
                it = INS[e[1]]; s = POP[e[2]]
                im = it["im"] if s == 1.0 else it["im"].resize((round(it["im"].width * s), round(it["im"].height * s)))
                sombra = Image.new("RGBA", im.size, (0, 0, 0, 0))
                cam.alpha_composite(im, (round(it["cx"] - im.width / 2), round(it["cy"] - im.height / 2)))
        for e in estado:
            if e[0] == "leg":
                desenha_legenda(cam, e[1], e[2])
        a = np.asarray(cam)
        ult = []
        linhas = np.nonzero(a[:, :, 3].max(1))[0]
        if len(linhas):  # faixas separadas (inserto no topo, legenda embaixo): blend só onde há camada
            cortes = np.nonzero(np.diff(linhas) > 1)[0]
            ini_f = [linhas[0]] + [linhas[c + 1] for c in cortes]
            fim_f = [linhas[c] for c in cortes] + [linhas[-1]]
            for y0, y1 in zip(ini_f, fim_f):
                y1 += 1
                cols = np.nonzero(a[y0:y1, :, 3].max(0))[0]
                x0, x1 = cols.min(), cols.max() + 1
                sub = a[y0:y1, x0:x1]
                al = sub[:, :, 3:4].astype(np.uint16)
                ult.append((y0, y1, x0, x1, sub[:, :, :3].astype(np.uint16) * al, 255 - al))
        ult_chave = chave
    fr = np.frombuffer(raw, np.uint8).reshape(H, W, 3)
    if ult:
        fr = fr.copy()
        for y0, y1, x0, x1, rgba, inv in ult:
            reg = fr[y0:y1, x0:x1].astype(np.uint16)
            fr[y0:y1, x0:x1] = ((reg * inv + rgba + 127) // 255).astype(np.uint8)
    encp.stdin.write(fr.tobytes())
encp.stdin.close(); encp.wait(); dec.stdout.close(); dec.wait()
print("vídeo ok", flush=True)


# ------------------------------------------------------------ 5. áudio
def lufs(p):
    o = subprocess.run(["ffmpeg", "-hide_banner", "-i", str(p), "-af", "ebur128", "-f", "null", "-"], capture_output=True, text=True).stderr
    return float([l for l in o.splitlines() if l.strip().startswith("I:")][-1].split()[1])


a1 = TMP / "a1.wav"
run(["ffmpeg", "-y", "-i", NARR, "-af", "loudnorm=I=-14:TP=-1:LRA=7,aresample=48000", "-t", f"{DUR:.3f}", a1])
corr = -14 - lufs(a1)
aud = TMP / "audio.wav"
run(["ffmpeg", "-y", "-i", a1, "-af", f"volume={corr:.2f}dB,alimiter=limit=0.891:level=disabled", aud])
run(["ffmpeg", "-y", "-i", VID, "-i", aud, "-map", "0:v", "-map", "1:a", "-c:v", "copy", "-c:a", "aac", "-b:a", "192k",
     "-ar", "48000", "-shortest", "-movflags", "+faststart", saida])
l_fin = lufs(saida)
if abs(l_fin + 14) > 0.15:  # o AAC muda a medida: corrige o ganho e mede de novo
    aud2 = TMP / "audio2.wav"
    run(["ffmpeg", "-y", "-i", aud, "-af", f"volume={-14 - l_fin:.2f}dB,alimiter=limit=0.891:level=disabled", aud2])
    run(["ffmpeg", "-y", "-i", VID, "-i", aud2, "-map", "0:v", "-map", "1:a", "-c:v", "copy", "-c:a", "aac", "-b:a", "192k",
         "-ar", "48000", "-shortest", "-movflags", "+faststart", saida])
print(f"pronto: {saida} {dur(saida):.2f} s, {lufs(saida):.1f} LUFS")
for f in TMP.iterdir():
    if f.name != "base.mp4":
        shutil.rmtree(f) if f.is_dir() else f.unlink()
