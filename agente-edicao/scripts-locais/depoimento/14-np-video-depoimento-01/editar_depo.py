"""Editor local do depoimento green screen (molde 202218194 + selo da 177910863).

Uso: .venv/bin/python editar_depo.py <pasta> [--so-camada] [--planos 1,2,3]

Tipos de plano:
- pip: b-roll em tela cheia + narradora recortada do verde no canto inferior esquerdo (~50% da largura, do peito
  para cima, como na 202218194);
- fala: narradora recortada em tela cheia sobre a foto da sala (sala-fundo.jpg).
B-roll: broll-videos/<nome>.mp4 (com "ss" opcional e "ate" para pegar só o começo) ou broll-imagens/<nome>.jpg parado
com zoom lento. "selo": vídeo com alfa (entrada animada) sobre o plano.
Legenda: blocos da coluna "Texto na tela" do roteiro (edicao.json "blocos"), em caixa branca arredondada, texto preto,
trecho em **negrito** em vermelho; fonte configurável (TikTok Sans SemiBold). Cada bloco começa na 1ª palavra dele na
narração (narracao/tempos.json). Posição padrão logo acima da cabeça da narradora; "leg" no plano muda (cx, cy, largura).
Selo fixo do gancho (177910863): caixa branca com a solução antiga em vermelho + a falha em branco com contorno.
A camada de texto vira texto.mov (qtrle) antes do overlay (lição do batch 3: o concat de PNGs perdia planos).
"""
import json
import re
import shutil
import subprocess
import sys
from pathlib import Path

from PIL import Image, ImageDraw, ImageFont

W, H, FPS = 1080, 1920, 30
PASTA = Path(sys.argv[1]).resolve()
SO_CAMADA = "--so-camada" in sys.argv
TMP = PASTA / "edicao-tmp"
FONTES = Path("/Users/derickcarneiro/Documents/good-herb/ads/agente-edicao/fontes")


def run(cmd):
    r = subprocess.run([str(c) for c in cmd], capture_output=True, text=True)
    if r.returncode != 0:
        sys.exit(f"falhou: {' '.join(map(str, cmd[:12]))}...\n{r.stderr[-2500:]}")
    return r.stdout


def dur(p):
    return float(run(["ffprobe", "-v", "error", "-show_entries", "format=duration", "-of", "csv=p=0", p]))


def q(t):
    return round(t * FPS)


pl = json.loads((PASTA / "planos.json").read_text())
cfg = json.loads((PASTA / "edicao.json").read_text())
tp = json.loads((PASTA / "narracao" / "tempos.json").read_text())
narr = PASTA / pl["narracao"]
DUR = dur(narr)
trechos = {t["id"]: t for t in pl["trechos"]}
lista = pl["planos"]
for i, p in enumerate(lista):
    p["fim_s"] = lista[i + 1]["inicio_s"] if i + 1 < len(lista) else DUR
TMP.mkdir(exist_ok=True)
(TMP / "clipes").mkdir(exist_ok=True)
(TMP / "camadas").mkdir(exist_ok=True)

CH = cfg["chroma"]
PIP = cfg["pip"]


def chave(entrada, larg=1080):
    return (f"{entrada}scale={larg}:{round(larg * 1920 / 1080 / 2) * 2},setsar=1,fps={FPS},tpad=stop_mode=clone:stop_duration=3,"
            f"chromakey={CH['cor']}:{CH['similaridade']}:{CH['mistura']},despill=type=green:mix={CH.get('despill', 0.6)},"
            f"format=rgba[k]")


def broll(p, n):
    nome = p["broll"]
    v = PASTA / "broll-videos" / f"{nome}.mp4"
    if v.exists() and not p.get("parada"):
        ss = p.get("ss", 0.0)
        disp = p.get("ate", dur(v)) - ss
        vel = min(1.0, disp / (n / FPS))
        pre = f"crop={p['pre_crop']}," if p.get("pre_crop") else ""
        return (["-ss", f"{ss:.3f}", "-i", v],
                f"{pre}scale={W}:{H}:force_original_aspect_ratio=increase,crop={W}:{H},setsar=1,"
                f"setpts=(PTS-STARTPTS)/{vel:.4f},fps={FPS},tpad=stop_mode=clone:stop_duration=3")
    img = PASTA / "broll-imagens" / f"{nome}.jpg"
    z = p.get("zoom", 0.06)
    return (["-loop", "1", "-framerate", str(FPS), "-i", img],
            f"scale={W * 2}:{H * 2}:force_original_aspect_ratio=increase,crop={W * 2}:{H * 2},setsar=1,"
            f"zoompan=z='1+{z}*on/{max(n, 1)}':x='iw/2-(iw/zoom/2)':y='ih/2-(ih/zoom/2)':d=1:s={W}x{H}:fps={FPS}")


so = None
if "--planos" in sys.argv:
    so = {int(x) for x in sys.argv[sys.argv.index("--planos") + 1].split(",")}

clipes = []
for p in lista:
    n = q(p["fim_s"]) - q(p["inicio_s"])
    out = TMP / "clipes" / f"{p['id']:02d}.mp4"
    clipes.append(out)
    if SO_CAMADA or (so and p["id"] not in so) or (out.exists() and not so):
        continue
    t = trechos[f"T{p['cena']}"]
    tv = PASTA / "trechos-videos" / f"T{p['cena']:02d}.mp4"
    off = max(0.0, p["inicio_s"] - t["inicio_s"])
    enc = ["-frames:v", str(n), "-an", "-c:v", "h264_videotoolbox", "-b:v", "14M", "-pix_fmt", "yuv420p", out]
    if p["tipo"] == "pip":
        ins, fb = broll(p, n)
        lw = round(W * PIP["largura_frac"])
        corte = PIP["corte_altura_frac"]
        ins = ins + ["-ss", f"{off:.3f}", "-i", tv]
        if p.get("selo"):  # selo animado entre o b-roll e a narradora
            s = p["selo"]
            ins += ["-i", PASTA / s["mov"]]
            fc = (f"[0:v]{fb}[b0];[2:v]fps={FPS},scale={s['largura']}:-2,"
                  f"setpts=PTS-STARTPTS+{s.get('atraso', 0.15)}/TB[s];"
                  f"[b0][s]overlay={s['cx']}-w/2:{s['cy']}-h/2:eof_action=repeat[b];")
        else:
            fc = f"[0:v]{fb}[b];"
        fc += (f"{chave('[1:v]', lw)};[k]crop={lw}:{round(lw * 1920 / 1080 * corte)}:0:0[k2];"
               f"[b][k2]overlay=0:H-h:shortest=1,format=yuv420p")
        run(["ffmpeg", "-y", *ins, "-filter_complex", fc, *enc])
    elif p["tipo"] == "fala":
        fundo = PASTA / cfg["fala"]["fundo"]
        fc = (f"[0:v]scale={W}:{H}:force_original_aspect_ratio=increase,crop={W}:{H},setsar=1,boxblur=6:1[f];"
              f"{chave('[1:v]')};[f][k]overlay=0:H-h:shortest=1,format=yuv420p")
        run(["ffmpeg", "-y", "-loop", "1", "-framerate", str(FPS), "-i", fundo, "-ss", f"{off:.3f}", "-i", tv,
             "-filter_complex", fc, *enc])
    print(f"plano {p['id']:2d} {p['tipo']} {p.get('broll', '')} {n} q", flush=True)

base = TMP / "base.mp4"
if not SO_CAMADA or not base.exists():
    (TMP / "clipes.txt").write_text("".join(f"file '{c}'\n" for c in clipes))
    run(["ffmpeg", "-y", "-f", "concat", "-safe", "0", "-i", TMP / "clipes.txt", "-c", "copy", base])

# ------------------------------------------------------------------ legenda por blocos
LG = cfg["legenda"]
F = ImageFont.truetype(str(FONTES / LG["fonte"]), LG["tamanho"])
VERM = tuple(LG["vermelho"])
NUM = {"1": "one", "2": "two", "3": "three", "4": "four", "5": "five", "6": "six", "8": "eight", "9": "nine",
       "14": "fourteen", "90": "ninety", "600": "six hundred", "mg": "milligrams"}
norm = lambda s: re.sub(r"[^a-z0-9]", "", s.lower())  # noqa: E731
pal = tp["palavras"]
pn = [norm(w["palavra"]) for w in pal]


def chaves(texto):
    ws = []
    for w in re.sub(r"\*\*", "", texto).split():
        w = norm(w)
        if not w:
            continue
        ws += NUM.get(w, w).split()
    return ws


blocos, ptr = [], 0
for b in cfg["blocos"]:
    k = chaves(b)
    alvo = k[:2] if len(k) > 1 else k
    achou = None
    for i in range(ptr, len(pn)):
        if pn[i:i + len(alvo)] == alvo:
            achou = i
            break
    if achou is None:
        sys.exit(f"bloco não achado: {b} (a partir de {pal[ptr]['palavra']})")
    blocos.append({"texto": b, "t0": pal[achou]["inicio"]})
    ptr = achou + 1
for i, b in enumerate(blocos):
    b["t1"] = blocos[i + 1]["t0"] if i + 1 < len(blocos) else DUR


def runs(texto):
    """[(palavra, vermelho)] a partir de **...**"""
    out, red = [], False
    for parte in re.split(r"(\*\*)", texto):
        if parte == "**":
            red = not red
            continue
        for w in parte.split():
            if out and re.fullmatch(r"[,.;:!?\"']+", w):  # pontuação solta gruda na palavra anterior
                out[-1] = (out[-1][0] + w, out[-1][1])
            else:
                out.append((w, red))
    return out


def quebra(itens, larg_max):
    esp = F.getlength(" ")
    linhas, at = [], []
    for it in itens:
        teste = at + [it]
        L = sum(F.getlength(w) for w, _ in teste) + esp * (len(teste) - 1)
        if at and L > larg_max:
            linhas.append(at)
            at = [it]
        else:
            at = teste
    linhas.append(at)
    if len(linhas) == 2 and len(linhas[1]) == 1 and len(linhas[0]) > 2:  # evita viúva
        linhas[1].insert(0, linhas[0].pop())
    return linhas


def caixa(cam, itens, cx, cy, larg_max):
    esp = F.getlength(" ")
    linhas = quebra(itens, larg_max - 2 * LG["pad_x"])
    asc, desc = F.getmetrics()
    lh = round((asc + desc) * 1.02)
    larguras = [sum(F.getlength(w) for w, _ in ln) + esp * (len(ln) - 1) for ln in linhas]
    bw = max(larguras) + 2 * LG["pad_x"]
    bh = lh * len(linhas) + 2 * LG["pad_y"]
    x0, y0 = cx - bw / 2, cy - bh / 2
    d = ImageDraw.Draw(cam)
    d.rounded_rectangle([x0, y0, x0 + bw, y0 + bh], LG["raio"], fill=(255, 255, 255, 255))
    for k, ln in enumerate(linhas):
        x = cx - larguras[k] / 2
        y = y0 + LG["pad_y"] + k * lh
        for w, red in ln:
            d.text((x, y), w, font=F, fill=(VERM if red else (0, 0, 0)) + (255,))
            x += F.getlength(w) + esp


def plano_em(t):
    for p in lista:
        if p["inicio_s"] <= t < p["fim_s"]:
            return p
    return lista[-1]


SF = cfg["selo_fixo"]
FS1 = ImageFont.truetype(str(FONTES / SF["fonte"]), SF["tamanho"])


def selo_fixo(cam):
    d = ImageDraw.Draw(cam)
    itens = runs(SF["linha1"])
    esp = FS1.getlength(" ")
    L = sum(FS1.getlength(w) for w, _ in itens) + esp * (len(itens) - 1)
    asc, desc = FS1.getmetrics()
    bw, bh = L + 2 * SF["pad_x"], asc + desc + 2 * SF["pad_y"]
    x0, y0 = W / 2 - bw / 2, SF["y"]
    d.rounded_rectangle([x0, y0, x0 + bw, y0 + bh], SF["raio"], fill=(255, 255, 255, 255))
    x = x0 + SF["pad_x"]
    for w, red in itens:
        d.text((x, y0 + SF["pad_y"]), w, font=FS1, fill=(VERM if red else (0, 0, 0)) + (255,))
        x += FS1.getlength(w) + esp
    t2 = SF["linha2"]
    L2 = FS1.getlength(t2)
    d.text((W / 2 - L2 / 2, y0 + bh + SF["entre"]), t2, font=FS1, fill=(255, 255, 255, 255),
           stroke_width=SF["contorno"], stroke_fill=(0, 0, 0, 255))


cortes = {0.0, DUR, SF["t1"]}
for b in blocos:
    cortes.update((b["t0"], b["t1"]))
cortes.update(p["inicio_s"] for p in lista)
cortes = sorted(c for c in cortes if 0 <= c <= DUR)
cache, seq = {}, []
for a, b in zip(cortes, cortes[1:]):
    if b - a < 1e-3:
        continue
    m = (a + b) / 2
    p = plano_em(m)
    bl = [k for k, x in enumerate(blocos) if x["t0"] <= m < x["t1"]]
    leg = p.get("leg") or LG["por_tipo"][p["tipo"]]
    key = (tuple(bl), json.dumps(leg), m < SF["t1"])
    if key not in cache:
        cam = Image.new("RGBA", (W, H), (0, 0, 0, 0))
        if m < SF["t1"]:
            selo_fixo(cam)
        for k in bl:
            caixa(cam, runs(blocos[k]["texto"]), leg["cx"], leg["cy"], leg.get("largura", LG["largura_max"]))
        f = TMP / "camadas" / f"c{len(cache):04d}.png"
        cam.save(f, compress_level=1)
        cache[key] = f
    seq.append((cache[key], q(b) - q(a)))
(TMP / "camadas.txt").write_text("".join(f"file '{f}'\nduration {n / FPS:.6f}\n" for f, n in seq if n > 0)
                                 + f"file '{seq[-1][0]}'\n")
texto = TMP / "texto.mov"
run(["ffmpeg", "-y", "-f", "concat", "-safe", "0", "-i", TMP / "camadas.txt", "-vf", f"fps={FPS},format=argb",
     "-frames:v", str(q(DUR)), "-c:v", "qtrle", texto])
video = TMP / "video.mp4"
run(["ffmpeg", "-y", "-i", base, "-i", texto, "-filter_complex",
     "[0:v][1:v]overlay=0:0:eof_action=pass,format=yuv420p", "-frames:v", str(q(DUR)),
     "-c:v", "h264_videotoolbox", "-b:v", "10M", "-r", str(FPS), video])
texto.unlink()
print(f"camada: {len(cache)} imagens, {len(blocos)} blocos", flush=True)


# ------------------------------------------------------------------ áudio -14 LUFS
def lufs(path):
    o = subprocess.run(["ffmpeg", "-hide_banner", "-i", str(path), "-af", "ebur128", "-f", "null", "-"],
                       capture_output=True, text=True).stderr
    return float([ln for ln in o.splitlines() if ln.strip().startswith("I:")][-1].split()[1])


VEL = cfg.get("velocidade", 1.0)
narr_v = TMP / "narr-vel.wav"
run(["ffmpeg", "-y", "-i", narr, "-af", f"atempo={VEL}" if VEL != 1.0 else "anull", "-ar", "48000", narr_v])
narr = narr_v
if VEL != 1.0:
    v2 = TMP / "video-vel.mp4"
    run(["ffmpeg", "-y", "-i", video, "-vf", f"setpts=PTS/{VEL},fps={FPS}", "-an", "-c:v", "h264_videotoolbox",
         "-b:v", "6M", "-pix_fmt", "yuv420p", v2])
    video = v2
o = subprocess.run(["ffmpeg", "-hide_banner", "-i", str(narr), "-af", "loudnorm=I=-14:TP=-1:LRA=11:print_format=json",
                    "-f", "null", "-"], capture_output=True, text=True).stderr
m = json.loads(o[o.rindex("{"):o.rindex("}") + 1])
a2 = TMP / "a2.wav"
run(["ffmpeg", "-y", "-i", narr, "-af", f"loudnorm=I=-14:TP=-1:LRA=11:measured_I={m['input_i']}:measured_TP={m['input_tp']}:"
     f"measured_LRA={m['input_lra']}:measured_thresh={m['input_thresh']}:offset={m['target_offset']}:linear=true,"
     "aresample=48000", a2])
if abs(lufs(a2) + 14) > 0.3:  # correção final só de ganho
    a3 = TMP / "a3.wav"
    run(["ffmpeg", "-y", "-i", a2, "-af", f"volume={-14 - lufs(a2):.2f}dB", a3])
    a2 = a3
saida = PASTA / cfg["saida"]
saida.parent.mkdir(exist_ok=True)
run(["ffmpeg", "-y", "-i", video, "-i", a2, "-map", "0:v", "-map", "1:a", "-c:v", "copy", "-c:a", "aac", "-b:a", "192k",
     "-ar", "48000", "-shortest", "-movflags", "+faststart", saida])
print(f"pronto: {saida} {dur(saida):.2f} s, {lufs(a2):.1f} LUFS", flush=True)
