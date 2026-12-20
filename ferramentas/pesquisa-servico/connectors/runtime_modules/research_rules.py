"""Evidence-based research decisions; no external requests and no invented measurements."""
import re,unicodedata,hashlib,math
from datetime import date,datetime,timedelta,timezone
from urllib.parse import urlsplit,urlunsplit,urlencode
from statistics import median

def norm(s):
 return re.sub(r'\s+',' ',''.join(c for c in unicodedata.normalize('NFKD',str(s)).lower() if not unicodedata.combining(c))).strip()

def domain(url):
 p=urlsplit(url);host=(p.hostname or '').lower().removeprefix('www.')
 if p.scheme not in ('https','http') or not host:raise ValueError('URL HTTP(S) completa obrigatória')
 return host

def meta_url(term,country,discovery=True):
 if not re.fullmatch('[A-Z]{2}',country):raise ValueError('País ISO de duas letras obrigatório')
 return 'https://www.facebook.com/ads/library/?'+urlencode(dict(active_status='active',ad_type='all',country=country,media_type='video' if discovery else 'all',q=term,search_type='keyword_unordered'))

def plan(broad,specific,country,popular):
 if len(broad)!=15 or len(specific)!=5:raise ValueError('Rodada inicial exige exatamente 15 amplas e 5 específicas')
 if len({norm(x) for x in broad+specific})!=20 or any(not x.strip() for x in broad+specific):raise ValueError('As 20 keywords devem ser distintas e não vazias')
 if not popular or any(not any(norm(p) in norm(q) for q in broad+specific) for p in popular):raise ValueError('Todas as soluções populares declaradas precisam estar cobertas')
 return {'consultas':[{'keyword':q,'grupo':'ampla' if i<15 else 'especifica','url':meta_url(q,country),'limite_inicial':100} for i,q in enumerate(broad+specific)],'pais':country,'solucoes_populares':popular,'observacao':'100 registros/consulta é lote técnico inicial de teste, não teto metodológico nem garantia de exaustividade. Retomar somente consultas com novos destinos; declarar cobertura.'}

def normalize_ads(items):
 out={};unknown=[];invalid=0
 for a in items:
  if not isinstance(a,dict):invalid+=1;continue
  snap=a.get('snapshot') or {};cards=snap.get('cards') or []
  aid=str(a.get('ad_archive_id') or a.get('adArchiveID') or a.get('ad_id') or a.get('id') or '')
  if not aid:
   unknown.append(a);continue
  urls=[]
  for v in [a.get('landing_url'),a.get('destination_url'),a.get('link_url'),snap.get('link_url'),*[c.get('link_url') for c in cards if isinstance(c,dict)]]:
   if isinstance(v,str) and v.startswith(('http://','https://')) and v not in urls:urls.append(v)
  row={'ad_id':aid,'pagina_id':str(a.get('page_id') or a.get('pageID') or ''),'pagina_nome':a.get('page_name') or a.get('pageName'),'destinos_originais':urls,'dominios':sorted({domain(u) for u in urls}),'ativo':a.get('is_active',a.get('isActive')),'video':bool(snap.get('videos') or a.get('video_url') or any(c.get('video_hd_url') or c.get('video_sd_url') for c in cards if isinstance(c,dict))),'origens':[]}
  origin=a.get('_origem')
  if aid in out:
   prev=out[aid]
   prev['destinos_originais']=list(dict.fromkeys(prev['destinos_originais']+urls));prev['dominios']=sorted(set(prev['dominios']+row['dominios']))
  else:out[aid]=row
  if origin and origin not in out[aid]['origens']:out[aid]['origens'].append(origin)
 return {'anuncios':list(out.values()),'duplicados_removidos':len(items)-len(out)-len(unknown)-invalid,'invalidos':invalid,'sem_id':len(unknown),'sem_destino':sum(not a['destinos_originais'] for a in out.values()),'total_unicos':len(out),'observacao':'Sem ID não deduplicar por texto. País e formato devem estar comprovados pelos filtros da coleta. URL original nunca é substituída pelo domínio.'}

def qualify(eligibility,signals,period,identity_confirmed=False):
 required=['pais_correto','mercado_correto','player_aceito','compra_oculta','e_vsl']
 missing=[k for k in required if type(eligibility.get(k)) is not bool]
 failed=[k for k in required if eligibility.get(k) is False]
 duration=eligibility.get('duracao_segundos')
 if duration is None:missing.append('duracao_segundos')
 elif not isinstance(duration,(int,float)) or not __import__('math').isfinite(duration) or duration<=0:missing.append('duracao_valida')
 elif duration<900:failed.append('mini_vsl')
 accepted={}
 for s in signals:
  kind=s.get('tipo')
  undated_ra=kind=='reclame_aqui' and s.get('periodo') in (None,'sem_periodo_confirmado') and s.get('origem')=='google'
  if kind not in ('anuncios','similarweb','trends','reclame_aqui','usuario') or not s.get('fonte') or (s.get('periodo')!=period and not undated_ra) or s.get('confirmado') is not True:continue
  if s.get('escopo')=='dominio' and not identity_confirmed:continue
  n=s.get('valor')
  if kind in ('anuncios','similarweb','reclame_aqui') and (type(n) not in (int,float) or not math.isfinite(n)):continue
  if kind=='anuncios' and (not isinstance(n,(int,float)) or n<=10):continue
  if kind=='similarweb' and (not isinstance(n,(int,float)) or n<=10000):continue
  if kind=='reclame_aqui' and (eligibility.get('pais')!='BR' or not isinstance(n,int) or n<=3):continue
  accepted[kind]=s
 category='Rejeitado' if failed else 'Pendente' if missing else 'Escalado' if len(accepted)>=2 else 'Potencialmente Escalado' if accepted else 'Sem Performance Confirmada'
 return {'classificacao':category,'periodo':period,'periodo_confirmado_para_todos_sinais':all(x.get('periodo')==period for x in accepted.values()),'sinais_sem_periodo':[k for k,v in accepted.items() if v.get('periodo')!=period],'sinais':list(accepted.values()),'quantidade_sinais':len(accepted),'faltantes':missing,'rejeicoes':failed,'aviso':'Estimativa baseada em sinais, não comprovação de faturamento, lucro ou continuidade entre períodos. Ausência de sinal não significa fracasso.'}

def specialist_queries(name,product='',attribute='',niche='',title=''):
 full=name.strip();first=full.split()[0] if full else ''
 groups=[('nome',[first,full]),('produto',[f'{first} {product}',f'{full} {product}'] if product else []),('atributo',[f'{first} {attribute}',f'{full} {attribute}'] if attribute else []),('nicho',[f'{prefix}{n} {niche}' for prefix in (['',title+' '] if title else ['']) for n in [first,full]] if niche else [])]
 seen=set();out=[]
 for group,terms in groups:
  for term in terms:
   if term.strip() and norm(term) not in seen:out.append({'frente':group,'consulta':term.strip()});seen.add(norm(term))
 return out

def analyze_timeline(rows,window_start,window_end):
 """Candidate detector, explicitly subject to calibration. Keeps partial and missing separate."""
 points=[]
 for row in rows:
  vals=row.get('values') or []
  if not vals:continue
  v=vals[0].get('extracted_value')
  if row.get('partial_data') or row.get('isPartial') or row.get('is_partial') or vals[0].get('is_partial'):continue
  ts=row.get('timestamp')
  try:d=datetime.fromtimestamp(int(ts),timezone.utc).date() if ts else date.fromisoformat(row['date'][:10])
  except (ValueError,KeyError,TypeError):continue
  if type(v) in (int,float) and math.isfinite(v) and v>=0:points.append((d,float(v)))
 points.sort();start=date.fromisoformat(window_start);end=date.fromisoformat(window_end)
 before=[v for d,v in points if d<start];recent=[(d,v) for d,v in points if start<=d<=end]
 if not before or not recent:return {'estado':'dados_insuficientes','sinal_automatico':False,'picos':[]}
 base=median(before);mad=median([abs(v-base) for v in before]);threshold=max(base+3*mad,base*2,1)
 peaks=[{'data':str(d),'indice':v} for d,v in recent if v>threshold]
 return {'estado':'pico_candidato' if peaks else 'sem_pico_detectado','picos':peaks,'base_mediana':base,'limiar_tecnico':threshold,'ultimo_indice':recent[-1][1],'sinal_automatico':False,'calibracao':'Candidato experimental: > max(mediana+3*MAD,2*mediana,1). Exige revisão contextual e calibração; não é regra de escala aprovada. Queda posterior não apaga pico. Zero no Trends não prova ausência absoluta de buscas.'}

def period_bounds(year=None,today=None):
 today=today or date.today()
 return (date(year,1,1),date(year,12,31)) if year else (today-timedelta(days=59),today)

def complaint_record(url,html,start,end,identifiers):
 from bs4 import BeautifulSoup
 import json
 soup=BeautifulSoup(html,'html.parser');dates=[]
 for script in soup.find_all('script',type='application/ld+json'):
  try:obj=json.loads(script.string or script.get_text())
  except ValueError:continue
  def walk(x):
   if isinstance(x,dict):
    if x.get('datePublished'):dates.append(str(x['datePublished'])[:10])
    for v in x.values():walk(v)
   elif isinstance(x,list):
    for v in x:walk(v)
  walk(obj)
 for e in soup.select('meta[property="article:published_time"],meta[itemprop="datePublished"],time[itemprop="datePublished"]'):
  dates.append(str(e.get('content') or e.get('datetime') or '')[:10])
 # Published date from the site's rendered complaint-specific field.
 for e in soup.select('[data-testid="complaint-creation-date"]'):
  m=re.search(r'(\d{2})/(\d{2})/(\d{4})',e.get_text(' ',strip=True))
  if m:dates.append(f'{m[3]}-{m[2]}-{m[1]}')
 for t in soup(['script','style','nav','footer']):t.decompose()
 text=soup.get_text(' ',strip=True);hits=[x for x in identifiers if norm(x) and norm(x) in norm(text)]
 valid=[]
 for d in set(dates):
  try:valid.append(date.fromisoformat(d))
  except ValueError:pass
 published=valid[0] if len(set(valid))==1 else None
 p=urlsplit(url);canonical=urlunsplit((p.scheme,p.netloc,p.path.rstrip('/'),'',''))
 return {'id':hashlib.sha256(canonical.encode()).hexdigest()[:20],'url':url,'data_publicacao':str(published) if published else None,'identificadores_encontrados':hits,'no_periodo':bool(published and start<=published<=end),'estado':'candidato_com_data' if published and hits else 'pendente','texto':text[:16000],'observacao':'Confirmar contexto da reclamação e identidade da oferta. Trecho de resultado Google e data de atualização não substituem data de publicação. Homônimos e duplicatas não contam.'}


def next_queries(rows):
 """Rank real coverage without manufacturing a global exhaustion claim."""
 required=('keyword','coleta_id','estado','destinos_novos','total_retornado','limite_solicitado')
 for r in rows:
  if any(k not in r for k in required):raise ValueError('Cobertura incompleta')
 productive=[r for r in rows if r['destinos_novos']>0 and (r.get('proximo_inicio') is not None or r['total_retornado']>=r['limite_solicitado'])]
 return {'leitura_pendente':[r for r in rows if r.get('proximo_inicio') is not None],'aprofundar':sorted(productive,key=lambda r:r['destinos_novos'],reverse=True),'pendentes':[r for r in rows if r['estado']!='SUCCEEDED'],'restante_estimado':None,'observacao':'Quantidade ainda existente desconhecida. Paginar dataset existente antes de ampliar limite em nova coleta. Consulta sem novos destinos não prova exaustividade do mercado.'}

def count_complaints(records,year=None,today=None):
 start,end=period_bounds(year,today);accepted={};undated={};pending=[]
 for r in records:
  ident=r.get('id');url=r.get('url','')
  if not ident or urlsplit(url).hostname not in ('www.reclameaqui.com.br','reclameaqui.com.br') or r.get('vinculo_confirmado') is not True or not r.get('trecho_vinculo'):
   pending.append(ident);continue
  try:d=date.fromisoformat(r.get('data_publicacao',''))
  except (ValueError,TypeError):
   if r.get('origem')=='google' and r.get('titulo_url_trecho_coerentes') is True and r.get('trecho_de_reclamacoes_relacionadas') is False:undated[ident]=r
   else:pending.append(ident)
   continue
  if start<=d<=end:accepted[ident]=r
 for ident in accepted:undated.pop(ident,None)
 return {'quantidade':len(accepted)+len(undated),'quantidade_no_periodo':len(accepted),'quantidade_sem_periodo':len(undated),'sinal':len(accepted)+len(undated)>=4,'sinal_datado':len(accepted)>=4,'inicio':str(start),'fim':str(end),'ids':list(accepted)+list(undated),'pendentes':pending,'observacao':'Reclame Aqui via Google com vínculo direto pode contar sem data, mas não comprova escala atual/histórica naquele período. Não contar sugestões relacionadas, duplicatas ou totais da empresa. Não datar a reclamação pelo pico do Trends.'}
