"""Monta anúncio de personagem falando com lip-sync + b-roll (Q&A em selfie, médico em green screen).

Uso: .venv/bin/python editar_falado.py <pasta-do-criativo>

Derivado do editar_autoridade.py (que continua valendo para a enfermeira). O que muda:
- tipos de plano: fala (personagem em tela cheia), close (zoom de recorte), broll (b-roll em tela cheia),
  split (personagem na metade de cima + insert na metade de baixo) e pip (b-roll em tela cheia + personagem
  recortada do fundo verde num canto);
- chroma (edicao.json "chroma"): a personagem foi gerada em fundo verde; em "fala"/"close" ela entra
  sobre a imagem de estúdio (edicao.json "estudio.fundo") e em "pip" sobre o b-roll;
- b-roll: broll-videos/<nome>.mp4 ou, se não houver vídeo, broll-imagens/<nome>.png parado com zoom lento
  (planos de texto legível e bloqueados). <nome> = plano["broll"] ou plano-NN;
- vários balões "Reply to" (edicao.json "comentarios"), textos de cena ("textos": YES ✅, WEEK 2...),
  faixa fixa no topo ("faixa_topo", com linhas e palavras em destaque), selos por plano;
- legenda do texto do roteiro com tempos do Whisper, altura por tipo de plano e karaokê opcional
  (palavra falada em amarelo, "legenda.karaoke": true);
- trilha opcional; a velocidade já vem aplicada na narração (montar_narracao.py).
"""
import difflib
import json
import re
import shutil
import subprocess
import sys
from pathlib import Path

from PIL import Image, ImageDraw, ImageFilter, ImageFont

W, H, FPS = 1080, 1920, 30
AGENTE = Path(__file__).resolve().parent.parent
PASTA = Path(sys.argv[1]).resolve()
TMP = PASTA / "edicao-tmp"


def run(cmd):
    r = subprocess.run([str(c) for c in cmd], capture_output=True, text=True)
    if r.returncode != 0:
        sys.exit(f"falhou: {' '.join(map(str, cmd[:10]))}...\n{r.stderr[-2500:]}")
    return r.stdout


def dur(path):
    return float(run(["ffprobe", "-v", "error", "-show_entries", "format=duration", "-of", "csv=p=0", path]))


# ScaleBrain (28/11): a fonte de cada texto vem do edicao.json, campo "fontes" ({"legenda": "<arquivo .ttf>", "selo", "nota", "headline"}),
# pela regra de Derick de 28/11 (a fonte é a da referência principal, sempre sem serifa). O arquivo é procurado em fontes/ da pasta
# do vídeo, em AGENTE/fontes, em /System/Library/Fonts/Supplemental/ (Mac) e em /usr/share/fonts/truetype/msttcorefonts/ (máquina). Sem o campo, fica o Montserrat ExtraBold do validado
# (fabrica/ORIGEM.md, "agente-edicao (28/11)", troca 6). O peso de cada texto vem do campo "<papel>_peso" do mesmo "fontes"
# (por exemplo, "legenda_peso": "Bold"); sem ele, fica o peso do validado. O peso só vale nas fontes variáveis.
VARIAVEIS = {"Montserrat-wght.ttf", "TikTokSans-VF.ttf"}


def arquivo_da_fonte(papel="legenda"):
    nome = ((globals().get("cfg") or {}).get("fontes") or {}).get(papel)
    if not nome:
        return AGENTE / "fontes" / "Montserrat-wght.ttf"
    nome = Path(nome).name
    # Na máquina (Debian), as Arial do msttcorefonts têm "_" no lugar do espaço: "Arial Bold.ttf" vira "Arial_Bold.ttf".
    for pasta in (PASTA / "fontes", AGENTE / "fontes", Path("/System/Library/Fonts/Supplemental"), Path("/usr/share/fonts/truetype/msttcorefonts")):
        for variante in (nome, nome.replace(" ", "_")):
            if (pasta / variante).exists():
                return pasta / variante
    sys.exit(f"A fonte {nome} não está nesta máquina")


def peso_de(papel, padrao):
    """O peso que o edicao.json dá ao papel ("fontes": {"<papel>_peso": ...}); sem ele, o peso do validado."""
    return ((globals().get("cfg") or {}).get("fontes") or {}).get(f"{papel}_peso") or padrao


def fonte(tamanho, peso=None, papel="legenda"):
    peso = peso or peso_de(papel, "ExtraBold")
    arquivo = arquivo_da_fonte(papel)
    f = ImageFont.truetype(str(arquivo), tamanho)
    if arquivo.name in VARIAVEIS:
        nomes = [n.decode() if isinstance(n, bytes) else n for n in f.get_variation_names()]
        if peso not in nomes:
            sys.exit(f"O peso {peso} não existe em {arquivo.name}; use um destes: {', '.join(nomes)}")
        f.set_variation_by_name(peso)
    return f


def fonte_por_maiuscula(altura_px, peso=None, papel="legenda"):
    b = fonte(100, peso, papel).getbbox("H")
    return fonte(round(100 * altura_px / (b[3] - b[1])), peso, papel)


def q(t):
    return round(t * FPS)


planos = json.loads((PASTA / "planos.json").read_text())
cfg = json.loads((PASTA / "edicao.json").read_text())
palavras = json.loads((PASTA / planos["palavras"]).read_text())["palavras"]
narracao = PASTA / planos["narracao"]
DUR = dur(narracao)
trechos = {t["id"]: t for t in planos["trechos"]}
lista = planos["planos"]
for i, p in enumerate(lista):
    p["fim_s"] = lista[i + 1]["inicio_s"] if i + 1 < len(lista) else DUR

if TMP.exists():
    shutil.rmtree(TMP)
(TMP / "clipes").mkdir(parents=True)
(TMP / "camadas").mkdir()

# ---------------------------------------------------------------- 1. clipes
CL = cfg.get("close", {"zoom": 1.35, "topo": 0.0})
SP = cfg.get("split", {"y_src": 200})
CH = cfg.get("chroma")
EST = cfg.get("estudio", {})
PIP = cfg.get("pip", {"largura_frac": 0.56, "x_dir_px": 0, "base_px": 0})
HM = H // 2


def trecho_video(p):
    t = trechos[p["trecho"]]
    return PASTA / "trechos-videos" / f"T{int(t['id'][1:]):02d}.mp4", max(0.0, p["inicio_s"] - t["inicio_s"])


def broll_fonte(p, n, w, h):
    """Devolve (args de entrada, filtro que gera [b] em w x h com n quadros)."""
    nome = p.get("broll", f"plano-{p['id']:02d}")
    v = PASTA / "broll-videos" / f"{nome}.mp4"
    if v.exists() and not p.get("parada"):
        d = dur(v) - p.get("broll_ss", 0.0)
        vel = min(1.0, d / (n / FPS))
        return (["-ss", f"{p.get('broll_ss', 0.0):.3f}", "-i", v],
                f"scale={w}:{h}:force_original_aspect_ratio=increase,crop={w}:{h},setsar=1,"
                f"setpts=(PTS-STARTPTS)/{vel:.4f},fps={FPS},tpad=stop_mode=clone:stop_duration=3")
    img = PASTA / "broll-imagens" / f"{nome}.png"
    z = p.get("zoom", 0.06)
    return (["-loop", "1", "-framerate", str(FPS), "-i", img],
            f"scale={w * 2}:{h * 2}:force_original_aspect_ratio=increase,crop={w * 2}:{h * 2},setsar=1,"
            f"zoompan=z='1+{z}*on/{max(n, 1)}':x='iw/2-(iw/zoom/2)':y='ih/2-(ih/zoom/2)':d=1:s={w}x{h}:fps={FPS}")


def chave(entrada):
    """Filtro que recorta o fundo verde da personagem (entrada -> [k], RGBA 720x1280)."""
    cor, sim, mis = CH.get("cor", "0x10B040"), CH.get("similaridade", 0.16), CH.get("mistura", 0.06)
    return (f"{entrada}scale=720:1280,setsar=1,fps={FPS},tpad=stop_mode=clone:stop_duration=3,chromakey={cor}:{sim}:{mis},"
            f"despill=type=green:mix={CH.get('despill', 0.6)},format=rgba[k]")


clipes = []
for p in lista:
    n = q(p["fim_s"]) - q(p["inicio_s"])
    out = TMP / "clipes" / f"{p['id']:02d}.mp4"
    enc = ["-frames:v", str(n), "-an", "-c:v", "libx264", "-crf", "14", "-preset", "fast", "-pix_fmt", "yuv420p", out]
    tipo = p["tipo"]
    zoom_close = p.get("close_zoom", CL["zoom"]) if tipo == "close" else 1.0
    if tipo in ("fala", "close"):
        tv, ss = trecho_video(p)
        if CH:
            fundo = PASTA / EST["fundo"]
            esc = EST.get("escala", 1.0)
            lw = round(W * esc)
            fc = (f"[0:v]scale={W}:{H}:force_original_aspect_ratio=increase,crop={W}:{H},setsar=1[f];"
                  f"{chave('[1:v]')};[k]scale={lw}:-2[k2];"
                  f"[f][k2]overlay=(W-w)/2+{EST.get('x_px', 0)}:H-h+{EST.get('base_px', 0)}:shortest=1[c];")
            ins = ["-loop", "1", "-framerate", str(FPS), "-i", fundo, "-ss", f"{ss:.3f}", "-i", tv]
        else:
            fc = f"[0:v]scale={W}:{H},setsar=1,fps={FPS},tpad=stop_mode=clone:stop_duration=2[c];"
            ins = ["-ss", f"{ss:.3f}", "-i", tv]
        z = zoom_close
        fc += (f"[c]crop=iw/{z}:ih/{z}:(iw-iw/{z})/2:ih*{CL.get('topo', 0.0) if z != 1.0 else 0},"
               f"scale={W}:{H},setsar=1,format=yuv420p")
        run(["ffmpeg", "-y", *ins, "-filter_complex", fc, *enc])
    elif tipo == "broll":
        ins, fb = broll_fonte(p, n, W, H)
        run(["ffmpeg", "-y", *ins, "-filter_complex", f"[0:v]{fb},format=yuv420p", *enc])
    elif tipo == "split":
        tv, ss = trecho_video(p)
        ins, fb = broll_fonte(p, n, W, HM)
        ysrc = p.get("split_y_src", SP["y_src"])
        hsrc = round(720 * HM / W)
        fc = (f"[0:v]{fb}[b];[1:v]scale=720:1280,setsar=1,crop=720:{hsrc}:0:{ysrc},scale={W}:{HM},fps={FPS},"
              f"tpad=stop_mode=clone:stop_duration=2[t];[t][b]vstack,format=yuv420p")
        run(["ffmpeg", "-y", "-ss", f"{ss:.3f}", "-i", tv, *ins, "-filter_complex", fc, *enc])
    elif tipo == "pip":
        tv, ss = trecho_video(p)
        ins, fb = broll_fonte(p, n, W, H)
        lw = round(W * PIP["largura_frac"])
        fc = (f"[0:v]{fb}[b];{chave('[1:v]')};[k]scale={lw}:-2[k2];"
              f"[b][k2]overlay=W-w+{PIP.get('x_dir_px', 0)}:H-h+{PIP.get('base_px', 0)}:shortest=1,format=yuv420p")
        run(["ffmpeg", "-y", *ins, "-ss", f"{ss:.3f}", "-i", tv, "-filter_complex", fc, *enc])
    else:
        sys.exit(f"tipo desconhecido: {tipo}")
    clipes.append(out)
    print(f"plano {p['id']:2d}: {tipo:6s} {n} quadros", flush=True)

lst = TMP / "clipes.txt"
lst.write_text("".join(f"file '{c}'\n" for c in clipes))
base = TMP / "base.mp4"
run(["ffmpeg", "-y", "-f", "concat", "-safe", "0", "-i", lst, "-c", "copy", base])
shutil.rmtree(TMP / "clipes")  # disco cheio (14/11/2026): os clipes já estão no base.mp4

# ---------------------------------------------------------------- 2. legenda (texto do roteiro + tempos do Whisper)
lg = cfg["legenda"]
norm = lambda s: re.sub(r"[^a-z0-9]", "", s.lower())  # noqa: E731
roteiro = [w for w in (PASTA / "narracao" / "fala.txt").read_text().split() if norm(w)]
ouvido = [norm(w["palavra"]) for w in palavras]
sm = difflib.SequenceMatcher(None, [norm(w) for w in roteiro], ouvido, autojunk=False)
ini = [None] * len(roteiro)
for a, b, s in sm.get_matching_blocks():
    for k in range(s):
        ini[a + k] = palavras[b + k]["inicio"]
conhecidos = [i for i, v in enumerate(ini) if v is not None]
for i in range(len(ini)):
    if ini[i] is None:
        ant = max([k for k in conhecidos if k < i], default=None)
        pro = min([k for k in conhecidos if k > i], default=None)
        a = ini[ant] if ant is not None else 0.0
        b = ini[pro] if pro is not None else DUR
        ka = ant if ant is not None else -1
        kb = pro if pro is not None else len(ini)
        ini[i] = a + (b - a) * (i - ka) / (kb - ka)

destaque = [False] * len(roteiro)
rn = [norm(w) for w in roteiro]
for k in [[norm(x) for x in k.split()] for k in lg.get("palavras_destaque", [])]:
    for i in range(len(rn) - len(k) + 1):
        if rn[i:i + len(k)] == k:
            for j in range(i, i + len(k)):
                destaque[j] = True


def mostra(w):
    w = w.strip("\"'“”‘’")
    w = re.sub(r"[.,?!:;]+['\"’”]*$", "", w).strip("'\"‘’“”")
    return w.upper()


blocos, atual = [], []
for i, w in enumerate(roteiro):
    atual.append(i)
    chars = sum(len(roteiro[j]) + 1 for j in atual)
    fim_frase = re.search(r"[.?!]['\"’”]*$", w)
    if fim_frase or len(atual) >= lg.get("max_palavras", 3) or chars > lg.get("max_caracteres", 18) or \
            (w.endswith(",") and len(atual) >= 2):
        blocos.append(atual)
        atual = []
if atual:
    blocos.append(atual)
KARAOKE = lg.get("karaoke", False)
legendas = []  # (itens, t0, t1)  itens = ((texto, destaque), ...)
for k, bl in enumerate(blocos):
    t0 = ini[bl[0]]
    t1 = ini[blocos[k + 1][0]] if k + 1 < len(blocos) else DUR
    if not KARAOKE:
        legendas.append((tuple((mostra(roteiro[j]), destaque[j]) for j in bl), t0, t1))
    else:  # um estado por palavra: a palavra falada fica em destaque
        for m, j in enumerate(bl):
            a = ini[j]
            b = ini[bl[m + 1]] if m + 1 < len(bl) else t1
            legendas.append((tuple((mostra(roteiro[x]), destaque[x] or x == j) for x in bl), a, b))

F_LEG = fonte_por_maiuscula(lg["altura_maiuscula_px"])
COR_D = tuple(lg.get("cor_destaque", [255, 221, 0]))


def tipo_em(t):
    for p in lista:
        if p["inicio_s"] <= t < p["fim_s"]:
            return p["tipo"]
    return "fala"


def desenha_legenda(cam, itens, centro_y):
    esp = F_LEG.getlength(" ")
    larg = sum(F_LEG.getlength(t) for t, _ in itens) + esp * (len(itens) - 1)
    f = F_LEG
    if larg > lg["largura_max_px"]:
        f = fonte(int(F_LEG.size * lg["largura_max_px"] / larg))
        esp = f.getlength(" ")
        larg = sum(f.getlength(t) for t, _ in itens) + esp * (len(itens) - 1)
    hb = f.getbbox("H")
    y = centro_y - (hb[1] + hb[3]) / 2
    x = W / 2 - larg / 2
    sombra = Image.new("L", (W, H), 0)
    ds = ImageDraw.Draw(sombra)
    xx = x
    for t, _ in itens:
        ds.text((xx, y), t, font=f, fill=255, stroke_width=max(4, f.size // 12), stroke_fill=255)
        xx += f.getlength(t) + esp
    sombra = sombra.filter(ImageFilter.GaussianBlur(f.size / 9))
    preto = Image.new("RGBA", (W, H), (0, 0, 0, 0))
    preto.putalpha(sombra.point(lambda v: int(v * 0.8)))
    cam.alpha_composite(preto)
    d = ImageDraw.Draw(cam)
    xx = x
    for t, dst in itens:
        d.text((xx, y), t, font=f, fill=(COR_D if dst else (255, 255, 255)) + (255,),
               stroke_width=max(2, f.size // lg.get("contorno_div", 14)), stroke_fill=(0, 0, 0, 255))
        xx += f.getlength(t) + esp


# ---------------------------------------------------------------- 3. elementos
elementos = []  # (t0, t1, função, esconde_legenda)


def d_coment_fn(cm):
    def d(cam):
        x, y, larg = cm.get("x", 60), cm.get("y", 170), cm.get("largura", 960)
        f1, f2 = fonte(30, "Medium"), fonte(cm.get("tamanho", 42), "Bold")
        linhas, at = [], ""
        for palavra in cm["texto"].split():
            teste = (at + " " + palavra).strip()
            if f2.getlength(teste) > larg - 80:
                linhas.append(at)
                at = palavra
            else:
                at = teste
        linhas.append(at)
        lh = round(f2.size * 1.33)
        alt = 40 + 44 + 18 + len(linhas) * lh + 26
        sombra = Image.new("RGBA", (W, H), (0, 0, 0, 0))
        ImageDraw.Draw(sombra).rounded_rectangle([x, y + 8, x + larg, y + alt + 8], 30, fill=(0, 0, 0, 90))
        cam.alpha_composite(sombra.filter(ImageFilter.GaussianBlur(10)))
        dd = ImageDraw.Draw(cam)
        dd.rounded_rectangle([x, y, x + larg, y + alt], 30, fill=(255, 255, 255, 250))
        dd.ellipse([x + 36, y + 34, x + 80, y + 78], fill=tuple(cm.get("cor_avatar", [150, 150, 150])) + (255,))
        dd.text((x + 96, y + 40), f"Reply to {cm['usuario']}'s comment", font=f1, fill=(110, 110, 110, 255))
        for k, l in enumerate(linhas):
            dd.text((x + 36, y + 102 + k * lh), l, font=f2, fill=(20, 20, 20, 255))
        if cm.get("emoji"):  # emoji colorido (Apple Color Emoji só desenha em 160 px), depois do texto
            fe = ImageFont.truetype("/System/Library/Fonts/Apple Color Emoji.ttc", 160)
            em = Image.new("RGBA", (200, 200), (0, 0, 0, 0))
            ImageDraw.Draw(em).text((0, 0), cm["emoji"], font=fe, embedded_color=True)
            em = em.crop(em.getbbox())
            s = round(f2.size * 1.05)
            em = em.resize((s, round(em.height * s / em.width)), Image.LANCZOS)
            xe = x + 36 + f2.getlength(linhas[-1]) + 12
            cam.alpha_composite(em, (round(xe), round(y + 102 + (len(linhas) - 1) * lh + f2.size * 0.05)))
    return d


def por_plano(d):
    """Permite "plano": id (e "plano_fim") no lugar de t0/t1, com "atraso" opcional."""
    if "plano" in d:
        p0 = next(p for p in lista if p["id"] == d["plano"])
        p1 = next(p for p in lista if p["id"] == d.get("plano_fim", d["plano"]))
        d["t0"], d["t1"] = p0["inicio_s"] + d.get("atraso", 0.0), p1["fim_s"]
    return d


for cm in cfg.get("comentarios", []):
    por_plano(cm)
    elementos.append((cm["t0"], cm["t1"], d_coment_fn(cm), False))

for so in cfg.get("selos", []):
    p0 = next(p for p in lista if p["id"] == so["planos"][0])
    p1 = next(p for p in lista if p["id"] == so["planos"][-1])
    img = Image.open(PASTA / so["arquivo"]).convert("RGBA")
    img = img.crop(img.getbbox())
    img = img.resize((so["largura"], round(img.height * so["largura"] / img.width)), Image.LANCZOS)

    def d_selo(cam, img=img, so=so):
        cam.alpha_composite(img, (round(so["centro"][0] - img.width / 2), round(so["centro"][1] - img.height / 2)))
    elementos.append((p0["inicio_s"] + so.get("atraso", 0.1), p1["fim_s"], d_selo, False))


def d_check(dd, x, y, s):
    dd.rounded_rectangle([x, y, x + s, y + s], round(s * 0.18), fill=(46, 182, 74, 255))
    dd.line([(x + s * 0.22, y + s * 0.52), (x + s * 0.42, y + s * 0.72), (x + s * 0.78, y + s * 0.3)],
            fill=(255, 255, 255, 255), width=max(4, round(s * 0.13)), joint="curve")


for tx in cfg.get("textos", []):
    por_plano(tx)

    def d_texto(cam, tx=tx):
        f = fonte_por_maiuscula(tx.get("altura_maiuscula_px", 120), tx.get("peso", peso_de("headline", "Black")), "headline")
        t = tx["texto"]
        hb = f.getbbox(t)
        lw, lh = hb[2] - hb[0], hb[3] - hb[1]
        s = round(lh * 1.15) if tx.get("check") else 0
        gap = round(lh * 0.3) if s else 0
        total = lw + gap + s
        cy = tx.get("centro_y_px", H / 2)
        x0 = W / 2 - total / 2
        dd = ImageDraw.Draw(cam)
        if tx.get("cor_fundo"):
            px, py = tx.get("pad_x", 50), tx.get("pad_y", 34)
            caixa = [x0 - px, cy - lh / 2 - py, x0 + total + px, cy + lh / 2 + py]
            dd.rounded_rectangle(caixa, tx.get("raio", 24), fill=tuple(tx["cor_fundo"]) + (255,))
            dd.text((x0 - hb[0], cy - lh / 2 - hb[1]), t, font=f, fill=tuple(tx.get("cor_texto", [0, 0, 0])) + (255,))
        else:
            sombra = Image.new("L", (W, H), 0)
            ImageDraw.Draw(sombra).text((x0 - hb[0], cy - lh / 2 - hb[1]), t, font=f, fill=255,
                                        stroke_width=f.size // 10, stroke_fill=255)
            preto = Image.new("RGBA", (W, H), (0, 0, 0, 0))
            preto.putalpha(sombra.filter(ImageFilter.GaussianBlur(f.size / 8)).point(lambda v: int(v * 0.8)))
            cam.alpha_composite(preto)
            dd.text((x0 - hb[0], cy - lh / 2 - hb[1]), t, font=f, fill=tuple(tx.get("cor_texto", [255, 255, 255])) + (255,),
                    stroke_width=max(3, f.size // 14), stroke_fill=(0, 0, 0, 255))
        if s:
            d_check(dd, x0 + lw + gap, cy - s / 2, s)
    elementos.append((tx["t0"], tx["t1"], d_texto, tx.get("esconde_legenda", True)))

fx = cfg.get("faixa_topo")
if fx:
    def d_faixa(cam, fx=fx):
        d = ImageDraw.Draw(cam)
        pad, y0 = fx.get("padding_px", 22), fx.get("y_px", 120)
        linhas = []
        for ln in fx["linhas"]:
            alt_m = ln.get("altura_maiuscula_px", 52)
            f = fonte_por_maiuscula(alt_m, ln.get("peso", peso_de("headline", "ExtraBold")), "headline")
            while f.getlength(ln["texto"]) > W - 2 * fx.get("margem_px", 40) and alt_m > 12:
                alt_m -= 1  # encolhe até caber na largura
                f = fonte_por_maiuscula(alt_m, ln.get("peso", peso_de("headline", "ExtraBold")), "headline")
            linhas.append((ln, f))
        alturas = [round(f.getbbox("H")[3] - f.getbbox("H")[1]) for _, f in linhas]
        esp = fx.get("entre_linhas_px", 22)
        alt = pad * 2 + sum(alturas) + esp * (len(linhas) - 1)
        d.rectangle([0, y0, W, y0 + alt], fill=tuple(fx.get("cor", [215, 38, 30])) + (255,))
        y = y0 + pad
        for (ln, f), ah in zip(linhas, alturas):
            pals = ln["texto"].split()
            sp = f.getlength(" ")
            larg = sum(f.getlength(p) for p in pals) + sp * (len(pals) - 1)
            x = W / 2 - larg / 2
            hb = f.getbbox("H")
            for p in pals:
                cor = fx.get("cor_destaque", [255, 221, 0]) if p.strip("?!.,") in ln.get("destaque", []) else \
                    fx.get("cor_texto", [255, 255, 255])
                d.text((x, y - hb[1]), p, font=f, fill=tuple(cor) + (255,))
                x += f.getlength(p) + sp
            y += ah + esp
    elementos.append((fx.get("t0", 0.0), fx.get("t1", 1e9), d_faixa, False))

# ---------------------------------------------------------------- 4. camada de texto
cy_tipo = lg.get("centro_y_por_tipo", {})
cortes = {0.0, DUR}
for _, a, b in legendas:
    cortes.update((a, b))
for a, b, _, _ in elementos:
    cortes.update((a, b))
cortes.update(p["inicio_s"] for p in lista)
cortes = sorted(c for c in cortes if 0 <= c <= DUR)
cache, seq = {}, []
for a, b in zip(cortes, cortes[1:]):
    if b - a < 1e-3:
        continue
    m = (a + b) / 2
    el = [k for k, (x0, x1, _, _) in enumerate(elementos) if x0 <= m < x1]
    esconde = any(elementos[k][3] for k in el)
    leg = [] if esconde else [k for k, (_, x0, x1) in enumerate(legendas) if x0 <= m < x1]
    cy = cy_tipo.get(tipo_em(m), lg["centro_y_px"])
    chave_c = (tuple(leg), tuple(el), cy)
    if chave_c not in cache:
        cam = Image.new("RGBA", (W, H), (0, 0, 0, 0))
        for k in el:
            elementos[k][2](cam)
        for k in leg:
            desenha_legenda(cam, legendas[k][0], cy)
        arq = TMP / "camadas" / f"c{len(cache):04d}.png"
        cam.save(arq, compress_level=1)
        cache[chave_c] = arq
    seq.append((cache[chave_c], q(b) - q(a)))
camada = TMP / "camadas.txt"
camada.write_text("".join(f"file '{f}'\nduration {n / FPS:.6f}\n" for f, n in seq if n > 0) + f"file '{seq[-1][0]}'\n")
video = TMP / "video.mp4"
run(["ffmpeg", "-y", "-i", base, "-f", "concat", "-safe", "0", "-i", camada, "-filter_complex",
     f"[1:v]fps={FPS},format=rgba[t];[0:v][t]overlay=0:0:eof_action=pass:format=auto,format=yuv420p",
     "-frames:v", str(q(DUR)), "-c:v", "libx264", "-crf", "16", "-preset", "medium", "-pix_fmt", "yuv420p",
     "-r", str(FPS), video])
print(f"camada: {len(cache)} imagens, {len(legendas)} estados de legenda", flush=True)


# ---------------------------------------------------------------- 5. áudio
def lufs(path):
    out = subprocess.run(["ffmpeg", "-hide_banner", "-i", str(path), "-af", "ebur128", "-f", "null", "-"],
                         capture_output=True, text=True).stderr
    return float([l for l in out.splitlines() if l.strip().startswith("I:")][-1].split()[1])


ins = ["-i", narracao]
filtros, rot = [], ["[0:a]"]
tri = cfg.get("trilha")
if tri:
    g = (lufs(narracao) - tri["abaixo_da_voz_db"]) - lufs(PASTA / tri["arquivo"])
    ins += ["-stream_loop", "-1", "-i", PASTA / tri["arquivo"]]
    filtros.append(f"[1:a]atrim=0:{DUR:.3f},volume={g:.2f}dB,afade=t=out:st={DUR - tri['fade_out_s']:.3f}:d={tri['fade_out_s']}[mus]")
    rot.append("[mus]")
for k, e in enumerate(cfg.get("efeitos", [])):
    t0 = e["t"] if "t" in e else next(p for p in lista if p["id"] == e["plano"])["inicio_s"] + e.get("atraso", 0.1)
    ins += ["-i", PASTA / e["arquivo"]]
    ms = int(t0 * 1000)
    filtros.append(f"[{len(rot)}:a]volume={e['db']}dB,adelay={ms}|{ms}[e{k}]")
    rot.append(f"[e{k}]")
alvo = cfg["loudness_final"]
filtros.append("".join(rot) + f"amix=inputs={len(rot)}:normalize=0:duration=first,"
               f"loudnorm=I={alvo['lufs']}:TP={alvo['pico_dbtp']}:LRA=7,aresample=48000[a]")
a1 = TMP / "audio1.wav"
run(["ffmpeg", "-y", *ins, "-filter_complex", ";".join(filtros), "-map", "[a]", "-t", f"{DUR:.3f}", a1])
corr = alvo["lufs"] - lufs(a1)
audio = TMP / "audio.wav"
run(["ffmpeg", "-y", "-i", a1, "-af", f"volume={corr:.2f}dB,alimiter=limit={10 ** (alvo['pico_dbtp'] / 20):.4f}:level=disabled", audio])

saida = PASTA / cfg["saida"]
saida.parent.mkdir(parents=True, exist_ok=True)
vel = cfg.get("velocidade", 1.0)
if vel == 1.0:
    run(["ffmpeg", "-y", "-i", video, "-i", audio, "-map", "0:v", "-map", "1:a", "-c:v", "copy", "-c:a", "aac",
         "-b:a", "192k", "-ar", "48000", "-shortest", "-movflags", "+faststart", saida])
else:  # acelera vídeo e áudio juntos (lip-sync gerado na velocidade natural; a boca continua sincronizada)
    run(["ffmpeg", "-y", "-i", video, "-i", audio, "-filter_complex",
         f"[0:v]setpts=PTS/{vel},fps={FPS}[v];[1:a]atempo={vel}[a]", "-map", "[v]", "-map", "[a]",
         "-c:v", "libx264", "-crf", "18", "-preset", "medium", "-pix_fmt", "yuv420p", "-c:a", "aac",
         "-b:a", "192k", "-ar", "48000", "-shortest", "-movflags", "+faststart", saida])
print(f"pronto: {saida} ({dur(saida):.2f} s), áudio {lufs(audio):.1f} LUFS", flush=True)
if not cfg.get("manter_tmp"):
    shutil.rmtree(TMP)
