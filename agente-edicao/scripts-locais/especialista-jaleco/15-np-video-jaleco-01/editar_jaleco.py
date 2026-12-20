"""Monta o especialista de jaleco (np-video-jaleco-01), no molde da Olvexa 212284451.

Uso: ads/agente-edicao/.venv/bin/python scripts-locais/editar_jaleco.py <pasta-do-criativo>

Medidas da 212284451 (720x1280, x1,5 para 1080x1920):
- caixa preta com o texto branco em 2 linhas, x 102-617, y 151-292, só no gancho (some aos ~6,3 s);
- legenda da fala inteira, 2 a 3 palavras, caixa baixa, texto preto em caixa branca arredondada justa,
  centro a 70,5% da altura, caixa de ~80 px de altura (fonte ~44 px) na 720p;
- plano único, sem trilha, sem efeitos.
1. junta os trechos de lip-sync (cada um cortado no tempo do seu áudio) em 1080x1920, 30 fps;
2. legenda com o texto do roteiro e o tempo do Whisper (narracao/tempos.json), números em algarismo;
3. camada de texto: PNGs por estado -> texto.mov (qtrle) -> overlay (lição do batch 3: o concat direto perde camada);
4. áudio: voz + ambiente de sala bem baixo, -14 LUFS (2 passadas + conferência); cópia leve < 30 MB.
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
TMP = PASTA / "edicao-tmp"
cfg = json.loads((PASTA / "edicao.json").read_text())
planos = json.loads((PASTA / "planos.json").read_text())
FM = str(PASTA / cfg.get("fonte", "fontes/Ubuntu-M.ttf"))


def run(cmd):
    r = subprocess.run([str(c) for c in cmd], capture_output=True, text=True)
    if r.returncode != 0:
        sys.exit(f"falhou: {' '.join(map(str, cmd[:14]))}\n{r.stderr[-2500:]}")
    return r.stdout + r.stderr


def dur(p):
    return float(run(["ffprobe", "-v", "error", "-show_entries", "format=duration", "-of", "csv=p=0", p]))


if TMP.exists():
    shutil.rmtree(TMP)
(TMP / "estados").mkdir(parents=True)
narr = PASTA / planos["narracao"]
DUR = dur(narr)

# ------------------------------------------------------------ 1. vídeo base
SO_LEG = "--so-legenda" in sys.argv
partes = []
for t in ([] if SO_LEG else planos["trechos"]):
    v = PASTA / "trechos-videos" / f"T{int(t['id'][1:]):02d}.mp4"
    o = TMP / f"{t['id']}.mp4"
    n = round(t["fim_s"] * FPS) - round(t["inicio_s"] * FPS)
    ss = t.get("ss_video", 0.0)  # trecho reaproveitado a partir de um ponto do vídeo
    run(["ffmpeg", "-y", "-ss", f"{ss:.3f}", "-i", v, "-vf",
         f"scale={W}:{H}:force_original_aspect_ratio=increase:flags=lanczos,crop={W}:{H},setsar=1,fps={FPS},"
         f"tpad=stop_mode=clone:stop_duration=2", "-frames:v", n, "-an", "-c:v", "libx264", "-crf", "15",
         "-preset", "fast", "-pix_fmt", "yuv420p", o])
    partes.append(o)
(TMP / "lista.txt").write_text("".join(f"file '{p}'\n" for p in partes))
base = TMP / "base.mp4"
if not SO_LEG:
    run(["ffmpeg", "-y", "-f", "concat", "-safe", "0", "-i", TMP / "lista.txt", "-c", "copy", base])
for p in partes:
    p.unlink()

# ------------------------------------------------------------ 2. legenda
pal = json.loads((PASTA / "narracao" / "tempos.json").read_text())["palavras"]
NUM = [(("thirty-four",), "34"), (("thirty-eight",), "38"), (("six", "hundred"), "600"),
       (("fifty-one", "percent"), "51%"), (("thirty-two", "percent"), "32%"), (("thirty", "percent"), "30%"),
       (("ninety-day",), "90-day"), (("ninety-nine", "dollars"), "$99"), (("eighty-nine",), "$89"),
       (("ninety",), "90"), (("two",), "2"), (("three",), "3"), (("five",), "5")]


def limpa(w):
    return re.sub(r"[^a-z0-9'\-]", "", w.lower())


toks = []  # {txt, ini, fim, quebra}
i = 0
while i < len(pal):
    feito = False
    for chave, rep in NUM:
        k = len(chave)
        if tuple(limpa(p["palavra"]) for p in pal[i:i + k]) == chave:
            ult = pal[i + k - 1]["palavra"]
            toks.append({"txt": rep, "ini": pal[i]["inicio"], "fim": pal[i + k - 1]["fim"],
                         "quebra": bool(re.search(r"[.,?!]$", ult))})
            i += k
            feito = True
            break
    if feito:
        continue
    w = pal[i]["palavra"]
    if limpa(w) == "one" and i > 0 and limpa(pal[i - 1]["palavra"]) == "not":
        txt = "1"
    elif w.startswith("R-ALA"):
        txt = "R-ALA"
    elif w.lower().startswith("r-"):
        txt = "R-" + re.sub(r"[^A-Za-z0-9'\-]", "", w[2:]).lower()
    else:
        txt = re.sub(r"[^a-z0-9'\-$%]", "", w.lower())
    toks.append({"txt": txt, "ini": pal[i]["inicio"], "fim": pal[i]["fim"], "quebra": bool(re.search(r"[.,?!]$", w))})
    i += 1

MAXC = cfg["legenda"].get("max_chars", 19)
frases, fr = [], []
for t in toks:
    fr.append(t)
    if t["quebra"]:
        frases.append(fr)
        fr = []
if fr:
    frases.append(fr)


def divide(fr):
    # grupos de até 3 palavras e MAXC letras; equilibra para não deixar palavra sozinha pendurada
    n = len(fr)
    for k in range(-(-n // 3), n + 1):
        tam = [n // k + (1 if j < n % k else 0) for j in range(k)]
        gs, i0 = [], 0
        for tm in tam:
            gs.append(fr[i0:i0 + tm])
            i0 += tm
        if all(len(" ".join(x["txt"] for x in g)) <= MAXC or len(g) == 1 for g in gs):
            if k == -(-n // 3) or not any(len(g) == 1 for g in gs):
                return gs
            break
    # empacotamento guloso + tira a palavra sozinha do fim
    gs, g = [], []
    for t in fr:
        if g and (len(g) == 3 or len(" ".join(x["txt"] for x in g + [t])) > MAXC):
            gs.append(g)
            g = []
        g.append(t)
    gs.append(g)
    if len(gs) > 1 and len(gs[-1]) == 1 and len(gs[-2]) == 3:
        gs[-1].insert(0, gs[-2].pop())
    return gs


grupos = [g for fr in frases for g in divide(fr)]
# evita grupo de 1 palavra curta pendurada no fim de frase: junta com o anterior se couber
leg = []
for k, g in enumerate(grupos):
    t0 = g[0]["ini"]
    t1 = grupos[k + 1][0]["ini"] if k + 1 < len(grupos) else DUR
    leg.append((max(0.0, t0 - 0.05) if k else 0.0, t1 - 0.05 if k + 1 < len(grupos) else DUR,
                " ".join(x["txt"] for x in g)))

# ------------------------------------------------------------ 3. desenho
lg, tp = cfg["legenda"], cfg["titulo"]
FL = ImageFont.truetype(FM, lg["tamanho_px"])
FT = ImageFont.truetype(FM, tp["tamanho_px"])


def titulo(cam):
    d = ImageDraw.Draw(cam)
    linhas = tp["linhas"]
    hb = FT.getbbox("Wg")
    alt = hb[3] - hb[1]
    esp = tp.get("entrelinha", 1.12) * FT.size
    total = esp * (len(linhas) - 1) + alt
    larg = max(FT.getlength(l) for l in linhas) + 2 * tp["pad_x"]
    x0, x1 = W / 2 - larg / 2, W / 2 + larg / 2
    y0 = tp["topo"]
    y1 = y0 + total + 2 * tp["pad_y"]
    d.rounded_rectangle([x0, y0, x1, y1], tp.get("raio", 6), fill=(0, 0, 0, 255))
    y = (y0 + y1) / 2 - total / 2 - hb[1]
    for ln in linhas:
        d.text(((x0 + x1) / 2 - FT.getlength(ln) / 2, y), ln, font=FT, fill=(255, 255, 255, 255))
        y += esp


def cy_em(t):
    cy = lg["centro_y_px"]
    for a, b, yy in lg.get("centro_y_por_intervalo", []):
        if a <= t < b:
            cy = yy
    return cy


def estado(txt, t0, com_titulo):
    cam = Image.new("RGBA", (W, H), (0, 0, 0, 0))
    if com_titulo:
        titulo(cam)
    if txt:
        d = ImageDraw.Draw(cam)
        f = FL
        larg = f.getlength(txt)
        if larg > lg["largura_max_px"]:
            f = ImageFont.truetype(FM, int(FL.size * lg["largura_max_px"] / larg))
            larg = f.getlength(txt)
        px, bx_h = lg["pad_x"], lg["altura_caixa_px"]
        cy = cy_em(t0)
        d.rounded_rectangle([W / 2 - larg / 2 - px, cy - bx_h / 2, W / 2 + larg / 2 + px, cy + bx_h / 2],
                            lg["raio"], fill=(255, 255, 255, 255))
        hb = f.getbbox("xg")  # centra pela altura-x + descendente, como a caixa da referência
        hx = f.getbbox("x")
        y = cy - (hx[1] + hb[3]) / 2 + lg.get("ajuste_y", 0)
        d.text((W / 2 - larg / 2, y), txt, font=f, fill=(0, 0, 0, 255))
    return cam


# estados: corta a linha do tempo nos limites da legenda e no fim do título
fim_tit = tp["fim_s"]
marcos = sorted({0.0, DUR, fim_tit, *[a for a, _, _ in leg], *[b for _, b, _ in leg],
                 *[a for a, _, _ in lg.get("centro_y_por_intervalo", [])],
                 *[b for _, b, _ in lg.get("centro_y_por_intervalo", [])]})
marcos = [m for m in marcos if 0 <= m <= DUR]
linhas, cache, n_total = [], {}, 0
for a, b in zip(marcos[:-1], marcos[1:]):
    if b - a < 1 / FPS / 2:
        continue
    meio = (a + b) / 2
    txt = next((s for x, y, s in leg if x <= meio < y), "")
    chave = (txt, meio < fim_tit, cy_em(meio))
    if chave not in cache:
        p = TMP / "estados" / f"{len(cache):04d}.png"
        estado(txt, meio, meio < fim_tit).save(p)
        cache[chave] = p
    nq = round(b * FPS) - round(a * FPS)
    if nq <= 0:
        continue
    linhas.append(f"file '{cache[chave]}'\nduration {nq / FPS:.6f}\n")
    n_total += nq
linhas.append(f"file '{cache[chave]}'\n")
(TMP / "estados.txt").write_text("".join(linhas))
(PASTA / "final" / "legendas.txt").write_text("".join(f"{a:7.2f} {b:7.2f}  {s}\n" for a, b, s in leg))
estado(leg[0][2], 0.1, True).save(TMP / "exemplo.png")
if SO_LEG:
    shutil.copy(TMP / "exemplo.png", PASTA / "audit" / "exemplo-legenda.png")
    estado(next(s for a, b, s in leg if a <= 206.5 < b), 206.5, False).save(PASTA / "audit" / "exemplo-palma.png")
    shutil.rmtree(TMP)
    sys.exit(0)

# ------------------------------------------------------------ 4. composição
texto = TMP / "texto.mov"
run(["ffmpeg", "-y", "-f", "concat", "-safe", "0", "-i", TMP / "estados.txt", "-vf", f"fps={FPS},format=argb",
     "-frames:v", n_total, "-c:v", "qtrle", texto])
mud = TMP / "mudo.mp4"
run(["ffmpeg", "-y", "-i", base, "-i", texto, "-filter_complex", "[0:v][1:v]overlay=0:0:eof_action=repeat,format=yuv420p",
     "-t", f"{DUR:.3f}", "-c:v", "libx264", "-crf", "18", "-preset", "medium", mud])
texto.unlink()
base.unlink()

amb = cfg.get("ambiente_db", -50)
aud0 = TMP / "audio0.wav"
run(["ffmpeg", "-y", "-i", narr, "-f", "lavfi", "-t", f"{DUR:.3f}", "-i", "anoisesrc=color=brown:r=48000:a=1",
     "-filter_complex", f"[1:a]lowpass=f=600,volume={amb}dB[n];[0:a]aresample=48000,aformat=channel_layouts=mono[v];"
     f"[v][n]amix=inputs=2:duration=first:normalize=0", aud0])


def medir(f):
    s = run(["ffmpeg", "-i", f, "-af", "loudnorm=I=-14:TP=-1:LRA=11:print_format=json", "-f", "null", "-"])
    j = json.loads(s[s.rfind("{"):s.rfind("}") + 1])
    return j


m = medir(aud0)
aud = TMP / "audio.wav"
run(["ffmpeg", "-y", "-i", aud0, "-af",
     f"loudnorm=I=-14:TP=-1:LRA=11:measured_I={m['input_i']}:measured_TP={m['input_tp']}:"
     f"measured_LRA={m['input_lra']}:measured_thresh={m['input_thresh']}:offset={m['target_offset']}:linear=true,"
     "aresample=48000", aud])
lufs = float(medir(aud)["input_i"])
if abs(lufs + 14) > 0.3:  # voz com pouca dinâmica: corrige com ganho e limitador
    g = -14 - lufs
    aud2 = TMP / "audio2.wav"
    run(["ffmpeg", "-y", "-i", aud, "-af", f"volume={g:.2f}dB,alimiter=limit=0.89:level=false", aud2])
    aud = aud2
    lufs = float(medir(aud)["input_i"])
saida = PASTA / cfg["saida"]
run(["ffmpeg", "-y", "-i", mud, "-i", aud, "-map", "0:v", "-map", "1:a", "-c:v", "copy", "-c:a", "aac",
     "-b:a", "192k", "-shortest", "-movflags", "+faststart", saida])
leve = saida.with_name(saida.stem + "-leve.mp4")
run(["ffmpeg", "-y", "-i", saida, "-c:v", "libx264", "-b:v", "750k", "-maxrate", "900k", "-bufsize", "1800k",
     "-preset", "medium", "-c:a", "aac", "-b:a", "96k", "-movflags", "+faststart", leve])
lufs_final = float(medir(saida)["input_i"])
if not cfg.get("manter_tmp"):
    shutil.rmtree(TMP)
print("ok", saida, f"{dur(saida):.2f} s", f"leve {leve.stat().st_size / 1e6:.1f} MB", f"LUFS {lufs_final:.1f}")
