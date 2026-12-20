"""Editor local do anúncio 08 (bs-video-ranking-01), padrão da Aurivita 207323419.

Uso: .venv/bin/python editar08.py <pasta-trabalho> [--so-camada] [--prancha]
Lê planos.json (trechos), narracao/*, edicao.json. Monta:
  1. planos automáticos: cortes de pulo a cada ~3 s em fim de frase, alternando quadro cheio e close 1,16x;
  2. inserts (balcão, oferta A + selo dourado, garantia D + selo magenta);
  3. camada de texto (headline em caixas vermelhas, legenda itálica 2-3 palavras com amarelo, tarjas ITEM? N/10)
     convertida em texto.mov (qtrle) antes do overlay;
  4. áudio: voz + torneira no gancho + ambiente baixo, -14 LUFS em 2 passadas.
"""
import difflib, json, math, re, shutil, subprocess, sys
from pathlib import Path
from PIL import Image, ImageDraw, ImageFilter, ImageFont

W, H, FPS = 1080, 1920, 30
P = Path(sys.argv[1]).resolve()
SO_CAMADA = '--so-camada' in sys.argv
TMP = P / 'edicao-tmp'
OFERTA = P.parents[3] / 'batch-3' / 'oferta-nova'
cfg = json.loads((P / 'edicao.json').read_text())
# fontes configuráveis (caminho de .ttf) no edicao.json: "fontes": {"legenda", "tarja", "nota"}
_F = cfg.get('fontes', {})
F_IT = _F.get('legenda', '/System/Library/Fonts/Supplemental/Arial Bold Italic.ttf')
F_REG = _F.get('tarja', '/System/Library/Fonts/Supplemental/Arial.ttf')
F_BOLD = _F.get('nota', '/System/Library/Fonts/Supplemental/Arial Bold.ttf')
pl = json.loads((P / 'planos.json').read_text())
falas = json.loads((P / 'narracao' / 'falas.json').read_text())
tf = {x['id']: x for x in json.loads((P / 'narracao' / 'tempos-falas.json').read_text())}
ouv = json.loads((P / 'narracao' / 'narracao.palavras.json').read_text())
DUR = ouv['duracao_s']
NF = round(DUR * FPS)


def run(c):
    r = subprocess.run([str(x) for x in c], capture_output=True, text=True)
    if r.returncode:
        sys.exit('falhou: ' + ' '.join(map(str, c[:10])) + '\n' + r.stderr[-2000:])
    return r.stdout + r.stderr


# ------------------------------------------------------------ palavras do roteiro com tempo
NUM = {'zero': '0', 'two': '2', 'three': '3', 'four': '4', 'seven': '7', 'ten': '10', 'thirty-six': '36',
       'nineteen': '19', 'ninety': '90', 'three-month': '3-month'}
norm = lambda s: re.sub(r'[^a-z0-9]', '', s.lower())
toks = []
for f in falas:
    ws = f['texto'].split()
    i = 0
    while i < len(ws):
        w = ws[i]
        base = norm(w)
        if base in ('six', 'three') and i + 1 < len(ws) and norm(ws[i + 1]).startswith('hundred'):
            w = ('600' if base == 'six' else '300') + re.sub(r'^[A-Za-z]+', '', ws[i + 1])
            i += 1
        else:
            m = re.match(r'^([A-Za-z-]+)(.*)$', w)
            if m and m.group(1).lower() in NUM:
                w = NUM[m.group(1).lower()] + m.group(2)
        toks.append({'txt': w, 'fala': f['id'], 'cena': f['cena'], 'quem': f['quem']})
        i += 1
pal = ouv['palavras']
sm = difflib.SequenceMatcher(None, [norm(t['txt']) for t in toks], [norm(o['palavra']) for o in pal], autojunk=False)
for a, b, s in sm.get_matching_blocks():
    for k in range(s):
        toks[a + k]['ini'], toks[a + k]['fim'] = pal[b + k]['inicio'], pal[b + k]['fim']
# palavras não casadas: interpola dentro da fala
for i, t in enumerate(toks):
    if 'ini' not in t:
        ant = next((toks[k] for k in range(i - 1, -1, -1) if 'ini' in toks[k]), None)
        pro = next((toks[k] for k in range(i + 1, len(toks)) if 'ini' in toks[k]), None)
        a = ant['fim'] if ant else 0
        b = pro['ini'] if pro else DUR
        t['ini'] = a + 0.02
        t['fim'] = max(t['ini'] + 0.1, b - 0.02)
        t['interp'] = True

# destaques: frases em negrito da coluna "Texto na tela" (parte da legenda) do roteiro
rot = (P.parent / 'roteiro.md').read_text()
dest = set()
for linha in rot.splitlines():
    m = re.match(r'^\| (\d+) \|', linha)
    if not m:
        continue
    cena = int(m.group(1))
    col = linha.split('|')[5]
    leg = col.split('Legenda:', 1)[1] if 'Legenda:' in col else ''
    frases = [[norm(x) for x in re.split(r'[\s,]+', b) if norm(x)] for b in re.findall(r'\*\*(.+?)\*\*', leg)]
    idx = [i for i, t in enumerate(toks) if t['cena'] == cena]
    seq = [norm(toks[i]['txt']) for i in idx]
    pos = 0
    for fr in frases:
        for j in range(pos, len(seq) - len(fr) + 1):
            if seq[j:j + len(fr)] == fr:
                for k in range(len(fr)):
                    dest.add(idx[j + k])
                pos = j + len(fr)
                break
for i in cfg.get('destaque_extra', []):
    pass

# grupos de legenda (2-3 palavras)
grupos = []
g = []
for i, t in enumerate(toks):
    g.append(i)
    txt = ' '.join(toks[k]['txt'] for k in g)
    prox = toks[i + 1] if i + 1 < len(toks) else None
    fim = (prox is None or prox['fala'] != t['fala'] or re.search(r'[.?!,;]$', t['txt'])
           or len(g) >= 3 or (prox and prox['ini'] - t['fim'] > 0.45)
           or (prox and len(txt) + 1 + len(prox['txt']) > 18))
    if fim:
        grupos.append(g)
        g = []
for n, g in enumerate(grupos):
    ini = toks[g[0]]['ini']
    prox = grupos[n + 1] if n + 1 < len(grupos) else None
    fimfala = toks[g[-1]]['fim'] + 0.25
    fim = min(toks[prox[0]]['ini'], fimfala if toks[prox[0]]['fala'] != toks[g[-1]]['fala'] else 1e9) if prox else DUR
    grupos[n] = {'idx': g, 'ini': ini, 'fim': max(fim, toks[g[-1]]['fim'])}

# ------------------------------------------------------------ planos
trechos = pl['trechos']
cut_pts = [(toks[i]['fim'] + toks[i + 1]['ini']) / 2 for i in range(len(toks) - 1)
           if re.search(r'[.?!,]$', toks[i]['txt'])]
planos = []
for tr in trechos:
    a, b = tr['inicio_s'], tr['fim_s']
    pts = [a]
    if tr['id'] != 'T01':
        for c in cut_pts:
            if c - pts[-1] >= cfg['plano_min_s'] and b - c >= 1.6:
                pts.append(c)
    pts.append(b)
    for k in range(len(pts) - 1):
        planos.append({'tipo': 'fala', 'trecho': tr['id'], 'ini': pts[k], 'fim': pts[k + 1],
                       'zoom': 1.0 if k % 2 == 0 else cfg['close_zoom']})
for ins in cfg['inserts'] + cfg.get('ouvindo', []):
    novo = []
    for p in planos:
        if p['fim'] <= ins['ini'] or p['ini'] >= ins['fim']:
            novo.append(p)
            continue
        if p['ini'] < ins['ini']:
            novo.append(dict(p, fim=ins['ini']))
        if p['fim'] > ins['fim']:
            novo.append(dict(p, ini=ins['fim']))
    if ins.get('video'):
        novo.append({'tipo': 'video', 'src': ins['video'], 'off0': ins.get('offset', 0) - ins['ini'],
                     'ini': ins['ini'], 'fim': ins['fim'], 'zoom': 1.0})
    else:
        novo.append({'tipo': 'insert', 'ini': ins['ini'], 'fim': ins['fim'], **ins})
    planos = sorted(novo, key=lambda x: x['ini'])
# buraco sem trecho (ex.: 178,1-180,7 é o insert do balcão) -> confere
for p0, p1 in zip(planos, planos[1:]):
    if abs(p0['fim'] - p1['ini']) > 0.01:
        sys.exit(f'buraco na linha do tempo: {p0} -> {p1}')
planos[-1]['fim'] = DUR
(P / 'planos-montados.json').write_text(json.dumps(planos, indent=1, ensure_ascii=False))
print(len(planos), 'planos; mediana', sorted(p['fim'] - p['ini'] for p in planos)[len(planos) // 2])

# ------------------------------------------------------------ v2: pausas mais curtas + velocidade
# Tudo acima está no tempo da narração antiga. KEEP = trechos mantidos (tira o meio das pausas longas);
# M(t) leva um tempo antigo para o tempo final (já com a velocidade).
VEL = cfg.get('velocidade', 1.0)
rem = []
if cfg.get('pausa_max_s'):
    for l in open(P / 'narracao' / 'silencios-v1.txt'):
        s0, e0 = map(float, l.split())
        keep = cfg['pausa_max_s']
        for x in cfg.get('pausas_longas', []):
            if s0 - 0.3 <= x[0] <= e0 + 0.3:
                keep = x[1]
        if e0 - s0 > keep + 0.02:
            rem.append((s0 + keep / 2, e0 - keep / 2))
KEEP, c = [], 0.0
for a, b in rem:
    KEEP.append((c, a))
    c = b
KEEP.append((c, DUR))


def M(t):
    acc = 0.0
    for a, b in KEEP:
        if t < a:
            return acc / VEL
        if t <= b:
            return (acc + t - a) / VEL
        acc += b - a
    return acc / VEL


for t in toks:
    t['ini'], t['fim'] = M(t['ini']), M(t['fim'])
for g in grupos:
    g['ini'], g['fim'] = M(g['ini']), M(g['fim'])
cfg['tarjas'] = [dict(x, ini=M(x['ini']), fim=M(x['fim']), nota_ini=M(x.get('nota_ini', x['ini']))) for x in cfg['tarjas']]
cfg['headline']['ini'], cfg['headline']['fim'] = M(cfg['headline']['ini']), M(cfg['headline']['fim'])
cfg['centro_por_intervalo'] = [[M(a), M(min(b, DUR)), y] for a, b, y in cfg['centro_por_intervalo']]
DURF = M(DUR)
NF = round(DURF * FPS)
print(f'pausas cortadas: {len(rem)} ({sum(b - a for a, b in rem):.1f} s) · duração final {DURF:.2f} s')

# ------------------------------------------------------------ camada de texto
def fonte_cap(path, cap):
    b = ImageFont.truetype(path, 100).getbbox('H')
    return ImageFont.truetype(path, round(100 * cap / (b[3] - b[1])))


L = cfg['legenda']
FL = fonte_cap(F_IT, L['cap_px'])
FT = fonte_cap(F_REG, cfg['tarja']['cap_px'])
FTB = fonte_cap(F_BOLD, cfg['tarja']['cap_nota_px'])
FH = fonte_cap(F_REG, cfg['headline']['cap_px'])
VERM = tuple(cfg['vermelho'])
AMAR = tuple(L['amarelo'])


def centro_leg(t):
    for c in cfg['centro_por_intervalo']:
        if c[0] <= t < c[1]:
            return c[2]
    return L['centro_y']


def caixas(d, linhas, fonte, cy, pad=(22, 12), raio=10, gap=0, cor=None):
    """linhas de texto branco em caixas vermelhas justas, empilhadas e centradas em cy (px)."""
    asc, desc = fonte.getmetrics()
    lh = asc + desc
    bh = lh + 2 * pad[1] - 6
    tot = len(linhas) * bh + (len(linhas) - 1) * gap
    y = cy - tot / 2
    for ln in linhas:
        w = d.textlength(ln, font=fonte)
        x0 = (W - w) / 2 - pad[0]
        d.rounded_rectangle([x0, y, x0 + w + 2 * pad[0], y + bh], raio, fill=cor or VERM)
        d.text((W / 2, y + bh / 2 + 1), ln, font=fonte, fill='white', anchor='mm')
        y += bh + gap


def quebra(txt, fonte, larg, d):
    ws, linhas, cur = txt.split(), [], ''
    for w in ws:
        t = (cur + ' ' + w).strip()
        if d.textlength(t, font=fonte) > larg and cur:
            linhas.append(cur)
            cur = w
        else:
            cur = t
    return linhas + [cur]


def desenha(estado):
    im = Image.new('RGBA', (W, H), (0, 0, 0, 0))
    d = ImageDraw.Draw(im)
    gi, nvis, hl, tarja, nota, cy = estado
    cyl = cy * H
    if hl:
        hcfg = cfg['headline']
        caixas(d, hcfg['linhas'], FH, hcfg['centro_y'] * H, pad=tuple(hcfg['pad']), raio=6, gap=0, cor=tuple(hcfg['cor']))
    if tarja:
        linhas = tarja.split('\n')
        asc, desc = FT.getmetrics()
        T = cfg['tarja']
        bh = asc + desc + 2 * T['pad'][1] - 6
        topo = cyl + T['dy1'] * H - bh / 2
        c1 = topo + len(linhas) * bh / 2
        caixas(d, linhas, FT, c1, pad=tuple(T['pad']), raio=8)
        if nota:
            a2, d2 = FTB.getmetrics()
            bh2 = a2 + d2 + 2 * T['pad_nota'][1] - 6
            caixas(d, [nota], FTB, topo + len(linhas) * bh + T['gap2_px'] + bh2 / 2, pad=tuple(T['pad_nota']), raio=8)
    if gi is not None:
        g = grupos[gi]['idx'][:nvis]
        todos = grupos[gi]['idx']
        sp = d.textlength(' ', font=FL)
        larg = [d.textlength(toks[k]['txt'], font=FL) for k in todos]
        tot = sum(larg) + sp * (len(todos) - 1)
        x = (W - tot) / 2
        cam = Image.new('RGBA', (W, H), (0, 0, 0, 0))
        dc = ImageDraw.Draw(cam)
        sombra = Image.new('RGBA', (W, H), (0, 0, 0, 0))
        ds = ImageDraw.Draw(sombra)
        atual = g[-1]
        for k, lw in zip(todos, larg):
            if True:
                # padrão 207323419: o grupo inteiro na tela, a palavra falada no momento em amarelo
                cor = AMAR if (k == atual if cfg['legenda'].get('amarelo_na_palavra_falada', True) else k in dest) else (255, 255, 255)
                ds.text((x + 3, cyl + 4), toks[k]['txt'], font=FL, fill=(0, 0, 0, 190), anchor='lm')
                dc.text((x, cyl), toks[k]['txt'], font=FL, fill=cor, anchor='lm',
                        stroke_width=L['contorno_px'], stroke_fill=(20, 20, 20))
            x += lw + sp
        y0, y1 = int(cyl - 120), int(cyl + 120)
        faixa = sombra.crop((0, y0, W, y1)).filter(ImageFilter.GaussianBlur(4))
        im.alpha_composite(faixa, (0, y0))
        im.alpha_composite(cam)
    return im


tarjas = cfg['tarjas']
estados = []
gptr = 0
for f in range(NF):
    t = (f + 0.5) / FPS
    gi = None
    for n in range(max(0, gptr - 2), min(len(grupos), gptr + 4)):
        if grupos[n]['ini'] <= t < grupos[n]['fim']:
            gi = n
            gptr = n
            break
    nvis = sum(1 for k in grupos[gi]['idx'] if toks[k]['ini'] <= t + 0.02) if gi is not None else 0
    if gi is not None and nvis == 0:
        gi = None
    hl = cfg['headline']['ini'] <= t < cfg['headline']['fim']
    tj, nota = None, None
    for x in tarjas:
        if x['ini'] <= t < x['fim']:
            tj = x['texto']
            nota = x.get('nota') if t >= x.get('nota_ini', 1e9) else None
    cy = centro_leg(t)
    estados.append((gi, nvis, hl, tj, nota, cy))

if TMP.exists():
    shutil.rmtree(TMP)
(TMP / 'png').mkdir(parents=True)
segs = []
for f, e in enumerate(estados):
    if segs and segs[-1][0] == e:
        segs[-1][2] += 1
    else:
        segs.append([e, f, 1])
cache = {}
linhas = []
for e, f0, n in segs:
    if e not in cache:
        arq = TMP / 'png' / f'{len(cache):05d}.png'
        desenha(e).save(arq, compress_level=1)
        cache[e] = arq
    linhas.append(f"file '{cache[e]}'\nduration {n / FPS:.6f}\n")
linhas.append(f"file '{cache[segs[-1][0]]}'\n")
(TMP / 'camada.txt').write_text(''.join(linhas))
print(len(cache), 'pngs de texto', len(grupos), 'grupos de legenda')
if '--prancha' in sys.argv:
    (TMP / 'amostra').mkdir(exist_ok=True)
    for t in [float(x) for x in sys.argv[sys.argv.index('--prancha') + 1].split(',')]:
        shutil.copy(cache[estados[min(NF - 1, round(t * FPS))]], TMP / 'amostra' / f'{t:07.2f}.png')
    sys.exit(0)
run(['ffmpeg', '-y', '-f', 'concat', '-safe', '0', '-i', TMP / 'camada.txt', '-vf', f'fps={FPS},format=argb',
     '-frames:v', NF, '-c:v', 'qtrle', TMP / 'texto.mov'])
# ------------------------------------------------------------ clipes
(TMP / 'clipes').mkdir()
tv = {t['id']: t for t in trechos}
AMP = cfg['tremida_px']
lst = []
for n, p in enumerate(planos):
    d = round(p['fim'] * FPS) - round(p['ini'] * FPS)
    out = TMP / 'clipes' / f'{n:03d}.mp4'
    if p['tipo'] in ('fala', 'video'):
        if p['tipo'] == 'video':
            tr = {}
            src = P / p['src']
            off = p['ini'] + p['off0']
        else:
            tr = tv[p['trecho']]
            src = P / 'trechos-videos' / f"{p['trecho']}.mp4"
            off = p['ini'] - tr['inicio_s']
        S = p['zoom'] * 1.04
        sw, sh = math.ceil(W * S / 2) * 2, math.ceil(H * S / 2) * 2
        fx = tr.get('close_cx', 0.5) if p['zoom'] > 1 else 0.5
        fy = 0.3 if p['zoom'] > 1 else 0.5
        ph = n * 1.7
        vf = (f"fps={FPS},scale={sw}:{sh}:flags=lanczos,"
              f"crop={W}:{H}:x='({sw}-{W})*{fx}+{AMP}*sin(t*1.1+{ph})+{AMP*0.5}*sin(t*2.9)':"
              f"y='({sh}-{H})*{fy}+{AMP}*sin(t*0.9+{ph*0.7})+{AMP*0.4}*sin(t*2.3)',setsar=1")
        run(['ffmpeg', '-y', '-ss', f'{off:.3f}', '-i', src, '-frames:v', d, '-vf', vf, '-an',
             '-c:v', 'libx264', '-preset', 'veryfast', '-crf', '17', '-pix_fmt', 'yuv420p', out])
    else:
        img = P / p['imagem'] if not p['imagem'].startswith('/') else Path(p['imagem'])
        z0, z1 = p.get('zoom', [1.0, 1.06])
        x0, x1 = p.get('cx', [0.5, 0.5])
        S = max(z0, z1) * 1.04
        sw, sh = math.ceil(W * S / 2) * 2, math.ceil(H * S / 2) * 2
        dur = d / FPS
        # zoom animado: escala por quadro via zoompan seria serrilhado; usa crop de área variável + scale
        e = f"(1-cos(PI*min(t/{dur:.3f},1)))/2"
        z = f"({z0}+({z1}-{z0})*{e})"
        cw, ch = f"{W}*{S}/{z}", f"{H}*{S}/{z}"
        vf = (f"scale={sw}:{sh}:flags=lanczos,loop=-1:1:0,fps={FPS},"
              f"crop=w='{cw}':h='{ch}':x='({sw}-{cw})*({x0}+({x1}-{x0})*{e})+{AMP*0.6}*sin(t*1.3)':"
              f"y='({sh}-{ch})*0.5+{AMP*0.6}*sin(t*1.1)',scale={W}:{H}:flags=bicubic,setsar=1")
        cmd = ['ffmpeg', '-y', '-i', img]
        if p.get('selo'):
            s = p['selo']
            cmd += ['-i', OFERTA / s['arquivo']]
            fc = (f"[0]{vf}[b];[1]fps={FPS},scale={s['tam']}:-1[s];"
                  f"[b][s]overlay=x={s['x']}:y={s['y']}:format=auto,format=yuv420p[v]")
            cmd += ['-filter_complex', fc, '-map', '[v]']
        else:
            cmd += ['-vf', vf + ',format=yuv420p']
        cmd += ['-frames:v', d, '-an', '-c:v', 'libx264', '-preset', 'veryfast', '-crf', '17', out]
        run(cmd)
    # v2: tira o meio das pausas longas (KEEP) e acelera, plano por plano (o trim de 80 trechos
    # num arquivo só embaralhou os quadros na 1ª tentativa)
    pecas = [(max(a, p['ini']) - p['ini'], min(b, p['fim']) - p['ini']) for a, b in KEEP if b > p['ini'] and a < p['fim']]
    pecas = [x for x in pecas if x[1] - x[0] > 0.01]
    nf = round(M(p['fim']) * FPS) - round(M(p['ini']) * FPS)
    if nf <= 0:
        out.unlink()
        continue
    k = len(pecas)
    fc = f"[0:v]split={k}" + ''.join(f"[s{i}]" for i in range(k)) + ';' + ''.join(
        f"[s{i}]trim=start={a:.4f}:end={b:.4f},setpts=PTS-STARTPTS[q{i}];" for i, (a, b) in enumerate(pecas)) + ''.join(
        f"[q{i}]" for i in range(k)) + f"concat=n={k}:v=1:a=0,setpts=PTS/{VEL},fps={FPS},tpad=stop_mode=clone:stop_duration=0.5[v]"
    out2 = out.with_name(out.stem + '-v2.mp4')
    run(['ffmpeg', '-y', '-i', out, '-filter_complex', fc, '-map', '[v]', '-frames:v', nf, '-an',
         '-c:v', 'libx264', '-preset', 'veryfast', '-crf', '16', '-pix_fmt', 'yuv420p', out2])
    out.unlink()
    lst.append(out2)
(TMP / 'clipes.txt').write_text(''.join(f"file '{x}'\n" for x in lst))
run(['ffmpeg', '-y', '-f', 'concat', '-safe', '0', '-i', TMP / 'clipes.txt', '-c', 'copy', TMP / 'base.mp4'])
for x in lst:
    x.unlink()
(TMP / 'base.mp4').replace(TMP / 'base2.mp4')

# ------------------------------------------------------------ áudio
A = cfg['audio']
fc = (f"[0]aresample=48000,aformat=channel_layouts=stereo[v];"
      f"[1]aresample=48000,aformat=channel_layouts=stereo,volume={A['torneira_vol']},atrim=0:{A['torneira_fim']},"
      f"afade=t=out:st={A['torneira_fim']-0.25}:d=0.25[t];"
      f"[2]aresample=48000,aformat=channel_layouts=stereo,volume={A['ambiente_vol']},aloop=loop=-1:size=2e6,atrim=0:{DUR}[a];"
      f"[v][t][a]amix=inputs=3:normalize=0:duration=first[m]")
run(['ffmpeg', '-y', '-i', P / 'narracao' / 'narracao.wav', '-i', P / 'sons' / 'torneira.mp3', '-i', P / 'sons' / 'ambiente.mp3',
     '-filter_complex', fc, '-map', '[m]', TMP / 'mix.wav'])
segs_a = ''.join(f"[0:a]atrim={a:.4f}:{b:.4f},asetpts=PTS-STARTPTS[a{i}];" for i, (a, b) in enumerate(KEEP))
fca = segs_a + ''.join(f"[a{i}]" for i in range(len(KEEP))) + f"concat=n={len(KEEP)}:v=0:a=1,atempo={VEL}[a]"
(TMP / 'corte_a.txt').write_text(fca)
run(['ffmpeg', '-y', '-i', TMP / 'mix.wav', '-filter_complex_script', TMP / 'corte_a.txt', '-map', '[a]', TMP / 'mix2.wav'])
(TMP / 'mix.wav').replace(TMP / 'mix-antigo.wav')
(TMP / 'mix2.wav').replace(TMP / 'mix.wav')
o = run(['ffmpeg', '-i', TMP / 'mix.wav', '-af', 'loudnorm=I=-14:TP=-1:LRA=11:print_format=json', '-f', 'null', '-'])
j = json.loads(o[o.rindex('{'):o.rindex('}') + 1])
ln = (f"loudnorm=I=-14:TP=-1:LRA=11:measured_I={j['input_i']}:measured_TP={j['input_tp']}:measured_LRA={j['input_lra']}:"
      f"measured_thresh={j['input_thresh']}:offset={j['target_offset']}:linear=true")
run(['ffmpeg', '-y', '-i', TMP / 'mix.wav', '-af', ln + ',alimiter=limit=0.87:level=false:attack=2:release=50,aresample=48000', TMP / 'audio.wav'])

# ------------------------------------------------------------ final
saida = P.parent / 'final' / cfg['saida']
saida.parent.mkdir(exist_ok=True)
run(['ffmpeg', '-y', '-i', TMP / 'base2.mp4', '-i', TMP / 'texto.mov', '-i', TMP / 'audio.wav',
     '-filter_complex', '[0][1]overlay=0:0:format=auto,format=yuv420p[v]', '-map', '[v]', '-map', '2:a',
     '-c:v', 'libx264', '-preset', 'medium', '-crf', '20', '-c:a', 'aac', '-b:a', '192k', '-movflags', '+faststart',
     '-shortest', saida])
print('ok', saida)
