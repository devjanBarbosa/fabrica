# Acha a URL do resultado do Higgsfield pelo horário de envio (hf_AAAAMMDD_HHMMSS_<job>.ext) e baixa.
# Os jobs do arquivo estão na ordem de envio; cada job é procurado a partir do horário do anterior.
import json,subprocess,sys,time,os
from concurrent.futures import ThreadPoolExecutor
jobs_f, pasta, ext, ini = sys.argv[1], sys.argv[2], sys.argv[3], sys.argv[4]
B="https://d8j0ntlcm91z4.cloudfront.net/user_3LwyZLSVUPZrNnY9pweFAmmjMAg/hf_20261114_"
seg=lambda a:int(a[:2])*3600+int(a[2:4])*60+int(a[4:])
hms=lambda x:f"{x//3600:02d}{x%3600//60:02d}{x%60:02d}"
J=list(json.load(open(jobs_f))['jobs'].items())
def ok(u): return subprocess.run(['curl','-s','-o','/dev/null','-w','%{http_code}','-I',u],capture_output=True,text=True).stdout=='200'
t0=seg(ini); urls={}
for k,v in J:
    alvo=f"{pasta}/plano-{int(k):02d}.{ext}"
    cand=list(range(t0-3,t0+900))
    achou=None
    with ThreadPoolExecutor(30) as ex:
        for i in range(0,len(cand),30):
            res=list(ex.map(lambda t:(t,ok(f"{B}{hms(t)}_{v}.{ext}")),cand[i:i+30]))
            hit=[t for t,r in res if r]
            if hit: achou=hit[0]; break
    if achou:
        t0=achou; urls[k]=f"{B}{hms(achou)}_{v}.{ext}"
        if not os.path.exists(alvo): subprocess.run(['curl','-s','--retry','5','-o',alvo,urls[k]])
        print(k,hms(achou),flush=True)
    else: print(k,'NAO ACHOU (ainda gerando?)',flush=True)
json.dump(urls,open(jobs_f.replace('.json','-urls.json'),'w'),indent=0)
