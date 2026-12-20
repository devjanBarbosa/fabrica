"""Stable ad identity and explicit media/analysis coverage for the repertoire."""
import copy,hashlib,json
from urllib.parse import urlparse,parse_qs

def same_media(left,right):
 if not left or not right:return False
 if left==right:return True
 a,b=urlparse(left),urlparse(right)
 return a.hostname is not None and b.hostname is not None and a.hostname.endswith('.fbcdn.net') and b.hostname.endswith('.fbcdn.net') and a.path==b.path

MEDIA_FIELDS=('media_url','video_url','video','arquivo_local','arquivo')
DERIVED_FIELDS=('transcricao','transcricao_markdown','fala_segmentos','segmentos','dissecacao','dissecacao_markdown','ficha_skill06','analise_visual','revisao_visual','cobertura','thumbnail','remote_asset_id','media_provider','hosting_receipt')

def library_id(ad):
 value=ad.get('ad_archive_id') or ad.get('adArchiveID')
 if value:return str(value)
 return str(parse_qs(urlparse(ad.get('ad_library_url','')).query).get('id',[''])[0])

def merge_ads(existing, incoming=()):
 rows=[];by_id={};by_library={}
 for item in list(existing)+list(incoming):
  a=copy.deepcopy(item);lid=library_id(a);aid=str(a.get('id') or '')
  prior=by_library.get(lid) if lid else None
  if prior is None and aid:prior=by_id.get(aid)
  if prior is not None:
   old=rows[prior]
   if lid and library_id(old) and lid!=library_id(old):raise ValueError('ID local pertence a outro anúncio da Biblioteca')
   aliases=set(old.get('ids_anteriores',[]))|set(a.get('ids_anteriores',[]))
   if aid and aid!=old['id']:aliases.add(aid)
   old_source=next((old[k] for k in MEDIA_FIELDS if old.get(k)),None)
   new_source=next((a[k] for k in MEDIA_FIELDS if a.get(k)),None)
   if old_source and new_source and not same_media(old_source,new_source):
    history=old.setdefault('historico_midia',[])
    history.append({k:copy.deepcopy(old[k]) for k in (*MEDIA_FIELDS,*DERIVED_FIELDS) if k in old})
    for key in (*MEDIA_FIELDS,*DERIVED_FIELDS):old.pop(key,None)
   # Empty fields from raw collection must not erase already processed content.
   old.update({k:v for k,v in a.items() if k not in ('id','ids_anteriores') and v not in (None,'',[],{})})
   if new_source:
    # A fresh video alias must not be hidden by a stale higher-priority alias.
    old.update(video=new_source,video_url=new_source,media_url=new_source)
   if aliases:old['ids_anteriores']=sorted(aliases)
   row=old
  else:
   aid=aid or ('meta-'+lid if lid else hashlib.sha256(json.dumps(a,sort_keys=True).encode()).hexdigest()[:14])
   row={**a,'id':aid};prior=len(rows);rows.append(row)
  if lid:row['ad_archive_id']=lid;by_library[lid]=prior
  by_id[row['id']]=prior
  for alias in row.get('ids_anteriores',[]):by_id[alias]=prior
 return rows

def coverage(ad):
 visual=ad.get('analise_visual') or {}
 has_text=bool(ad.get('transcricao') or ad.get('transcricao_markdown'))
 has_sheet=bool(ad.get('dissecacao_markdown') or ad.get('ficha_skill06'))
 video=ad.get('media_url') or ad.get('video_url') or ad.get('video') or ad.get('arquivo_local')
 observed=visual.get('estado')=='concluido' and bool(visual.get('segmentos')) and bool(visual.get('analise_id'))
 pending=[]
 if not video:pending.append('Vídeo pendente')
 if not has_text:pending.append('Transcrição pendente')
 if not has_sheet:pending.append('Ficha pendente')
 if not observed:pending.append('Análise visual pendente')
 if observed and (ad.get('revisao_visual') or {}).get('analise_id')!=visual.get('analise_id'):pending.append('Ficha aguarda integração do visual')
 return {'completo':not pending,'visual_analisado':observed,'pendencias':pending,'estado':'completo' if not pending else 'parcial' if has_sheet or has_text else 'coletado'}

def ordered(ads):
 return sorted(merge_ads(ads),key=lambda a:(not coverage(a)['completo'],not bool(a.get('dissecacao_markdown')),not bool(a.get('transcricao')),not bool(a.get('media_url') or a.get('video'))))

def source_records(receipts,cid,wanted):
 """Read source metadata only from collection receipts in this conversation."""
 found={}
 def walk(obj):
  if isinstance(obj,dict):
   lid=library_id(obj)
   if lid in wanted and isinstance(obj.get('snapshot'),dict):found[lid]=obj;return
   for value in obj.values():walk(value)
  elif isinstance(obj,list):
   for value in obj:walk(value)
 for r in receipts:
  if r.get('conversa_id')!=cid or r.get('ferramenta')!='coletar_anuncios_meta':continue
  obj=r.get('resultado_integral')
  if isinstance(obj,str):
   try:obj=json.loads(obj)
   except ValueError:continue
  walk(obj)
 return found

def source_metadata(raw):
 s=raw.get('snapshot') or {};videos=s.get('videos') or [];v=videos[0] if videos else {}
 return {k:value for k,value in {'page_name':s.get('page_name') or raw.get('page_name'),'page_profile_picture_url':s.get('page_profile_picture_url'),'primary_text':(s.get('body') or {}).get('text'),'texto_primario':(s.get('body') or {}).get('text'),'ad_library_url':raw.get('ad_library_url'),'destination_url':s.get('link_url'),'thumbnail':v.get('video_preview_image_url'),'source_video_hd_url':v.get('video_hd_url'),'source_video_sd_url':v.get('video_sd_url')}.items() if value}


def sanitize_incoming(ads):
 return [{k:v for k,v in a.items() if k not in ('analise_visual','cobertura','revisao_visual','historico_midia')} for a in ads]
