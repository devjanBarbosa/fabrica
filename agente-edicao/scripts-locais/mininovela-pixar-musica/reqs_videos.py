import json,sys,math
P=json.load(open('planos.json'))['planos']
J=json.load(open('planos-imagens/jobs-v1.json'))['jobs']
J['1']="103e9dac-4467-4b73-8f80-b23792ef0796"; J['2']="e37d4e9a-6fee-435f-8ce2-f34fb313066f"
ids=[int(x) for x in sys.argv[1].split(',')]
out=[]
for p in P:
    if p['id'] not in ids or p.get('imagem_parada'): continue
    d=min(15,max(3,math.ceil(p['duracao_s']+0.15)))
    anim=p['luz'].startswith('realistic 3D medical')
    pr=f"{p['movimento']}. {'Realistic 3D medical animation' if anim else 'Pixar-style 3D animated film'}, smooth natural motion, consistent characters and faces, camera mostly steady. No text, no subtitles, no captions."
    out.append({"index":p['id'],"params":{"model":"kling3_0","mode":"pro","sound":"off","aspect_ratio":"9:16","duration":d,"prompt":pr,"medias":[{"role":"start_image","value":J[str(p['id'])]}]}})
print(sum({3:5.25,4:7,5:8.75,6:10.5,7:12.25,8:14}.get(o['params']['duration'],o['params']['duration']*1.75) for o in out),file=sys.stderr)
print(json.dumps(out,ensure_ascii=False))
