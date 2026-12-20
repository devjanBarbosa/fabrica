"""Monta o anúncio do formato "Entrevista de celular" (pessoa falando, entrevistador só na voz).

Uso: .venv/bin/python editar_entrevista.py <pasta-do-criativo>

Derivado de editar_autoridade.py. Diferenças:
  - câmera de celular na mão: leve tremida em todos os planos da personagem (edicao.json "tremida");
  - tipo "zoom": zoom de mão lento do quadro inteiro até um ponto ("zoom": [cx, cy, z] em fração do quadro);
  - faixa fixa no topo (edicao.json "faixa_topo") e tarjas no centro (edicao.json "tarjas");
  - trilha e efeitos opcionais.

Lê planos.json (trechos de lip-sync e planos da edição) e edicao.json. Tipos de plano:
  fala          -> o vídeo de lip-sync do trecho em tela cheia
  close         -> o mesmo vídeo com zoom de recorte no rosto
  broll         -> o vídeo de b-roll em tela cheia
  broll_recorte -> o b-roll com a personagem recortada (sem fundo) na parte de baixo
Legenda: texto do roteiro (narracao/fala.txt) casado com o tempo de cada palavra do Whisper,
2 a 3 palavras por vez, caixa alta, palavras-chave do roteiro em destaque.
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
        sys.exit(f"falhou: {' '.join(map(str, cmd[:8]))}...\n{r.stderr[-2500:]}")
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
rc = cfg.get("recorte", {})
CL = cfg.get("close", {"zoom": 1.35})
clipes = []
for p in lista:
    n = q(p["fim_s"]) - q(p["inicio_s"])
    alvo = n / FPS
    out = TMP / "clipes" / f"{p['id']:02d}.mp4"
    t = trechos.get(p.get("trecho"))
    tv = PASTA / "trechos-videos" / f"T{int(t['id'][1:]):02d}.mp4" if t else None
    ss = max(0.0, p["inicio_s"] - t["inicio_s"]) if t else 0.0
    enc = ["-frames:v", str(n), "-an", "-c:v", "libx264", "-crf", "14", "-preset", "fast", "-pix_fmt", "yuv420p", out]
    tr = cfg.get("tremida", {})
    A = tr.get("amplitude_px", 10) * p.get("tremida", 1.0)
    t0 = p["inicio_s"]
    trem = (f"scale={round(W * 1.06)}:{round(H * 1.06)},crop={W}:{H}:"
            f"'(iw-{W})/2+{A:.1f}*sin(2*PI*(t+{t0:.2f})*0.43)+{A / 2:.1f}*sin(2*PI*(t+{t0:.2f})*1.7+1)':"
            f"'(ih-{H})/2+{A * 0.8:.1f}*sin(2*PI*(t+{t0:.2f})*0.37+2)+{A / 2:.1f}*sin(2*PI*(t+{t0:.2f})*2.1)'") if A else f"scale={W}:{H}"
    if p["tipo"] == "fala":
        run(["ffmpeg", "-y", "-ss", f"{ss:.3f}", "-i", tv, "-vf",
             f"scale={W}:{H},setsar=1,fps={FPS},{trem}", *enc])
    elif p["tipo"] == "close":
        z = p.get("zoom_close", CL["zoom"])
        cx = p.get("centro_x", 0.5)
        run(["ffmpeg", "-y", "-ss", f"{ss:.3f}", "-i", tv, "-vf",
             f"crop=iw/{z}:ih/{z}:min(max(iw*{cx}-iw/{z}/2\,0)\,iw-iw/{z}):ih*{CL.get('topo', 0.0)},"
             f"scale={W}:{H},setsar=1,fps={FPS},{trem}", *enc])
    elif p["tipo"] == "zoom":
        cx, cy, z = p["zoom"]
        rampa = p.get("rampa_s", alvo)
        zf = f"min(1+({z}-1)*on/{max(1, round(rampa * FPS))}\,{z})"
        run(["ffmpeg", "-y", "-ss", f"{ss:.3f}", "-i", tv, "-vf",
             f"scale={W}:{H},setsar=1,fps={FPS},"
             f"zoompan=z='{zf}':x='min(max(iw*{cx}-iw/zoom/2\,0)\,iw-iw/zoom)':"
             f"y='min(max(ih*{cy}-ih/zoom/2\,0)\,ih-ih/zoom)':d=1:s={W}x{H}:fps={FPS},{trem}", *enc])
    else:
        br = PASTA / cfg.get("pasta_broll", "broll-videos") / f"plano-{p['id']:02d}.mp4"
        d = dur(br)
        vel = min(1.0, d / alvo)
        base = f"scale={W}:{H}:force_original_aspect_ratio=increase,crop={W}:{H},setsar=1,setpts=(PTS-STARTPTS)/{vel:.4f},fps={FPS}"
        if p["tipo"] == "broll":
            run(["ffmpeg", "-y", "-i", br, "-vf", base, *enc])
        else:
            rec = PASTA / "trechos-videos" / "recorte" / f"T{int(t['id'][1:]):02d}.mp4"
            larg = round(W * rc.get("largura_frac", 0.75))
            x, topo = rc.get("x", -105), rc.get("topo_y", 935)
            fc = (f"[0:v]{base}[b];"
                  f"[1:v]scale=720:1280,format=rgb24,setsar=1[o];"
                  f"[2:v]scale=720:1280,format=rgb24,setsar=1,split[c][c1];"
                  f"[o][c]blend=all_mode=difference,format=gray,lut=y='if(gt(val\\,45)\\,0\\,255)',erosion,boxblur=2:1[m];"
                  f"[c1]format=rgba[c2];[c2][m]alphamerge,scale={larg}:-1,fps={FPS}[p];"
                  f"[b][p]overlay={x}:{topo}:shortest=1,format=yuv420p")
            run(["ffmpeg", "-y", "-i", br, "-ss", f"{ss:.3f}", "-i", tv, "-ss", f"{ss:.3f}", "-i", rec,
                 "-filter_complex", fc, *enc])
    clipes.append(out)
    print(f"plano {p['id']:2d}: {p['tipo']:13s} {n} quadros", flush=True)

lst = TMP / "clipes.txt"
lst.write_text("".join(f"file '{c}'\n" for c in clipes))
base = TMP / "base.mp4"
run(["ffmpeg", "-y", "-f", "concat", "-safe", "0", "-i", lst, "-c", "copy", base])

# ---------------------------------------------------------------- 2. legenda (texto do roteiro + tempos do Whisper)
lg = cfg["legenda"]
norm = lambda s: re.sub(r"[^a-z0-9]", "", s.lower())  # noqa: E731
roteiro = [w.strip("\"'") for w in (PASTA / lg.get("texto", "narracao/fala.txt")).read_text().split()]
roteiro = [w for w in roteiro if norm(w)]
ouvido = [norm(w["palavra"]) for w in palavras]
sm = difflib.SequenceMatcher(None, [norm(w) for w in roteiro], ouvido, autojunk=False)
ini = [None] * len(roteiro)
for a, b, s in sm.get_matching_blocks():
    for k in range(s):
        ini[a + k] = palavras[b + k]["inicio"]
# palavras do roteiro sem par no Whisper: tempo interpolado entre as vizinhas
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
chaves = [[norm(x) for x in k.split()] for k in lg.get("palavras_destaque", [])]
rn = [norm(w) for w in roteiro]
for k in chaves:
    for i in range(len(rn) - len(k) + 1):
        if rn[i:i + len(k)] == k:
            for j in range(i, i + len(k)):
                destaque[j] = True

blocos, atual = [], []
for i, w in enumerate(roteiro):
    atual.append(i)
    chars = sum(len(roteiro[j]) + 1 for j in atual)
    fim_frase = w[-1] in ".?!"
    if fim_frase or len(atual) >= lg.get("max_palavras", 3) or chars > lg.get("max_caracteres", 18) or \
            (w[-1] == "," and len(atual) >= 2):
        blocos.append(atual)
        atual = []
if atual:
    blocos.append(atual)
legendas = []
for k, bl in enumerate(blocos):
    t0 = ini[bl[0]]
    t1 = ini[blocos[k + 1][0]] if k + 1 < len(blocos) else DUR
    cens = {k.lower(): v for k, v in lg.get("censura", {}).items()}
    def mostra(w):
        w = re.sub(r"[.,?!:;]+$", "", w.strip("\"\u201c\u201d"))
        return cens.get(norm(w), w).upper()
    legendas.append((tuple((mostra(roteiro[j]), destaque[j]) for j in bl), t0, min(t1, t0 + lg.get("max_dur_s", 99))))

F_LEG = fonte_por_maiuscula(lg["altura_maiuscula_px"])
COR_D = tuple(lg.get("cor_destaque", [227, 240, 19]))


def em_broll(t):
    return any(p["inicio_s"] <= t < p["fim_s"] and p["tipo"].startswith("broll") for p in lista)


def desenha_legenda(cam, itens, centro_y=None):
    esp = F_LEG.getlength(" ")
    larg = sum(F_LEG.getlength(t) for t, _ in itens) + esp * (len(itens) - 1)
    f = F_LEG
    if larg > lg["largura_max_px"]:
        f = fonte(int(F_LEG.size * lg["largura_max_px"] / larg))
        esp = f.getlength(" ")
        larg = sum(f.getlength(t) for t, _ in itens) + esp * (len(itens) - 1)
    hb = f.getbbox("H")
    y = (centro_y or lg["centro_y_px"]) - (hb[1] + hb[3]) / 2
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
               stroke_width=max(2, round(f.size * lg.get("contorno_frac", 1 / 14))), stroke_fill=(0, 0, 0, 255))
        xx += f.getlength(t) + esp


# ---------------------------------------------------------------- 3. elementos (balão de comentário, selos)
elementos = []
cm = cfg.get("comentario")
if cm:
    def d_coment(cam, cm=cm):
        x, y, larg = cm.get("x", 60), cm.get("y", 170), cm.get("largura", 960)
        f1, f2 = fonte(30, "Medium"), fonte(42, "Bold")
        linhas, atual_l = [], ""
        for palavra in cm["texto"].split():
            teste = (atual_l + " " + palavra).strip()
            if f2.getlength(teste) > larg - 80:
                linhas.append(atual_l)
                atual_l = palavra
            else:
                atual_l = teste
        linhas.append(atual_l)
        alt = 40 + 44 + 18 + len(linhas) * 56 + 26
        sombra = Image.new("RGBA", (W, H), (0, 0, 0, 0))
        ImageDraw.Draw(sombra).rounded_rectangle([x, y + 8, x + larg, y + alt + 8], 30, fill=(0, 0, 0, 90))
        cam.alpha_composite(sombra.filter(ImageFilter.GaussianBlur(10)))
        d = ImageDraw.Draw(cam)
        d.rounded_rectangle([x, y, x + larg, y + alt], 30, fill=(255, 255, 255, 250))
        d.ellipse([x + 36, y + 34, x + 80, y + 78], fill=(150, 150, 150, 255))
        d.text((x + 96, y + 40), f"Reply to {cm['usuario']}'s comment", font=f1, fill=(110, 110, 110, 255))
        for k, l in enumerate(linhas):
            d.text((x + 36, y + 102 + k * 56), l, font=f2, fill=(20, 20, 20, 255))
    elementos.append((cm["t0"], cm["t1"], d_coment))

for so in cfg.get("selos", []):
    p0 = next(p for p in lista if p["id"] == so["planos"][0])
    p1 = next(p for p in lista if p["id"] == so["planos"][-1])
    img = Image.open(PASTA / so["arquivo"]).convert("RGBA")
    bb = img.getbbox()
    img = img.crop(bb)
    img = img.resize((so["largura"], round(img.height * so["largura"] / img.width)), Image.LANCZOS)

    def d_selo(cam, img=img, so=so):
        cam.alpha_composite(img, (round(so["centro"][0] - img.width / 2), round(so["centro"][1] - img.height / 2)))
    elementos.append((p0["inicio_s"] + so.get("atraso", 0.1), p1["fim_s"], d_selo))

fx = cfg.get("faixa_topo")
if fx:
    def d_faixa(cam, fx=fx):
        f = fonte_por_maiuscula(fx.get("altura_maiuscula_px", 40), peso_de("headline", "ExtraBold"), "headline")
        linhas, at = [], ""
        for palavra in fx["texto"].split():
            teste = (at + " " + palavra).strip()
            if f.getlength(teste) > W - 2 * fx.get("margem_px", 60):
                linhas.append(at)
                at = palavra
            else:
                at = teste
        linhas.append(at)
        hb = f.getbbox("Hg")
        lh = (hb[3] - hb[1]) * 1.25
        pad = fx.get("padding_px", 26)
        alt = pad * 2 + lh * len(linhas)
        y0 = fx.get("y_px", 150)
        d = ImageDraw.Draw(cam)
        if fx.get("largura_total", True):
            d.rectangle([0, y0, W, y0 + alt], fill=tuple(fx.get("cor", [214, 24, 30])) + (255,))
        else:
            lw = max(f.getlength(l) for l in linhas) + 2 * pad
            d.rounded_rectangle([W / 2 - lw / 2, y0, W / 2 + lw / 2, y0 + alt], fx.get("raio", 18),
                                fill=tuple(fx.get("cor", [214, 24, 30])) + (255,))
        for k, l in enumerate(linhas):
            d.text((W / 2 - f.getlength(l) / 2, y0 + pad + k * lh - hb[1]), l, font=f,
                   fill=tuple(fx.get("cor_texto", [255, 255, 255])) + (255,))
    elementos.append((fx.get("t0", 0.0), fx.get("t1", 1e9), d_faixa))

for tj in cfg.get("tarjas", []):
    def d_tarja(cam, tj=tj):
        f = fonte_por_maiuscula(tj.get("altura_maiuscula_px", 90), peso_de("headline", "Black"), "headline")
        hb = f.getbbox(tj["texto"])
        lw, lh = hb[2] - hb[0], hb[3] - hb[1]
        px, py = 60, 40
        cy = tj.get("centro_y_px", H / 2)
        d = ImageDraw.Draw(cam)
        fundo = tuple(tj.get("cor_fundo", [0, 0, 0])) + (255,)
        caixa = [W / 2 - lw / 2 - px, cy - lh / 2 - py, W / 2 + lw / 2 + px, cy + lh / 2 + py]
        if tj.get("raio"):
            d.rounded_rectangle(caixa, tj["raio"], fill=fundo)
        else:
            d.rectangle(caixa, fill=fundo)
        d.text((W / 2 - lw / 2 - hb[0], cy - lh / 2 - hb[1]), tj["texto"], font=f,
               fill=tuple(tj.get("cor_texto", [255, 255, 255])) + (255,))
    elementos.append((tj["t0"], tj["t0"] + tj.get("dur_s", 2.0), d_tarja))

# ---------------------------------------------------------------- 4. camada de texto
cortes = {0.0, DUR}
for _, a, b in legendas:
    cortes.update((a, b))
for a, b, _ in elementos:
    cortes.update((a, b))
if lg.get("centro_y_broll_px"):  # a legenda muda de altura no corte para o b-roll
    cortes.update(p["inicio_s"] for p in lista)
cortes = sorted(c for c in cortes if 0 <= c <= DUR)
cache, seq = {}, []
for a, b in zip(cortes, cortes[1:]):
    if b - a < 1e-3:
        continue
    m = (a + b) / 2
    leg = [k for k, (_, x0, x1) in enumerate(legendas) if x0 <= m < x1]
    el = [k for k, (x0, x1, _) in enumerate(elementos) if x0 <= m < x1]
    cy = lg.get("centro_y_broll_px") if em_broll(m) else None
    chave = (tuple(leg), tuple(el), cy)
    if chave not in cache:
        cam = Image.new("RGBA", (W, H), (0, 0, 0, 0))
        for k in el:
            elementos[k][2](cam)
        tarja_on = any(x0 <= m < x0 + tj.get("dur_s", 2.0) for tj in cfg.get("tarjas", []) for x0 in [tj["t0"]])
        for k in leg:
            if not (tarja_on and lg.get("esconder_na_tarja", False)):
                desenha_legenda(cam, legendas[k][0], cy)
        arq = TMP / "camadas" / f"c{len(cache):04d}.png"
        cam.save(arq, compress_level=1)
        cache[chave] = arq
    seq.append((cache[chave], q(b) - q(a)))
camada = TMP / "camadas.txt"
camada.write_text("".join(f"file '{f}'\nduration {n / FPS:.6f}\n" for f, n in seq if n > 0) + f"file '{seq[-1][0]}'\n")
video = TMP / "video.mp4"
run(["ffmpeg", "-y", "-i", base, "-f", "concat", "-safe", "0", "-i", camada, "-filter_complex",
     f"[1:v]fps={FPS},format=rgba[t];[0:v][t]overlay=0:0:eof_action=pass:format=auto,format=yuv420p",
     "-frames:v", str(q(DUR)), "-c:v", "libx264", "-crf", "16", "-preset", "medium", "-pix_fmt", "yuv420p",
     "-r", str(FPS), video])
print(f"camada: {len(cache)} imagens, {len(legendas)} blocos de legenda", flush=True)


# ---------------------------------------------------------------- 5. áudio
def lufs(path):
    out = subprocess.run(["ffmpeg", "-hide_banner", "-i", str(path), "-af", "ebur128", "-f", "null", "-"],
                         capture_output=True, text=True).stderr
    return float([l for l in out.splitlines() if l.strip().startswith("I:")][-1].split()[1])


tri = cfg.get("trilha")
narr_mix = PASTA / planos.get("narracao_completa", planos["narracao"])
ins = ["-i", narr_mix]
filtros, rot = [], ["[0:a]"]
if tri:
    g = (lufs(narr_mix) - tri["abaixo_da_voz_db"]) - lufs(PASTA / tri["arquivo"])
    ins += ["-i", PASTA / tri["arquivo"]]
    filtros.append(f"[1:a]atrim=0:{DUR:.3f},volume={g:.2f}dB,afade=t=out:st={DUR - tri['fade_out_s']:.3f}:d={tri['fade_out_s']}[mus]")
    rot.append("[mus]")
base_ef = len(ins) // 2
for k, e in enumerate(cfg.get("efeitos", [])):
    t0 = e["t"] if "t" in e else next(p for p in lista if p["id"] == e["plano"])["inicio_s"] + e.get("atraso", 0.1)
    ins += ["-i", AGENTE.parent / e["arquivo"] if e["arquivo"].startswith("batch") else PASTA / e["arquivo"]]
    ms = int(t0 * 1000)
    filtros.append(f"[{k + base_ef}:a]volume={e['db']}dB,adelay={ms}|{ms}[e{k}]")
    rot.append(f"[e{k}]")
alvo = cfg["loudness_final"]
filtros.append("".join(rot) + (f"amix=inputs={len(rot)}:normalize=0:duration=first," if len(rot) > 1 else "") +
               f"aformat=channel_layouts=stereo,"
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
else:  # acelera vídeo e áudio juntos (a sincronia da boca se mantém)
    run(["ffmpeg", "-y", "-i", video, "-i", audio, "-filter_complex",
         f"[0:v]setpts=PTS/{vel},fps={FPS}[v];[1:a]atempo={vel}[a]", "-map", "[v]", "-map", "[a]",
         "-c:v", "libx264", "-crf", "16", "-preset", "medium", "-pix_fmt", "yuv420p", "-c:a", "aac",
         "-b:a", "192k", "-ar", "48000", "-shortest", "-movflags", "+faststart", saida])
print(f"pronto: {saida} ({dur(saida):.2f} s), áudio {lufs(audio):.1f} LUFS", flush=True)
