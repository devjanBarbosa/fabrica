"""Monta o depoimento (bs-video-depoimento-01) no padrão agente-edicao/padroes/depoimento.md.

Uso: ads/agente-edicao/.venv/bin/python scripts-locais/editar_depoimento.py <pasta> [--so-camada]

Molde: Noverly 177910863 (plano fixo na cozinha, selo fixo de 2 linhas no gancho, legenda karaokê
caixa alta 2-3 palavras com a palavra dita em vermelho, sem trilha).
1. junta os trechos de lip-sync (cada um no tamanho do seu áudio) em 1080x1920/30 fps, com jump cuts de zoom
   leve (1,00 <-> zoom) em fim de frase, como os pulos de pose da Noverly;
2. legenda = blocos da coluna "Texto na tela" (" · "), quebrados em até 3 palavras; cada palavra acende
   em vermelho no instante em que é dita (tempos de narracao/tempos.json);
3. cada estado vira PNG -> texto.mov (qtrle) -> overlay (o concat direto perdia a camada, batch 3);
4. áudio: narração + ambiente de cozinha bem baixo, -14 LUFS em 2 passadas; cópia leve < 30 MB.
"""
import difflib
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
cfg = json.loads((PASTA / "edicao.json").read_text())
planos = json.loads((PASTA / "planos.json").read_text())
SUP = Path("/System/Library/Fonts/Supplemental")
UBU = Path("/Users/derickcarneiro/Documents/good-herb/ads/batch-3/criativos/np-video-simulacao-corpo-01/fontes/Ubuntu-B.ttf")


def run(cmd):
    r = subprocess.run([str(c) for c in cmd], capture_output=True, text=True)
    if r.returncode != 0:
        sys.exit(f"falhou: {' '.join(map(str, cmd[:14]))}\n{r.stderr[-2500:]}")
    return r.stdout + r.stderr


def dur(p):
    return float(run(["ffprobe", "-v", "error", "-show_entries", "format=duration", "-of", "csv=p=0", p]).strip().split()[0])


narr = PASTA / planos["narracao"]
DUR = dur(narr)
tempos = json.loads((PASTA / "narracao" / "tempos.json").read_text())
fala = tempos["palavras"]

if not SO_CAMADA:
    if TMP.exists():
        shutil.rmtree(TMP)
TMP.mkdir(exist_ok=True)
(TMP / "estados").mkdir(exist_ok=True)

# ------------------------------------------------------------ 1. vídeo base com jump cuts
fins = [w["fim"] for w in fala if re.search(r"[.?!]$", w["palavra"])]
inis = {round(w["fim"], 3): fala[i + 1]["inicio"] for i, w in enumerate(fala[:-1])}
zoom = cfg.get("zoom_jump", 1.07)
segs = []  # (trecho, a, b, z)  a/b em tempo do vídeo final
for t in planos["trechos"]:
    a0, b0 = t["inicio_s"], t["fim_s"]
    cortes = [a0]
    if t["id"] not in cfg.get("sem_jump", []):
        ult = a0
        for f in fins:
            c = (f + inis.get(round(f, 3), f)) / 2
            if c - ult >= cfg.get("jump_min_s", 4.5) and b0 - c >= 2.0 and a0 < c < b0:
                cortes.append(c)
                ult = c
    cortes.append(b0)
    for k in range(len(cortes) - 1):
        segs.append((t, cortes[k], cortes[k + 1], 1.0 if k % 2 == 0 else zoom))
if not SO_CAMADA:
    partes = []
    for i, (t, a, b, z) in enumerate(segs):
        v = PASTA / "trechos-videos" / f"T{int(t['id'][1:]):02d}.mp4"
        n = round(b * FPS) - round(a * FPS)
        ss = a - t["inicio_s"]
        yfoc = cfg.get("zoom_foco_y", 0.3)
        vf = (f"fps={FPS},scale={W}:{H}:flags=lanczos,setsar=1,"
              f"crop=iw/{z}:ih/{z}:(iw-iw/{z})/2:(ih-ih/{z})*{yfoc},scale={W}:{H}:flags=lanczos,"
              f"tpad=stop_mode=clone:stop_duration=2")
        o = TMP / f"s{i:03d}.mp4"
        run(["ffmpeg", "-y", "-ss", f"{ss:.3f}", "-i", v, "-vf", vf, "-frames:v", n, "-an", "-c:v", "libx264",
             "-crf", "15", "-preset", "fast", "-pix_fmt", "yuv420p", o])
        partes.append(o)
    (TMP / "lista.txt").write_text("".join(f"file '{p}'\n" for p in partes))
    run(["ffmpeg", "-y", "-f", "concat", "-safe", "0", "-i", TMP / "lista.txt", "-c", "copy", TMP / "base.mp4"])
    for p in partes:
        p.unlink()
print("segmentos:", [(s[0]["id"], round(s[1], 2), round(s[2], 2), s[3]) for s in segs])

# ------------------------------------------------------------ 2. blocos e tempo de cada palavra
NUM = {"2": "two", "3": "three", "5": "five", "10": "ten", "31": "thirty one", "240": "two forty", "7.6": "seven point six",
       "600": "six hundred", "mg": "milligrams", "200": "two hundred", "6.4": "six point four", "170": "one seventy",
       "90": "ninety", "238": "two thirty eight", "211": "two eleven", "187": "one eighty seven", "164": "one sixty four",
       "132": "one thirty two", "14": "fourteen", "21": "twenty one", "148": "one forty eight", "1": "one", "6": "six"}


def toks(s):
    out = []
    for w in s.replace("-", " ").split():
        w2 = re.sub(r"[^a-z0-9.']", "", w.lower()).strip(".")
        w2 = w2.replace("'", "")
        if not w2:
            continue
        out += NUM.get(w2, w2).split()
    return [x for x in (re.sub(r"[^a-z0-9]", "", y) for y in out) if x]


cenas = json.loads((PASTA / "narracao" / "cenas.json").read_text())
blocos = []  # lista de listas de palavras de tela
for c in cenas:
    tx = cfg.get("legenda_por_cena", {}).get(str(c["cena"])) or c["texto_tela"].split("Legenda:", 1)[-1]
    for b in tx.split("·"):
        b = b.replace("**", "").strip().strip(".").strip()
        if not b:
            continue
        pal = b.split()
        n = -(-len(pal) // 3)
        tam = [len(pal) // n + (1 if k < len(pal) % n else 0) for k in range(n)]
        k0 = 0
        for tm in tam:
            blocos.append(pal[k0:k0 + tm])
            k0 += tm
ft = []
for w in fala:
    for k in toks(w["palavra"]):
        ft.append((k, w["inicio"], w["fim"]))
bt = []  # (token, bloco, palavra)
for i, b in enumerate(blocos):
    for j, p in enumerate(b):
        for k in toks(p):
            bt.append((k, i, j))
sm = difflib.SequenceMatcher(None, [x[0] for x in bt], [x[0] for x in ft], autojunk=False)
tp = {}
for a, b, s in sm.get_matching_blocks():
    for k in range(s):
        _, i, j = bt[a + k]
        tp.setdefault((i, j), ft[b + k][1])
chaves = [(i, j) for i, b in enumerate(blocos) for j in range(len(b))]
conh = [k for k, c in enumerate(chaves) if c in tp]
falt = []
for k, c in enumerate(chaves):
    if c in tp:
        continue
    falt.append(" ".join(blocos[c[0]]) + f" [{blocos[c[0]][c[1]]}]")
    ant = max([q for q in conh if q < k], default=None)
    pro = min([q for q in conh if q > k], default=None)
    ta = tp[chaves[ant]] if ant is not None else 0.0
    tb = tp[chaves[pro]] if pro is not None else DUR
    ka = ant if ant is not None else -1
    kb = pro if pro is not None else len(chaves)
    tp[c] = ta + (tb - ta) * (k - ka) / (kb - ka)
if falt:
    print("palavras de tela sem par na fala (interpoladas):", falt)
seq = [tp[c] for c in chaves]
for k in range(1, len(seq)):
    seq[k] = max(seq[k], seq[k - 1] + 0.08)
seq[0] = 0.0
tp = dict(zip(chaves, seq))

# ------------------------------------------------------------ 3. desenho
lg, sl = cfg["legenda"], cfg["selo"]
FONTE_L = lg.get("fonte_ttf", str(SUP / lg.get("fonte", "Arial Black.ttf")))
FL = ImageFont.truetype(FONTE_L, lg["tamanho_px"])
FS = ImageFont.truetype(sl.get("fonte_ttf", str(UBU)), sl["tamanho_px"])
VERM = tuple(lg["cor_ativa"])


def selo(cam):
    d = ImageDraw.Draw(cam)
    l1 = [(s, i % 2 == 1) for i, s in enumerate(sl["linha1"].split("**")) if s]
    larg = sum(FS.getlength(s) for s, _ in l1)
    hb = FS.getbbox("Hy")
    padx, pady = sl["pad_x"], sl["pad_y"]
    cx, cy = sl.get("centro_x_px", W / 2), sl["centro_y_px"]
    x0, x1 = cx - larg / 2 - padx, cx + larg / 2 + padx
    y0 = cy - (hb[3] - hb[1]) / 2 - pady
    y1 = cy + (hb[3] - hb[1]) / 2 + pady
    d.rounded_rectangle([x0, y0, x1, y1], sl["raio"], fill=(255, 255, 255, 255))
    x = cx - larg / 2
    ty = cy - (hb[1] + hb[3]) / 2
    for s, r in l1:
        d.text((x, ty), s, font=FS, fill=tuple(sl["cor_vermelho"]) + (255,) if r else (20, 20, 20, 255))
        x += FS.getlength(s)
    l2 = sl["linha2"]
    y2 = y1 + sl["gap2"] + (hb[3] - hb[1]) / 2
    d.text((cx - FS.getlength(l2) / 2, y2 - (hb[1] + hb[3]) / 2), l2, font=FS, fill=(255, 255, 255, 255),
           stroke_width=sl["contorno"], stroke_fill=(0, 0, 0, 255))


def centro_y(t0):
    cy = lg["centro_y_px"]
    for a, b, yy in lg.get("centro_y_por_intervalo", []):
        if a <= t0 < b:
            cy = yy
    return cy


def estado(b, ativo, t0, com_selo):
    cam = Image.new("RGBA", (W, H), (0, 0, 0, 0))
    if com_selo:
        selo(cam)
    if b is None:
        return cam
    d = ImageDraw.Draw(cam)
    txt = [p.upper() for p in b]
    f = FL
    esp = f.getlength(" ")
    larg = sum(f.getlength(s) for s in txt) + esp * (len(txt) - 1)
    if larg > lg["largura_max_px"]:
        f = ImageFont.truetype(FONTE_L, int(FL.size * lg["largura_max_px"] / larg))
        esp = f.getlength(" ")
        larg = sum(f.getlength(s) for s in txt) + esp * (len(txt) - 1)
    hb = f.getbbox("HQ")
    y = centro_y(t0) - (hb[1] + hb[3]) / 2
    cxl = W / 2
    for a, b2, xx in lg.get("centro_x_por_intervalo", []):
        if a <= t0 < b2:
            cxl = xx
    x = cxl - larg / 2
    sw = max(3, round(f.size * lg.get("contorno_rel", 0.09)))
    for j, s in enumerate(txt):
        cor = VERM if j == ativo else (255, 255, 255)
        d.text((x + 3, y + 4), s, font=f, fill=(0, 0, 0, 150), stroke_width=sw, stroke_fill=(0, 0, 0, 150))
        d.text((x, y), s, font=f, fill=cor + (255,), stroke_width=sw, stroke_fill=(0, 0, 0, 255))
        x += f.getlength(s) + esp
    return cam


SELO_FIM = sl["fim_s"]
eventos = []  # (t, bloco, ativo)
for i, b in enumerate(blocos):
    for j in range(len(b)):
        eventos.append((tp[(i, j)], i, j))
cortes_estado = sorted(set([e[0] for e in eventos] + [SELO_FIM]))
linhas, nfr = [], 0
total = round(DUR * FPS)
for k, t0 in enumerate(cortes_estado):
    t1 = cortes_estado[k + 1] if k + 1 < len(cortes_estado) else DUR
    atual = [e for e in eventos if e[0] <= t0 + 1e-6]
    e = atual[-1] if atual else None
    p = TMP / "estados" / f"{k:04d}.png"
    estado(blocos[e[1]] if e else None, e[2] if e else -1, t0, t0 < SELO_FIM - 1e-6).save(p)
    f1 = total if k + 1 == len(cortes_estado) else round(t1 * FPS)
    nq = max(0, f1 - nfr)
    if nq:
        linhas.append(f"file '{p}'\nduration {nq / FPS:.6f}\n")
        nfr += nq
linhas.append(f"file '{p}'\n")
(TMP / "estados.txt").write_text("".join(linhas))
for i, b in enumerate(blocos):
    print(f"{tp[(i, 0)]:6.2f}  {' '.join(b)}")
camada = TMP / "texto.mov"
run(["ffmpeg", "-y", "-f", "concat", "-safe", "0", "-i", TMP / "estados.txt", "-vf", f"fps={FPS},format=argb",
     "-frames:v", total, "-c:v", "qtrle", camada])

# ------------------------------------------------------------ 4. composição e áudio
mud = TMP / "mudo.mp4"
run(["ffmpeg", "-y", "-i", TMP / "base.mp4", "-i", camada, "-filter_complex",
     "[0:v][1:v]overlay=0:0:eof_action=repeat,format=yuv420p", "-frames:v", total,
     "-c:v", "libx264", "-crf", "17", "-preset", "medium", mud])
amb = cfg.get("ambiente_db", -50)
pre = TMP / "audio-pre.wav"
run(["ffmpeg", "-y", "-i", narr, "-f", "lavfi", "-t", f"{DUR:.3f}", "-i", "anoisesrc=color=brown:r=48000:a=1",
     "-filter_complex", f"[1:a]lowpass=f=500,volume={amb}dB[n];[0:a]aresample=48000,aformat=channel_layouts=mono[v];"
     f"[v][n]amix=inputs=2:duration=first:normalize=0", pre])
med = run(["ffmpeg", "-i", pre, "-af", "loudnorm=I=-14:TP=-1:LRA=11:print_format=json", "-f", "null", "-"])
js = json.loads(med[med.rfind("{"):med.rfind("}") + 1])
aud = TMP / "audio.wav"
run(["ffmpeg", "-y", "-i", pre, "-af",
     f"loudnorm=I=-14:TP=-1:LRA=11:measured_I={js['input_i']}:measured_TP={js['input_tp']}:"
     f"measured_LRA={js['input_lra']}:measured_thresh={js['input_thresh']}:offset={js['target_offset']}:linear=true,"
     "aresample=48000", aud])
saida = PASTA / cfg["saida"]
saida.parent.mkdir(exist_ok=True)
run(["ffmpeg", "-y", "-i", mud, "-i", aud, "-map", "0:v", "-map", "1:a", "-c:v", "copy", "-c:a", "aac",
     "-b:a", "192k", "-shortest", "-movflags", "+faststart", saida])
leve = saida.with_name(saida.stem + "-leve.mp4")
run(["ffmpeg", "-y", "-i", saida, "-c:v", "libx264", "-b:v", "1500k", "-maxrate", "1800k", "-bufsize", "3000k",
     "-preset", "medium", "-c:a", "aac", "-b:a", "128k", "-movflags", "+faststart", leve])
fim = run(["ffmpeg", "-i", saida, "-af", "loudnorm=print_format=json", "-f", "null", "-"])
jf = json.loads(fim[fim.rfind("{"):fim.rfind("}") + 1])
if not cfg.get("manter_tmp"):
    shutil.rmtree(TMP)
print("ok", saida, f"{dur(saida):.2f} s", f"leve {leve.stat().st_size / 1e6:.1f} MB", f"LUFS {jf['input_i']}")
