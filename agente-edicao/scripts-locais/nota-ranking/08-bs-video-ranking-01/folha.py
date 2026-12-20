"""uso: folha.py <nosso.mp4> <saida.jpg> ; linhas fixas abaixo (referência × nossa)."""
import subprocess, sys
from PIL import Image, ImageDraw, ImageFont
R = '/Users/derickcarneiro/Documents/good-herb/ads/batch-4/research/swipe-file/'
A = R + 'aurivita.co/videos/207323419.mp4'; M = R + 'metabolae.com/videos/200219735.mp4'
nosso, saida = sys.argv[1], sys.argv[2]
L = [('Gancho', A, 2.0, 3.0, 'Em pé na cozinha, headline vermelha + legenda acima'),
     ('Pessoa + tarja', A, 20.0, 20.5, 'Sentado, legenda itálica, tarja ITEM? + N/10'),
     ('Produto que o público já usa', A, 75.0, 86.0, 'Tarja do item; nosso: pouch real da Metabolae no peito'),
     ('Oferta', M, 244.0, 207.5, 'Ref. 200219735: packshot com oferta impressa; nosso: oferta A + selo dourado'),
     ('Fecho / produto', A, 196.0, 219.0, 'Produto em pé no balcão, à frente dele, legenda acima')]
FB = ImageFont.truetype('/Users/derickcarneiro/Documents/good-herb/ads/agente-edicao/fontes/Ubuntu-Bold.ttf', 30)
FR = ImageFont.truetype('/Users/derickcarneiro/Documents/good-herb/ads/agente-edicao/fontes/Ubuntu-Regular.ttf', 24)
def q(v, t):
    subprocess.run(['ffmpeg','-y','-loglevel','error','-ss',str(t),'-i',v,'-frames:v','1','-vf','scale=405:720','/tmp/_fl.png'])
    return Image.open('/tmp/_fl.png').convert('RGB')
lw = 330; o = Image.new('RGB', (lw + 2*405 + 30, 60 + len(L)*730), 'white'); d = ImageDraw.Draw(o)
d.text((lw+10, 15), 'Referência', font=FB, fill='black'); d.text((lw+425, 15), 'Nossa (v1)', font=FB, fill='black')
for i, (nome, ref, tr, tn, obs) in enumerate(L):
    y = 60 + i*730
    o.paste(q(ref, tr), (lw, y)); o.paste(q(nosso, tn), (lw+415, y))
    d.text((15, y+10), nome, font=FB, fill='black')
    ws, linhas, cur = obs.split(), [], ''
    for w in ws:
        if FR.getlength(cur+' '+w) > lw-30 and cur: linhas.append(cur); cur = w
        else: cur = (cur+' '+w).strip()
    linhas.append(cur)
    for k, ln in enumerate(linhas): d.text((15, y+60+k*32), ln, font=FR, fill=(60,60,60))
    d.text((15, y+680), f'ref {tr:.1f} s · nossa {tn:.1f} s', font=FR, fill=(120,120,120))
o.save(saida, quality=88)
