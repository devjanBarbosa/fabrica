"""Monta o anúncio a partir do material bruto aprovado.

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
AGENTE = Path(__file__).resolve().parents[5] / "ads" / "agente-edicao"  # cópia local do editar.py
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


def fonte(tamanho, peso="ExtraBold"):
    f = ImageFont.truetype(str(AGENTE / "fontes" / "Montserrat-wght.ttf"), tamanho)
    f.set_variation_by_name(peso)
    return f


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
legendas = [(t, ini, itens[k + 1][1] if k + 1 < len(itens) else DUR) for k, (t, ini) in enumerate(itens)]

F_LEG = fonte_por_maiuscula(lg["altura_maiuscula_px"])

# ---- legenda do padrão pé na clínica (Noverly 205910412): frases curtas em minúsculas,
# Arial Narrow Bold Italic, palavra a palavra acumulando dentro da frase, cor nas palavras-chave
import re as _re
F_NAR = ImageFont.truetype("/System/Library/Fonts/Supplemental/Arial Narrow Bold Italic.ttf", 10)
_b = F_NAR.getbbox("H")
F_NAR = ImageFont.truetype("/System/Library/Fonts/Supplemental/Arial Narrow Bold Italic.ttf",
                           round(10 * lg["altura_maiuscula_px"] / (_b[3] - _b[1])))
CORES = {k: tuple(v) for k, v in lg.get("cores", {}).items()}
PALAVRA_COR = {}
for cor, _lst in lg.get("palavras_cor", {}).items():
    for w in _lst:
        PALAVRA_COR[w] = CORES[cor]
MAX_PAL = lg.get("max_palavras", 4)


def _limpa(w):
    w = w.lower().replace("…", "")
    s = ""
    for k, c in enumerate(w):
        meio_num = 0 < k < len(w) - 1 and w[k - 1].isdigit() and w[k + 1].isdigit()
        if c.isalnum() or c in "-'" or (c in ".," and meio_num) or (c == "%"):
            s += c
    return s


_itens = []  # [texto, inicio, fim_de_frase]
for w in palavras:
    bruto = w["palavra"]
    t = _limpa(bruto)
    if not t:
        continue
    fim_frase = bool(_re.search(r"[.,!?…]$", bruto.strip()))
    if _itens and (t.startswith("-") or t == "%" or (_itens[-1][0], t) in juntar):
        _itens[-1][0] += t
        _itens[-1][2] = fim_frase
        continue
    _itens.append([lg.get("trocas", {}).get(t, t), w["inicio"], fim_frase])
for it in _itens:
    it[0] = lg.get("trocas", {}).get(it[0], it[0])
# frases
_frases, _cur = [], []
for k, it in enumerate(_itens):
    _cur.append(k)
    if it[2] or len(_cur) >= MAX_PAL or k in lg.get("quebrar_depois", []):
        _frases.append(_cur)
        _cur = []
if _cur:
    _frases.append(_cur)
legendas = []
for fi, fr in enumerate(_frases):
    for j, k in enumerate(fr):
        t0 = _itens[k][1]
        if j + 1 < len(fr):
            t1 = _itens[fr[j + 1]][1]
        elif fi + 1 < len(_frases):
            t1 = _itens[_frases[fi + 1][0]][1]
        else:
            t1 = DUR
        legendas.append(("|".join(str(x) for x in fr[: j + 1]), t0, t1))


POS_PLANO = {int(k): v for k, v in lg.get("centro_y_por_plano", {}).items()}


def plano_em(t):
    for p in lista:
        if p["inicio_s"] <= t < p["fim_s"]:
            return p["id"]
    return lista[-1]["id"]


def desenha_leg(cam, chave, pid=None):
    idx = [int(x) for x in chave.split("|")]
    ws = [_itens[i][0] for i in idx]
    esp = F_NAR.getlength(" ")
    larg_max = lg["largura_max_px"]
    linhas, atual, la = [], [], 0
    for w in ws:
        lw = F_NAR.getlength(w)
        if atual and la + esp + lw > larg_max:
            linhas.append(atual)
            atual, la = [], 0
        la = la + (esp if atual else 0) + lw
        atual.append(w)
    linhas.append(atual)
    hb = F_NAR.getbbox("Hg")
    alt_l = (hb[3] - hb[1]) * 1.08
    y0 = POS_PLANO.get(pid, lg["centro_y_px"]) - alt_l * len(linhas) / 2
    sombra = Image.new("L", (W, H), 0)
    ds = ImageDraw.Draw(sombra)
    pos = []
    for n, ln in enumerate(linhas):
        tot = sum(F_NAR.getlength(w) for w in ln) + esp * (len(ln) - 1)
        x = (W - tot) / 2
        y = y0 + n * alt_l - hb[1]
        for w in ln:
            pos.append((x, y, w))
            ds.text((x + 4, y + 6), w, font=F_NAR, fill=255)
            x += F_NAR.getlength(w) + esp
    sombra = sombra.filter(ImageFilter.GaussianBlur(F_NAR.size / 9))
    preto = Image.new("RGBA", (W, H), (0, 0, 0, 0))
    preto.putalpha(sombra.point(lambda v: int(v * 0.9)))
    cam.alpha_composite(preto)
    d = ImageDraw.Draw(cam)
    for x, y, w in pos:
        cor = PALAVRA_COR.get(w.strip("'"), (255, 255, 255))
        d.text((x, y), w, font=F_NAR, fill=cor + (255,), stroke_width=2, stroke_fill=(0, 0, 0, 255))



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

for tx in cfg.get("textos", []):
    p = p_by_id[tx["plano"]]
    t0, t1 = p["inicio_s"], p["fim_s"]
    if tx["tipo"] == "titulo":
        f = fonte_por_maiuscula(tx["altura_maiuscula_px"])
        cor = tuple(tx.get("cor", [255, 255, 255]))

        def d_tit(cam, tx=tx, f=f, cor=cor):
            texto_com_sombra(cam, tx["texto"], f, W / 2, tx["centro_y"], cor=cor, largura_max=W * 0.9)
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
cortes = {0.0, DUR} | {p["inicio_s"] for p in lista}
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
    pid_m = plano_em(meio)
    chave = (tuple(ativos_leg), tuple(ativos_el), POS_PLANO.get(pid_m))
    if chave not in cache:
        cam = Image.new("RGBA", (W, H), (0, 0, 0, 0))
        for k in ativos_el:
            elementos[k][2](cam)
        for t in ativos_leg:
            desenha_leg(cam, t, pid_m)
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
run(["ffmpeg", "-y", "-i", str(base), "-f", "concat", "-safe", "0", "-i", str(camada_lst),
     "-filter_complex", f"[1:v]fps={FPS},format=rgba[t];[0:v][t]overlay=0:0:eof_action=pass:format=auto,format=yuv420p",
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

shutil.rmtree(TMP)
print("edicao-tmp apagada", flush=True)
