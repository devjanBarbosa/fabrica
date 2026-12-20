import json,sys
R={"Y":"bc165542-af8f-4508-80eb-99841546301a","Y3":"2bd91ae7-fe44-4f8d-9557-33dcac549b02","CT":"aee41be9-63bd-44f9-9250-7535ba317e37","RM":"52917dea-7684-4cd2-8b11-23f8da9aa694","O":"23253572-86f2-440c-bb99-5b4f2fa02cd2","GA":"103e9dac-4467-4b73-8f80-b23792ef0796"}
P=json.load(open('planos.json'))['planos']
ids=[int(x) for x in sys.argv[1].split(',')] if len(sys.argv)>1 else None
out=[]
for p in P:
    if not p['imagem'] or (ids and p['id'] not in ids): continue
    refs=[r for r in p['refs'].split(',') if r]
    anim=p['luz'].startswith('realistic 3D medical')
    if anim:
        pr=f"9:16 realistic 3D medical animation still, dark background, shallow depth of field. {p['imagem']}. No people, no text."
    else:
        pr=(f"9:16 frame from a Pixar-style 3D animated feature film, cinematic. Light: {p['luz']}. {p['imagem']}. "
            + ("Characters exactly as in the reference sheets. " if any(r in ('Y','Y3','CT','RM') for r in refs) else "")
            + "Nobody looks at the camera. No captions or labels.")
        if 'GA' not in refs and not anim: refs=refs+['GA'] if refs==[] else refs
    temfrasco=any(k in p['imagem'] for k in ('GoodHerb','bottle','softgel'))
    if 'O' in refs and not temfrasco and 'meter' not in p['imagem']:
        refs=[x for x in refs if x!='O'] or ['GA']
    if not temfrasco and not anim: pr=pr.replace('Nobody looks','No supplement bottles. Nobody looks')
    med=[{"role":"image_references","value":R[r]} for r in refs]
    out.append({"index":p['id'],"params":{"model":"nano_banana_pro","aspect_ratio":"9:16","resolution":"2k","prompt":pr,**({"medias":med} if med else {})}})
print(len(out),file=sys.stderr)
json.dump(out,open('/private/tmp/claude-501/-Users-derickcarneiro-Documents-good-herb/8de94f5e-e1fb-4e63-a4a0-c966474b5da2/scratchpad/reqs.json','w'))
