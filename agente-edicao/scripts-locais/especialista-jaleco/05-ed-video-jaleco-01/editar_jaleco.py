"""Monta o especialista de jaleco (ed-video-jaleco-01). Padrão: ads/agente-edicao/padroes/especialista-jaleco.md

Uso: ../../../agente-edicao/.venv/bin/python scripts-locais/editar_jaleco.py <pasta-do-criativo>

Molde: Noverly 216155215 (plano único da urologista sentada, cortes secos de pulo, legenda caixa alta itálica
branca com contorno preto e a palavra falada em amarelo, 1 a 3 palavras, sem trilha) + Nervora 227876045
(título de tutorial: caixa branca que se digita + faixa vermelha, só no começo).
1. junta os trechos de lip-sync (cada um cortado no tamanho do seu áudio) em 1080x1920, 30 fps;
2. legenda = fala inteira (tempos.json), grupos de até 3 palavras, números em algarismo, karaokê amarelo;
3. desenha cada estado num PNG -> camada em vídeo qtrle (texto.mov, lição do texto que sumia) -> overlay;
4. áudio: narração + ambiente de sala bem baixo; -14 LUFS em 2 passadas; cópia leve < 30 MB.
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
TMP = PASTA / "edicao-tmp"
cfg = json.loads((PASTA / "edicao.json").read_text())
planos = json.loads((PASTA / "planos.json").read_text())
FONTES = Path("/Users/derickcarneiro/Documents/good-herb/ads/agente-edicao/fontes")
SO_CAMADA = "--so-camada" in sys.argv  # gera só os PNGs de conferência


def run(cmd):
    r = subprocess.run([str(c) for c in cmd], capture_output=True, text=True)
    if r.returncode != 0:
        sys.exit(f"falhou: {' '.join(map(str, cmd[:14]))}\n{r.stderr[-2500:]}")
    return r.stdout + r.stderr


def dur(p):
    return float(subprocess.run(["ffprobe", "-v", "error", "-show_entries", "format=duration", "-of", "csv=p=0",
                                 str(p)], capture_output=True, text=True).stdout)


if TMP.exists():
    shutil.rmtree(TMP)
(TMP / "estados").mkdir(parents=True)
narr = PASTA / planos["narracao"]
DUR = dur(narr)

# ------------------------------------------------------------ 2. grupos da legenda
tempos = json.loads((PASTA / "narracao" / "tempos.json").read_text())["palavras"]
# troca de palavras faladas por algarismos (o roteiro pede números em algarismo)
TROCAS = [
    (["six", "hundred", "milligrams"], "600 MG"), (["fifty-one", "percent"], "51%"),
    (["ninety-nine", "dollars"], "$99"), (["eighty-nine"], "$89"), (["ninety-day"], "90-DAY"),
    (["twelve"], "12"), (["fifty"], "50"), (["thirty"], "30"), (["forty"], "40"), (["thirty-two"], "32"),
    (["six", "hundred"], "600"), (["fifty-nine"], "59"), (["ninety"], "90"), (["five"], "5"),
    (["three"], "3"),
]
TROCA_CTX = {("get", "two"): "2"}  # "buy three, get two free" -> 3 / 2 (não mexe em "two softgels")


def lim(s):
    return re.sub(r"[^a-z0-9'-]", "", s.lower())


pal = []  # {txt, ini, fim, cena, pont}
i = 0
while i < len(tempos):
    w = tempos[i]
    feito = False
    for seq, rep in TROCAS:
        n = len(seq)
        if [lim(x["palavra"]) for x in tempos[i:i + n]] == seq:
            ult = tempos[i + n - 1]
            pont = re.findall(r"[.,?!]+$", ult["palavra"])
            pal.append({"txt": rep + (pont[0] if pont else ""), "ini": w["inicio"], "fim": ult["fim"],
                        "cena": w["cena"]})
            i += n
            feito = True
            break
    if feito:
        continue
    t = w["palavra"]
    if pal and (lim(pal[-1]["txt"]), lim(t)) in TROCA_CTX:
        t = TROCA_CTX[(lim(pal[-1]["txt"]), lim(t))] + re.sub(r"^[^.,?!]*", "", t)
    pal.append({"txt": t, "ini": w["inicio"], "fim": w["fim"], "cena": w["cena"]})
    i += 1

lg = cfg["legenda"]
# frases: quebra na pontuação, em pausa > 0,5 s e na troca de cena; cada frase vira blocos equilibrados
# de 1 a 3 palavras (7 palavras = 3+2+2, nunca 3+3+1), sem passar de max_letras quando der
frases, atual = [], []
for p in pal:
    if atual and (re.search(r"[.,?!]$", atual[-1]["txt"]) or p["cena"] != atual[-1]["cena"]
                  or p["ini"] - atual[-1]["fim"] > 0.5):
        frases.append(atual)
        atual = []
    atual.append(p)
frases.append(atual)
grupos = []
MX, ML = lg.get("max_palavras", 3), lg.get("max_letras", 22)
for fr in frases:
    n = -(-len(fr) // MX)
    while True:
        tam = [len(fr) // n + (1 if k < len(fr) % n else 0) for k in range(n)]
        blocos, k0 = [], 0
        for tm in tam:
            blocos.append(fr[k0:k0 + tm])
            k0 += tm
        if n >= len(fr) or all(len(" ".join(x["txt"] for x in b)) <= ML for b in blocos):
            break
        n += 1
    grupos += blocos

# ------------------------------------------------------------ 3. desenho
F = ImageFont.truetype(str(FONTES / lg.get("fonte", "Ubuntu-BoldItalic.ttf")), lg["tamanho_px"])
AMARELO = tuple(lg.get("amarelo", [244, 255, 37]))
tt = cfg["titulo"]
FT = ImageFont.truetype(str(FONTES / tt.get("fonte", "Ubuntu-Medium.ttf")), tt["tamanho_px"])
FT2 = ImageFont.truetype(str(FONTES / tt.get("fonte", "Ubuntu-Medium.ttf")), tt["tamanho2_px"])


def centro_y(t):
    cy = lg["centro_y_px"]
    for a, b, yy in lg.get("centro_y_por_intervalo", []):
        if a <= t < b:
            cy = yy
    return cy


def titulo(cam, t):
    """Caixa branca que se digita (227876045) + faixa vermelha que entra com fade."""
    if t >= tt["fim_s"]:
        return
    d = ImageDraw.Draw(cam)
    larg = round(W * tt["largura_frac"])
    x0 = (W - larg) // 2
    y0 = tt["topo_px"]
    hb = FT.getbbox("HQ")
    linhas_t = tt["texto"].split("\n")
    lh = round((hb[3] - hb[1]) * 1.42)
    alt1 = lh * (len(linhas_t) - 1) + (hb[3] - hb[1]) + 2 * tt["pad_y"]
    d.rounded_rectangle([x0, y0, x0 + larg, y0 + alt1], 8, fill=(255, 255, 255, 255))
    n = sum(len(x) for x in linhas_t)
    k = n if t >= tt["digita_s"] else int(n * t / tt["digita_s"])
    for j, ln in enumerate(linhas_t):  # digita linha a linha, cada linha centrada pelo tamanho final
        vis = ln[:max(0, k)]
        k -= len(ln)
        tw = FT.getlength(ln)
        d.text((W / 2 - tw / 2, y0 + tt["pad_y"] - hb[1] + j * lh), vis, font=FT, fill=(0, 0, 0, 255))
    a = min(1.0, t / 0.4)
    hb2 = FT2.getbbox("HQ")
    alt2 = (hb2[3] - hb2[1]) + 2 * tt["pad2_y"]
    y2 = y0 + alt1 + tt["gap_px"] + round((1 - a) * 18)
    camada = Image.new("RGBA", cam.size, (0, 0, 0, 0))
    d2 = ImageDraw.Draw(camada)
    d2.rounded_rectangle([x0, y2, x0 + larg, y2 + alt2], 6, fill=tuple(tt["vermelho"]) + (255,))
    tw2 = FT2.getlength(tt["texto2"])
    d2.text((W / 2 - tw2 / 2, y2 + tt["pad2_y"] - hb2[1]), tt["texto2"], font=FT2, fill=(255, 255, 255, 255))
    if a < 1:
        al = camada.getchannel("A").point(lambda v: int(v * a))
        camada.putalpha(al)
    cam.alpha_composite(camada)


def legenda(cam, g, ativa, t):
    linhas_txt = [[(x["txt"].upper().rstrip(",."), j == ativa) for j, x in enumerate(g)]]
    esp = F.getlength(" ")
    largura = lambda ln: sum(F.getlength(s) for s, _ in ln) + esp * (len(ln) - 1)
    if largura(linhas_txt[0]) > lg["largura_max_px"] and len(g) > 1:
        ln = linhas_txt[0]
        linhas_txt = [ln[:-1], ln[-1:]] if len(ln) == 2 or largura(ln[:2]) <= lg["largura_max_px"] else [ln[:1], ln[1:]]
    hb = F.getbbox("HQ")
    lh = (hb[3] - hb[1]) * 1.25
    cy = centro_y(t)
    y = cy - lh * len(linhas_txt) / 2 - hb[1] + ((hb[3] - hb[1]) * 0.25) / 2
    Y0 = int(cy - 220)
    y -= Y0
    sombra = Image.new("RGBA", (W, 440), (0, 0, 0, 0))
    texto = Image.new("RGBA", (W, 440), (0, 0, 0, 0))
    ds, dt = ImageDraw.Draw(sombra), ImageDraw.Draw(texto)
    sw = lg.get("contorno_px", 4)
    for ln in linhas_txt:
        x = W / 2 - largura(ln) / 2
        for s, at in ln:
            ds.text((x + 4, y + 5), s, font=F, fill=(0, 0, 0, 170), stroke_width=sw, stroke_fill=(0, 0, 0, 170))
            dt.text((x, y), s, font=F, fill=(AMARELO if at else (255, 255, 255)) + (255,), stroke_width=sw,
                    stroke_fill=(0, 0, 0, 255))
            x += F.getlength(s) + esp
        y += lh
    cam.alpha_composite(sombra.filter(ImageFilter.GaussianBlur(4)), (0, Y0))
    cam.alpha_composite(texto, (0, Y0))


# estados: muda a cada palavra (karaokê), e a cada quadro do título enquanto ele se digita
marcos = {0.0}
for g in grupos:
    for p in g:
        marcos.add(round(p["ini"], 3))
    fim_g = g[-1]["fim"] + 0.35
    marcos.add(round(fim_g, 3))
for f in range(int(tt["digita_s"] * FPS) + 1):
    marcos.add(round(f / FPS, 3))
marcos.add(round(min(0.4, tt["fim_s"]), 3))
marcos.add(round(tt["fim_s"], 3))
marcos = sorted(m for m in marcos if m < DUR)


def estado_em(t):
    """Grupo e palavra ativa no tempo t (grupo fica até o próximo começar, ou até 0,35 s após o fim)."""
    gi = None
    for k, g in enumerate(grupos):
        prox = grupos[k + 1][0]["ini"] if k + 1 < len(grupos) else DUR
        fim = prox if prox - g[-1]["fim"] < 0.6 else min(prox, g[-1]["fim"] + 0.35)
        if g[0]["ini"] <= t < fim:
            gi = k
            break
    if gi is None:
        return None, None
    g = grupos[gi]
    ativa = max(j for j, p in enumerate(g) if p["ini"] <= t + 1e-6)
    return gi, ativa


linhas = []
ultimo = None
cache = {}
for k, t0 in enumerate(marcos):
    t1 = marcos[k + 1] if k + 1 < len(marcos) else DUR
    if t1 - t0 < 1e-3:
        continue
    gi, at = estado_em(t0 + 1e-4)
    tit = (round(t0, 3) if t0 < max(tt["digita_s"], 0.4) else "fixo") if t0 < tt["fim_s"] else None
    chave = (gi, at, tit, centro_y(t0 + 1e-4))
    if chave not in cache:
        cam = Image.new("RGBA", (W, H), (0, 0, 0, 0))
        titulo(cam, t0 + 1e-4)
        if gi is not None:
            legenda(cam, grupos[gi], at, t0 + 1e-4)
        p = TMP / "estados" / f"{len(cache):04d}.png"
        cam.save(p, compress_level=1)
        cache[chave] = p
    linhas.append(f"file '{cache[chave]}'\nduration {t1 - t0:.4f}\n")
linhas.append(f"file '{cache[chave]}'\n")
(TMP / "estados.txt").write_text("".join(linhas))
(PASTA / "final").mkdir(exist_ok=True)
with open(PASTA / "final" / "legenda-grupos.txt", "w") as f:
    for g in grupos:
        f.write(f"{g[0]['ini']:7.2f}  {' '.join(x['txt'] for x in g)}\n")
print(f"{len(grupos)} grupos de legenda · {len(cache)} estados")
if SO_CAMADA:
    sys.exit(0)

# ------------------------------------------------------------ 1. vídeo base
partes = []
for t in planos["trechos"]:
    v = PASTA / "trechos-videos" / t.get("video", f"T{int(t['id'][1:]):02d}.mp4")
    o = TMP / f"{t['id']}.mp4"
    n = round(t["fim_s"] * FPS) - round(t["inicio_s"] * FPS)
    ss = ["-ss", f"{t['src_ini_s']:.3f}"] if t.get("src_ini_s") else []  # v2: trecho que começa no meio do vídeo
    run(["ffmpeg", "-y", *ss, "-i", v, "-vf", f"scale={W}:{H}:flags=lanczos,setsar=1,fps={FPS},"
         f"tpad=stop_mode=clone:stop_duration=1", "-frames:v", n, "-an", "-c:v", "libx264", "-crf", "16",
         "-preset", "fast", "-pix_fmt", "yuv420p", o])
    partes.append(o)
(TMP / "lista.txt").write_text("".join(f"file '{p}'\n" for p in partes))
base = TMP / "base.mp4"
run(["ffmpeg", "-y", "-f", "concat", "-safe", "0", "-i", TMP / "lista.txt", "-c", "copy", base])
for p in partes:
    p.unlink()

# ------------------------------------------------------------ 4. composição e áudio
texto = TMP / "texto.mov"
run(["ffmpeg", "-y", "-f", "concat", "-safe", "0", "-i", TMP / "estados.txt", "-vf", f"fps={FPS},format=argb",
     "-t", f"{DUR:.3f}", "-c:v", "qtrle", texto])
shutil.rmtree(TMP / "estados")
mud = TMP / "mudo.mp4"
run(["ffmpeg", "-y", "-i", base, "-i", texto, "-filter_complex",
     "[0:v][1:v]overlay=0:0:shortest=0:eof_action=repeat,format=yuv420p",
     "-t", f"{DUR:.3f}", "-c:v", "libx264", "-crf", "18", "-preset", "medium", mud])
texto.unlink()
base.unlink()
amb = cfg.get("ambiente_db", -50)
aud0 = TMP / "audio0.wav"
run(["ffmpeg", "-y", "-i", narr, "-f", "lavfi", "-t", f"{DUR:.3f}", "-i", "anoisesrc=color=brown:r=48000:a=1",
     "-filter_complex", f"[1:a]lowpass=f=600,volume={amb}dB[n];[0:a]aresample=48000,aformat=channel_layouts=mono[v];"
     f"[v][n]amix=inputs=2:duration=first:normalize=0", aud0])
m = run(["ffmpeg", "-hide_banner", "-i", aud0, "-af", "loudnorm=I=-14:TP=-1:LRA=11:print_format=json", "-f", "null", "-"])
js = json.loads(m[m.rindex("{"):m.rindex("}") + 1])
aud = TMP / "audio.wav"
run(["ffmpeg", "-y", "-i", aud0, "-af",
     f"loudnorm=I=-14:TP=-1:LRA=11:measured_I={js['input_i']}:measured_TP={js['input_tp']}:"
     f"measured_LRA={js['input_lra']}:measured_thresh={js['input_thresh']}:offset={js['target_offset']}:linear=true,"
     "aresample=48000", aud])
saida = PASTA / cfg["saida"]
run(["ffmpeg", "-y", "-i", mud, "-i", aud, "-map", "0:v", "-map", "1:a", "-c:v", "copy", "-c:a", "aac",
     "-b:a", "192k", "-shortest", "-movflags", "+faststart", saida])
leve = saida.with_name(saida.stem + "-leve.mp4")
run(["ffmpeg", "-y", "-i", saida, "-c:v", "libx264", "-b:v", "750k", "-maxrate", "900k", "-bufsize", "1800k",
     "-preset", "medium", "-c:a", "aac", "-b:a", "96k", "-movflags", "+faststart", leve])
if not cfg.get("manter_tmp"):
    shutil.rmtree(TMP)
e = run(["ffmpeg", "-hide_banner", "-i", saida, "-af", "ebur128=peak=true", "-f", "null", "-"])
I = [l for l in e.splitlines() if l.strip().startswith("I:")]
print("ok", saida, f"{dur(saida):.2f} s", f"leve {leve.stat().st_size / 1e6:.1f} MB", "LUFS", I[-1] if I else "?")
