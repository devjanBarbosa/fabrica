"""Editor do formato nota-ranking (padrão em ads/agente-edicao/padroes/nota-ranking.md).

Uso: editar_ranking.py <pasta> [--so-texto] [--quadros t1,t2,...]
Lê edicao.json, planos.json, narracao/falas.json, narracao/falas-roteiro.json, narracao/mix.palavras.json.
1. tempos de cada palavra do roteiro (alinhamento com o Whisper), números viram algarismos;
2. base.mp4: gancho (Kling) + trechos de lip-sync com cortes de pulo (zoom 100%/110%) nas pausas;
3. camada de texto (headline, legenda karaokê, selos) em PNG por estado -> texto.mov (qtrle, 30 fps);
4. áudio: pai + filho (+ganho) + ambiente baixo, loudnorm em 2 passadas até -14 LUFS;
5. monta o final e apaga o edicao-tmp.
--quadros: só desenha a camada de texto desses instantes sobre um quadro do vídeo base (conferência).
"""
import difflib, json, re, shutil, subprocess, sys
from pathlib import Path
from PIL import Image, ImageDraw, ImageFont, ImageFilter

W, H, FPS = 1080, 1920, 30
pasta = Path(sys.argv[1]).resolve()
args = sys.argv[2:]
E = json.loads((pasta / 'edicao.json').read_text())
P = json.loads((pasta / 'planos.json').read_text())
FALAS = json.loads((pasta / 'narracao/falas.json').read_text())
ROT = json.loads((pasta / 'narracao/falas-roteiro.json').read_text())
WH = json.loads((pasta / 'narracao/mix.palavras.json').read_text())
DUR = FALAS['duracao_s']
tmp = pasta / 'edicao-tmp'; tmp.mkdir(exist_ok=True)
FT = E['fontes']


def run(c, **k):
    return subprocess.run([str(x) for x in c], check=True, capture_output=True, text=True, **k)


def dur(f):
    return float(run(['ffprobe', '-v', 'error', '-show_entries', 'format=duration', '-of', 'csv=p=0', f]).stdout)


# ---------- 1. palavras do roteiro com tempo ----------
norm = lambda s: re.sub(r"[^a-z0-9]", "", s.lower())
NUM = {'one': '1', 'two': '2', 'three': '3', 'four': '4', 'six': '6', 'eight': '8', 'ten': '10', 'forty': '40',
       'sixty': '60', 'nineteen': '19', 'ninety': '90', 'thirty-four': '34'}
rot = []
for f in ROT:
    for x in f['texto'].split():
        rot.append({'w': x, 'quem': f['quem'], 'fala': f['i']})
ouv = WH['palavras']
# o whisper escreve números em algarismo e junta/separa palavras: alinhar pelas formas normalizadas
def forma(x):
    n = norm(x)
    return NUM.get(x.lower().strip('.,?!'), n) if n else n
sm = difflib.SequenceMatcher(None, [forma(r['w']) for r in rot], [norm(o['palavra']) for o in ouv], autojunk=False)
for a, b, s in sm.get_matching_blocks():
    for k in range(s):
        rot[a + k]['ini'], rot[a + k]['fim'] = ouv[b + k]['inicio'], ouv[b + k]['fim']
# palavra do roteiro que o whisper partiu em 2 ("R" + "-alpha"): começa na 1ª parte
usados = set()
for a, b, s_ in sm.get_matching_blocks():
    usados |= set(range(b, b + s_))
for i in range(1, len(rot)):
    r, ant = rot[i], rot[i - 1]
    if 'ini' in r and 'fim' in ant:
        sob = [o['inicio'] for k, o in enumerate(ouv) if k not in usados and ant['fim'] - 0.01 <= o['inicio'] < r['ini']]
        if sob:
            r['ini'] = min(sob)
# palavra sem par entre 2 com par: usa as palavras do whisper que sobraram entre elas
sempar = [i for i, r in enumerate(rot) if 'ini' not in r]
for i in sempar:
    if 0 < i < len(rot) - 1 and 'ini' in rot[i - 1] and 'ini' in rot[i + 1] and rot[i - 1]['fala'] == rot[i]['fala'] == rot[i + 1]['fala']:
        meio = [o for k, o in enumerate(ouv) if k not in usados and rot[i - 1]['fim'] - 0.01 <= o['inicio'] and o['fim'] <= rot[i + 1]['ini'] + 0.01]
        if meio:
            rot[i]['ini'], rot[i]['fim'] = meio[0]['inicio'], meio[-1]['fim']
# palavras sem par: interpolar dentro da fala (limites da fala vêm de falas.json)
lim = {f['i']: (f['inicio_s'], f['fim_s']) for f in FALAS['falas']}
for i, r in enumerate(rot):
    if 'ini' in r:
        continue
    ant = next((k for k in range(i - 1, -1, -1) if 'ini' in rot[k] and rot[k]['fala'] == r['fala']), None)
    pro = next((k for k in range(i + 1, len(rot)) if 'ini' in rot[k] and rot[k]['fala'] == r['fala']), None)
    a = rot[ant]['fim'] if ant is not None else lim[r['fala']][0]
    b = rot[pro]['ini'] if pro is not None else lim[r['fala']][1]
    ka = ant if ant is not None else min(k for k in range(len(rot)) if rot[k]['fala'] == r['fala']) - 1
    kb = pro if pro is not None else max(k for k in range(len(rot)) if rot[k]['fala'] == r['fala']) + 1
    frac = (i - ka - 1) / max(1, kb - ka - 1) if ant is None else (i - ka) / (kb - ka)
    r['ini'] = a + (b - a) * frac
    r['fim'] = min(b, r['ini'] + (b - a) / (kb - ka))
# limita cada palavra à sua fala (o whisper às vezes cola falas vizinhas)
for r in rot:
    a, b = lim[r['fala']]
    r['ini'] = min(max(r['ini'], a - 0.05), b); r['fim'] = min(max(r['fim'], r['ini'] + 0.05), b + 0.05)

# tokens da legenda, com números em algarismo
tok = []
i = 0
while i < len(rot):
    r = rot[i]; w = r['w']; base = w.strip('.,?!'); pont = w[len(base):] if w.startswith(base) else ''
    low = base.lower()
    nxt = rot[i + 1]['w'].lower().strip('.,?!') if i + 1 < len(rot) else ''
    if low in ('six', 'three') and nxt == 'hundred':
        h = rot[i + 1]; hb = h['w'].strip('.,?!')
        tok.append({**r, 'w': NUM[low] + '00' + h['w'][len(hb):], 'fim': h['fim']}); i += 2; continue
    if low == 'one' and (base == 'One' or nxt == 'to'):
        w = '1' + pont
    elif low in NUM and low != 'one':
        w = NUM[low] + pont
    tok.append({**r, 'w': w}); i += 1

# grupos de 1 a 3 palavras
LG = E['legenda']
grupos, g = [], []
for k, t in enumerate(tok):
    if g:
        prev = g[-1]
        quebra = (len(g) >= LG['max_palavras'] or prev['w'][-1] in '.?!' or t['fala'] != prev['fala']
                  or t['ini'] - prev['fim'] > 0.3 or len(' '.join(x['w'] for x in g + [t])) > LG['max_letras']
                  or (prev['w'][-1] == ',' and len(g) >= 2))
        if quebra:
            grupos.append(g); g = []
    g.append(t)
grupos.append(g)
for k, g in enumerate(grupos):
    g0 = g[0]['ini']; g1 = g[-1]['fim'] + 0.25
    if k + 1 < len(grupos):
        g1 = min(max(g1, g[-1]['fim']), grupos[k + 1][0]['ini']) if grupos[k + 1][0]['ini'] - g[-1]['fim'] < 0.6 else g[-1]['fim'] + 0.25
    for j, t in enumerate(g):
        t['ate'] = g[j + 1]['ini'] if j + 1 < len(g) else g1
    grupos[k] = {'ini': g0, 'fim': g1, 'pal': g}
(tmp / 'legenda.json').write_text(json.dumps([{'ini': round(x['ini'], 2), 'fim': round(x['fim'], 2),
    'texto': ' '.join(t['w'] for t in x['pal'])} for x in grupos], indent=0, ensure_ascii=False))

# nota de cada selo: na palavra pedida (1ª ocorrência depois do início do selo)
for s in E['selos']:
    if s.get('nota') and s.get('nota_em'):
        alvo = norm(s['nota_em'])
        s['nota_t'] = next(r['ini'] for r in rot if r['ini'] >= s['ini'] - 0.05 and norm(r['w']) == alvo)
    elif s.get('nota'):
        s['nota_t'] = s['ini']

# ---------- desenho ----------
VERM = (222, 12, 18); AMAR = (247, 240, 60); BRANCO = (255, 255, 255)
F_LEG = ImageFont.truetype(FT['legenda'], LG['tamanho_px'])
SL = E['selo']


def subir(t):
    for a, b, d in E.get('subir_px_intervalos', []):
        if a <= t < b:
            return d
    return 0


def caixa(d, xy, raio=9):
    d.rounded_rectangle(xy, raio, fill=VERM)


def legenda(img, g, ativo, cy):
    d = ImageDraw.Draw(img)
    f = F_LEG
    palavras = [t['w'] for t in g['pal']]
    while True:
        esp = f.getlength(' ')
        larg = [f.getlength(p) for p in palavras]
        tot = sum(larg) + esp * (len(palavras) - 1)
        if tot <= 960 or f.size < 40:
            break
        f = ImageFont.truetype(FT['legenda'], f.size - 4)
    x = (W - tot) / 2
    sombra = Image.new('RGBA', img.size, (0, 0, 0, 0)); ds = ImageDraw.Draw(sombra)
    xx = x
    for p, l in zip(palavras, larg):
        ds.text((xx + 3, cy + 4), p, font=f, fill=(0, 0, 0, 170), anchor='lm', stroke_width=6, stroke_fill=(0, 0, 0, 170)); xx += l + esp
    img.alpha_composite(sombra.filter(ImageFilter.GaussianBlur(4)))
    for k, (p, l) in enumerate(zip(palavras, larg)):
        d.text((x, cy), p, font=f, fill=AMAR if k == ativo else BRANCO, anchor='lm', stroke_width=4, stroke_fill=(0, 0, 0))
        x += l + esp


def selo(img, s, mostra_nota, topo):
    d = ImageDraw.Draw(img)
    linhas = s['nome'].split('|')
    tam = SL["tamanho_px"] if len(linhas) == 1 else SL["tamanho_px"] - 12
    f = ImageFont.truetype(FT['selo'], tam)
    while max(f.getlength(l) for l in linhas) > 940:
        f = ImageFont.truetype(FT['selo'], f.size - 3)
    asc, desc = f.getmetrics(); lh = int((asc + desc) * 1.02)
    larg = max(f.getlength(l) for l in linhas)
    px, py = 30, 12
    h = lh * len(linhas) + 2 * py
    x0 = (W - larg) / 2 - px
    caixa(d, (x0, topo, x0 + larg + 2 * px, topo + h))
    for k, l in enumerate(linhas):
        d.text((W / 2, topo + py + lh * k + lh / 2), l, font=f, fill=BRANCO, anchor='mm')
    if mostra_nota and s.get('nota'):
        fn = ImageFont.truetype(FT['nota'], SL['nota_px'])
        ln = fn.getlength(s['nota']); a2, d2 = fn.getmetrics()
        t2 = topo + h + 14; h2 = a2 + d2 + 12
        caixa(d, ((W - ln) / 2 - 26, t2, (W + ln) / 2 + 26, t2 + h2))
        d.text((W / 2, t2 + h2 / 2), s['nota'], font=fn, fill=BRANCO, anchor='mm')


HL = E['headline']
F_HL = ImageFont.truetype(FT['headline'], HL['tamanho_px'])


def headline(img):
    d = ImageDraw.Draw(img)
    a, de = F_HL.getmetrics(); lh = a + de + 14
    topo = HL['centro_y_px'] - lh * len(HL['linhas']) / 2
    for k, l in enumerate(HL['linhas']):
        lw = F_HL.getlength(l); y = topo + k * lh
        caixa(d, ((W - lw) / 2 - 18, y, (W + lw) / 2 + 18, y + lh + 1), raio=8)
    for k, l in enumerate(HL['linhas']):
        d.text((W / 2, topo + k * lh + lh / 2), l, font=F_HL, fill=BRANCO, anchor='mm')


def estado(t):
    gi = next((k for k, g in enumerate(grupos) if g['ini'] <= t < g['fim']), None)
    at = None
    if gi is not None:
        at = next((j for j, p in enumerate(grupos[gi]['pal']) if p['ini'] <= t < p['ate']), None)
    si = next((k for k, s in enumerate(E['selos']) if s['ini'] <= t < s['fim']), None)
    nota = si is not None and 'nota_t' in E['selos'][si] and t >= E['selos'][si]['nota_t']
    return (gi, at, si, nota, t < HL['fim_s'], subir(t))


def desenha(st):
    gi, at, si, nota, hl, up = st
    img = Image.new('RGBA', (W, H), (0, 0, 0, 0))
    cy = LG['centro_y_px'] - up
    if hl:
        headline(img)
    if si is not None:
        selo(img, E['selos'][si], nota, SL['topo_px'] - up)
    if gi is not None:
        legenda(img, grupos[gi], at if at is not None else -1, cy)
    return img


# ---------- conferência rápida de quadros ----------
if '--quadros' in args:
    ts = [float(x) for x in args[args.index('--quadros') + 1].split(',')]
    base = pasta / 'edicao-tmp' / 'base.mp4'
    outs = []
    for t in ts:
        q = tmp / f'q-{t:.2f}.png'
        if base.exists():
            run(['ffmpeg', '-y', '-ss', f'{t}', '-i', base, '-frames:v', '1', q]); fundo = Image.open(q).convert('RGBA')
        else:
            fundo = Image.new('RGBA', (W, H), (90, 90, 90, 255))
        fundo.alpha_composite(desenha(estado(t))); fundo.convert('RGB').resize((360, 640)).save(q.with_suffix('.jpg')); outs.append(q.with_suffix('.jpg'))
    run(['ffmpeg', '-y', *sum((['-i', o] for o in outs), []), '-filter_complex', f'hstack={len(outs)}' if len(outs) > 1 else 'null',
         pasta / 'auditoria' / 'quadros-texto.jpg'])
    print('auditoria/quadros-texto.jpg'); sys.exit()

# ---------- 2. vídeo base ----------
NF = round(DUR * FPS)
planos = []
gk = E['gancho']; t_g = P['trechos'][0]['inicio_s']
planos.append({'src': pasta / gk['clipe'], 'src_ini': gk['de_s'], 'vel': (gk['ate_s'] - gk['de_s']) / t_g, 't0': 0.0, 't1': t_g, 'zoom': 1.0})
CZ = E['cortes_zoom']
pausas = [(a['fim'] + b['ini']) / 2 for a, b in zip(rot, rot[1:]) if b['ini'] - a['fim'] >= 0.12]
for tr in P['trechos']:
    a, b = tr['inicio_s'], tr['fim_s']
    cortes, ult = [], a
    for p in pausas:
        if p - ult >= CZ['alvo_s'] and b - p >= CZ['intervalo_min_s']:
            cortes.append(p); ult = p
    marcos = [a] + cortes + [b]
    src = pasta / 'trechos-videos' / f"T{int(tr['id'][1:]):02d}.mp4"
    for k, (x, y) in enumerate(zip(marcos, marcos[1:])):
        planos.append({'src': src, 'src_ini': x - a, 'vel': 1.0, 't0': x, 't1': y, 'zoom': CZ['zoom'] if k % 2 else 1.0})
planos[-1]['t1'] = DUR
# congelamento automático: em cada fala do filho, se a boca do pai abre, congela o quadro de boca mais fechada
if E.get('congelar_auto'):
    sys.path.insert(0, str(Path(__file__).parent)); from boca import abertura
    auto = []
    for f in FALAS['falas']:
        if f['quem'] != 'FILHO' or f['i'] == 1:
            continue
        tr = next((t for t in P['trechos'] if t['inicio_s'] <= f['inicio_s'] < t['fim_s']), None)
        if not tr:
            continue
        src = pasta / 'trechos-videos' / f"T{int(tr['id'][1:]):02d}.mp4"
        a = max(tr['inicio_s'], f['inicio_s'] - 0.05); b = min(tr['fim_s'], f['fim_s'] + 0.08)
        med = abertura(src, max(0, a - 1.2 - tr['inicio_s']), b - tr['inicio_s'])
        dentro = [v for t, v, _ in med if a - tr['inicio_s'] <= t <= b - tr['inicio_s']]
        if dentro and max(dentro) > E['congelar_auto'].get('limiar', 0.035):
            tq, vq, _ = min(med, key=lambda x: x[1])
            auto.append({'trecho': src.stem, 'de': round(a, 3), 'ate': round(b, 3), 'quadro': round(tq, 3), 'abertura': round(vq, 3), 'max': round(max(dentro), 3)})
    (tmp / 'congelar-auto.json').write_text(json.dumps(auto, indent=1))
    print('congelados:', [(c['de'], c['ate']) for c in auto])
    E['congelar'] = E.get('congelar', []) + auto
# trechos congelados (boca fechada enquanto o filho fala): quadro parado com aproximação leve
for cg in E.get('congelar', []):
    a, b = cg['de'], cg['ate']; novo = []
    for p in planos:
        if p['t1'] <= a or p['t0'] >= b:
            novo.append(p); continue
        if p['t0'] < a:
            novo.append({**p, 't1': a})
        if not any(q.get('congela') and q['t0'] == a for q in novo):
            src = pasta / 'trechos-videos' / f"{cg['trecho']}.mp4"
            novo.append({'src': src, 'src_ini': cg['quadro'], 'vel': 1.0, 't0': a, 't1': b, 'zoom': CZ['zoom'] if p['zoom'] == 1.0 else 1.0, 'congela': True})
        if p['t1'] > b:
            novo.append({**p, 't0': b, 'src_ini': p['src_ini'] + (b - p['t0']) * p['vel']})
    planos = novo
(tmp / 'planos-montagem.json').write_text(json.dumps([{**p, 'src': p['src'].name} for p in planos], indent=0))
lista = []
for k, p in enumerate(planos if not ('--sem-base' in args and (tmp / 'base.mp4').exists()) else []):
    f0, f1 = round(p['t0'] * FPS), round(p['t1'] * FPS)
    out = tmp / f'p{k:03d}.mp4'
    z = p['zoom']
    crop = f"crop=iw/{z}:ih/{z}:(iw-iw/{z})/2:(ih-ih/{z})*{CZ['y_bias']}," if z != 1.0 else ''
    if p.get('congela'):
        q = tmp / f'cg{k:03d}.png'
        run(['ffmpeg', '-y', '-ss', f"{p['src_ini']:.3f}", '-i', p['src'], '-frames:v', '1', q])
        d = p['t1'] - p['t0']
        vf = (f"{crop}scale=w='{W}*(1+0.035*t/{d:.3f})':h='{H}*(1+0.035*t/{d:.3f})':eval=frame:flags=lanczos,"
              f"crop={W}:{H}:(iw-{W})/2:(ih-{H})*0.35,format=yuv420p")
        run(['ffmpeg', '-y', '-loop', '1', '-framerate', str(FPS), '-i', q, '-vf', vf, '-frames:v', str(f1 - f0),
             '-c:v', 'libx264', '-preset', 'veryfast', '-crf', '18', '-r', str(FPS), out])
        q.unlink(); lista.append(out); continue
    vf = f"setpts=(PTS-STARTPTS)/{p['vel']},{crop}scale={W}:{H}:flags=lanczos,fps={FPS},tpad=stop_mode=clone:stop_duration=2,format=yuv420p"
    run(['ffmpeg', '-y', '-ss', f"{p['src_ini']:.3f}", '-i', p['src'], '-an', '-vf', vf, '-frames:v', str(f1 - f0),
         '-c:v', 'libx264', '-preset', 'veryfast', '-crf', '18', '-r', str(FPS), out])
    lista.append(out)
if lista:
    (tmp / 'base.txt').write_text(''.join(f"file '{x}'\n" for x in lista))
if lista:
    run(['ffmpeg', '-y', '-f', 'concat', '-safe', '0', '-i', tmp / 'base.txt', '-c', 'copy', tmp / 'base.mp4'])
for x in lista:
    x.unlink()
print('base ok', len(planos), 'planos', f"{len(planos) / DUR * 10:.1f} cortes/10 s")

# ---------- 3. camada de texto ----------
evs = {0.0, DUR, HL['fim_s']}
for g in grupos:
    evs |= {g['ini'], g['fim']} | {p['ini'] for p in g['pal']}
for s in E['selos']:
    evs |= {s['ini'], s['fim']} | ({s['nota_t']} if 'nota_t' in s else set())
for a, b, _ in E.get('subir_px_intervalos', []):
    evs |= {a, b}
fr = sorted({min(NF, max(0, round(e * FPS))) for e in evs})
cache, linhas = {}, []
(tmp / 'tx').mkdir(exist_ok=True)
for a, b in zip(fr, fr[1:]):
    if b <= a:
        continue
    st = estado((a + 0.5) / FPS)
    if st not in cache:
        f = tmp / 'tx' / f'e{len(cache):04d}.png'; desenha(st).save(f); cache[st] = f
    linhas.append((cache[st], (b - a) / FPS))
(tmp / 'texto.txt').write_text(''.join(f"file '{f}'\nduration {d:.6f}\n" for f, d in linhas) + f"file '{linhas[-1][0]}'\n")
run(['ffmpeg', '-y', '-f', 'concat', '-safe', '0', '-i', tmp / 'texto.txt', '-vf', f'fps={FPS},format=argb', '-frames:v', str(NF),
     '-c:v', 'qtrle', tmp / 'texto.mov'])
print('texto ok', len(cache), 'estados')

# ---------- 4. áudio ----------
n = pasta / 'narracao'
filho = tmp / 'filho.wav'
run(['ffmpeg', '-y', '-i', n / 'mix.wav', '-i', n / 'pai.wav', '-filter_complex', '[1]volume=-1[i];[0][i]amix=inputs=2:normalize=0', filho])
amb = E['ambiente_db']
fc = (f"[0]volume=1[p];[1]volume={E['filho_ganho_db']}dB[f];"
      f"anoisesrc=color=brown:amplitude=0.5:d={DUR:.2f},lowpass=f=900,highpass=f=80,volume={amb}dB[a];"
      "[p][f][a]amix=inputs=3:normalize=0,aformat=sample_rates=48000:channel_layouts=stereo[m]")
mixf = tmp / 'mix-final.wav'
run(['ffmpeg', '-y', '-i', n / 'pai.wav', '-i', filho, '-filter_complex', fc, '-map', '[m]', mixf])
LF = E['loudness_final']
m = run(['ffmpeg', '-i', mixf, '-af', f"loudnorm=I={LF['lufs']}:TP={LF['pico_dbtp']}:LRA=11:print_format=json", '-f', 'null', '-']).stderr
j = json.loads(m[m.rindex('{'):m.rindex('}') + 1])
ln = (f"loudnorm=I={LF['lufs']}:TP={LF['pico_dbtp']}:LRA=11:measured_I={j['input_i']}:measured_TP={j['input_tp']}:"
      f"measured_LRA={j['input_lra']}:measured_thresh={j['input_thresh']}:offset={j['target_offset']}:linear=true")
audio = tmp / 'audio.wav'
run(['ffmpeg', '-y', '-i', mixf, '-af', ln + ',aresample=48000', audio])
med = run(['ffmpeg', '-i', audio, '-af', 'ebur128=peak=true', '-f', 'null', '-']).stderr
I = float([l for l in med.splitlines() if l.strip().startswith('I:')][-1].split()[1])
if abs(I - LF['lufs']) > 0.3:
    a2 = tmp / 'audio2.wav'
    run(['ffmpeg', '-y', '-i', audio, '-af', f"volume={LF['lufs'] - I:.2f}dB,alimiter=limit={10 ** (LF['pico_dbtp'] / 20):.3f}", a2]); a2.replace(audio)
print('audio ok', I)

# ---------- 5. final ----------
saida = pasta / E['saida']; saida.parent.mkdir(exist_ok=True)
run(['ffmpeg', '-y', '-i', tmp / 'base.mp4', '-i', tmp / 'texto.mov', '-i', audio, '-filter_complex', '[0][1]overlay=0:0:format=auto,format=yuv420p[v]',
     '-map', '[v]', '-map', '2:a', '-c:v', 'libx264', '-preset', 'medium', '-crf', '19', '-c:a', 'aac', '-b:a', '192k',
     '-movflags', '+faststart', '-shortest', saida])
leve = saida.with_name(saida.stem + '-leve.mp4')
run(['ffmpeg', '-y', '-i', saida, '-vf', 'scale=720:1280', '-c:v', 'libx264', '-b:v', '1000k', '-maxrate', '1200k', '-bufsize', '2400k',
     '-c:a', 'aac', '-b:a', '96k', '-movflags', '+faststart', leve])
print('final', saida, dur(saida), 's ·', round(saida.stat().st_size / 1e6, 1), 'MB · leve', round(leve.stat().st_size / 1e6, 1), 'MB')
if '--manter' not in args:
    for x in ('texto.mov', 'mix-final.wav', 'filho.wav'):
        (tmp / x).unlink(missing_ok=True)
    shutil.rmtree(tmp / 'tx', ignore_errors=True)
