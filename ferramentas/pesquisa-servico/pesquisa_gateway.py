"""Fixed research operations, provider credentials remain on the gateway.

Serviço de pesquisa (Etapas A e B): a parte de pesquisa do servidor de acesso do DerickAI 2.0.1 (gateway/research.py), no mesmo processo das
ferramentas. O que mudou (lista completa no ORIGEM.md):
- a rota FastAPI `POST /research/{op}` virou a função `pesquisar(op, b)`, que as ferramentas chamam direto (antes, `signed('POST', …)`);
- o membro da licença virou a conta do ScaleBrain: a coleta (o run da Apify) fica registrada na pasta da conta, e só a mesma conta
  retoma uma coleta (antes, a tabela `resources` do banco do servidor de acesso);
- o registro em `calls` saiu (o uso por conta e por ferramenta é registrado no central, em public.uso);
- o HTTPException virou ErroDoServico, com o mesmo código e a mesma mensagem;
- as operações meta, trafego e noticias (Etapa A) e, na Etapa B, tiktok, youtube, instagram, youtube_organico, comentarios_organicos e
  comentarios_youtube (os mineradores e os comentários, todos pela Apify, com os mesmos atores e entradas da origem); visibilidade
  (Chromium) não entra aqui (o navegador é da Etapa C, navegador.py);
- correções de 30/11: a operação imagem voltou, igual à origem (xAI, grok-imagine-image-2.0, com a XAI_API_KEY do ambiente do
  serviço). Sem a chave, o gerar_imagem usa a OpenRouter e avisa (ferramentas_outras.py);
- os endereços da Apify e da SerpAPI vêm de enderecos.py (trocáveis nos testes).
"""
import os,re,json,asyncio
from urllib.parse import urlsplit
import httpx
import contexto
import enderecos
ACTORS={'meta':'XtaWFhbtfxyzqrFmd','trafego':'tri_angle~similarweb-scraper','tiktok':'GdWCkxBtKWOsKjdch','youtube':'VfztCF92saVMldq1A','instagram':'shu8hvrXbJbY3Eb9W','comentarios_youtube':'VfztCF92saVMldq1A'}
ACTORS.update(youtube_organico='streamers~youtube-scraper',comentarios_organicos='mExYO4A2k9976zMfA')


class ErroDoServico(ValueError):
 """O HTTPException do servidor de acesso, como o programa do DerickAI o recebia: o GatewayError do founders_access (um ValueError
 com a mensagem do servidor, detail, e o código em status_code). Até 30/11 a mensagem vinha com o prefixo "HTTP NNN:", que a origem
 não tinha (auditoria, T2); o código continua em status_code, que é o que limites.py e a parada em 401/402/403/429 leem."""
 def __init__(self,status_code,detail):
  super().__init__(str(detail))
  self.status_code=status_code;self.detail=detail


# Correções de 04/12: o que cada marca curta de inputs() quer dizer, para a mensagem de parâmetro inválido.
_CAMPOS={'url biblioteca':'url precisa ser um link da Biblioteca de Anúncios (https://www.facebook.com/ads/library/...)',
         'perfis':'perfis precisa de 1 a 5 perfis do Instagram','perfil':'cada perfil é um link (https://www.instagram.com/<usuario>/) ou @usuario',
         'domínio':'um dos links é de outro site','dominios':'dominios precisa de domínios como exemplo.com',
         'keywords':'keywords precisa de 1 a 5 termos','video_urls':'video_urls precisa de links de vídeo do YouTube',
         'canais/keywords':'informe canais ou keywords','idioma':'idioma é um código como pt, en, es ou pt-BR'}


def idioma(v):
 # 2.0.1: idioma opcional (pt, de, it, pt-br, en-GB…); vazio mantém o padrão de cada ferramenta.
 if not isinstance(v,str) or (v and not re.fullmatch(r'[a-z]{2,3}(-[a-zA-Z]{2,4})?',v)):raise ValueError('idioma')
 return v
def inputs(op,b):
 def strings(k,limit=10):
  v=b.get(k,[])
  # Correções de 04/12: o erro diz o campo e a faixa (antes, só "Parâmetros da ferramenta inválidos").
  if not isinstance(v,list) or len(v)>limit or any(not isinstance(s,str) or not s.strip() or len(s)>500 for s in v):
   raise ValueError(f'{k} aceita de 1 a {limit} itens de texto por chamada'+(f' (vieram {len(v)})' if isinstance(v,list) else ''))
  return [s.strip() for s in v]
 def count(k,default,maximum):
  v=b.get(k,default)
  if not isinstance(v,int) or not 1<=v<=maximum:raise ValueError(f'{k} aceita um número inteiro de 1 a {maximum} (veio {v!r})')
  return v
 def urls(values,host):
  out=[]
  for v in values:
   if not v.startswith('https://'):
    if not re.fullmatch(r'@?[\w.-]+',v):raise ValueError('perfil')
    v='https://www.'+host+'/'+v
   if urlsplit(v).hostname not in (host,'www.'+host,'youtu.be' if host=='youtube.com' else host):raise ValueError('domínio')
   out.append(v)
  return out
 country=str(b.get('pais','BR')).strip().upper()
 # Correções de 04/12: "ALL" (todos os países) só na Biblioteca de Anúncios (o padrão do ator da Meta é ALL).
 if not re.fullmatch('[A-Z]{2}',country) and not (op=='meta' and country=='ALL'):raise ValueError(f'pais aceita o código de 2 letras, como BR ou US (veio {country!r})')
 lang=idioma(b.get('idioma',''))
 if op=='meta':
  url=b.get('url','')
  parsed=urlsplit(url)
  if parsed.scheme!='https' or parsed.hostname not in ('www.facebook.com','facebook.com') or parsed.path.rstrip('/')!='/ads/library':raise ValueError('url biblioteca')
  return {'urls':[{'url':url}],'count':count('limite',500,2000),'scrapePageAds.countryCode':country}
 if op=='trafego':
  domains=strings('dominios')
  if not domains or any(not re.fullmatch(r'[a-zA-Z0-9-]+(?:\.[a-zA-Z0-9-]+)+',v) or v.endswith(('.local','.internal','.localhost')) for v in domains):raise ValueError('dominios')
  return {'websites':domains}
 if op=='tiktok':
  keywords=strings('keywords',5)
  if not keywords:raise ValueError('keywords')
  return {'searchQueries':keywords,'resultsPerPage':count('limite',10,30),'excludePinnedPosts':True,'proxyCountryCode':country,'shouldDownloadVideos':False,'shouldDownloadCovers':False}
 if op=='youtube':
  channels=urls(strings('canais',5),'youtube.com');keywords=strings('keywords',5)
  if not channels and not keywords:raise ValueError('canais/keywords')
  d={'maxResults':count('limite',10,30),'maxComments':0,'country':country,'language':lang or ('pt' if country=='BR' else 'en')}
  if channels:d['channelUrls']=channels
  if keywords:d.update(searchQueries=keywords,sortBy='relevance')
  return d
 if op=='youtube_organico':
  keywords=strings('keywords',5)
  if not keywords:raise ValueError('keywords')
  return {'searchQueries':keywords,'maxResults':count('limite',30,300),'maxResultsShorts':0,'maxResultStreams':0,'sortingOrder':'views','dateFilter':'year','videoType':'video','transcriptionAndSubtitle':'NONE','aiVideoDescription':False,'aiVideoSummary':False}
 if op=='comentarios_organicos':
  videos=urls(strings('video_urls',1),'youtube.com')
  if not videos:raise ValueError('video_urls')
  return {'startUrls':videos,'maxItems':count('limite',20,1000),'sort':'top','includeReplies':False}
 if op=='instagram':
  profiles=urls(strings('perfis',5),'instagram.com')
  if not profiles:raise ValueError('perfis')
  return {'directUrls':profiles,'resultsType':'posts','resultsLimit':count('limite',10,30),'onlyPostsNewerThan':str(count('janela_dias',7,90))+' days','addParentData':False}
 if op=='comentarios_youtube':
  videos=urls(strings('video_urls',10),'youtube.com')
  if not videos:raise ValueError('video_urls')
  return {'videoUrls':videos,'maxResults':len(videos),'maxComments':count('limite',5,100),'language':lang or ('pt' if country=='BR' else 'en'),'country':country}
 raise ValueError('operação')


# A coleta pertence à conta que a começou (no DerickAI, ao membro: tabela resources do servidor de acesso).
def _arquivo_da_coleta(op,run):
 if not re.fullmatch(r'[A-Za-z0-9]{1,64}',str(run)):raise ErroDoServico(404,'Coleta não pertence a este acesso')
 return contexto.pasta_da_conta()/'.coletas'/f'{op}-{run}.json'

def _registrar_coleta(op,run):
 p=_arquivo_da_coleta(op,run);p.parent.mkdir(parents=True,exist_ok=True)
 p.write_text(json.dumps({'op':op,'coleta_id':run,'execucao':contexto.atual().execucao},ensure_ascii=False),encoding='utf-8')

def _coleta_da_conta(op,run):
 return _arquivo_da_coleta(op,run).is_file()


async def _pesquisar(op,b):
 if not isinstance(b,dict):raise ErroDoServico(400,'Entrada inválida')
 if op not in (*ACTORS,'imagem','noticias'):raise ErroDoServico(404,'Not Found')
 run=b.get('coleta_id')
 if run:
  if not _coleta_da_conta(op,run):raise ErroDoServico(404,'Coleta não pertence a este acesso')
 key=os.getenv('XAI_API_KEY' if op=='imagem' else 'SERPAPI_KEY' if op=='noticias' else 'APIFY_TOKEN','').strip()
 if not key:raise ErroDoServico(503,'Ferramenta não configurada')
 async with httpx.AsyncClient(timeout=180) as client:
  async def request(method,url,**kwargs):
   try:
    res=await client.request(method,url,**kwargs)
    if res.status_code>=400:raise ErroDoServico(502,f'Coleta respondeu HTTP {res.status_code}; não houve resultado confirmado.')
    return res.json()
   except (httpx.RequestError,ValueError):raise ErroDoServico(502,'Falha de comunicação com a ferramenta.')
  apify=enderecos.base('apify')
  if run:
   data=(await request('GET',apify+'/v2/actor-runs/'+run,headers={'Authorization':'Bearer '+key}))['data']
   if op not in ('meta','youtube_organico','comentarios_organicos') and data['status']!='SUCCEEDED':return {'coleta_id':run,'estado':data['status']}
   offset=b.get('inicio',0)
   if not isinstance(offset,int) or offset<0:raise ErroDoServico(400,'Offset inválido')
   dataset=data.get('defaultDatasetId')
   if not dataset:return {'coleta_id':run,'estado':data['status'],'itens':[],'completo':False}
   info=(await request('GET',apify+'/v2/datasets/'+dataset,headers={'Authorization':'Bearer '+key}))['data']
   total=info.get('itemCount',0)
   size=20 if op=='meta' else 100 if op in ('youtube_organico','comentarios_organicos') else 500
   items=await request('GET',apify+'/v2/datasets/'+dataset+'/items',params={'offset':offset,'limit':size,'clean':'true'},headers={'Authorization':'Bearer '+key})
   end=offset+len(items);terminal=data['status'] in ('SUCCEEDED','FAILED','ABORTED','TIMED-OUT')
   return {'coleta_id':run,'estado':data['status'],'itens':items,'inicio':offset,'total_coletado':total,'completo':terminal and end>=total,'proximo_inicio':end if end<total or not terminal else None,'observacao':'Total do dataset coletado, não garantia de total da biblioteca.'}
  try:
   if op in ACTORS:payload=inputs(op,b)
   elif op=='imagem':
    prompt=b.get('prompt','')
    if not isinstance(prompt,str) or not 1<=len(prompt)<=10000:raise ValueError()
    ratio=b.get('proporcao','1:1')
    if ratio not in ('1:1','9:16','16:9','3:2','2:3'):raise ValueError()
    payload={'model':'grok-imagine-image-2.0','prompt':prompt,'n':1,'aspect_ratio':ratio,'response_format':'b64_json'}
   else:
    if not isinstance(b.get('consulta'),str) or not 1<=len(b['consulta'])<=1000:raise ValueError()
    # 2.0.1: país e idioma opcionais. Sem os dois, a busca é a de sempre (Brasil, português); outro país sem idioma usa o padrão do Google News.
    gl=b.get('pais','br');hl=idioma(b.get('idioma',''))
    if not isinstance(gl,str) or not re.fullmatch('[A-Za-z]{2}',gl):raise ValueError()
    payload={'engine':'google_news','q':b['consulta'],'gl':gl.lower(),'api_key':key}
    if hl or gl.lower()=='br':payload['hl']=hl or 'pt-br'
  except (ValueError,TypeError,AttributeError) as e:
   # Correções de 04/12: o campo e a faixa vão junto (28 falhas do minerar_instagram de 27/11 a 04/12 eram janela_dias acima de 90 ou
   # limite acima de 30, e a mensagem não dizia qual). A validação vem antes de qualquer pedido pago.
   detalhe=str(e).strip();detalhe=_CAMPOS.get(detalhe,detalhe)
   dica=' O Instagram aceita até 5 perfis, até 30 posts por perfil e até 90 dias por chamada: para mais, divida em várias chamadas.' if op=='instagram' else ''
   raise ErroDoServico(400,'Parâmetros da ferramenta inválidos'+(f': {detalhe}.' if detalhe else '.')+dica+' Nada foi cobrado; corrija e chame de novo.')
  if op=='imagem':return await request('POST',enderecos.url('xai','/v1/images/generations'),headers={'Authorization':'Bearer '+key},json=payload)
  if op=='noticias':
   data=await request('GET',enderecos.url('serpapi','/search.json'),params=payload)
   if data.get('error'):raise ErroDoServico(502,'Busca de notícias não concluída')
   return {'noticias':data.get('news_results',[]),'consulta':b['consulta'],**({'pais':payload['gl'],'idioma':payload.get('hl','')} if 'pais' in b or 'idioma' in b else {})}
  data=(await request('POST',apify+'/v2/acts/'+ACTORS[op]+'/runs',params={'maxItems':payload.get('maxItems',payload.get('maxResults',30)*len(payload.get('searchQueries',[]))) if op in ('youtube_organico','comentarios_organicos') else payload.get('count',500)},headers={'Authorization':'Bearer '+key},json=payload))['data']
  _registrar_coleta(op,data['id'])
  return {'coleta_id':data['id'],'estado':data['status']}


def pesquisar(op,b):
 """O que era `POST /research/<op>` no servidor de acesso, chamado no mesmo processo (a ferramenta roda numa thread própria)."""
 return asyncio.run(_pesquisar(op,b))
