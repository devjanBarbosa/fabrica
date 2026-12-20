"""Monta o anúncio de ranking da farmacêutica (np-video-ranking-01), no padrão da 196248483.

Uso: .venv/bin/python editar_ranking.py <pasta> [--so-video] [--ate <s>]

Entradas: cortes.json (planos), edicao.json (título, notas, legenda, trilha), planos.json (trechos de lip-sync),
narracao/narracao-final.mp3 e narracao/tempos.json (palavras do roteiro com tempo).
Tipos de plano: fala (trecho do OmniHuman, zoom opcional), broll (broll-videos/<fonte>.mp4),
imagem (broll-imagens/<fonte>.png parada com zoom lento), oferta (imagem + selo animado .mov com alfa).
A camada de texto (legenda, título, notas) vira texto.mov (qtrle) antes do overlay (regra dos batches 3).
"""
import json
import re
import shutil
import subprocess
import sys
from pathlib import Path

from PIL import Image, ImageDraw, ImageFilter, ImageFont

W, H, FPS = 1080, 1920, 30
PASTA = Path(sys.argv[1]).resolve()
SO_VIDEO = "--so-video" in sys.argv
ATE = float(sys.argv[sys.argv.index("--ate") + 1]) if "--ate" in sys.argv else None
FONTES = Path("/Users/derickcarneiro/Documents/good-herb/ads/agente-edicao/fontes")
TMP = PASTA / "edicao-tmp"


def run(cmd):
    r = subprocess.run([str(c) for c in cmd], capture_output=True, text=True)
    if r.returncode != 0:
        sys.exit(f"falhou: {' '.join(map(str, cmd[:12]))}...\n{r.stderr[-2500:]}")
    return r.stdout


def dur(p):
    return float(run(["ffprobe", "-v", "error", "-show_entries", "format=duration", "-of", "csv=p=0", p]))


def q(t):
    return round(t * FPS)


cfg = json.loads((PASTA / "edicao.json").read_text())
cortes = json.loads((PASTA / "cortes.json").read_text())["cortes"]
trechos = {t["id"]: t for t in json.loads((PASTA / "planos.json").read_text())["trechos"]}
narr = PASTA / "narracao" / "narracao-final.mp3"
DUR = dur(narr) if ATE is None else ATE
cortes = [c for c in cortes if c["inicio_s"] < DUR]
for i, c in enumerate(cortes):
    c["fim_s"] = cortes[i + 1]["inicio_s"] if i + 1 < len(cortes) else DUR

if TMP.exists():
    shutil.rmtree(TMP)
(TMP / "clipes").mkdir(parents=True)
(TMP / "camadas").mkdir()

# ------------------------------------------------------------------ 1. clipes
clipes = []
CACHE = PASTA / "edicao-cache-base.mp4"
REUSA = "--reusar-base" in sys.argv and CACHE.exists()
for c in ([] if REUSA else cortes):
    n = q(c["fim_s"]) - q(c["inicio_s"])
    out = TMP / "clipes" / f"{c['id']:02d}.mp4"
    enc = ["-frames:v", str(n), "-an", "-c:v", "h264_videotoolbox", "-b:v", "14M", "-pix_fmt", "yuv420p",
           "-r", str(FPS), out]
    if c["tipo"] == "fala":
        t = trechos[c["fonte"]]
        tv = PASTA / "trechos-videos" / f"T{int(t['id'][1:]):02d}.mp4"
        ss = max(0.0, c["inicio_s"] - t["inicio_s"])
        z = c.get("zoom", 1.0)
        f = (f"[0:v]fps={FPS},scale=720:1280,setsar=1,tpad=stop_mode=clone:stop_duration=3,"
             f"crop=iw/{z}:ih/{z}:(iw-iw/{z})/2:(ih-ih/{z})*0.25,scale={W}:{H}:flags=lanczos,setsar=1,format=yuv420p")
        run(["ffmpeg", "-y", "-ss", f"{ss:.3f}", "-i", tv, "-filter_complex", f, *enc])
    elif c["tipo"] == "broll":
        v = PASTA / "broll-videos" / f"{c['fonte']}.mp4"
        d = c.get("usar_s", dur(v) - c.get("ss", 0.0))
        vel = min(1.0, max(c.get("vel_min", 0.6), d / (n / FPS)))
        f = (f"[0:v]scale={W}:{H}:force_original_aspect_ratio=increase,crop={W}:{H},setsar=1,"
             f"setpts=(PTS-STARTPTS)/{vel:.4f},fps={FPS},tpad=stop_mode=clone:stop_duration=4,format=yuv420p")
        run(["ffmpeg", "-y", "-ss", f"{c.get('ss', 0.0):.3f}", "-i", v, "-filter_complex", f, *enc])
    elif c["tipo"] == "imagem":
        img = PASTA / "broll-imagens" / f"{c['fonte']}.png"
        z = c.get("zoom", 0.05)
        f = (f"[0:v]scale={W * 2}:{H * 2}:force_original_aspect_ratio=increase,crop={W * 2}:{H * 2},setsar=1,"
             f"zoompan=z='1+{z}*on/{max(n, 1)}':x='iw/2-(iw/zoom/2)':y='ih/2-(ih/zoom/2)':d=1:s={W}x{H}:fps={FPS},format=yuv420p")
        run(["ffmpeg", "-y", "-loop", "1", "-framerate", str(FPS), "-i", img, "-filter_complex", f, *enc])
    elif c["tipo"] == "oferta":
        img, selo = (PASTA / c["img"]).resolve(), (PASTA / c["selo"]).resolve()
        sw = c["selo_w"]
        x, y = round(c["selo_cx"] - sw / 2), round(c["selo_cy"] - sw / 2)
        f = (f"[0:v]scale={W * 2}:{H * 2}:force_original_aspect_ratio=increase,crop={W * 2}:{H * 2},setsar=1,"
             f"zoompan=z='1+0.04*on/{max(n, 1)}':x='iw/2-(iw/zoom/2)':y='ih/2-(ih/zoom/2)':d=1:s={W}x{H}:fps={FPS}[b];"
             f"[1:v]fps={FPS},scale={sw}:{sw},format=rgba[s];[b][s]overlay={x}:{y}:eof_action=repeat,format=yuv420p")
        run(["ffmpeg", "-y", "-loop", "1", "-framerate", str(FPS), "-i", img, "-i", selo, "-filter_complex", f, *enc])
    clipes.append(out)
    print(f"plano {c['id']:2d} {c['tipo']:6s} {c['fonte']:14s} {c['inicio_s']:7.2f}-{c['fim_s']:7.2f}", flush=True)

base = TMP / "base.mp4"
if REUSA:
    shutil.copy(CACHE, base)
else:
    (TMP / "clipes.txt").write_text("".join(f"file '{c}'\n" for c in clipes))
    run(["ffmpeg", "-y", "-f", "concat", "-safe", "0", "-i", TMP / "clipes.txt", "-c", "copy", base])
    if "--guardar-base" in sys.argv:
        shutil.copy(base, CACHE)
shutil.rmtree(TMP / "clipes")

# ------------------------------------------------------------------ 2. legenda
tp = json.loads((PASTA / "narracao" / "tempos.json").read_text())
pal = tp["palavras"]
norm = lambda s: re.sub(r"[^a-z0-9]", "", s.lower())  # noqa: E731
FRASES = [
    (("six", "hundred", "milligrams"), "600 MG"), (("six", "hundred"), "600"), (("twentysix",), "26"),
    (("one", "to", "ten"), "1 TO 10"), (("fiftyfifty",), "50/50"), (("fiftyone", "percent"), "51%"),
    (("thirtytwo",), "32%"), (("nineteen", "dollars"), "$19"), (("ninety",), "90"),
    (("three",), "3"), (("six",), "6"), (("four",), "4"), (("five",), "5"), (("ten",), "10"),
]
toks = []
i = 0
while i < len(pal):
    w = pal[i]
    feito = False
    for seq, disp in FRASES:
        k = len(seq)
        if tuple(norm(x["palavra"]) for x in pal[i:i + k]) == seq:
            fim_pont = re.search(r"[.,?!]+$", pal[i + k - 1]["palavra"])
            toks.append({"txt": disp, "pont": fim_pont.group(0) if fim_pont else "", "ini": w["inicio"],
                         "fim": pal[i + k - 1]["fim"], "cena": w["cena"]})
            i += k
            feito = True
            break
    if feito:
        continue
    raw = w["palavra"]
    if norm(raw) == "two" and i + 1 < len(pal) and norm(pal[i + 1]["palavra"]) != "stop":
        raw = "2" + re.sub(r"^[A-Za-z]+", "", raw)
    m = re.search(r"[.,?!]+$", raw)
    txt = re.sub(r"[.,?!\"“”]+$", "", raw).strip("\"“”")
    toks.append({"txt": txt.upper(), "pont": m.group(0) if m else "", "ini": w["inicio"], "fim": w["fim"], "cena": w["cena"]})
    i += 1
for t in toks:
    t["txt"] = t["txt"].upper()

# destaques: palavras em negrito na coluna "Texto na tela" do roteiro
rot = (PASTA / "roteiro.md").read_text()
negrito = set()
for linha in rot.splitlines():
    if re.match(r"^\| (\d+) \|", linha):
        col = linha.split("|")[5]
        for b in re.findall(r"\*\*(.+?)\*\*", col):
            for x in b.upper().replace(",", " ").split():
                negrito.add(x.strip("?!.\"“”()"))
PARADAS = {"A", "THE", "OF", "TO", "IN", "ON", "IS", "IT", "YOU", "YOUR", "AND", "FOR", "I", "I'M", "IT'S", "SO",
           "THAT", "THIS", "BUT", "OR", "AT", "BY", "WITH", "ARE", "BE", "MY", "ME", "WHAT", "ONE", "THEY", "HE",
           "HIS", "WAS", "WERE", "AN", "IF", "NOT", "ALL", "FROM", "THAT'S", "THERE", "THEIR", "HERE"}
LG = cfg["legenda"]
grupos, at = [], []
for k, t in enumerate(toks):
    at.append(t)
    nxt = toks[k + 1] if k + 1 < len(toks) else None
    chars = sum(len(x["txt"]) + 1 for x in at)
    quebra = (re.search(r"[.?!]", t["pont"]) or len(at) >= LG["max_palavras"] or
              (nxt and chars + len(nxt["txt"]) > LG["max_caracteres"]) or ("," in t["pont"] and len(at) >= 2) or
              (nxt and nxt["ini"] - t["fim"] > 0.45) or (nxt and nxt["cena"] != t["cena"]))
    if quebra or nxt is None:
        grupos.append(at)
        at = []
legendas = []
for k, g in enumerate(grupos):
    t0 = g[0]["ini"]
    prox = grupos[k + 1][0]["ini"] if k + 1 < len(grupos) else DUR
    t1 = prox if prox - g[-1]["fim"] < 0.7 else g[-1]["fim"] + 0.35
    cand = sorted([j for j, x in enumerate(g) if x["txt"].strip("?!.") in negrito and x["txt"] not in PARADAS],
                  key=lambda j: -len(g[j]["txt"]))
    if not cand or (len(g[cand[0]]["txt"]) < 4 and any(len(x["txt"]) > 4 and x["txt"] not in PARADAS for x in g)):
        cand = sorted([j for j, x in enumerate(g) if x["txt"] not in PARADAS], key=lambda j: -len(g[j]["txt"]))[:1]
    legendas.append(([(x["txt"], j in cand[:1]) for j, x in enumerate(g)], t0, t1))
(TMP / "legendas.txt").write_text("\n".join(f"{a:7.2f} {b:7.2f} " + " ".join(f"[{t}]" if d else t for t, d in it)
                                            for it, a, b in legendas))


def fonte(nome, alt_maiuscula):
    f = ImageFont.truetype(str(FONTES / nome), 100)
    b = f.getbbox("H")
    return ImageFont.truetype(str(FONTES / nome), round(100 * alt_maiuscula / (b[3] - b[1])))


F_LEG = fonte(cfg["fonte_legenda"], LG["altura_maiuscula_px"])
AMARELO = (255, 222, 0)


def desenha_legenda(cam, itens, cy):
    f = F_LEG
    esp = f.getlength(" ")
    larg = sum(f.getlength(t) for t, _ in itens) + esp * (len(itens) - 1)
    if larg > W * 0.86:
        f = fonte(cfg["fonte_legenda"], LG["altura_maiuscula_px"] * W * 0.86 / larg)
        esp = f.getlength(" ")
        larg = sum(f.getlength(t) for t, _ in itens) + esp * (len(itens) - 1)
    hb = f.getbbox("H")
    y = cy - (hb[1] + hb[3]) / 2
    x0 = W / 2 - larg / 2
    sombra = Image.new("L", (W, H), 0)
    ds = ImageDraw.Draw(sombra)
    x = x0
    for t, _ in itens:
        ds.text((x, y + 3), t, font=f, fill=255, stroke_width=7, stroke_fill=255)
        x += f.getlength(t) + esp
    pr = Image.new("RGBA", (W, H), (0, 0, 0, 0))
    pr.putalpha(sombra.filter(ImageFilter.GaussianBlur(6)).point(lambda v: int(v * 0.55)))
    cam.alpha_composite(pr)
    d = ImageDraw.Draw(cam)
    x = x0
    for t, dst in itens:
        d.text((x, y), t, font=f, fill=(AMARELO if dst else (255, 255, 255)) + (255,), stroke_width=5,
               stroke_fill=(0, 0, 0, 255))
        x += f.getlength(t) + esp


# ------------------------------------------------------------------ 3. título e notas
TI = cfg["titulo"]


def emoji(ch, altura):
    fe = ImageFont.truetype("/System/Library/Fonts/Apple Color Emoji.ttc", 160)
    em = Image.new("RGBA", (220, 220), (0, 0, 0, 0))
    ImageDraw.Draw(em).text((0, 0), ch, font=fe, embedded_color=True)
    em = em.crop(em.getbbox())
    return em.resize((round(em.width * altura / em.height), altura), Image.LANCZOS)


def desenha_titulo(cam):
    d = ImageDraw.Draw(cam)
    blocos = []
    for texto, cor, cap in TI["linhas"]:
        f = fonte(cfg["fonte_titulo"], cap)
        em = None
        if "\U0001F3C6" in texto:
            texto = texto.replace("\U0001F3C6", "").rstrip()
            em = emoji("\U0001F3C6", round(cap * 1.35))
        lw = f.getlength(texto) + (em.width + 8 if em else 0)
        blocos.append((texto, cor, f, em, lw, cap))
    padx, pady, gap = 16, 11, 4
    alturas = [cap + 2 * pady + 10 for *_, cap in blocos]
    y = TI["centro_y"] * H - (sum(alturas) + gap * (len(blocos) - 1)) / 2
    for (texto, cor, f, em, lw, cap), ah in zip(blocos, alturas):
        x = W / 2 - lw / 2
        d.rounded_rectangle([x - padx, y, x + lw + padx, y + ah], 9, fill=(255, 255, 255, 255))
        hb = f.getbbox("H")
        ty = y + ah / 2 - (hb[1] + hb[3]) / 2
        d.text((x, ty), texto, font=f, fill=tuple(cor) + (255,))
        if em:
            cam.alpha_composite(em, (round(x + f.getlength(texto) + 8), round(y + ah / 2 - em.height / 2)))
        y += ah + gap


F_NOTA = fonte(cfg["fonte_nota"], 118)


def desenha_nota(cam, nt):
    cor = (232, 30, 36) if nt["cor"] == "vermelho" else (38, 196, 74)
    t = nt["texto"]
    bb = F_NOTA.getbbox(t, stroke_width=9)
    x = nt["cx"] * W - (bb[0] + bb[2]) / 2
    y = nt["cy"] * H - (bb[1] + bb[3]) / 2
    sombra = Image.new("L", (W, H), 0)
    ImageDraw.Draw(sombra).text((x, y + 6), t, font=F_NOTA, fill=255, stroke_width=12, stroke_fill=255)
    pr = Image.new("RGBA", (W, H), (0, 0, 0, 0))
    pr.putalpha(sombra.filter(ImageFilter.GaussianBlur(8)).point(lambda v: int(v * 0.5)))
    cam.alpha_composite(pr)
    ImageDraw.Draw(cam).text((x, y), t, font=F_NOTA, fill=cor + (255,), stroke_width=9, stroke_fill=(0, 0, 0, 255))


notas = [(n["t"], min(DUR, n["t"] + n["dur"]), n) for n in cfg["notas"] if n["t"] < DUR]


def corte_em(t):
    for c in cortes:
        if c["inicio_s"] <= t < c["fim_s"]:
            return c
    return cortes[-1]


# ------------------------------------------------------------------ 4. camada de texto -> texto.mov
marcos = {0.0, DUR, TI["t0"], TI["t1"]}
for _, a, b in legendas:
    marcos.update((a, b))
for a, b, _ in notas:
    marcos.update((a, b))
marcos.update(c["inicio_s"] for c in cortes)
marcos = sorted(m for m in marcos if 0 <= m <= DUR)
cache, seq = {}, []
cyf = LG.get("centro_y_por_fonte", {})
for a, b in zip(marcos, marcos[1:]):
    nq = q(b) - q(a)
    if nq <= 0:
        continue
    m = (a + b) / 2
    nt = [k for k, (x0, x1, _) in enumerate(notas) if x0 <= m < x1]
    lg = [] if nt else [k for k, (_, x0, x1) in enumerate(legendas) if x0 <= m < x1]
    tit = TI["t0"] <= m < TI["t1"]
    cy = cyf.get(corte_em(m)["fonte"], LG["centro_y"]) * H
    chave = (tuple(nt), tuple(lg), tit, cy)
    if chave not in cache:
        cam = Image.new("RGBA", (W, H), (0, 0, 0, 0))
        if tit:
            desenha_titulo(cam)
        for k in nt:
            desenha_nota(cam, notas[k][2])
        for k in lg:
            desenha_legenda(cam, legendas[k][0], cy)
        arq = TMP / "camadas" / f"c{len(cache):04d}.png"
        cam.save(arq, compress_level=1)
        cache[chave] = arq
    seq.append((cache[chave], nq))
lst = TMP / "camadas.txt"
lst.write_text("".join(f"file '{f}'\nduration {n / FPS:.6f}\n" for f, n in seq) + f"file '{seq[-1][0]}'\n")
texto = TMP / "texto.mov"
run(["ffmpeg", "-y", "-f", "concat", "-safe", "0", "-i", lst, "-vf", f"fps={FPS},format=argb", "-frames:v", str(q(DUR)),
     "-c:v", "qtrle", texto])
video = TMP / "video.mp4"
run(["ffmpeg", "-y", "-i", base, "-i", texto, "-filter_complex", "[0:v][1:v]overlay=0:0:format=auto,format=yuv420p",
     "-frames:v", str(q(DUR)), "-c:v", "h264_videotoolbox", "-b:v", "6M", "-pix_fmt", "yuv420p",
     "-r", str(FPS), video])
(TMP / "texto.mov").unlink()
print(f"camada: {len(cache)} estados, {len(legendas)} blocos de legenda", flush=True)


# ------------------------------------------------------------------ 5. áudio
def lufs(p):
    o = subprocess.run(["ffmpeg", "-hide_banner", "-i", str(p), "-af", "ebur128", "-f", "null", "-"],
                       capture_output=True, text=True).stderr
    return float([l for l in o.splitlines() if l.strip().startswith("I:")][-1].split()[1])


tri = cfg["trilha"]
g = (lufs(narr) - tri["abaixo_da_voz_db"]) - lufs(PASTA / tri["arquivo"])
fc = (f"[1:a]atrim=0:{DUR:.3f},volume={g:.2f}dB,afade=t=in:d=0.5,afade=t=out:st={DUR - tri['fade_out_s']:.3f}:d={tri['fade_out_s']}[m];"
      f"[0:a]atrim=0:{DUR:.3f}[v];[v][m]amix=inputs=2:normalize=0:duration=first,"
      f"loudnorm=I={cfg['lufs']}:TP={cfg['pico_dbtp']}:LRA=7,aresample=48000[a]")
a1 = TMP / "a1.wav"
run(["ffmpeg", "-y", "-i", narr, "-stream_loop", "-1", "-i", PASTA / tri["arquivo"], "-filter_complex", fc, "-map", "[a]",
     "-t", f"{DUR:.3f}", a1])
audio = TMP / "audio.wav"
fonte_a = a1
for _ in range(4):  # ganho + limitador até chegar no alvo (o limitador come um pouco a cada passada)
    corr = cfg["lufs"] - lufs(fonte_a)
    if abs(corr) < 0.15 and fonte_a != a1:
        break
    tmp_a = TMP / f"a_{_}.wav"
    run(["ffmpeg", "-y", "-i", fonte_a, "-af", f"volume={corr + 0.1:.2f}dB,alimiter=limit={10 ** (cfg['pico_dbtp'] / 20):.4f}:level=disabled",
         tmp_a])
    fonte_a = tmp_a
shutil.copy(fonte_a, audio)
saida = PASTA / cfg["saida"]
if ATE is not None:
    saida = saida.with_name(saida.stem + f"-teste-{int(ATE)}s.mp4")
saida.parent.mkdir(parents=True, exist_ok=True)
run(["ffmpeg", "-y", "-i", video, "-i", audio, "-map", "0:v", "-map", "1:a", "-c:v", "copy", "-c:a", "aac", "-b:a", "192k",
     "-ar", "48000", "-shortest", "-movflags", "+faststart", saida])
print(f"pronto: {saida} ({dur(saida):.2f} s), áudio {lufs(saida):.1f} LUFS", flush=True)
shutil.rmtree(TMP)
