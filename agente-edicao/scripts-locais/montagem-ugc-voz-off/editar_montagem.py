"""Editor da montagem UGC com voz off (variação local do editar.py do agente).

Uso: ../../../agente-edicao/.venv/bin/python scripts-locais/editar_montagem.py   (dentro da pasta do criativo)

Diferenças do editar.py:
- legenda em grupos de até 3 palavras (Arial Bold branca, palavra-chave em Arial Black amarela),
  gancho em blocos rosa-coral grandes (Nuubu 194173656);
- posição da legenda por plano (sobe/desce para não cobrir os rótulos STAGE do pé);
- títulos com início em segundos (para "51%" entrar junto com a fala);
- apaga o edicao-tmp no fim.
"""
import json
import shutil
import subprocess
import sys
from pathlib import Path

from PIL import Image, ImageDraw, ImageFilter, ImageFont

W, H, FPS = 1080, 1920, 30
PASTA = Path.cwd()
TMP = PASTA / "edicao-tmp"
ARB = "/System/Library/Fonts/Supplemental/Arial Bold.ttf"
ARK = "/System/Library/Fonts/Supplemental/Arial Black.ttf"


def run(cmd):
    r = subprocess.run(cmd, capture_output=True, text=True)
    if r.returncode != 0:
        sys.exit(f"falhou: {' '.join(map(str, cmd[:6]))}...\n{r.stderr[-2500:]}")
    return r.stdout


def dur(path):
    return float(run(["ffprobe", "-v", "error", "-show_entries", "format=duration", "-of", "csv=p=0", str(path)]))


def fonte_cap(path, cap):
    b = ImageFont.truetype(path, 100).getbbox("H")
    return ImageFont.truetype(path, round(100 * cap / (b[3] - b[1])))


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


def q(t):
    return round(t * FPS)


# ---------------------------------------------------------------- 1. clipes
COVER = f"scale={W}:{H}:force_original_aspect_ratio=increase,crop={W}:{H},setsar=1"
clipes = []
for p in lista:
    n = q(p["fim_s"]) - q(p["inicio_s"])
    out = TMP / "clipes" / f"{p['id']:02d}.mp4"
    fp = p["fonte"]
    src = PASTA / fp["arquivo"]
    if fp["tipo"] == "video":
        tr = cfg.get("trechos", {}).get(str(p["id"]), {})
        ini = tr.get("inicio", 0.0)
        fim = tr.get("fim", dur(src))
        disp = fim - ini
        vel = disp / (n / FPS) if ("fim" in tr or disp < n / FPS) else 1.0
        run(["ffmpeg", "-y", "-ss", f"{ini:.3f}", "-i", str(src), "-vf",
             f"{COVER},setpts=(PTS-STARTPTS)/{vel:.5f},fps={FPS}", "-frames:v", str(n), "-an",
             "-c:v", "libx264", "-crf", "14", "-preset", "fast", "-pix_fmt", "yuv420p", str(out)])
    else:
        z = fp.get("zoom", 0.05)
        vf = (f"scale={W*2}:{H*2}:force_original_aspect_ratio=increase,crop={W*2}:{H*2},"
              f"zoompan=z='1+{z}*on/{max(n-1,1)}':x='iw/2-(iw/zoom/2)':y='ih/2-(ih/zoom/2)'"
              f":d={n}:s={W}x{H}:fps={FPS},setsar=1,scale=out_range=tv,format=yuv420p")  # JPG sai yuvj420p e quebra o overlay
        run(["ffmpeg", "-y", "-loop", "1", "-i", str(src), "-vf", vf, "-frames:v", str(n),
             "-c:v", "libx264", "-crf", "14", "-preset", "fast", "-pix_fmt", "yuv420p", str(out)])
    clipes.append(out)
    print(f"plano {p['id']:2d}: {n} quadros ({fp['tipo']})", flush=True)
(TMP / "clipes.txt").write_text("".join(f"file '{c}'\n" for c in clipes))
base = TMP / "base.mp4"
run(["ffmpeg", "-y", "-f", "concat", "-safe", "0", "-i", str(TMP / "clipes.txt"), "-c", "copy", str(base)])

# ---------------------------------------------------------------- 2. legenda
lg = cfg["legenda"]
tokens = []  # [texto, inicio, fim_de_frase]
for w in palavras:
    raw = w["palavra"].strip()
    t = raw.upper() if lg.get("caixa_alta", True) else raw
    if tokens and (t[:1] in ".,-%" or (tokens[-1][0].upper(), t.upper()) in [tuple(j) for j in lg.get("juntar", [])]):
        tokens[-1][0] += t
        tokens[-1][2] = raw[-1:] in ".?!,"
        continue
    tokens.append([t, w["inicio"], raw[-1:] in ".?!,"])


def limpa(t):
    t = t.strip(".,?!")
    if t.upper().endswith(".M"):
        t += "."
    return lg.get("trocas", {}).get(t, t)


for tk in tokens:
    tk[0] = limpa(tk[0])

grupos = []  # (palavras, inicio, gancho)
for bloco in lg["gancho_blocos"]:
    a, b = bloco
    grupos.append(([tk[0] for tk in tokens[a:b + 1]], tokens[a][1], True))
k = lg["gancho_blocos"][-1][1] + 1
# v2: frase inteira (até a pontuação), dividida em partes equilibradas de até max_palavras (sem palavra sozinha no fim)
frases, atual = [], []
for tk in tokens[k:]:
    atual.append(tk)
    if tk[2] and not tk[0].lower().endswith("a.m."):
        frases.append(atual); atual = []
if atual:
    frases.append(atual)
mx = lg.get("max_palavras", 3)
for fr in frases:
    n = -(-len(fr) // mx)
    tam = -(-len(fr) // n)
    for i in range(0, len(fr), tam):
        g = fr[i:i + tam]
        grupos.append(([x[0] for x in g], g[0][1], False))
legendas = [(ws, ini, grupos[i + 1][1] if i + 1 < len(grupos) else DUR, gan)
            for i, (ws, ini, gan) in enumerate(grupos)]
CHAVES = set(lg["chaves"])
AMAR = tuple(lg["cor_chave"])
ROSA = tuple(lg["cor_gancho"])
FL = str(PASTA / lg["fonte"]) if lg.get("fonte") else None
F_N = fonte_cap(FL or ARB, lg["altura_maiuscula_px"])
F_K = fonte_cap(FL or ARK, lg["altura_maiuscula_px"])
F_G = fonte_cap(FL or ARK, lg["gancho_altura_maiuscula_px"])


def y_legenda(t):
    for p in lista:
        if p["inicio_s"] <= t < p["fim_s"]:
            return lg.get("centro_y_por_plano", {}).get(str(p["id"]), lg["centro_y_px"])
    return lg["centro_y_px"]


def desenha_linhas(cam, linhas, cy):
    """linhas: lista de [(texto, fonte, cor)]; centradas em cy, contorno preto e sombra."""
    alt = [max(f.getbbox("H")[3] - f.getbbox("H")[1] for _, f, _ in ln) for ln in linhas]
    gap = [a * 0.45 for a in alt]
    total = sum(alt) + sum(gap[:-1])
    y = cy - total / 2
    sombra = Image.new("L", (W, H), 0)
    ds = ImageDraw.Draw(sombra)
    itens = []
    for ln, a, g in zip(linhas, alt, gap):
        esp = [f.getlength(" ") for _, f, _ in ln]
        larg = sum(f.getlength(t) for t, f, _ in ln) + sum(esp[:-1])
        x = (W - larg) / 2
        for (t, f, cor), e in zip(ln, esp):
            hb = f.getbbox("H")
            yy = y - hb[1]
            sw = max(3, f.size // 11)
            ds.text((x, yy + 4), t, font=f, fill=255, stroke_width=sw + 2, stroke_fill=255)
            itens.append((x, yy, t, f, cor, sw))
            x += f.getlength(t) + e
        y += a + g
    sombra = sombra.filter(ImageFilter.GaussianBlur(10))
    preto = Image.new("RGBA", (W, H), (0, 0, 0, 0))
    preto.putalpha(sombra.point(lambda v: int(v * 0.55)))
    cam.alpha_composite(preto)
    d = ImageDraw.Draw(cam)
    for x, yy, t, f, cor, sw in itens:
        d.text((x, yy), t, font=f, fill=cor + (255,), stroke_width=sw, stroke_fill=(0, 0, 0, 255))


def quebra(itens, largura):
    linhas, atual = [], []
    for it in itens:
        teste = atual + [it]
        larg = sum(f.getlength(t) for t, f, _ in teste) + it[1].getlength(" ") * (len(teste) - 1)
        if atual and larg > largura:
            linhas.append(atual)
            atual = [it]
        else:
            atual = teste
    linhas.append(atual)
    return linhas


def desenha_legenda(cam, ws, gancho, t0):
    if gancho:
        itens = [(w.upper(), F_G, AMAR if w.upper() in lg["gancho_chaves"] else ROSA) for w in ws]
        gy = lg["gancho_centro_y_px"]
        for pp in lista:
            if pp["inicio_s"] <= t0 < pp["fim_s"]:
                gy = lg.get("gancho_y_por_plano", {}).get(str(pp["id"]), gy)
        desenha_linhas(cam, quebra(itens, lg["largura_max_px"]), gy)
    else:
        itens = [(w, F_K, AMAR) if w.upper().strip(".,?!") in CHAVES else (w, F_N, (255, 255, 255)) for w in ws]
        desenha_linhas(cam, quebra(itens, lg["largura_max_px"]), y_legenda(t0))


# ---------------------------------------------------------------- 3. títulos
elementos = []
for tx in cfg.get("textos", []):
    p = p_by_id[tx["plano"]]
    t0 = tx.get("inicio_s", p["inicio_s"] + tx.get("atraso", 0.1))
    t1 = p_by_id[tx.get("plano_fim", tx["plano"])]["fim_s"]
    cap = tx["altura_maiuscula_px"]
    f = fonte_cap(ARK, cap)
    while f.getlength(tx["texto"]) > W * 0.88 and cap > 20:
        cap -= 4
        f = fonte_cap(ARK, cap)

    def d_tit(cam, tx=tx, f=f):
        desenha_linhas(cam, [[(tx["texto"], f, tuple(tx.get("cor", [255, 255, 255])))]], tx["centro_y"])
    elementos.append((t0, t1, d_tit))

# ---------------------------------------------------------------- 4. camada de texto
cortes = {0.0, DUR}
for _, a, b, _ in legendas:
    cortes.update((a, b))
for a, b, _ in elementos:
    cortes.update((a, b))
cortes = sorted(c for c in cortes if 0 <= c <= DUR)
cache, quadros_txt = {}, []
for a, b in zip(cortes, cortes[1:]):
    if b - a < 1e-3:
        continue
    meio = (a + b) / 2
    al = [i for i, (_, x0, x1, _) in enumerate(legendas) if x0 <= meio < x1]
    ae = [i for i, (x0, x1, _) in enumerate(elementos) if x0 <= meio < x1]
    yl = y_legenda(meio)
    chave = (tuple(al), tuple(ae), yl)
    if chave not in cache:
        cam = Image.new("RGBA", (W, H), (0, 0, 0, 0))
        for i in ae:
            elementos[i][2](cam)
        for i in al:
            ws, x0, _, gan = legendas[i]
            desenha_legenda(cam, ws, gan, meio)
        arq = TMP / "camadas" / f"c{len(cache):04d}.png"
        cam.save(arq, compress_level=1)
        cache[chave] = arq
    quadros_txt.append((cache[chave], q(b) - q(a)))
linhas = [f"file '{arq}'\nduration {nq / FPS:.6f}\n" for arq, nq in quadros_txt if nq > 0]
linhas.append(f"file '{quadros_txt[-1][0]}'\n")
(TMP / "camadas.txt").write_text("".join(linhas))
video = TMP / "video.mp4"
# a camada vira um vídeo de quadros fixos antes do overlay: com o concat de PNG direto no overlay,
# a legenda sumiu nos planos 5 e 6 (montagem v2, batch 3), como na simulação
texto_mov = TMP / "texto.mov"
run(["ffmpeg", "-y", "-f", "concat", "-safe", "0", "-i", str(TMP / "camadas.txt"), "-vf", f"fps={FPS},format=rgba",
     "-c:v", "qtrle", "-frames:v", str(q(DUR)), str(texto_mov)])
run(["ffmpeg", "-y", "-i", str(base), "-i", str(texto_mov),
     "-filter_complex", "[1:v]format=rgba[t];[0:v][t]overlay=0:0:eof_action=pass:format=auto,format=yuv420p",
     "-frames:v", str(q(DUR)), "-c:v", "libx264", "-crf", "16", "-preset", "medium", "-pix_fmt", "yuv420p",
     "-r", str(FPS), str(video)])
print(f"camada de texto: {len(cache)} imagens, {len(legendas)} grupos de legenda", flush=True)


# ---------------------------------------------------------------- 5. áudio
def lufs(path):
    out = subprocess.run(["ffmpeg", "-hide_banner", "-i", str(path), "-af", "ebur128", "-f", "null", "-"],
                         capture_output=True, text=True).stderr
    return float([l for l in out.splitlines() if l.strip().startswith("I:")][-1].split()[1])


tri = cfg["trilha"]
ganho = (lufs(narracao) - tri["abaixo_da_voz_db"]) - lufs(PASTA / tri["arquivo"])
alvo = cfg["loudness_final"]
filt = (f"[1:a]atrim=0:{DUR:.3f},volume={ganho:.2f}dB,afade=t=out:st={DUR - tri['fade_out_s']:.3f}:d={tri['fade_out_s']}[m];"
        f"[0:a][m]amix=inputs=2:normalize=0:duration=first,loudnorm=I={alvo['lufs']}:TP={alvo['pico_dbtp']}:LRA=7,aresample=48000[a]")
a1 = TMP / "a1.wav"
run(["ffmpeg", "-y", "-i", str(narracao), "-i", str(PASTA / tri["arquivo"]), "-filter_complex", filt,
     "-map", "[a]", "-t", f"{DUR:.3f}", str(a1)])
corr = alvo["lufs"] - lufs(a1)
audio = TMP / "audio.wav"
run(["ffmpeg", "-y", "-i", str(a1), "-af",
     f"volume={corr:.2f}dB,alimiter=limit={10 ** (alvo['pico_dbtp'] / 20):.4f}:level=disabled", str(audio)])
print(f"áudio: {lufs(audio):.1f} LUFS", flush=True)

saida = PASTA / cfg["saida"]
saida.parent.mkdir(parents=True, exist_ok=True)
run(["ffmpeg", "-y", "-i", str(video), "-i", str(audio), "-map", "0:v", "-map", "1:a", "-c:v", "copy",
     "-c:a", "aac", "-b:a", "192k", "-ar", "48000", "-shortest", "-movflags", "+faststart", str(saida)])
print(f"pronto: {saida} ({dur(saida):.2f} s)", flush=True)
if not cfg.get("manter_tmp"):
    shutil.rmtree(TMP)
