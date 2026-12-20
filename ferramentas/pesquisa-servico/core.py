"""O núcleo do programa do DerickAI 2.0.1 (client/core.py), no serviço de pesquisa (Etapas A e B).

Mudanças (lista completa no ORIGEM.md):
- DATA deixa de ser uma pasta fixa: dados() é a pasta da conversa que está chamando (contexto.py). Cada `DATA/...` virou `dados()/...`.
- scope() lê a chamada do contexto, não o ambiente (DEMO_CID, DEMO_PID, DEMO_EID).
- O redigir de chaves nos erros cobre também as chaves novas do serviço.
- O catálogo das skills (Etapa B) lê SKILLS_RAIZ/skills: as 5 skills de pesquisa copiadas para fabrica/skills/ (com o sha256 da cópia e
  precedência sobre a do DerickAI de mesmo id) e, desde as correções de 30/11, as outras skills que o DerickAI serve, copiadas como
  estão (metodo-derickai/skills/), no mesmo caminho e com a mesma regra de escolha da origem.
- Saiu a apresentação de documentos para a tela do DerickAI (public_doc), que nenhuma ferramenta usa.
"""
from pathlib import Path
from contextlib import contextmanager
import os,json,uuid,hashlib,time,re,unicodedata,threading
import portable_lock as fcntl
import sys
sys.path.insert(0,str(Path(__file__).resolve().parent/'connectors/runtime_modules'))
from event_log import EventLogReader,next_sequence
import contexto
ROOT=Path(__file__).resolve().parent
_CONVERSAS=set()
def dados():
 """A pasta DATA do DerickAI, uma por conta e conversa. Na primeira vez, cria o registro da conversa, como o ScaleBrain criava na
 máquina (ensureConversa, src/trilhas.ts): carregar_skill_v2 e atualizar_tarefa gravam nele."""
 p=contexto.dados()
 if p not in _CONVERSAS:
  cid=contexto.atual().execucao;arq=p/'conversations'/f'{cid}.json'
  if not arq.exists():
   from datetime import datetime,timezone
   agora=datetime.now(timezone.utc).isoformat()
   atomic(arq,{'id':cid,'titulo':f'ScaleBrain · {cid}','mensagens':[],'uploads':[],'modo':'vsl','criado_em':agora,'atualizado_em':agora})
  _CONVERSAS.add(p)
 return p
_LOCK=threading.RLock()
def now():
 from datetime import datetime,timezone
 return datetime.now(timezone.utc).isoformat()
def uid():return str(uuid.uuid4())
def slug(s):
 s=unicodedata.normalize('NFKD',str(s)).encode('ascii','ignore').decode().lower()
 return re.sub(r'[^a-z0-9_-]+','-',s).strip('-')[:110] or 'documento'
def safe_part(s):
 if not s or str(s) in ('.','..') or '/' in str(s) or '\\' in str(s):raise ValueError('Identificação inválida')
 return str(s)
def read(p,default=None):
 try:return json.loads(Path(p).read_text(encoding='utf-8'))
 except FileNotFoundError:return default

def atomic(p,value):
 p=Path(p);p.parent.mkdir(parents=True,exist_ok=True);tmp=p.with_name(p.name+'.'+uuid.uuid4().hex+'.tmp')
 with tmp.open('w', encoding='utf-8') as f:
  f.write(value if isinstance(value,str) else json.dumps(value,ensure_ascii=False,indent=2));f.flush();os.fsync(f.fileno())
 # Windows readers/antivirus can temporarily deny replacing an open JSON.
 # Retry this local atomic commit, not the LLM or the paid tool that saved it.
 for attempt in range(6):
  try:os.replace(tmp,p);break
  except PermissionError as exc:
   if getattr(exc,'winerror',None) not in (5,32,33) or attempt==5:raise
   time.sleep(.02*(2**attempt))
@contextmanager
def lock():
 with _LOCK:
  with (dados()/'.lock').open('a', encoding='utf-8') as f:
   fcntl.flock(f,fcntl.LOCK_EX)
   try:yield
   finally:fcntl.flock(f,fcntl.LOCK_UN)
def path(kind,id):return dados()/kind/(safe_part(id)+'.json')
def get(kind,id):return read(path(kind,id))
def put(kind,id,obj):atomic(path(kind,id),obj);return obj
def all_items(kind):return [v for p in (dados()/kind).glob('*.json') if isinstance(v:=read(p),dict) and v.get('id')]
def mutate(kind,id,fn):
 with lock():
  obj=get(kind,id)
  if obj is None:raise ValueError('Registro não encontrado')
  fn(obj);put(kind,id,obj);return obj

def event(eid,t,d=None,**extra):
 if not eid:return
 with lock():
  p=dados()/'executions'/f'{safe_part(eid)}.events.jsonl'
  n=next_sequence(p)
  ev={'seq':n,'tipo':t,'dado':d,'em':now(),**extra}
  with p.open('a', encoding='utf-8') as f:f.write(json.dumps(ev,ensure_ascii=False)+'\n');f.flush();os.fsync(f.fileno())
 return ev

def events(eid):
 p=dados()/'executions'/f'{safe_part(eid)}.events.jsonl'
 return EventLogReader(p).read_pending()

# As skills do método que o serviço serve (listar_skills, carregar_skill_v2, ler_arquivo): as cópias do ScaleBrain em fabrica/skills/,
# montadas com a pasta _comum por skills_do_servico.montar() (no Dockerfile, em /app/skills). No DerickAI eram client/skills/.
SKILLS_RAIZ=Path(os.environ.get('PESQUISA_SKILLS_RAIZ') or ROOT).resolve()

def _hashes_da_copia(skill_file,manifest):
 """O manifest.json veio igual da origem, com o sha256 do texto do DerickAI. A fase 1 da migração mudou de propósito o SKILL.md e
 algumas referências (o pedido da peça ao servidor virou a leitura do arquivo; lista em cada ORIGEM.md da skill). Aqui o sha256 de
 cada arquivo passa a ser o da cópia, para a conferência do pacote (package_contract.verify_files) valer sobre o texto servido."""
 import copy
 m=copy.deepcopy(manifest);base=Path(skill_file).parent
 grupos=[m['procedure']] if isinstance(m.get('procedure'),dict) else []
 for k in ('resources','templates'):
  if isinstance(m.get(k),list):grupos+=[x for x in m[k] if isinstance(x,dict)]
 mudados=[]
 for item in grupos:
  if isinstance(item.get('path'),str) and isinstance(item.get('sha256'),str) and (base/item['path']).is_file():
   atual=hashlib.sha256((base/item['path']).read_bytes()).hexdigest()
   if atual!=item['sha256'].lower():mudados.append(item['path']);item['sha256']=atual
 if mudados:m['_mudados_na_copia']=mudados
 return m

def _da_fabrica():
 """Os ids das skills montadas de fabrica/skills/ (skills_do_servico.montar grava skills/.fabrica.json)."""
 try:return set(json.loads((SKILLS_RAIZ/'skills'/'.fabrica.json').read_text(encoding='utf-8')))
 except (OSError,ValueError):return set()

def catalog():
 from package_contract import metadata
 from connectors.skill_origins import is_personal
 import logging
 out=[];fabrica=_da_fabrica()
 for p in sorted((SKILLS_RAIZ/'skills').rglob('SKILL.md')):
  # Serviço: as skills de fabrica/skills/ ficam em skills/<id>/SKILL.md; as do DerickAI, no caminho de lá (skills/<id>/<versão>/…).
  da_fabrica=len(p.relative_to(SKILLS_RAIZ/'skills').parts)==2 and p.parent.name in fabrica
  try:
   meta,manifest,text=metadata(p)
   if da_fabrica:manifest=_hashes_da_copia(p,manifest)
  except (OSError,ValueError):
   logging.getLogger(__name__).warning('Pacote ignorado por metadados inválidos ou ilegíveis: %s',p.relative_to(SKILLS_RAIZ))
   continue
  id=manifest.get('id') or manifest.get('skill_id') or meta.get('name') or p.parent.name
  original_id=id
  personal=is_personal(p.relative_to(SKILLS_RAIZ).as_posix())
  if personal:id='pessoal-'+hashlib.sha256(p.relative_to(SKILLS_RAIZ).as_posix().encode()).hexdigest()[:24]
  name=meta.get('name') or manifest.get('name') or id
  desc=meta.get('description') or manifest.get('description') or ''
  out.append({'id':id,'id_original':original_id,'nome':name,'name':name,'description':desc,'descricao':desc,'version':str(manifest.get('version') or meta.get('version') or meta.get('metadata',{}).get('versao') or '1.0.0'),'caminho':str(p.relative_to(SKILLS_RAIZ)),'sha256':hashlib.sha256(text.encode()).hexdigest(),'origem':'pessoal' if personal else 'canonica','manifest':manifest,**({'_fabrica':True} if da_fabrica else {})})
 latest={}
 def ver(v):return tuple(int(n) if n.isdigit() else 0 for n in str(v).split('.'))
 out=[item for item in out if not hidden_by_feature(item,ver)]
 for item in out:
  if item['id']=='pesquisar-consolidar-avatar':continue
  # Serviço: a skill de fabrica/skills/ fica no lugar da do DerickAI de mesmo id, qualquer que seja a versão (a posição na lista é a
  # da origem: a do primeiro caminho com esse id).
  if latest.get(item['id'],{}).get('_fabrica'):continue
  if item['id'] not in latest or item.get('_fabrica') or ver(item['version'])>ver(latest[item['id']]['version']):latest[item['id']]=item
 return [{k:v for k,v in s.items() if k!='_fabrica'} for s in latest.values()]

# 1.0.50: new skill versions stay behind per-member features. Each id maps to the highest version the members received in
# 1.0.49 and the feature that releases anything newer; with the feature off, only up to that version is in the catalog, so
# the choice is exactly the 1.0.49 one (contract 5.3, 7 and the final direction). '0' = the members never had the skill.
HIDDEN_BY_FEATURE={'extrair-informacoes-vsl':('1.3.0','dissecacao_nova'),
 'briefing-vsl':('1.2.0','briefing_novo'),'escrita-vsl':('1.2.0','briefing_novo'),
 'nome-chiclete':('1.1.0','skills_alinhadas'),'escrever-anuncios':('1.0.0','skills_alinhadas'),
 'big-offer-vsl':('0','skills_alinhadas'),'close-vsl':('0','skills_alinhadas'),'lead-vsl':('0','skills_alinhadas'),
 'pesquisar-e-consolidar-avatar':('1.4.0','skills_alinhadas'),'conceito-correlacao':('1.1.0','skills_alinhadas'),
 'mecanismo':('1.3.0','skills_alinhadas'),'escrita-marketing-thesis':('1.1.0','skills_alinhadas'),
 'planejar-e-conduzir-pesquisa-vsl':('1.4.0','skills_alinhadas'),'encontrar-qualificar-campanhas':('1.3.0','skills_alinhadas'),
 'revisao-vsl':('1.2.0','skills_alinhadas')}
# 1.0.54: a second step for the same skill. Above the version here, the newer feature is needed as well (with the first one):
# extrair-informacoes-vsl 2.1.0 (the ficha without the 08 appendix) needs dissecacao_nova and ficha_sem_apendice.
HIDDEN_BY_FEATURE_STEP={'extrair-informacoes-vsl':('2.0.0','ficha_sem_apendice')}
# 2.0.0: the research method validated in the lab (mining, scale, the VSL Script and Briefing cards, the avatar, the crossing card)
# is one more step, behind pesquisa_nova (with the features above): above the version here, the research skills need it too.
# ficha-de-cruzamento is new ('0' = the members never had it).
HIDDEN_BY_FEATURE_PESQUISA={'encontrar-qualificar-campanhas':('1.4.0','pesquisa_nova'),'extrair-informacoes-vsl':('2.1.0','pesquisa_nova'),
 'pesquisar-e-consolidar-avatar':('1.5.0','pesquisa_nova'),'planejar-e-conduzir-pesquisa-vsl':('1.5.0','pesquisa_nova'),
 'ficha-de-cruzamento':('0','pesquisa_nova')}
def hidden_by_feature(item,ver):
 if item.get('origem')!='canonica':return False
 rules=[r for r in (HIDDEN_BY_FEATURE.get(item.get('id')),HIDDEN_BY_FEATURE_STEP.get(item.get('id')),
                    HIDDEN_BY_FEATURE_PESQUISA.get(item.get('id'))) if r]
 # The version folder counts too: a package being written may still declare its base version.
 folder=Path(item.get('caminho','')).parent.name
 for rule in rules:
  newer=ver(item.get('version'))>ver(rule[0]) or (re.fullmatch(r'\d+\.\d+\.\d+',folder) and ver(folder)>ver(rule[0]))
  if not newer:continue
  from connectors.recursos import ligado
  if not ligado(rule[1]):return True
 return False

# No ScaleBrain, a conversa do método é a execução da trilha (DEMO_CID); PID e EID ficavam vazios e continuam vazios
# (sem o painel do DerickAI, ninguém lê os eventos da execução).
def scope():
 # (CID, PID, EID). Correções de 30/11 (auditoria, T1): o PID volta a ser vazio, como a máquina do ScaleBrain mandava (DEMO_PID=""):
 # com ele preenchido, o salvar_memoria passava a gravar no escopo "projeto" e o anexar_funil a gerar outro id para o mesmo link. Cada
 # conversa já tem a sua pasta (PESQUISA_DADOS/<conta>/<execução>/), e a execução do trabalho avulso já leva o projeto no nome.
 c=contexto.atual()
 return c.execucao,'',''
class DocumentConflict(ValueError):
 def __init__(self,current):
  super().__init__('O documento mudou; reabra a versão atual antes de salvar')
  self.current=current

def document_revision(d):
 # Older records keep their existing token until the first mutation.
 return (d or {}).get('revision') or (d or {}).get('sha256')

def save_doc(cid,pid,name,text,title='',status='concluido',html=None,*,base_version=None):
 safe_part(cid);folder='chat-'+cid
 name=slug(Path(name).stem)+'.md';key=hashlib.sha256((folder+'/'+name).encode()).hexdigest()[:24]
 digest=hashlib.sha256(text.encode()).hexdigest()
 with lock():
  prev=get('documents',key);p=dados()/'docs'/folder/name
  if base_version is not None and (not prev or document_revision(prev)!=base_version):
   raise DocumentConflict(document_revision(prev))
  if prev and prev['sha256']==digest and all(prev.get(k)==v for k,v in {'titulo':title or name,'status':status,'html':html,'project_id':pid or None}.items()):return prev
  version=(prev or {}).get('version',0)+1
  if p.exists():
   atomic(p.parent/'.versions'/f'{key}-{version-1}.md',p.read_text(encoding='utf-8'))
   if prev:atomic(p.parent/'.versions'/f'{key}-{version-1}.json',prev)
  atomic(p,text)
  d={'id':key,'artifact_id':key,'nome':title or name,'titulo':title or name,'arquivo':name,'nome_arquivo':name,'projeto':folder,'pid':folder,'project_id':pid or None,'conversa_id':cid,'referencia':f'{folder}/{name}','version':version,'versao':version,'sha256':digest,'revision':uuid.uuid4().hex,'status':status,'atualizado_em':now(),'tamanho':len(text.encode()),'html':html}
  put('documents',key,d)
 return d

def save_media_asset(cid,pid,path,title,kind,mime):
 # Reuse the artifact index for discovery and history, but create no text document.
 safe_part(cid);path=Path(path);folder='chat-'+cid
 if path.parent.resolve()!=(dados()/'media').resolve():raise ValueError('Mídia fora do armazenamento local')
 key=hashlib.sha256((folder+'/media/'+path.name).encode()).hexdigest()[:24]
 digest=hashlib.sha256(path.read_bytes()).hexdigest()
 d={'id':key,'artifact_id':key,'nome':title,'titulo':title,'arquivo':path.name,'nome_arquivo':path.name,
    'pid':folder,'projeto':folder,'project_id':pid or None,'conversa_id':cid,
    'version':1,'versao':1,'sha256':digest,'revision':uid(),'status':'concluido','atualizado_em':now(),
    'tipo':kind,'media_url':'/media/'+path.name,'mime':mime,'media_bytes':path.stat().st_size,
    'tamanho':path.stat().st_size,'media_only':True}
 return put('documents',key,d)

class AmbiguousDocument(ValueError):
 pass

def document(pid,name):
 candidates=[d for d in all_items('documents') if d.get('arquivo')==name]
 exact=[d for d in candidates if d.get('pid')==pid]
 matches=exact or [d for d in candidates if d.get('project_id')==pid]
 if len(matches)>1:
  raise AmbiguousDocument('Há mais de um documento com esse nome no projeto. Abra o documento pela conversa de origem.')
 return matches[0] if matches else None

def doc_text(d):
 if d.get('media_only'):return ''
 return (dados()/'docs'/d['pid']/d['arquivo']).read_text(encoding='utf-8')

def document_media(d):
 # Metadata routes must never format document bodies. Only inspect tiny legacy
 # image stubs, with a bounded read independent of untrusted size metadata.
 if d.get('tipo'):return {k:d[k] for k in ('tipo','media_url','mime') if k in d}
 try:
  with (dados()/'docs'/d['pid']/d['arquivo']).open(encoding='utf-8') as source:txt=source.read(16385)
 except OSError:return {}
 if len(txt)>16384:return {}
 match=re.search(r'!\[[^\]\n]{0,1000}\]\((/media/[A-Za-z0-9_.-]+)\)',txt)
 if not match:return {}
 remaining=txt[:match.start()]+txt[match.end():]
 if any(line.strip() and not re.match(r'^#{1,6}\s',line) for line in remaining.splitlines()):return {}
 ext=Path(match[1]).suffix.lower()
 if ext not in ('.png','.jpg','.jpeg','.webp','.gif'):return {}
 return {'tipo':'imagem','media_url':match[1],'mime':{'.jpg':'image/jpeg','.jpeg':'image/jpeg'}.get(ext,'image/'+ext[1:])}


# As chaves que nunca aparecem num erro devolvido ao modelo (as do DerickAI e as do serviço).
CHAVES=('ANTHROPIC_API_KEY','OPENAI_API_KEY','SERPAPI_KEY','SERPAPI_API_KEY','APIFY_TOKEN','TRANSCRIPTAPI_API_KEY','TWELVELABS_API_KEY',
        'OPENROUTER_API_KEY','TYPESAFE_API_KEY','PESQUISA_TOKEN')

def write_tool_result(eid,name,args,fn):
 if eid and (get('executions',eid) or {}).get('validation_stop'):
  raise RuntimeError('Execução interrompida por validação repetida. Não repetir ferramentas nesta execução; trabalho preservado.')
 event(eid,'ferramenta',{'nome':name,'args':args})
 try:result=fn()
 except Exception as exc:
  if eid and getattr(exc,'retry_fingerprint',None) and get('executions',eid):
   from connectors.validation_retry import failure
   state=mutate('executions',eid,lambda j:failure(j,name,args,exc))
   if state.get('validation_stop'):event(eid,'erro',state['validation_stop']['mensagem'])
  detail=str(exc)
  for k in CHAVES:
   if os.getenv(k):detail=detail.replace(os.getenv(k),'[redigido]')
  rid=uid();put('receipts',rid,{'id':rid,'execucao_id':eid,'ferramenta':name,'args':args,'erro':detail,'estado':'falhou','em':now()})
  # 1.0.54 (conferencias_da_dissecacao): o limite do servidor (429) aparece com o motivo, e o modelo recebe a instrução de parar.
  # No serviço, os recursos do DerickAI ficam todos ligados (connectors/recursos.py).
  from connectors import limites
  from connectors.recursos import ligado
  limite=limites.eh_limite(exc) and ligado('conferencias_da_dissecacao')
  event(eid,'trabalho_erro',{'ferramenta':name,'mensagem':detail if limite else 'A ação não foi concluída. Os resultados anteriores foram preservados.'})
  raise RuntimeError(limites.para_o_modelo(detail) if limite else detail) from None
 if eid and (get('executions',eid) or {}).get('validation_retry',{}).get('tool')==name:
  from connectors.validation_retry import success
  mutate('executions',eid,lambda j:success(j,name))
 rid=uid();put('receipts',rid,{'id':rid,'execucao_id':eid,'ferramenta':name,'args':args,'estado':'respondido','em':now()})
 if isinstance(result,dict) and result.get('erro'):event(eid,'andamento',result['erro'])
 if name in ('ver_captura_pesquisa','avancar_quiz_pesquisa','abrir_pagina_pesquisa','atualizar_captura_pesquisa','pesquisar_organico_youtube','minerar_youtube','coletar_comentarios_youtube','coletar_comentarios_organicos','selecionar_comentarios_organicos','buscar_noticias','transcrever_video','salvar_artefato'):
  visible=dict(result) if isinstance(result,dict) else {}
  if name=='transcrever_video':
   visible={k:v for k,v in visible.items() if k not in ('texto','segmentos','documento')}
   visible['resumo']='Áudio transcrito. Organizando texto, falantes, blocos e quadros.' if result.get('completo') else 'Transcrevendo áudio por partes.'
  capture=visible.get('captura')
  if capture:
   import shutil
   source=Path(capture).resolve()
   if source.is_relative_to((dados()/'research-captures').resolve()) and source.is_file():
    digest=hashlib.sha256(str(source.parent).encode()+source.read_bytes()).hexdigest()[:32]
    target=dados()/'media'/('capture-'+digest+'.png')
    if not target.exists():shutil.copyfile(source,target)
    visible['captura_url']='/media/'+target.name
  event(eid,'trabalho_resultado',{'ferramenta':name,'resultado':visible})
 event(eid,'trabalho_fim',{'ferramenta':name,'sucesso':not (isinstance(result,dict) and (result.get('erro') or result.get('error')))})
 if name=='coletar_anuncios_meta':event(eid,'pesquisa_resultado',{'ferramenta':name,'resultado':result})
 return result


def normalize_funnel(f):
 """Normalize observed aliases for the reader; never manufacture analysis or metrics."""
 from repertoire_ads import ordered,coverage
 f['lista_anuncios']=ordered(f.get('lista_anuncios',[]))
 for ad in f['lista_anuncios']:ad['cobertura']=coverage(ad)
 vsl=f.setdefault('vsl',{})
 for key in ('transcricao','blocos','dissecacao'):
  if key in f:vsl[key]=f[key]
  elif key in vsl:f[key]=vsl[key]
 for ad in f.get('lista_anuncios',[]):
  for target,aliases in {
   'page_name':('pageName','nome_pagina','anunciante'),
   'page_profile_picture_url':('pageProfilePictureUrl','page_profile_uri','page_avatar','avatar_url'),
   'texto_primario':('primary_text','primaryText'),
   'ad_library_url':('adArchiveUrl','ad_archive_url','library_url'),
   'destination_url':('link_url','landing_page_url','cta_url'),
  }.items():
   if not ad.get(target):
    for alias in aliases:
     if ad.get(alias):ad[target]=ad[alias];break
  if not ad.get('ad_library_url'):
   meta_id=str(ad.get('ad_archive_id') or ad.get('adArchiveID') or '')
   if meta_id.isdigit():ad['ad_library_url']='https://www.facebook.com/ads/library/?id='+meta_id

  segments=ad.get('fala_segmentos') or ad.get('segmentos') or []
  normalized=[]
  for segment in segments:
   if not isinstance(segment,dict):continue
   item=dict(segment)
   for target,aliases in {'inicio':('start','ini'),'fim':('end',),'texto':('text','fala')}.items():
    if target not in item:
     for alias in aliases:
      if alias in item:item[target]=item[alias];break
   normalized.append(item)
  ad['fala_segmentos']=normalized
  analysis=ad.get('dissecacao')
  if analysis is None:analysis={}
  if isinstance(analysis,dict):
   for key in ('formato','visual_hook','copy_hook','body_introducao','body_explicacao','body_conclusao','cta_introducao','cta_conclusao'):
    if key not in analysis and key in ad:analysis[key]=ad[key]
   if analysis:ad['dissecacao']=analysis
 # Personal records also hold renewable cloud references. Never feed rgmedia:
 # directly to a browser, and never rely on an expiring URL as the identity.
 def cloud_identity(record,keys):
  for key in keys:
   match=re.fullmatch(r'rgmedia:([a-f0-9]{64})',str(record.get(key) or ''))
   if match:record['global_media_id']=match[1];return
 cloud_identity(f,('video','video_url'))
 if not f.get('video') and not f.get('video_url') and vsl.get('links'):
  f['video']=vsl['links'][0];cloud_identity(f,('video',))
 for ad in f.get('lista_anuncios',[]):
  cloud_identity(ad,('video','video_url','media_url'))
  if not ad.get('media_url'):ad['media_url']=ad.get('video') or ad.get('video_url','')
 f['anuncios']=f['total_anuncios']=len(f.get('lista_anuncios',[]))
 return f
