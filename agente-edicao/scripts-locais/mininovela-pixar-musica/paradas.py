import json,subprocess,math
P=json.load(open('planos.json'))['planos']
for p in P:
    if not p.get('imagem_parada'): continue
    n=p['id']; d=p['duracao_s']+0.5; fr=math.ceil(d*30)
    img=f'planos-imagens/plano-{n:02d}.jpg'; out=f'planos-videos/plano-{n:02d}.mp4'
    vf=(f"scale=2160:3840:force_original_aspect_ratio=increase,crop=2160:3840,"
        f"zoompan=z='1+0.07*on/{fr}':x='iw/2-(iw/zoom/2)':y='ih/2-(ih/zoom/2)':d={fr}:s=1080x1920:fps=30")
    subprocess.run(['ffmpeg','-v','error','-y','-loop','1','-i',img,'-vf',vf,'-frames:v',str(fr),'-c:v','libx264','-crf','16','-pix_fmt','yuv420p',out],check=True)
    print(n,round(d,2))
