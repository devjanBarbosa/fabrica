"""Monta a selfie de desabafo (np-video-selfie-insider-01).

Uso: ../../../agente-edicao/.venv/bin/python scripts-locais/editar_selfie.py <pasta-do-criativo>

Molde: Noverly 139244138 (plano único no sofá, sticker azul "Nerve pain 🔥🥵" fixo do 0 ao fim, sem trilha)
e 207604001 (legenda caixa alta estilo CapCut com 1 palavra-chave em fundo rosa).
1. junta os trechos de lip-sync (cada um cortado no tamanho do seu áudio) em 1080x1920, 30 fps;
2. legenda = blocos exatos da coluna "Texto na tela" do roteiro (" · "), com o trecho em **negrito** na
   caixa rosa; cada bloco começa na 1ª palavra dele achada na narração (difflib) e vai até o próximo;
3. desenha cada estado (sticker + bloco) num PNG e junta numa camada transparente (concat de imagens);
4. áudio: narração + ambiente de sala bem baixo; -14 LUFS; cópia leve < 30 MB.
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
TMP = PASTA / "edicao-tmp"
cfg = json.loads((PASTA / "edicao.json").read_text())
planos = json.loads((PASTA / "planos.json").read_text())
FONTES = Path("/System/Library/Fonts/Supplemental")


def run(cmd):
    r = subprocess.run([str(c) for c in cmd], capture_output=True, text=True)
    if r.returncode != 0:
        sys.exit(f"falhou: {' '.join(map(str, cmd[:12]))}\n{r.stderr[-2000:]}")
    return r.stdout


def dur(p):
    return float(run(["ffprobe", "-v", "error", "-show_entries", "format=duration", "-of", "csv=p=0", p]))


if TMP.exists():
    shutil.rmtree(TMP)
(TMP / "estados").mkdir(parents=True)

# ------------------------------------------------------------ 1. vídeo base
narr = PASTA / planos["narracao"]
DUR = dur(narr)
partes = []
for t in planos["trechos"]:
    v = PASTA / "trechos-videos" / f"T{int(t['id'][1:]):02d}.mp4"
    d = t["fim_s"] - t["inicio_s"]
    o = TMP / f"{t['id']}.mp4"
    n = round(t["fim_s"] * FPS) - round(t["inicio_s"] * FPS)
    run(["ffmpeg", "-y", "-i", v, "-vf", f"scale={W}:{H}:flags=lanczos,setsar=1,fps={FPS},"
         f"tpad=stop_mode=clone:stop_duration=1", "-frames:v", n, "-an", "-c:v", "libx264", "-crf", "14",
         "-preset", "fast", "-pix_fmt", "yuv420p", o])
    partes.append(o)
(TMP / "lista.txt").write_text("".join(f"file '{p}'\n" for p in partes))
base = TMP / "base.mp4"
run(["ffmpeg", "-y", "-f", "concat", "-safe", "0", "-i", TMP / "lista.txt", "-c", "copy", base])

# ------------------------------------------------------------ 2. blocos da legenda
cenas = json.loads((PASTA / "narracao" / "cenas.json").read_text())
blocos = []  # [(partes, ...)] partes = [(texto, rosa)]
for c in cenas:
    tx = c["texto_tela"]
    if "Legenda:" in tx:
        tx = tx.split("Legenda:", 1)[1]
    for b in tx.split("·"):
        b = b.strip().strip(".").strip()
        if not b:
            continue
        pedacos = [(s, i % 2 == 1) for i, s in enumerate(b.split("**")) if s.strip()]
        # v2: no máximo 3 palavras por bloco, no tamanho fixo, como a 207604001 (blocos de 4-5 palavras
        # encolhiam a fonte). Bloco longo vira 2+2, 3+2, 3+3...
        pal = [(w, r) for s, r in pedacos for w in s.split()]
        n = -(-len(pal) // 3)
        tam = [len(pal) // n + (1 if k < len(pal) % n else 0) for k in range(n)]
        k0 = 0
        for tm in tam:
            grupo = pal[k0:k0 + tm]
            k0 += tm
            junto = []
            for w, r in grupo:
                if junto and junto[-1][1] == r:
                    junto[-1] = (junto[-1][0] + " " + w, r)
                else:
                    junto.append((w, r))
            blocos.append(junto)

NUM = {"2": "two", "3": "three", "5": "five", "40": "forty", "600": "six hundred", "51": "fifty one",
       "32": "thirty two", "90": "ninety", "%": " percent"}


def tokens(s):
    s = s.replace("%", " percent").replace("-", " ")
    out = []
    for w in s.split():
        w = re.sub(r"[^a-z0-9']", "", w.lower())
        if not w:
            continue
        out += NUM.get(w, w).split()
    return [re.sub(r"[^a-z0-9]", "", w) for w in out if re.sub(r"[^a-z0-9]", "", w)]


fala = json.loads((PASTA / "narracao" / "tempos.json").read_text())["palavras"]
ft = []  # (token, inicio)
for w in fala:
    for k in tokens(w["palavra"]):
        ft.append((k, w["inicio"]))
bt = []  # (token, nº do bloco)
for i, b in enumerate(blocos):
    for k in tokens(" ".join(s for s, _ in b)):
        bt.append((k, i))
sm = difflib.SequenceMatcher(None, [x for x, _ in bt], [x for x, _ in ft], autojunk=False)
ini = {}
for a, b, s in sm.get_matching_blocks():
    for k in range(s):
        i = bt[a + k][1]
        ini.setdefault(i, ft[b + k][1])
        ini[i] = min(ini[i], ft[b + k][1])
falt = [i for i in range(len(blocos)) if i not in ini]
for i in falt:
    ant = max([k for k in ini if k < i], default=None)
    pro = min([k for k in ini if k > i], default=None)
    ini[i] = (ini[ant] + ini[pro]) / 2 if ant is not None and pro is not None else (ini.get(ant) or 0.0)
if falt:
    print("blocos sem palavra achada (interpolados):", [blocos[i] for i in falt])
tempos = [ini[i] for i in range(len(blocos))]
for i in range(1, len(tempos)):
    tempos[i] = max(tempos[i], tempos[i - 1] + 0.2)
tempos[0] = 0.0

# ------------------------------------------------------------ 3. desenho
lg = cfg["legenda"]
F = ImageFont.truetype(str(FONTES / "Arial Black.ttf"), lg["tamanho_px"])
ROSA = tuple(lg["cor_rosa"])
st = cfg["sticker"]


def emoji(ch, s):
    fe = ImageFont.truetype("/System/Library/Fonts/Apple Color Emoji.ttc", 160)
    im = Image.new("RGBA", (220, 220), (0, 0, 0, 0))
    ImageDraw.Draw(im).text((0, 0), ch, font=fe, embedded_color=True)
    im = im.crop(im.getbbox())
    return im.resize((round(im.width * s / im.height), s), Image.LANCZOS)


def sticker():
    fs = ImageFont.truetype(str(FONTES / "Arial Bold.ttf"), st["tamanho_px"])
    ems = [emoji(e, round(st["tamanho_px"] * 1.15)) for e in st["emojis"]]
    tw = fs.getlength(st["texto"])
    gap = round(st["tamanho_px"] * 0.3)
    larg = tw + sum(e.width for e in ems) + gap * (len(ems) + 0) + 2 * st["pad_x"]
    alt = round(st["tamanho_px"] * 1.25) + 2 * st["pad_y"]
    im = Image.new("RGBA", (round(larg), alt), (0, 0, 0, 0))
    d = ImageDraw.Draw(im)
    d.rounded_rectangle([0, 0, im.width - 1, alt - 1], st["raio"], fill=tuple(st["cor"]) + (255,))
    hb = fs.getbbox("Np")
    y = alt / 2 - (hb[1] + hb[3]) / 2
    d.text((st["pad_x"], y), st["texto"], font=fs, fill=(255, 255, 255, 255))
    x = st["pad_x"] + tw + gap
    for e in ems:
        im.alpha_composite(e, (round(x), round(alt / 2 - e.height / 2)))
        x += e.width + gap * 0.4
    return im


STK = sticker()


def estado(partes, t0=None):
    cam = Image.new("RGBA", (W, H), (0, 0, 0, 0))
    cam.alpha_composite(STK, (round(W / 2 - STK.width / 2), st["topo_px"]))
    if partes is None:
        return cam
    d = ImageDraw.Draw(cam)
    txt = [(s.upper(), r) for s, r in partes]
    f = F
    esp = f.getlength(" ")
    pad = round(f.size * 0.18)
    larg = sum(f.getlength(s) for s, _ in txt) + esp * (len(txt) - 1) + sum(2 * pad for _, r in txt if r)
    if larg > lg["largura_max_px"]:
        f = ImageFont.truetype(str(FONTES / "Arial Black.ttf"), int(F.size * lg["largura_max_px"] / larg))
        esp, pad = f.getlength(" "), round(f.size * 0.18)
        larg = sum(f.getlength(s) for s, _ in txt) + esp * (len(txt) - 1) + sum(2 * pad for _, r in txt if r)
    hb = f.getbbox("HQ")
    cy = lg["centro_y_px"]
    for a, b, yy in lg.get("centro_y_por_intervalo", []):  # v2: sobe a legenda onde ela cobriria a palma
        if t0 is not None and a <= t0 < b:
            cy = yy
    y = cy - (hb[1] + hb[3]) / 2
    x = W / 2 - larg / 2
    sw = max(3, f.size // 11)
    for s, r in txt:
        if r:
            d.rounded_rectangle([x, y + hb[1] - pad * 0.9, x + f.getlength(s) + 2 * pad, y + hb[3] + pad * 0.9],
                                round(pad * 1.1), fill=ROSA + (255,))
            d.text((x + pad, y), s, font=f, fill=(255, 255, 255, 255), stroke_width=sw, stroke_fill=(0, 0, 0, 255))
            x += f.getlength(s) + 2 * pad + esp
        else:
            d.text((x, y), s, font=f, fill=(255, 255, 255, 255), stroke_width=sw, stroke_fill=(0, 0, 0, 255))
            x += f.getlength(s) + esp
    return cam


linhas = []
for i, b in enumerate(blocos):
    t0 = tempos[i]
    t1 = tempos[i + 1] if i + 1 < len(blocos) else DUR
    p = TMP / "estados" / f"{i:03d}.png"
    estado(b, t0).save(p)
    linhas.append(f"file '{p}'\nduration {t1 - t0:.3f}\n")
    print(f"{t0:6.2f}-{t1:6.2f}  {' '.join(('['+s+']') if r else s for s, r in b)}")
linhas.append(f"file '{p}'\n")
(TMP / "estados.txt").write_text("".join(linhas))
estado(blocos[0]).save(PASTA / "final" / "quadro-legenda-exemplo.png") if (PASTA / "final").exists() else None

# ------------------------------------------------------------ 4. composição e áudio
mud = TMP / "mudo.mp4"
run(["ffmpeg", "-y", "-i", base, "-f", "concat", "-safe", "0", "-i", TMP / "estados.txt", "-filter_complex",
     f"[1:v]fps={FPS},format=rgba[o];[0:v][o]overlay=0:0:shortest=0:eof_action=repeat,format=yuv420p",
     "-t", f"{DUR:.3f}", "-c:v", "libx264", "-crf", "17", "-preset", "medium", mud])
amb = cfg.get("ambiente_db", -52)
aud = TMP / "audio.wav"
run(["ffmpeg", "-y", "-i", narr, "-f", "lavfi", "-t", f"{DUR:.3f}", "-i",
     "anoisesrc=color=brown:r=44100:a=1", "-filter_complex",
     f"[1:a]lowpass=f=600,volume={amb}dB[n];[0:a]aresample=44100,aformat=channel_layouts=mono[v];"
     f"[v][n]amix=inputs=2:duration=first:normalize=0,loudnorm=I=-14:TP=-1:LRA=11,aresample=48000", aud])
saida = PASTA / cfg["saida"]
saida.parent.mkdir(exist_ok=True)
run(["ffmpeg", "-y", "-i", mud, "-i", aud, "-map", "0:v", "-map", "1:a", "-c:v", "copy", "-c:a", "aac",
     "-b:a", "192k", "-shortest", "-movflags", "+faststart", saida])
leve = saida.with_name(saida.stem + "-leve.mp4")
run(["ffmpeg", "-y", "-i", saida, "-c:v", "libx264", "-crf", "26", "-preset", "medium", "-c:a", "aac",
     "-b:a", "128k", "-movflags", "+faststart", leve])
if not cfg.get("manter_tmp"):
    shutil.rmtree(TMP)
print("ok", saida, f"{dur(saida):.2f} s", f"leve {leve.stat().st_size / 1e6:.1f} MB")
