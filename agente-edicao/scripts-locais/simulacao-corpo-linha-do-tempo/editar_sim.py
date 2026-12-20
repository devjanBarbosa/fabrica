"""CÓPIA LOCAL de ads/agente-edicao/scripts/editar.py para np-video-simulacao-corpo-01 (batch 3).
Mudanças: fonte Ubuntu Bold; legenda karaokê em grupos de 1 a 3 palavras com palavras-chave em amarelo
(legenda.grupos_max, legenda.destaques); 'titulo_fixo' (caixa branca + faixa vermelha); textos com
'plano_fim' (vários planos) e tipo 'imagem' (PNG colado) e 'seta'.

Monta o anúncio a partir do material bruto aprovado.

Uso: .venv/bin/python editar.py <pasta-do-criativo>

Lê, dentro da pasta do criativo:
  planos.json  -> tempos e fonte (vídeo ou imagem parada) de cada plano
  edicao.json  -> legenda, textos de cena, calendário, efeitos, trilha e trechos dos clipes
  e os arquivos de narração, palavras, vídeos, imagens e áudio que eles apontam.

Segue o padrão de edição em ads/agente-edicao/padrao-de-edicao.md:
  1080x1920, 30 fps, corte seco, legenda uma palavra por vez em caixa alta,
  imagem parada com zoom lento, áudio final em -14 LUFS.
"""
import json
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
    r = subprocess.run(cmd, capture_output=True, text=True)
    if r.returncode != 0:
        sys.exit(f"falhou: {' '.join(map(str, cmd[:6]))}...\n{r.stderr[-2500:]}")
    return r.stdout


def dur(path):
    return float(run(["ffprobe", "-v", "error", "-show_entries", "format=duration",
                      "-of", "csv=p=0", str(path)]))


UBUNTU = str(Path(__file__).resolve().parent.parent / "fontes" / "Ubuntu-B.ttf")


def fonte(tamanho, peso="ExtraBold"):
    return ImageFont.truetype(UBUNTU, tamanho)


def fonte_por_maiuscula(altura_px, peso="ExtraBold"):
    """Tamanho de fonte cuja letra H tem a altura pedida."""
    base = fonte(100, peso)
    b = base.getbbox("H")
    return fonte(round(100 * altura_px / (b[3] - b[1])), peso)


# ---------------------------------------------------------------- dados
planos = json.loads((PASTA / "planos.json").read_text())
cfg = json.loads((PASTA / "edicao.json").read_text())
palavras = json.loads((PASTA / planos["palavras"]).read_text())["palavras"]
narracao = PASTA / planos["narracao"]
DUR = dur(narracao)
lista = planos["planos"]
for i, p in enumerate(lista):
    p["fim_s"] = lista[i + 1]["inicio_s"] if i + 1 < len(lista) else DUR
p_by_id = {p["id"]: p for p in lista}

if TMP.exists():
    shutil.rmtree(TMP)
(TMP / "clipes").mkdir(parents=True)
(TMP / "camadas").mkdir()


# ---------------------------------------------------------------- 1. clipes
def quadros(t):
    return round(t * FPS)


COVER = f"scale={W}:{H}:force_original_aspect_ratio=increase,crop={W}:{H},setsar=1"
clipes = []
for p in lista:
    n = quadros(p["fim_s"]) - quadros(p["inicio_s"])
    alvo = n / FPS
    out = TMP / "clipes" / f"{p['id']:02d}.mp4"
    fonte_p = p["fonte"]
    src = PASTA / fonte_p["arquivo"]
    if fonte_p["tipo"] == "video":
        tr = cfg.get("trechos", {}).get(str(p["id"]), {})
        ini = tr.get("inicio", 0.0)
        fim = tr.get("fim", dur(src))
        disponivel = fim - ini
        # se o trecho é mais curto que o plano, desacelera; se tem 'fim', encaixa o trecho inteiro
        vel = disponivel / alvo if ("fim" in tr or disponivel < alvo) else 1.0
        vf = f"{COVER},setpts=(PTS-STARTPTS)/{vel:.5f},fps={FPS}"
        run(["ffmpeg", "-y", "-ss", f"{ini:.3f}", "-i", str(src), "-vf", vf, "-frames:v", str(n),
             "-an", "-c:v", "libx264", "-crf", "14", "-preset", "fast", "-pix_fmt", "yuv420p", str(out)])
    else:
        zoom = 0.0 if p["id"] in map(int, cfg.get("calendario", {}).get("marcos", {})) else 0.04
        vf = (f"scale={W*2}:{H*2}:force_original_aspect_ratio=increase,crop={W*2}:{H*2},"
              f"zoompan=z='1+{zoom}*on/{max(n-1,1)}':x='iw/2-(iw/zoom/2)':y='ih/2-(ih/zoom/2)'"
              f":d={n}:s={W}x{H}:fps={FPS},setsar=1")
        run(["ffmpeg", "-y", "-loop", "1", "-i", str(src), "-vf", vf, "-frames:v", str(n),
             "-c:v", "libx264", "-crf", "14", "-preset", "fast", "-pix_fmt", "yuv420p", str(out)])
    clipes.append(out)
    print(f"plano {p['id']:2d}: {n} quadros ({fonte_p['tipo']})", flush=True)

lst = TMP / "clipes.txt"
lst.write_text("".join(f"file '{c}'\n" for c in clipes))
base = TMP / "base.mp4"
run(["ffmpeg", "-y", "-f", "concat", "-safe", "0", "-i", str(lst), "-c", "copy", str(base)])


# ---------------------------------------------------------------- 2. legenda
lg = cfg["legenda"]
trocas = lg.get("trocas", {})
juntar = [tuple(j) for j in lg.get("juntar", [])]


def limpa(w):
    # mantém . , / e % só entre dígitos (9.4, 28,000, 50/50, 7.1%); o resto da pontuação sai
    w = w.upper()
    s = ""
    for k, c in enumerate(w):
        meio_num = 0 < k < len(w) - 1 and w[k - 1].isdigit() and w[k + 1].isdigit()
        if c.isalnum() or c in "-'" or (c in ".,/" and meio_num) or (c == "%" and k and w[k - 1].isdigit()):
            s += c
    return s


itens = []  # (texto, inicio)
for w in palavras:
    t = limpa(w["palavra"])
    if not t:
        continue
    if itens and (t.startswith("-") or (itens[-1][0], t) in juntar):
        itens[-1] = (itens[-1][0] + t, itens[-1][1])
        continue
    itens.append((t, w["inicio"]))
itens = [(trocas.get(t, t), ini) for t, ini in itens]
# fim de frase/vírgula na palavra original, para quebrar os grupos
pausas = set()
for w in palavras:
    if w["palavra"].rstrip()[-1:] in ".,?!;:":
        pausas.add(round(w["inicio"], 3))
fins = {}
for k, (t, ini) in enumerate(itens):
    fins[k] = itens[k + 1][1] if k + 1 < len(itens) else DUR
# a palavra com pontuação: procura pelo início da última palavra juntada
inicio_por_item = [ini for _, ini in itens]
GMAX = lg.get("grupos_max", 3)
DEST = set(x.upper() for x in lg.get("destaques", []))
grupos, atual = [], []
for k, (t, ini) in enumerate(itens):
    atual.append(k)
    prox = itens[k + 1][1] if k + 1 < len(itens) else None
    # pontuação: alguma palavra original que começa entre ini e prox termina com pontuação
    tem_pausa = any(ini - 1e-3 <= w["inicio"] < (prox if prox is not None else 1e9) - 1e-3 and w["palavra"].rstrip()[-1:] in ".,?!;:"
                    for w in palavras)
    gap = (prox - ini) if prox is not None else 0
    txt = " ".join(itens[j][0] for j in atual)
    if len(atual) >= GMAX or tem_pausa or prox is None or len(txt) >= 13 or gap > 0.75:
        grupos.append(atual)
        atual = []
legendas = []
for g in grupos:
    pal = [(itens[j][0], (255, 221, 0) if itens[j][0].strip("-%") in DEST or itens[j][0] in DEST else (255, 255, 255)) for j in g]
    legendas.append((tuple(pal), itens[g[0]][1], fins[g[-1]]))

F_LEG = fonte_por_maiuscula(lg["altura_maiuscula_px"])


def legenda_grupo(cam, pal, f, cx, cy, largura_max):
    esp = f.getlength(" ")
    total = sum(f.getlength(t) for t, _ in pal) + esp * (len(pal) - 1)
    while total > largura_max and f.size > 24:
        f = fonte(f.size - 3)
        esp = f.getlength(" ")
        total = sum(f.getlength(t) for t, _ in pal) + esp * (len(pal) - 1)
    hb = f.getbbox("H")
    y = cy - (hb[1] + hb[3]) / 2
    x = cx - total / 2
    sw = max(5, f.size // 9)
    sombra = Image.new("L", (W, H), 0)
    ds = ImageDraw.Draw(sombra)
    xx = x
    for t, _ in pal:
        ds.text((xx, y + 6), t, font=f, fill=255, stroke_width=sw, stroke_fill=255)
        xx += f.getlength(t) + esp
    sombra = sombra.filter(ImageFilter.GaussianBlur(6))
    preto = Image.new("RGBA", (W, H), (0, 0, 0, 0))
    preto.putalpha(sombra.point(lambda v: int(v * 0.6)))
    cam.alpha_composite(preto)
    d = ImageDraw.Draw(cam)
    for t, cor in pal:
        d.text((x, y), t, font=f, fill=cor + (255,), stroke_width=sw, stroke_fill=(0, 0, 0, 255))
        x += f.getlength(t) + esp


def texto_com_sombra(cam, texto, f, cx, cy, cor=(255, 255, 255), largura_max=None):
    """Texto centrado em (cx, cy) com sombra preta suave e contorno fino."""
    if largura_max:
        while f.getlength(texto) > largura_max and f.size > 20:
            f = fonte(f.size - 2)
    b = f.getbbox(texto)
    x = cx - (b[0] + b[2]) / 2
    y = cy - (f.getbbox("H")[1] + f.getbbox("H")[3]) / 2
    sombra = Image.new("L", (W, H), 0)
    ImageDraw.Draw(sombra).text((x, y), texto, font=f, fill=255,
                                stroke_width=max(4, f.size // 14), stroke_fill=255)
    sombra = sombra.filter(ImageFilter.GaussianBlur(f.size / 10))
    preto = Image.new("RGBA", (W, H), (0, 0, 0, 0))
    preto.putalpha(sombra.point(lambda v: int(v * 0.85)))
    cam.alpha_composite(preto)
    ImageDraw.Draw(cam).text((x, y), texto, font=f, fill=cor + (255,),
                             stroke_width=max(2, f.size // 30), stroke_fill=(0, 0, 0, 255))


# ---------------------------------------------------------------- 3. elementos de cena
cal = cfg.get("calendario", {})
F_TIT_CAL = fonte_por_maiuscula(cal.get("titulo_altura_maiuscula_px", 95)) if cal else None
elementos = []  # (t0, t1, função de desenho)
efeitos_extra = []

for pid, m in cal.get("marcos", {}).items():
    p = p_by_id[int(pid)]
    t0, t1 = p["inicio_s"], p["fim_s"]
    anteriores = 0
    for outro, mm in cal["marcos"].items():
        if int(outro) < int(pid):
            anteriores = max(anteriores, mm["dias"])
    novos = m["dias"] - anteriores
    janela = (t1 - t0) * 0.75
    for d in range(m["dias"]):
        aparece = t0 if d < anteriores else t0 + 0.08 + janela * (d - anteriores) / max(novos, 1)
        col, lin = d % 7, d // 7
        cx, cy, s = cal["colunas_x"][col], cal["linhas_y"][lin], cal["tamanho_x_px"] / 2

        def desenha_x(cam, cx=cx, cy=cy, s=s):
            dr = ImageDraw.Draw(cam)
            for a, b in (((cx - s, cy - s), (cx + s, cy + s)), ((cx - s, cy + s), (cx + s, cy - s))):
                dr.line([a, b], fill=(120, 0, 0, 255), width=34)
                dr.line([a, b], fill=(230, 30, 30, 255), width=24)
        elementos.append((aparece, t1, desenha_x))
        if d >= anteriores and (novos <= 7 or (d - anteriores) % 2 == 0):
            efeitos_extra.append({"arquivo": cfg["efeito_x_calendario"]["arquivo"], "t": aparece,
                                  "db": cfg["efeito_x_calendario"]["db"]})

    def desenha_titulo(cam, titulo=m["titulo"]):
        texto_com_sombra(cam, titulo, F_TIT_CAL, W / 2, cal["titulo_centro_y_px"])
    elementos.append((t0, t1, desenha_titulo))

tf = cfg.get("titulo_fixo")
if tf:
    def d_tf(cam, tf=tf):
        y = tf["topo_y"]
        for ln in tf["linhas"]:
            f = fonte_por_maiuscula(ln["altura_maiuscula_px"])
            b = f.getbbox(ln["texto"])
            pad_x, pad_y = 30, int(ln["altura_maiuscula_px"] * 0.45)
            larg = (b[2] - b[0]) + 2 * pad_x
            alt = ln["altura_maiuscula_px"] + 2 * pad_y
            x0 = (W - larg) / 2
            ImageDraw.Draw(cam).rectangle([x0, y, x0 + larg, y + alt], fill=tuple(ln["fundo"]) + (255,))
            hb = f.getbbox("H")
            ImageDraw.Draw(cam).text((x0 + pad_x - b[0], y + alt / 2 - (hb[1] + hb[3]) / 2), ln["texto"], font=f,
                                     fill=tuple(ln["cor"]) + (255,))
            y += alt
    elementos.append((tf.get("inicio", 0.0), p_by_id[tf["ate_plano"]]["fim_s"], d_tf))

for tx in cfg.get("textos", []):
    p = p_by_id[tx["plano"]]
    t0, t1 = p["inicio_s"], p_by_id[tx.get("plano_fim", tx["plano"])]["fim_s"]
    t0 = tx.get("inicio_abs", t0)
    if tx["tipo"] == "imagem":
        img = Image.open(PASTA / tx["arquivo"]).convert("RGBA")
        img = img.resize((tx["largura"], round(img.height * tx["largura"] / img.width)), Image.LANCZOS)

        def d_img(cam, tx=tx, img=img):
            cam.alpha_composite(img, (round(tx["centro"][0] - img.width / 2), round(tx["centro"][1] - img.height / 2)))
        elementos.append((t0 + tx.get("atraso", 0.1), t1, d_img))
        continue
    if tx["tipo"] == "seta":
        def d_seta(cam, tx=tx):
            cx, cy, s = tx["centro"][0], tx["centro"][1], tx.get("tamanho", 120)
            d = ImageDraw.Draw(cam)
            pts = [(cx - s * 0.25, cy - s), (cx + s * 0.25, cy - s), (cx + s * 0.25, cy), (cx + s * 0.6, cy),
                   (cx, cy + s * 0.7), (cx - s * 0.6, cy), (cx - s * 0.25, cy)]
            d.polygon(pts, fill=(255, 255, 255, 255), outline=(0, 0, 0, 255), width=6)
        elementos.append((t0 + tx.get("atraso", 0.1), t1, d_seta))
        continue
    if tx["tipo"] == "titulo":
        if tx.get("fonte_arquivo"):
            _b = ImageFont.truetype(tx["fonte_arquivo"], 100).getbbox("H")
            f = ImageFont.truetype(tx["fonte_arquivo"], round(100 * tx["altura_maiuscula_px"] / (_b[3] - _b[1])))
        else:
            f = fonte_por_maiuscula(tx["altura_maiuscula_px"])
        cor = tuple(tx.get("cor", [255, 255, 255]))

        def d_tit(cam, tx=tx, f=f, cor=cor):
            texto_com_sombra(cam, tx["texto"], f, tx.get("centro_x", W / 2), tx["centro_y"], cor=cor, largura_max=tx.get("largura_max", W * 0.9))
        elementos.append((t0 + tx.get("atraso", 0.15), t1, d_tit))
    elif tx["tipo"] == "balao":
        def d_bal(cam, tx=tx):
            """Balão de mensagem do tamanho do texto, com a ponta apontando para 'cauda' (x, y)."""
            f = fonte(tx.get("tamanho_fonte", 44), "Bold")
            b = f.getbbox(tx["texto"])
            pad_x, alt = 34, int((b[3] - b[1]) * 2.3)
            larg = (b[2] - b[0]) + 2 * pad_x
            x, y = tx["x"], tx["y"]
            azul = (54, 139, 255, 255)
            dr = ImageDraw.Draw(cam)
            sombra = Image.new("RGBA", (W, H), (0, 0, 0, 0))
            ImageDraw.Draw(sombra).rounded_rectangle([x, y + 6, x + larg, y + alt + 6], alt // 2, fill=(0, 0, 0, 110))
            cam.alpha_composite(sombra.filter(ImageFilter.GaussianBlur(8)))
            dr.rounded_rectangle([x, y, x + larg, y + alt], alt // 2, fill=azul)
            cx, cy = tx.get("cauda", (x + 60, y + alt + 40))
            base_x = min(max(cx, x + alt // 2 + 10), x + larg - alt // 2 - 50)
            dr.polygon([(base_x, y + alt - 2), (base_x + 44, y + alt - 2), (cx, cy)], fill=azul)
            dr.text((x + pad_x - b[0], y + (alt - (b[3] - b[1])) / 2 - b[1]),
                    tx["texto"], font=f, fill=(255, 255, 255, 255))
        elementos.append((t0 + 0.4, t1, d_bal))
    elif tx["tipo"] == "selo":
        def d_selo(cam, tx=tx):
            n = len(tx["linhas"])
            alt_linha = tx["largura"] / 4.2
            f = fonte_por_maiuscula(alt_linha * 0.62, "Black")
            cx, cy = tx["centro"]
            for k, linha in enumerate(tx["linhas"]):
                ly = cy + (k - (n - 1) / 2) * alt_linha
                texto_com_sombra(cam, linha, f, cx, ly, largura_max=tx["largura"])
        elementos.append((t0 + 0.2, t1, d_selo))


# ---------------------------------------------------------------- 4. camada de texto (PNG por intervalo)
cortes = {0.0, DUR}
for _, a, b in legendas:
    cortes.update((a, b))
for a, b, _ in elementos:
    cortes.update((a, b))
cortes = sorted(c for c in cortes if 0 <= c <= DUR)
legy = lg["centro_y_px"]
quadros_txt = []
cache = {}
for a, b in zip(cortes, cortes[1:]):
    if b - a < 1e-3:
        continue
    meio = (a + b) / 2
    ativos_leg = [t for t, x0, x1 in legendas if x0 <= meio < x1]
    ativos_el = [k for k, (x0, x1, _) in enumerate(elementos) if x0 <= meio < x1]
    _pl = next((p for p in lista if p["inicio_s"] <= meio < p["fim_s"]), lista[-1])
    legy = lg.get("centro_y_por_plano", {}).get(str(_pl["id"]), lg["centro_y_px"])
    chave = (tuple(ativos_leg), tuple(ativos_el), legy)
    if chave not in cache:
        cam = Image.new("RGBA", (W, H), (0, 0, 0, 0))
        for k in ativos_el:
            elementos[k][2](cam)
        for t in ativos_leg:
            legenda_grupo(cam, t, F_LEG, W / 2, legy, lg["largura_max_px"])
        arq = TMP / "camadas" / f"c{len(cache):04d}.png"
        cam.save(arq, compress_level=1)
        cache[chave] = arq
    quadros_txt.append((cache[chave], quadros(b) - quadros(a)))

camada_lst = TMP / "camadas.txt"
linhas = []
for arq, nq in quadros_txt:
    if nq > 0:
        linhas.append(f"file '{arq}'\nduration {nq / FPS:.6f}\n")
linhas.append(f"file '{quadros_txt[-1][0]}'\n")
camada_lst.write_text("".join(linhas))
video = TMP / "video.mp4"
# a camada vira um vídeo de quadros fixos antes do overlay: com o concat de PNG direto no overlay,
# planos inteiros saíram sem texto (v1 e v2 da simulação, batch 3)
texto_mov = TMP / "texto.mov"
run(["ffmpeg", "-y", "-f", "concat", "-safe", "0", "-i", str(camada_lst), "-vf", f"fps={FPS},format=rgba",
     "-c:v", "qtrle", "-frames:v", str(quadros(DUR)), str(texto_mov)])
run(["ffmpeg", "-y", "-i", str(base), "-i", str(texto_mov),
     "-filter_complex", "[1:v]format=rgba[t];[0:v][t]overlay=0:0:eof_action=pass:format=auto,format=yuv420p",
     "-frames:v", str(quadros(DUR)), "-c:v", "libx264", "-crf", "16", "-preset", "medium",
     "-pix_fmt", "yuv420p", "-r", str(FPS), str(video)])
print(f"camada de texto: {len(cache)} imagens, {len(legendas)} palavras de legenda", flush=True)


# ---------------------------------------------------------------- 5. áudio
def lufs(path):
    out = subprocess.run(["ffmpeg", "-hide_banner", "-i", str(path), "-af", "ebur128", "-f", "null", "-"],
                         capture_output=True, text=True).stderr
    return float([l for l in out.splitlines() if l.strip().startswith("I:")][-1].split()[1])


tri = cfg["trilha"]
ganho_trilha = (lufs(narracao) - tri["abaixo_da_voz_db"]) - lufs(PASTA / tri["arquivo"])
ins = ["-i", str(narracao), "-i", str(PASTA / tri["arquivo"])]
filtros = [f"[1:a]atrim=0:{DUR:.3f},volume={ganho_trilha:.2f}dB,"
           f"afade=t=out:st={DUR - tri['fade_out_s']:.3f}:d={tri['fade_out_s']}[mus]"]
rotulos = ["[0:a]", "[mus]"]
efeitos = cfg.get("efeitos", []) + efeitos_extra
for k, e in enumerate(efeitos):
    ins += ["-i", str(PASTA / "audio" / "efeitos" / f"{e['arquivo']}.wav")]
    ms = int(e["t"] * 1000)
    filtros.append(f"[{k + 2}:a]volume={e['db']}dB,adelay={ms}|{ms}[e{k}]")
    rotulos.append(f"[e{k}]")
alvo = cfg["loudness_final"]
filtros.append("".join(rotulos) + f"amix=inputs={len(rotulos)}:normalize=0:duration=first,"
               f"loudnorm=I={alvo['lufs']}:TP={alvo['pico_dbtp']}:LRA=7,aresample=48000[a]")
audio1 = TMP / "audio-passo1.wav"
run(["ffmpeg", "-y", *ins, "-filter_complex", ";".join(filtros), "-map", "[a]", "-t", f"{DUR:.3f}", str(audio1)])
# segunda passada: o loudnorm de uma passada fica perto, mas não exato; corrige o que faltou
correcao = alvo["lufs"] - lufs(audio1)
audio = TMP / "audio.wav"
run(["ffmpeg", "-y", "-i", str(audio1), "-af",
     f"volume={correcao:.2f}dB,alimiter=limit={10 ** (alvo['pico_dbtp'] / 20):.4f}:level=disabled",
     str(audio)])
print(f"áudio: {lufs(audio):.1f} LUFS (correção de {correcao:+.1f} dB)", flush=True)

# ---------------------------------------------------------------- 6. final
saida = PASTA / cfg["saida"]
saida.parent.mkdir(parents=True, exist_ok=True)
run(["ffmpeg", "-y", "-i", str(video), "-i", str(audio), "-map", "0:v", "-map", "1:a", "-c:v", "copy",
     "-c:a", "aac", "-b:a", "192k", "-ar", "48000", "-shortest", "-movflags", "+faststart", str(saida)])
print(f"pronto: {saida} ({dur(saida):.2f} s), {len(efeitos)} efeitos", flush=True)
