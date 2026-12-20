import json,re,sys
sys.path.insert(0,'scripts-locais'); from cenas import C
norm=lambda s: re.sub(r'[^a-z0-9]','',s.lower())
T={x['linha']:x for x in json.load(open('narracao/linhas-tempos.json'))}
PARADA_TXT=("'A1C","showing the number","showing 122","five GoodHerb","GoodHerb bottle from the props reference")
usados={}
planos=[]
for i,(lin,ini,refs,luz,prompt,mov) in enumerate(C):
    ws=T[lin]['palavras']; start=usados.get(lin,0)
    mk=[norm(x) for x in ini.split()]
    k=next(j for j in range(start,len(ws)) if [norm(w) for w,_ in ws[j:j+len(mk)]]==mk)
    usados[lin]=k+1
    t=ws[k][1]
    if t is None:  # interpola
        t=next(w[1] for w in ws[k:] if w[1] is not None)-0.4 if k else T[lin]['inicio_s']
    if k==0: t=T[lin]['inicio_s']
    p={"id":i+1,"linha":lin,"fala":" ".join(w for w,_ in ws[k:]) ,"inicio_s":round(max(0,t-0.08),3),"tipo":"broll","refs":refs,"luz":luz,"imagem":prompt,"movimento":mov}
    if prompt and any(s in prompt for s in PARADA_TXT): p["imagem_parada"]=True; p["obs"]="texto/rótulo legível: imagem parada com zoom lento (regra: Kling deforma texto)"
    planos.append(p)
planos[0]['inicio_s']=0.0
DUR=460.209
for i,p in enumerate(planos):
    p['duracao_s']=round((planos[i+1]['inicio_s'] if i+1<len(planos) else DUR)-p['inicio_s'],2)
json.dump({"narracao":"narracao/narracao-v1.wav","palavras":"narracao/narracao-v1.palavras.json","trechos":[],
 "obs":"Novela Pixar NARRADA (não cantada): o roteiro pede voz off feminina em 1ª pessoa + trilha dramática, como as referências True Nutra 219848948/219848773 (critério nº 1, padrão da referência). A regra 'formato de música' do Derick valeu para a novela do batch 1. Voz Tallulah (ElevenLabs), escolhida entre 6 amostras: grave e madura (F0 ~150 Hz), a mais expressiva das graves. Pausas encurtadas para 0,3 s; vídeo final a 1,2x (14,3 car/s natural -> 17,1 car/s; roteiro calculado a 17,7).",
 "planos":planos},open('planos.json','w'),indent=1,ensure_ascii=False)
ds=[p['duracao_s'] for p in planos]
print(len(planos),'min',min(ds),'max',max(ds),'parada',sum(1 for p in planos if p.get('imagem_parada')))
for p in planos:
    if p['duracao_s']<2.6 or p['duracao_s']>6.5: print(p['id'],p['linha'],p['duracao_s'],p['fala'][:50])
