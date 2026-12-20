"""Etapa B do serviço de pesquisa: o repertório. Mesmos nomes, descrições e parâmetros das ferramentas do DerickAI 2.0.1, gravando e lendo
o repertório do ScaleBrain da conta (src/repertorio.ts, o mesmo de ver_repertorio, ler_repertorio e salvar_no_repertorio), pelo central.

Decisão de Derick (30/11): usar o repertório do ScaleBrain; trazer do repertório global do DerickAI só as transcrições das VSLs e os
anúncios, depois.

No DerickAI havia dois repertórios:
- o pessoal: o funil em client/data/funnels/<id>.json, no computador, com uma cópia na "nuvem privada" da conta
  (connectors/private_repertoire.py: enqueue, list_personal, read_personal);
- o global: uma API à parte (connectors/global_repertoire.py), com a mídia no Stream.
Aqui o pessoal é o repertório do ScaleBrain da conta. O funil continua gravado como na origem em dados()/funnels/<id>.json (a conversa)
e vai para o repertório em <nicho>/<produto>/vsl/<id do funil>/:
  funil.json        o registro inteiro do funil, como o DerickAI guardava (a "cópia na nuvem privada" da origem)
  transcricao.md    a transcrição aprovada (transcricao_markdown)
  ficha.md          a dissecação (dissecacao_markdown)
  fonte.md          o link, o nome, o país, o nicho e de onde veio
Os outros Brains leem esses arquivos com ver_repertorio e ler_repertorio. Na leitura, entram também as VSLs que o ScaleBrain guardou
por conta própria (salvar_no_repertorio, peça vsl): o id delas é o caminho do item (nicho/produto/vsl/item), e o funil é montado com
os arquivos (transcricao.md ou script.md, ficha.md, fonte.md).

Sem equivalente no ScaleBrain, as ferramentas respondem que não está disponível: o repertório global (publicar_funil_global,
consultar_publicacao_global, funil "g-…") e o catálogo de anúncios do DerickAI (buscar_catalogo_anuncios, detalhar_item_catalogo).
analisar_anuncio_repertorio, que pedia a análise ao Twelve Labs, vai pelo caminho novo da Etapa B (os quadros do vídeo, como o
beat-video).

O serviço fala com o central por PESQUISA_CENTRAL_URL (o endereço interno do central), com o PESQUISA_TOKEN e a conta em cabeçalho:
POST /api/pesquisa/repertorio {op: listar | ler | salvar}.
"""
import copy
import os
import re

import httpx

import contexto
from core import *
from local_tools import mcp, logged, _cid, _pid, _eid, recurso_ligado, algum_recurso
from ferramentas_base import media_path

PECA = 'vsl'
ARQUIVOS_DO_FUNIL = ('funil.json', 'transcricao.md', 'ficha.md', 'fonte.md')

# ------------------------------------------------------------------ o repertório do ScaleBrain, pelo central

def _central(op, **corpo):
 base=os.environ.get('PESQUISA_CENTRAL_URL','').strip().rstrip('/')
 if not base:raise ValueError('O repertório do ScaleBrain não está ligado no serviço de pesquisa (falta PESQUISA_CENTRAL_URL).')
 c=contexto.atual()
 cab={'authorization':'Bearer '+os.environ.get('PESQUISA_TOKEN',''),'x-scalebrain-conta':c.conta,**({'x-scalebrain-brain':c.brain} if c.brain else {})}
 try:r=httpx.post(base+'/api/pesquisa/repertorio',json={'op':op,**corpo},headers=cab,timeout=60)
 except httpx.RequestError as exc:raise ValueError(f'O repertório do ScaleBrain não respondeu ({type(exc).__name__}).') from None
 try:dado=r.json()
 except ValueError:dado={}
 if r.status_code>=400:raise ValueError('Repertório do ScaleBrain: '+str((dado or {}).get('erro') or f'HTTP {r.status_code}'))
 return dado

def _itens_vsl():
 """Os itens da peça vsl do repertório da conta: {base do item: {arquivo: metadados}}."""
 itens={}
 for a in _central('listar',prefixo='',peca=PECA).get('arquivos',[]):
  itens.setdefault(f"{a['nicho']}/{a['produto']}/{a['peca']}/{a['item']}",{})[a['arquivo']]=a
 return itens

def _ler(caminhos):
 out={}
 for i in range(0,len(caminhos),200):
  for a in _central('ler',caminhos=caminhos[i:i+200]).get('arquivos',[]):out[a['caminho']]=a
 return out

def _funil_do_item(base,arquivos,conteudo):
 """O funil de um item do repertório: o funil.json do anexar_funil ou, numa VSL guardada pelo ScaleBrain, montado dos arquivos."""
 if 'funil.json' in arquivos and base+'/funil.json' in conteudo:
  try:
   f=json.loads(conteudo[base+'/funil.json']['conteudo'])
   if isinstance(f,dict) and f.get('id'):return {**f,'repertorio_scalebrain':base}
  except ValueError:pass
 nicho,produto,_,item=base.split('/')
 texto=lambda n:(conteudo.get(base+'/'+n) or {}).get('conteudo') or ''
 transcricao=texto('transcricao.md') or texto('script.md');ficha=texto('ficha.md')
 fonte=texto('fonte.md');url=next(iter(re.findall(r'https?://[^\s)>\]]+',fonte)),'')
 atualizado=max((a.get('atualizado_em') or 0) for a in arquivos.values()) if arquivos else 0
 f={'id':base,'nome':item,'titulo':item,'nicho':nicho,'produto':produto,'pais':'','url':url,'url_pagina':url,'tipo':'funis','origem':'pessoal',
    'escopo_indexacao':'pessoal','lista_anuncios':[],'vsl':{},'repertorio_scalebrain':base,'arquivos_no_repertorio':sorted(arquivos),
    'atualizado_em':_quando(atualizado),
    'indexacao_completa':bool((transcricao or 'transcricao.md' in arquivos or 'script.md' in arquivos) and (ficha or 'ficha.md' in arquivos))}
 if transcricao:f['transcricao_markdown']=transcricao;f['transcricao']=transcricao
 if ficha:f['dissecacao_markdown']=ficha
 if fonte:f['fonte']=fonte
 return f

def _quando(ms):
 from datetime import datetime,timezone
 return datetime.fromtimestamp((ms or 0)/1000,timezone.utc).isoformat() if ms else ''

def _do_repertorio(fid):
 """O funil pelo id: o do anexar_funil (o item com o id) ou o caminho de um item da peça vsl."""
 itens=_itens_vsl()
 if '/' in fid:
  base=fid.strip('/')
  if base not in itens:return None
 else:
  base=next((b for b in itens if b.rsplit('/',1)[1]==slug(fid)),None)
  if not base:return None
 arquivos=itens[base]
 textos=[base+'/'+n for n,a in arquivos.items() if not a.get('binario')]
 return _funil_do_item(base,arquivos,_ler(textos))

def list_personal():
 """No DerickAI (private_repertoire.list_personal): os funis do computador e os da nuvem privada. Aqui: os desta conversa e os do
 repertório da conta."""
 local={f['id']:f for f in all_items('funnels')}
 itens=_itens_vsl()
 # O funil.json do anexar_funil; nas VSLs guardadas pelo ScaleBrain, os textos que montam o funil (a busca da origem olha o texto todo).
 caminhos=[b+'/funil.json' if 'funil.json' in arqs else b+'/'+n for b,arqs in itens.items() for n in (['funil.json'] if 'funil.json' in arqs else ('transcricao.md','script.md','ficha.md','fonte.md')) if n in arqs]
 conteudo=_ler(sorted(set(caminhos)))
 for base,arquivos in itens.items():
  f=_funil_do_item(base,arquivos,conteudo)
  if f['id'] not in local:local[f['id']]=f
 return [normalize_funnel(copy.deepcopy(f)) for f in local.values()]

def read_personal(fid):
 f=get('funnels',safe_part(fid)) if '/' not in fid else None
 if f:return normalize_funnel(copy.deepcopy(f))
 f=_do_repertorio(fid)
 return normalize_funnel(copy.deepcopy(f)) if f else None

def _funil_local_ou_do_repertorio(fid):
 """O registro do funil para gravar (anexar_funil, indexar_anuncios, corrigir_transcricao): o desta conversa ou, se o funil foi
 salvo noutra execução, a cópia do repertório, que passa a valer nesta conversa (no DerickAI, o computador tinha um só)."""
 f=get('funnels',safe_part(fid)) if '/' not in fid else None
 if f:return f
 f=_do_repertorio(fid)
 if f and '/' not in fid:
  f={k:v for k,v in f.items() if k!='repertorio_scalebrain'}
  put('funnels',fid,f)
 return f

def _sincronizar(f):
 """No DerickAI: private_repertoire.enqueue(f), a cópia na nuvem privada, assíncrona (consultar_sincronizacao_pessoal acompanhava).
 Aqui: o funil vai para o repertório da conta na hora, e o recibo fica com o mesmo tipo (private-outbox) e o estado final."""
 base=f.get('repertorio_scalebrain') or next((b for b in _itens_vsl() if b.rsplit('/',1)[1]==slug(f['id'])),None)
 if not base:base=f"{slug(f.get('nicho') or 'sem-nicho')}/{slug(f.get('nome') or f['id'])}/{PECA}/{slug(f['id'])}"
 snapshot={k:v for k,v in f.items() if k!='repertorio_scalebrain'}
 digest=hashlib.sha256(json.dumps(snapshot,sort_keys=True,ensure_ascii=False).encode()).hexdigest()
 jid='private-outbox-'+hashlib.sha256((f['id']+digest).encode()).hexdigest()[:24]
 existente=get('receipts',jid)
 if existente and existente.get('estado')=='concluido':return {k:existente[k] for k in ('id','estado','resultado') if k in existente}
 fonte='\n'.join([f"# {f.get('nome') or f['id']}",'',f"- Link: {f.get('url') or '—'}",f"- País: {f.get('pais') or '—'}",f"- Nicho: {f.get('nicho') or '—'}",
                  f"- Funil {f['id']}, salvo pelo anexar_funil (serviço de pesquisa) em {now()}, na execução {_cid()}."])
 arquivos=[('funil.json',json.dumps(snapshot,ensure_ascii=False,indent=1)),('fonte.md',fonte)]
 if f.get('transcricao_markdown'):arquivos.append(('transcricao.md',f['transcricao_markdown']))
 if f.get('dissecacao_markdown'):arquivos.append(('ficha.md',f['dissecacao_markdown']))
 # Do ScaleBrain (Derick, 30/11, plano da trilha de anúncios de VSL, pergunta 2): cada anúncio transcrito ou dissecado vira um item legível
 # da peça "ads" do repertório, ao lado da VSL do funil (<nicho>/<produto>/ads/<id do anúncio>/): fonte.md, transcricao.md e ficha.md.
 # O vídeo não vai para o repertório. O registro inteiro continua no funil.json.
 arquivos_ads=[]
 nicho_base,produto_base=base.split('/')[0],base.split('/')[1]
 for ad in snapshot.get('lista_anuncios') or []:
  if not isinstance(ad,dict) or not (ad.get('transcricao') or ad.get('dissecacao_markdown')):continue
  item=slug(str(ad.get('ad_archive_id') or ad.get('id') or ''))
  if not item:continue
  pasta=f'{nicho_base}/{produto_base}/ads/{item}'
  linhas=[f"# Anúncio {ad.get('ad_archive_id') or ad.get('id')}",'',f"- Anunciante: {ad.get('page_name') or '—'}",f"- Biblioteca de anúncios: {ad.get('ad_library_url') or '—'}",
          f"- Destino: {ad.get('destination_url') or '—'}",f"- Funil: {f.get('nome') or f['id']} ({base})"]
  if ad.get('primary_text'):linhas+=['','## Texto do feed (metadado; não é a fala)','',str(ad['primary_text'])]
  arquivos_ads.append((f'{pasta}/fonte.md','\n'.join(linhas)+'\n',ad.get('ad_library_url')))
  if ad.get('transcricao'):arquivos_ads.append((f'{pasta}/transcricao.md',str(ad['transcricao']),ad.get('ad_library_url')))
  if ad.get('dissecacao_markdown'):arquivos_ads.append((f'{pasta}/ficha.md',str(ad['dissecacao_markdown']),ad.get('ad_library_url')))
 job={'id':jid,'tipo':'private-outbox','local_id':f['id'],'conversa_id':_cid(),'destino':'repertório do ScaleBrain','caminho':base,'em':now()}
 try:
  feitos=[_central('salvar',caminho=f'{base}/{nome}',texto=texto,fonte=(f.get('url') or None)) for nome,texto in arquivos]
  feitos+=[_central('salvar',caminho=c,texto=texto,fonte=(fonte or None)) for c,texto,fonte in arquivos_ads]
  job.update(estado='concluido',resultado={'caminho':base,'arquivos':[n for n,_ in arquivos],**({'anuncios':[c for c,_,_ in arquivos_ads]} if arquivos_ads else {}),'mensagens':[x.get('texto') for x in feitos]})
 except ValueError as exc:
  job.update(estado='pendente',erro=str(exc)[:400])
 put('receipts',jid,job)
 return {k:job[k] for k in ('id','estado','resultado','erro') if k in job}

GLOBAL_FORA=('O repertório global do DerickAI não está no ScaleBrain: o funil fica no repertório da conta (ver_repertorio). '
             'Trazer do global as transcrições das VSLs e os anúncios é uma decisão para depois (Derick, 30/11).')
# Correções de 30/11: na máquina do ScaleBrain, rg.enabled() era verdadeiro (há o founders.json e não há o global-repertoire.json), e a
# busca sem escopo ia ao repertório global do DerickAI. Ele não veio (decisão de Derick: depois, só as transcrições e os anúncios); a
# busca sem escopo vai ao pessoal (o repertório do ScaleBrain da conta) e a resposta diz isso, para ninguém ler "nada achado" como
# "não existe no global".
GLOBAL_AINDA_NAO=('Esta busca foi só no repertório pessoal (o repertório do ScaleBrain desta conta). O repertório global do DerickAI, '
                  'onde a busca sem escopo ia antes, ainda não está disponível no ScaleBrain: o que não aparecer aqui pode existir lá. '
                  'Não diga ao usuário que algo não existe no repertório só por não estar nesta lista.')
CATALOGO_FORA=('O catálogo de anúncios do DerickAI não está no ScaleBrain. Para minerar anúncios, use coletar_anuncios_lote ou '
               'coletar_anuncios_meta (biblioteca da Meta); para o que já foi minerado, consultar_repertorio.')

# ------------------------------------------------------------------ as ferramentas (corpo da origem; as trocas estão nos comentários)

@mcp.tool()
def ler_do_repertorio(funil_id:str,anuncio_id:str='')->dict:
 """Recupera um funil ou anúncio pelo vínculo explícito, com texto e mídia originais já salvos."""
 if funil_id.startswith('g-'):
  # No DerickAI: global_repertoire.overview(funil_id, anuncio_id).
  return {'erro':GLOBAL_FORA}
 else:
  f=read_personal(funil_id)
 if not f:return {'erro':'Funil não encontrado no repertório solicitado'}
 if anuncio_id:return next((a for a in f.get('lista_anuncios',[]) if a['id']==anuncio_id or str(a.get('ad_archive_id',''))==anuncio_id or anuncio_id in a.get('ids_anteriores',[])),{'erro':'Anúncio não encontrado neste funil'})
 if algum_recurso('dissecacao_nova','briefing_novo','skills_alinhadas','ferramentas_por_skill'):return _funil_com_indice(funil_id,f)
 return f

SECAO_GRANDE=4000  # acima disso, o texto da transcrição ou da dissecação sai do funil e fica para ler_secao_repertorio

def _texto_da_secao(f,secao):
 """O mesmo texto que ler_secao_repertorio lê (pessoal)."""
 text=f.get(secao+'_markdown') or f.get(secao,'')
 return text if isinstance(text,str) else json.dumps(text,ensure_ascii=False)

def _funil_com_indice(funil_id,f):
 """Q04 (1.0.50): o funil sem os textos grandes, que o anexar_funil repete (a transcrição três vezes, a dissecação duas). No lugar
 de cada um, o tamanho e a seção; em secoes, o índice dos títulos de cada seção com a posição, para ler com ler_secao_repertorio."""
 def enxugar(valor,caminho):
  if isinstance(valor,dict):return {k:enxugar(v,caminho+(str(k),)) for k,v in valor.items()}
  if isinstance(valor,list):return [enxugar(v,caminho) for v in valor]
  if isinstance(valor,str) and len(valor)>SECAO_GRANDE:
   secao=next((n for n in ('transcricao','dissecacao') if any(n in c for c in caminho)),None)
   if secao:return {'omitido':True,'chars':len(valor),'ler_com':f"ler_secao_repertorio('{funil_id}', secao='{secao}')"}
  return valor
 saida=enxugar({k:v for k,v in f.items() if k!='lista_anuncios'},())
 saida['lista_anuncios']=f.get('lista_anuncios',[])
 secoes={}
 for secao in ('transcricao','dissecacao'):
  texto=_texto_da_secao(f,secao)
  if not texto:continue
  titulos,pos=[],0
  for linha in texto.split('\n'):
   if re.match(r'^#{1,3}\s+\S',linha) and len(titulos)<200:titulos.append({'titulo':linha.strip()[:160],'inicio':pos})
   pos+=len(linha)+1
  secoes[secao]={'chars_total':len(texto),'ferramenta':'ler_secao_repertorio','titulos':titulos}
 saida['secoes']=secoes
 saida['continuar']=("Isto é o funil com o índice das seções. Leia o texto com ler_secao_repertorio(funil_id, secao='transcricao' ou "
                     "'dissecacao', inicio=<inicio do título>), em partes de até 45 mil caracteres; siga proximo até o fim do que precisar.")
 return saida

def _canonical_input(cid,ref):
 """media_hosting.canonical_input: a identidade estável de uma mídia hospedada no Stream. Sem o Stream, nenhum recibo casa e a
 referência volta igual (o mesmo laço da origem)."""
 for r in all_items('receipts'):
  if r.get('conversa_id')==cid and r.get('fonte')=='Stream hosting' and ref in (r.get('media_ref'),r.get('media_url'),r.get('origem')):
   return r['media_ref']
 return ref

def _transcricao_aprovada(transcript,conversas,existing):
 """repertory_transcript.approved_transcript(DATA, …). No DerickAI, DATA tinha as transcrições de todas as conversas; aqui cada
 conversa tem a pasta dela: confere a desta e a da conversa de origem do funil."""
 from repertory_transcript import approved_transcript
 try:return approved_transcript(dados(),transcript,conversas,existing)
 except ValueError:
  outra=existing.get('conversa_id') if existing else None
  pasta=contexto.pasta_da_conta()/outra if outra and outra!=_cid() and contexto.ID_OK.match(str(outra)) else None
  if pasta and pasta.is_dir():return approved_transcript(pasta,transcript,conversas,existing)
  raise

@mcp.tool()
def anexar_funil(nome:str,url:str='',nicho:str='',pais:str='BR',video:str='',transcricao:str='',blocos:list[dict]|None=None,anuncios:list[dict]|None=None,funil_id:str='',dissecacao:dict|None=None,transcricao_markdown:str='',dissecacao_markdown:str='',captura_pagina:str='',fontes_documentos:list[dict]|None=None,transcricao_documento_id:str='',dissecacao_documento_id:str='',escopo:str='')->dict:
 """Salva o funil indexado. Mídia e fichas indexadas são sincronizadas na nuvem privada da conta. Pergunte Pessoal ou Global ao final se o usuário ainda não escolheu. Sem escolha explícita, mantenha pessoal; nunca publique automaticamente. Registros existentes mantêm a escolha anterior. Publicação global só se conclui após confirmar mídias e catálogo. blocos=[{titulo,texto,inicio,fim}]; anuncios=[{id,titulo,primary_text,video,transcricao,segmentos,thumbnail}]. URLs completas, sem remover slug. Pode atualizar o mesmo funil. transcricao_markdown guarda a ÍNTEGRA por blocos e falantes, nunca um resumo ou ponteiro; dissecacao_markdown guarda a ficha completa. transcricao_documento_id e dissecacao_documento_id copiam o Markdown integral de documentos salvos na conversa atual ou de origem do funil; preferir o ID retornado por finalizar_ficha_transcricao_vsl, nunca o rascunho de transcrever_video. O mapa de navegação é copiado automaticamente da ficha validada; texto bruto é recusado. Verificar indexacao_completa e resolver pendencias antes de declarar a indexação concluída. fontes_documentos preserva IDs/versões/variante. captura_pagina aceita captura local retornada pela pesquisa; sem capa tenta capturar a URL real. Anúncios preservam page_name, page_profile_picture_url, ad_archive_id, ad_library_url, primary_text, destination_url, video, transcricao, fala_segmentos (texto,visual,texto_tela), dissecacao_markdown e dissecacao (ficha estruturada da Skill06). Texto principal não é fala transcrita."""
 def run():
  CID,PID,EID,DATA=_cid(),_pid(),_eid(),dados()
  if escopo not in ('','global','pessoal'):raise ValueError('Escopo inválido')
  # No DerickAI: escopo global com o global desligado era 'Repertório global ainda não está ativo'. No ScaleBrain ele não existe.
  if escopo=='global':raise ValueError('Repertório global ainda não está ativo. '+GLOBAL_FORA)
  fid=funil_id or hashlib.sha256((PID+'|'+(url or nome)).encode()).hexdigest()[:20]
  if fid.startswith('g-'):raise ValueError(GLOBAL_FORA)
  safe_part(fid)
  transcript=transcricao_markdown or transcricao;analysis=dissecacao_markdown;refs=list(fontes_documentos or [])
  # No DerickAI: get('funnels',fid), o funil do computador. Aqui: o desta conversa ou a cópia do repertório da conta.
  existing=_funil_local_ou_do_repertorio(fid) or {}
  publication_scope=escopo or existing.get('escopo_indexacao') or 'pessoal'
  for kind,artifact_id in [('transcricao',transcricao_documento_id),('dissecacao',dissecacao_documento_id)]:
   if not artifact_id:continue
   d=get('documents',artifact_id)
   if not d or d.get('conversa_id') not in {CID,existing.get('conversa_id')}:raise ValueError('Documento precisa pertencer à conversa atual ou à origem deste funil')
   content=doc_text(d)
   if kind=='transcricao':transcript=content
   else:analysis=content
   refs.append({'tipo':kind,'artifact_id':d['id'],'sha256':d['sha256'],'versao':d['version']})
  approved=None
  effective_video=video or existing.get('video') or existing.get('video_url','')
  if transcript:
   approved=_transcricao_aprovada(transcript,{CID,existing.get('conversa_id')},existing)
  elif blocos is not None:
   raise ValueError('Os blocos são derivados da transcrição finalizada; envie transcricao_documento_id para atualizar o mapa sem perder a fala integral')
  if video and not transcript and existing.get('transcricao_markdown'):
   try:approved=_transcricao_aprovada(existing['transcricao_markdown'],{CID,existing.get('conversa_id')},existing)
   except ValueError:pass
   if video and video not in {existing.get('video'),existing.get('video_url')} and not approved:raise ValueError('Ao trocar o vídeo, finalize a transcrição da nova variante')
  avisos=[]
  if approved and approved.get('video'):
   source_ref=_canonical_input(CID,approved['video'])
   # 1.0.54 (ficha_sem_apendice): o vídeo desta VSL é o da transcrição aprovada. O video passado só conta se apontar para
   # OUTRO vídeo que o app conhece; um apelido da mesma mídia (rgmedia, hospedagem, URL de origem ou de reprodução, id do
   # preparo) é ignorado com aviso, em vez de recusado (na 1.0.51, 6 tentativas e ~3 min).
   mesma_midia=recurso_ligado('ficha_sem_apendice')
   if source_ref.startswith(('https://','rgmedia:')):
    if effective_video and _canonical_input(CID,effective_video)!=source_ref:
     outro=_canonical_input(CID,effective_video)
     if not mesma_midia or outro.startswith('rgmedia:'):raise ValueError('A transcrição pertence a outra variante de vídeo'+(f'. Omita video: o vídeo desta transcrição é {source_ref}.' if mesma_midia else ''))
     avisos.append(f'video ignorado ({str(video)[:80]}): o vídeo do funil é o da transcrição aprovada, {source_ref}.')
    effective_video=source_ref
   else:
    source_video=media_path(source_ref)
    if effective_video:
     try:passado=media_path(effective_video)
     except ValueError:
      if not mesma_midia:raise
      passado=None
      avisos.append(f"video ignorado ({str(video)[:80]}): o vídeo do funil é o da transcrição aprovada, /media/{source_video.name}.")
     if passado is not None and passado!=source_video:
      raise ValueError('A transcrição pertence a outra variante de vídeo; finalize a fonte correspondente antes de indexar'
                       +(f'. Para esta transcrição, omita video ou passe video="/media/{source_video.name}".' if mesma_midia else ''))
    effective_video='/media/'+source_video.name
  cover='';cover_warning=''
  page_url=url or existing.get('url') or existing.get('url_pagina','')
  if captura_pagina or (page_url.startswith(('https://','http://')) and (not existing.get('captura_pagina') or (url and url!=existing.get('url')))):
   try:
    capture=captura_pagina
    if not capture:
     # A capa é uma captura da página no navegador da pesquisa (research_browser, no serviço desde a Etapa C). Se o navegador falha,
     # a captura fica pendente, com o aviso, como no DerickAI.
     from repertory_transcript import capture_cover
     capture=capture_cover(DATA,safe_part(CID),page_url)
    source=Path(capture).resolve()
    if not source.is_relative_to((DATA/'research-captures'/safe_part(CID)).resolve()) or not source.is_file():raise ValueError('Captura deve pertencer à pesquisa desta conversa')
    import shutil
    target=DATA/'media'/('funnel-'+hashlib.sha256(source.read_bytes()).hexdigest()[:24]+'.png')
    shutil.copyfile(source,target);cover='/media/'+target.name
   except Exception as exc:
    cover_warning='Captura da página pendente: '+str(exc)[:200]+'; o conteúdo foi preservado. Tente abrir_pagina_pesquisa e depois anexar_funil com captura_pagina.'
  with lock():
   f=get('funnels',fid) or {'id':fid,'lista_anuncios':[],'vsl':{},'conversa_id':CID,'project_id':PID,'tipo':'funis','origem':'pessoal'}
   f.update(nome=nome,titulo=nome,pais=pais,nicho=nicho,url=url or f.get('url',''),url_pagina=url or f.get('url',''),atualizado_em=now())
   if cover_warning and url and url!=existing.get('url'):
    for key in ('thumbnail','captura_pagina','captura_url_origem'):f.pop(key,None)
   if cover:f['thumbnail']=cover;f['captura_pagina']=cover;f['captura_url_origem']=url or f.get('url','')
   if transcript:f['transcricao_markdown']=transcript;f['transcricao']=transcript;f['vsl']['transcricao']=transcript
   if analysis:
    f['dissecacao_markdown']=analysis
    if dissecacao is None:f['dissecacao']={'markdown':analysis};f['vsl']['dissecacao']=f['dissecacao']
   if refs:
    # Uma fonte sem 'tipo' (como o modelo costuma enviar) quebrava com KeyError 'tipo'; a chave cai para o id do documento.
    def _chave_fonte(r):return str(r.get('tipo') or r.get('documento_id') or r.get('artifact_id') or json.dumps(r,ensure_ascii=False,sort_keys=True))
    fontes={_chave_fonte(r):r for r in f.get('fontes_documentos',[]) if isinstance(r,dict)};fontes.update({_chave_fonte(r):r for r in refs if isinstance(r,dict)})
    f['fontes_documentos']=list(fontes.values())
   if effective_video:f['video']=effective_video;f['video_url']=effective_video;f['vsl']['links']=[effective_video]
   if approved:
    f['blocos']=approved['blocos'];f['vsl']['blocos']=approved['blocos']
    f['transcricao_padrao']=approved.get('padrao','legado-aprovado')
   if cover_warning:f['aviso_capa']=cover_warning
   elif cover:f.pop('aviso_capa',None)
   f['pendencias']=([f.get('aviso_capa') or 'Captura da página pendente'] if not f.get('captura_pagina') or cover_warning else [])
   if not f.get('transcricao_markdown') or not f.get('blocos') or not f.get('transcricao_padrao'):f['pendencias'].append('Transcrição organizada pendente')
   f['indexacao_completa']=not f['pendencias']
   if anuncios is not None:
    from repertoire_ads import merge_ads,library_id,source_records,source_metadata,sanitize_incoming,same_media
    # Visual receipts are produced by the server, never asserted by a model payload.
    safe_ads=sanitize_incoming(anuncios)
    receipts=all_items('receipts')
    sources=source_records(receipts,CID,{library_id(a) for a in safe_ads})
    safe_ads=[{**a,**source_metadata(sources[library_id(a)])} if library_id(a) in sources else a for a in safe_ads]
    # No DerickAI, o anúncio hospedado no Twelve Labs ganhava a mídia hospedada. O Twelve Labs saiu: nenhum recibo casa, e o
    # anúncio fica com a mídia que veio (o mesmo laço da origem).
    for a in safe_ads:
     source=a.get('media_url') or a.get('video_url') or a.get('video')
     hosted=next((r for r in receipts if r.get('conversa_id')==CID and r.get('fonte')=='Twelve Labs hosting' and r.get('estado')=='concluido' and any(same_media(source,u) for u in (r.get('origem'),r.get('media_url')))),None)
     # Compare the confirmed hosted identity before invalidating old analyses.
     if hosted:a.update(video=hosted['media_url'],video_url=hosted['media_url'],media_url=hosted['media_url'],media_provider='twelvelabs',remote_asset_id=hosted['asset_id'],hosting_receipt=hosted['id'])
    combined=merge_ads(f['lista_anuncios'],safe_ads)
    for i,a in enumerate(combined):
     incoming=next((x for x in safe_ads if (library_id(x) and library_id(x)==library_id(a)) or x.get('id')==a['id']),None)
     prior=next((x for x in f['lista_anuncios'] if (library_id(a) and library_id(x)==library_id(a)) or x.get('id')==a['id']),{})
     visual=a.get('analise_visual') or {}
     if incoming and incoming.get('dissecacao_markdown') and incoming['dissecacao_markdown']!=prior.get('dissecacao_markdown') and visual.get('estado')=='concluido':
      a['revisao_visual']={'analise_id':visual['analise_id'],'em':now(),'tipo':'ficha_atualizada_apos_retorno_visual'};visual['copy_anterior']=False
     a['titulo']=a.get('titulo') or f'Anúncio #{i+1}'
     if a.get('video'):
      if a['video'].startswith(('https://','http://')):
       a['media_url']=a['video'];a['video_url']=a['video'];a.pop('arquivo_local',None);a.pop('arquivo',None)
      else:a['arquivo_local']=a['video'];a['arquivo']=a['video']
     primary=next((a[k] for k in ('primary_text','texto_primario','primaryText') if a.get(k) is not None),None)
     if primary is not None:a['primary_text']=primary;a['texto_primario']=primary
     a['fala_segmentos']=a.get('fala_segmentos') or a.get('segmentos',[])
     a['funil_id']=fid
     source=a.get('media_url') or a.get('video_url') or a.get('video')
     hosted=next((r for r in receipts if r.get('conversa_id')==CID and r.get('fonte')=='Twelve Labs hosting' and r.get('estado')=='concluido' and any(same_media(source,u) for u in (r.get('origem'),r.get('media_url')))),None)
     if hosted:a.update(video=hosted['media_url'],video_url=hosted['media_url'],media_url=hosted['media_url'],media_provider='twelvelabs',remote_asset_id=hosted['asset_id'],hosting_receipt=hosted['id'])
    f['lista_anuncios']=combined
   if dissecacao is not None:f['dissecacao']=dissecacao;f['vsl']['dissecacao']=dissecacao
   f=normalize_funnel(f)
   f['escopo_indexacao']=publication_scope
   f['anuncios']=len(f['lista_anuncios']);f['total_anuncios']=len(f['lista_anuncios']);put('funnels',fid,f)
  event(EID,'andamento',('Funil salvo com pendências: ' if f['pendencias'] else 'Funil salvo no repertório: ')+nome)
  # No DerickAI: private_repertoire.enqueue(f) (a nuvem privada) e, no escopo global, global_repertoire.enqueue(f).
  f={**f,'sincronizacao_privada':_sincronizar({**f,**({'repertorio_scalebrain':existing['repertorio_scalebrain']} if existing.get('repertorio_scalebrain') else {})}),'escolha_repertorio_pendente':not escopo and not existing.get('escopo_indexacao'),**({'avisos':avisos} if avisos else {})}
  return f
 return logged('anexar_funil',{'nome_arquivo':nome},run)

@mcp.tool()
def consultar_repertorio(consulta:str='',pais:str='',nicho:str='',escopo:str='',inicio:int=0,limite:int=30)->dict:
 """Consulta o repertório disponível, com paginação. Sem escopo explícito, usa global quando configurado; caso contrário, pessoal. A resposta identifica a origem. Nunca descreva material pessoal como compartilhado. Retorna IDs, versões e componentes; leia os conteúdos exatos antes de analisar. escopo=pessoal consulta os registros privados locais e os sincronizados na nuvem da conta. Global indisponível é erro, não repertório vazio. Siga proximo até terminar a busca pertinente."""
 # Sem escopo, na origem: o global do DerickAI (ver GLOBAL_AINDA_NAO). Aqui, o pessoal (o repertório da conta), com o aviso.
 sem_escopo=not escopo
 if not escopo:escopo='pessoal'
 if escopo=='global':raise ValueError('Repertório global não configurado; nenhum registro privado foi retornado. '+GLOBAL_FORA)
 if escopo!='pessoal':raise ValueError('Escopo precisa ser global ou pessoal')
 fs=[f for f in list_personal() if (not pais or f.get('pais')==pais) and (not nicho or f.get('nicho')==nicho) and (not consulta or consulta.lower() in json.dumps(f,ensure_ascii=False).lower())]
 end=max(0,inicio)+max(1,min(limite,100))
 return {'itens':[{k:f.get(k) for k in ('id','nome','nicho','pais','url','atualizado_em','indexacao_completa')} for f in fs[max(0,inicio):end]],'proximo':end if end<len(fs) else None,'origem':'pessoal',
         **({'repertorio_global':'indisponivel','aviso':GLOBAL_AINDA_NAO} if sem_escopo else {})}

@mcp.tool()
def ler_secao_repertorio(funil_id:str,secao:str='dissecacao',inicio:int=0,limite:int=45000)->dict:
 """Lê a transcrição ou dissecação exata do funil pessoal ou global, em partes de até 45 mil caracteres. Continue em proximo até consumir a íntegra. Não refaça a análise já disponível e não confunda sinais antigos com qualificação atual."""
 if funil_id.startswith('g-'):return {'erro':GLOBAL_FORA}
 if secao not in ('transcricao','dissecacao'):raise ValueError('Seção inválida')
 f=read_personal(funil_id)
 if not f:raise ValueError('Funil não encontrado no repertório solicitado')
 text=f.get(secao+'_markdown') or f.get(secao,'')
 if not isinstance(text,str):text=json.dumps(text,ensure_ascii=False)
 start=max(0,inicio);end=start+max(1,min(limite,45000))
 return {'id':funil_id,'secao':secao,'texto':text[start:end],'chars_total':len(text),'proximo':end if end<len(text) else None,'origem':'pessoal'}

@mcp.tool()
def exportar_secao_repertorio(funil_id:str,secao:str='dissecacao')->dict:
 """Abre como documento privado da conversa uma cópia EXATA da seção já indexada, com fonte, versão e hash. Somente consulta/reutilização: não faz nova análise, não requer reexecutar a skill e não aceita texto gerado. Leia com ler_secao_repertorio antes de resumir no chat. Análises NOVAS continuam usando salvar_resultado_estruturado e salvar_artefato."""
 # No DerickAI: global_repertoire.export_section, que lia o item do global. Aqui: o mesmo, sobre o funil do repertório da conta.
 def run():
  if funil_id.startswith('g-'):raise ValueError(GLOBAL_FORA)
  if secao not in ('transcricao','dissecacao'):raise ValueError('Use transcricao ou dissecacao')
  f=read_personal(funil_id)
  if not f:raise ValueError('Funil não encontrado no repertório solicitado')
  text=f.get(secao+'_markdown','')
  if not isinstance(text,str) or not text.strip():raise ValueError('Esta seção ainda não está indexada')
  source_hash=hashlib.sha256(text.encode()).hexdigest()
  versao=re.sub(r'[^0-9]','',str(f.get('atualizado_em') or ''))[:14] or '1'
  label='Transcrição' if secao=='transcricao' else 'Dissecação'
  document=save_doc(_cid(),_pid(),secao+'-'+slug(funil_id)+'-v'+versao+'.md',text,label+' — '+str(f.get('nome') or funil_id),'concluido')
  provenance={'funil_id':funil_id,'versao':versao,'secao':secao,'url':f.get('url',''),'sha256_fonte':source_hash,'sha256_documento':hashlib.sha256(text.encode()).hexdigest(),'tipo':'consulta_repertorio_scalebrain'}
  mutate('documents',document['id'],lambda d:d.update(origem_repertorio=provenance))
  document=get('documents',document['id']);event(_eid(),'artefato',document)
  return {'documento':document,'fonte':provenance,'nova_analise':False,'orientacao':'Cópia integral da seção já indexada. Responda à consulta com base nas leituras; não reexecute a extração para exportar o material existente.'}
 return logged('exportar_secao_repertorio',{'funil_id':funil_id,'secao':secao},run)

@mcp.tool()
def publicar_funil_global(funil_id:str)->dict:
 """Indexa explicitamente um funil pessoal no repertório GLOBAL compartilhado: só VSL, anúncios, capturas, transcrição e análise indexados. Não envia chats, decisões ou documentos privados. Publicação assíncrona; consultar_publicacao_global acompanha. Preserva o registro pessoal e os arquivos originais."""
 # No DerickAI: private_repertoire.promote(funil_id) → a fila do global. O global não existe no ScaleBrain.
 return {'estado':'indisponivel','publicado':False,'funil_id':funil_id,'erro':GLOBAL_FORA}

@mcp.tool()
def consultar_publicacao_global(job_id:str)->dict:
 """Verifica a publicação global. Só concluido confirma catálogo e mídias disponíveis; pendente não autoriza dizer que já foi publicado."""
 j=get('receipts',job_id)
 if not j or j.get('tipo')!='global-outbox':raise ValueError('Publicação não encontrada. '+GLOBAL_FORA)
 return {k:v for k,v in j.items() if k!='snapshot'}

@mcp.tool()
def consultar_sincronizacao_pessoal(job_id:str)->dict:
 """Acompanha a cópia privada na nuvem da ficha indexada. concluido confirma persistência; pendente exige aguardar/reparar o erro. Não publica no global."""
 j=get('receipts',job_id)
 if not j or j.get('tipo')!='private-outbox':raise ValueError('Sincronização pessoal não encontrada')
 # A cópia vai para o repertório do ScaleBrain na hora (anexar_funil). Pendente é a que falhou: repete aqui.
 if j.get('estado')=='pendente':
  f=get('funnels',j.get('local_id',''))
  if f:
   novo=_sincronizar(f);j=get('receipts',novo['id']) or j
 return {k:v for k,v in j.items() if k not in ('snapshot','conversa_id')}

@mcp.tool()
def indexar_anuncios(funil_id:str,anuncios:list[dict])->dict:
 """Associa os anúncios ao funil correto sem substituir sua VSL."""
 if funil_id.startswith('g-'):return {'erro':GLOBAL_FORA}
 f=_funil_local_ou_do_repertorio(funil_id) if '/' not in funil_id else None
 if not f:return {'erro':'Funil não encontrado. Salve-o primeiro com anexar_funil.'}
 result=anexar_funil(f['nome'],f.get('url',''),f.get('nicho',''),f.get('pais','BR'),anuncios=anuncios,funil_id=funil_id)
 from repertoire_ads import merge_ads,library_id,coverage
 wanted={library_id(a) or a.get('id') for a in anuncios}
 saved=[a for a in merge_ads(get('funnels',funil_id).get('lista_anuncios',[])) if library_id(a) in wanted or a['id'] in wanted or wanted.intersection(a.get('ids_anteriores',[]))]
 checks=[{'anuncio_id':a['id'],'ad_archive_id':library_id(a),**coverage(a)} for a in saved]
 return {**result,'anuncios_verificados':checks,'analise_integral_concluida':bool(checks) and all(a['completo'] for a in checks),'orientacao':'Salvamento não conclui análise. Se o pedido é analisar vídeos, complete as pendências visuais com analisar_anuncio_repertorio e revise a ficha usando as observações. Só pedido explicitamente limitado à copy/áudio pode encerrar sem visual.'}

@mcp.tool()
def analisar_anuncio_repertorio(funil_id:str,anuncio_id:str,aguardar_segundos:int=20)->dict:
 """Analisa visualmente o vídeo já hospedado deste anúncio no Twelve Labs, sem novo upload. Retoma a mesma tarefa até concluido/parcial/falhou e vincula cenas/texto na tela ao anúncio correto. Use depois de indexar uma ficha parcial; depois leia o documento retornado e atualize a ficha da Skill06. concluido confirma o resultado audiovisual, não uma revisão editorial automática da ficha."""
 if not 0<=aguardar_segundos<=30:raise ValueError('Aguarde de 0 a 30 segundos')
 # No DerickAI: ad_visual.analyze, a análise do Twelve Labs sobre o vídeo hospedado lá. O Twelve Labs saiu (Derick, 30/11): o anúncio
 # vai pelo caminho novo, iniciar_analise_audiovisual (os cortes de cena e os quadros, como o beat-video), sobre a mídia do anúncio.
 def run():
  f=read_personal(funil_id) if not funil_id.startswith('g-') else None
  if not f:raise ValueError('Funil não encontrado no repertório solicitado')
  ad=next((a for a in f.get('lista_anuncios',[]) if a.get('id')==anuncio_id or str(a.get('ad_archive_id',''))==anuncio_id or anuncio_id in a.get('ids_anteriores',[])),None)
  if not ad:raise ValueError('Anúncio não encontrado neste funil')
  midia=ad.get('media_url') or ad.get('video_url') or ad.get('video') or ad.get('arquivo_local')
  if not midia:raise ValueError('O anúncio não tem vídeo salvo; colete a mídia (coletar_anuncios_meta, baixar_video) e indexe de novo.')
  from ferramentas_vsl import iniciar_analise_audiovisual
  analise=iniciar_analise_audiovisual(midia)
  return {**(analise if isinstance(analise,dict) else {'resultado':analise}),'funil_id':funil_id,'anuncio_id':ad.get('id'),
          'mudou':'Sem o Twelve Labs (Derick, 30/11): não há descrição pronta das cenas. A análise devolve os cortes de cena e os quadros do vídeo; quem assiste é você, abrindo os quadros (ver_quadros_video) e lendo a fala (transcrever_video).'}
 return logged('analisar_anuncio_repertorio',{'funil_id':funil_id,'anuncio_id':anuncio_id},run)

@mcp.tool()
def buscar_catalogo_anuncios(consulta:str,canal:str='facebook',limite:int=10)->dict:
 """Busca real no catálogo de anúncios (facebook, youtube ou offer para VSLs). Usa a cópia local da sessão autorizada."""
 # No DerickAI: POST /catalog/search no servidor de acesso (o catálogo do DerickAI). Não há equivalente no ScaleBrain.
 return logged('buscar_catalogo_anuncios',{'keyword':consulta},lambda:{'erro':CATALOGO_FORA,'consulta':consulta,'canal':canal})

@mcp.tool()
def detalhar_item_catalogo(id_item:str,canal:str='facebook')->dict:
 """Abre detalhes de um item previamente encontrado no catálogo: anúncios, ofertas e seus criativos. Preserva checkout/checkoutUrls e links completos quando fornecidos; não inventa campos ausentes."""
 return logged('detalhar_item_catalogo',{'item':id_item,'canal':canal},lambda:{'erro':CATALOGO_FORA,'item':id_item,'canal':canal})

# ------------------------------------------------------------------ revisar e corrigir a transcrição de um funil

def _transcription_fields(value,path=()):
 fields=[]
 if isinstance(value,dict):
  for k,v in value.items():
   if k in ('historico_correcao',):continue
   if isinstance(v,str) and (k=='transcricao' or (k in ('texto','text') and any(x in ('blocos','segmentos','fala_segmentos') for x in path))):
    fields.append((value,k,v,'.'.join(map(str,(*path,k)))))
   elif isinstance(v,(dict,list)):fields+=_transcription_fields(v,(*path,k))
 elif isinstance(value,list):
  for i,v in enumerate(value):fields+=_transcription_fields(v,(*path,i))
 return fields

@mcp.tool()
def revisar_transcricao(funil_id:str,termos:list[str]|None=None)->dict:
 """Mostra trechos candidatos a ruído de transcrição (números e termos informados). Não altera nada nem conclui que números estejam errados. Confira áudio e solicite confirmação da correção."""
 f=_funil_local_ou_do_repertorio(funil_id) if '/' not in funil_id else None
 if not f:raise ValueError('Funil não encontrado')
 found=[]
 for _,_,text,path in _transcription_fields(f):
  for m in re.finditer(r'\d[\d.,]*',text):
   found.append({'campo':path,'trecho':text[max(0,m.start()-60):m.end()+60],'motivo':'Número: conferir no áudio, não é erro confirmado'})
  for term in termos or []:
   if term and term in text:
    i=text.index(term);found.append({'campo':path,'trecho':text[max(0,i-60):i+len(term)+60],'motivo':'Termo solicitado para conferência'})
 return {'candidatos':found[:100],'total':len(found),'alterado':False}

@mcp.tool()
def corrigir_transcricao(funil_id:str,substituicoes:list[dict],confirmado_pelo_usuario:bool=False)->dict:
 """Aplica apenas substituições literais de→para confirmadas explicitamente pelo usuário. Sem confirmação, devolve prévia. Preserva backup do funil antes da alteração. Não muda nomes, preços ou números por suposição."""
 def run():
  if not substituicoes or any(not isinstance(x.get('de'),str) or not x['de'] or not isinstance(x.get('para'),str) for x in substituicoes):raise ValueError('Use [{de: texto original, para: texto corrigido}]')
  if '/' in funil_id:raise ValueError('Funil não encontrado')
  _funil_local_ou_do_repertorio(funil_id)
  with lock():
   f=get('funnels',funil_id)
   if not f:raise ValueError('Funil não encontrado')
   original=json.loads(json.dumps(f));count=0
   for parent,key,text,path in _transcription_fields(f):
    for change in substituicoes:
     count+=text.count(change['de']);text=text.replace(change['de'],change['para'])
    parent[key]=text
   if not confirmado_pelo_usuario:return {'previa':True,'ocorrencias':count,'salvo':False}
   if count:
    backup=dados()/'transcription-backups';backup.mkdir(exist_ok=True)
    atomic(backup/(safe_part(funil_id)+'-'+uid()+'.json'),original)
    f['atualizado_em']=now();put('funnels',funil_id,f)
  # A correção vai também para o repertório da conta (no DerickAI, o funil corrigido era o do computador).
  if count:_sincronizar(f)
  return {'salvo':bool(count),'ocorrencias':count,'backup_preservado':bool(count)}
 return logged('corrigir_transcricao',{'funil_id':funil_id},run)

# No fim da origem: com os recursos da dissecação ligados, ler_do_repertorio ganha o índice das seções, e o anexar_funil, a nota do
# vídeo da transcrição aprovada.
def _trocar_ferramenta(nome,fn,descricao=None):
 mcp.remove_tool(nome);mcp.tool(name=nome,description=descricao)(fn)
if algum_recurso('dissecacao_nova','briefing_novo','skills_alinhadas','ferramentas_por_skill'):
 _trocar_ferramenta('ler_do_repertorio',ler_do_repertorio,ler_do_repertorio.__doc__+' O funil vem com o índice das seções (secoes: tamanho e títulos com a posição); a transcrição e a dissecação se leem com ler_secao_repertorio, em partes, a partir do inicio de cada título.')
if recurso_ligado('ficha_sem_apendice'):
 _trocar_ferramenta('anexar_funil',anexar_funil,anexar_funil.__doc__+' Com transcricao_documento_id de uma transcrição aprovada (preparar_vsl ou finalizar_ficha_transcricao_vsl), omita video: o vídeo do funil é o da transcrição; um apelido da mesma mídia é ignorado com aviso. fontes_documentos: cada item com tipo (por exemplo esqueleto, plano), documento_id e versão.')
