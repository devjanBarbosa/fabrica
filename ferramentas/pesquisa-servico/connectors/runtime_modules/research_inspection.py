"""Bounded public-resource inspection. Parses JS data; never executes remote JavaScript in Python."""
import re,json,socket,ipaddress,time
from urllib.parse import urlsplit,urljoin
import httpx
from contextlib import contextmanager,ExitStack

# Serviço (correções de 04/12, auditoria dos Founders): 43 falhas do inventariar_variantes_vsl de 27/11 a 04/12 eram 406 e 403 de sites que
# recusam um pedido só com "User-Agent: Mozilla/5.0" (com os cabeçalhos de um navegador, abrem), e 6 eram DNS, rede ou TLS com o IP na
# mensagem no lugar do domínio. Agora: os cabeçalhos de um navegador por padrão (quem chama ainda pode trocar), o IPv4 antes do IPv6 (o
# serviço não tem saída IPv6: "Network is unreachable"), e as mensagens dizem o domínio, o que aconteceu e o que fazer.
NAVEGADOR={'User-Agent':'Mozilla/5.0 (Macintosh; Intel Mac OS X 10_15_7) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/141.0 Safari/537.36',
           'Accept':'text/html,application/xhtml+xml,application/xml;q=0.9,image/avif,image/webp,*/*;q=0.8','Accept-Language':'pt-BR,pt;q=0.9'}

def _erro_http(url,code):
 host=urlsplit(url).hostname or url
 if code in (401,403,406,429):
  causa='o site recusou o acesso automático (proteção contra robôs ou limite de pedidos)'
  passo='Isso não prova que a página não tem VSL: abra com abrir_pagina_pesquisa (um navegador de verdade) e confira a captura.'
 elif code==404:
  causa='a página não existe nesse endereço';passo='Confira o link (pode ter saído do ar ou mudado de caminho).'
 elif code>=500:
  causa='erro do próprio site';passo='Tente de novo mais tarde ou abra com abrir_pagina_pesquisa.'
 else:
  causa='resposta inesperada do site';passo='Confira o link ou abra com abrir_pagina_pesquisa.'
 return ValueError(f'{host} respondeu HTTP {code} ({causa}) em {url}. {passo}')

class PublicFetcher:
 def __init__(self,max_requests=30,max_bytes=12_000_000,deadline=90):
  self.count=0;self.bytes=0;self.max_requests=max_requests;self.max_bytes=max_bytes;self.until=time.monotonic()+deadline
 @contextmanager
 def _response(self,url,addresses,headers):
  original=httpx.URL(url)
  request_headers={**NAVEGADOR,**(headers or {}),'Host':httpx.Request('GET',original).headers['Host']}
  # Only connection failures may try another already checked address. Once
  # headers arrive, never replay a failed read as if it were a fresh response.
  with httpx.Client(trust_env=False) as client:
   for index,address in enumerate(addresses):
    if self.count>=self.max_requests or time.monotonic()>=self.until:raise ValueError('Limite de inspeção atingido; cobertura parcial')
    self.count+=1
    with ExitStack() as stack:
     try:
      response=stack.enter_context(client.stream('GET',original.copy_with(host=address[4][0]),headers=request_headers,extensions={'sni_hostname':original.raw_host.decode('ascii')},timeout=min(20,max(.1,self.until-time.monotonic())),follow_redirects=False))
     except (httpx.ConnectError,httpx.ConnectTimeout) as exc:
      if index==len(addresses)-1:
       host=original.host
       if 'ssl' in str(exc).lower() or 'tls' in str(exc).lower():
        raise ValueError(f'{host} recusou a conexão segura (TLS: {str(exc)[:120]}). O site pode bloquear acesso automático: abra com abrir_pagina_pesquisa.') from None
       raise ValueError(f'Não foi possível conectar a {host} ({type(exc).__name__}). O site pode estar fora do ar: tente de novo mais tarde ou abra com abrir_pagina_pesquisa.') from None
      continue
     yield response
     return
 def get(self,url,headers=None):
  for _ in range(6):
   if self.count>=self.max_requests or time.monotonic()>self.until:raise ValueError('Limite de inspeção atingido; cobertura parcial')
   p=urlsplit(url)
   if p.scheme not in ('http','https') or not p.hostname or p.username or p.password or p.port not in (None,80,443):raise ValueError('Destino público HTTP(S) obrigatório')
   try:addresses=socket.getaddrinfo(p.hostname,p.port or (443 if p.scheme=='https' else 80),type=socket.SOCK_STREAM)
   except socket.gaierror:raise ValueError(f'O domínio {p.hostname} não existe ou não responde no DNS. Confira o link (erro de digitação, domínio que expirou ou saiu do ar).') from None
   if not addresses or any(not ipaddress.ip_address(a[4][0]).is_global for a in addresses):raise ValueError('Rede privada não permitida')
   addresses=sorted(addresses,key=lambda a:a[0]!=socket.AF_INET)
   # Connect only to an address checked above. Preserve the original authority
   # for virtual hosting and TLS certificate validation, including IDNA names.
   with self._response(url,addresses,headers) as r:
    if r.is_redirect:url=urljoin(url,r.headers['location']);continue
    if not r.is_success:raise _erro_http(url,r.status_code)
    chunks=[]
    for b in r.iter_bytes():
     self.bytes+=len(b)
     if self.bytes>self.max_bytes or time.monotonic()>self.until:raise ValueError('Limite de bytes/tempo atingido')
     chunks.append(b)
    return b''.join(chunks).decode('utf-8',errors='replace'),url
  raise ValueError('Excesso de redirecionamentos')

class LiteralParser:
 """Restricted JSON-like literals used by public player configs; rejects executable expressions."""
 def __init__(self,s):self.s=s;self.i=0
 def ws(self):
  while self.i<len(self.s) and self.s[self.i].isspace():self.i+=1
 def string(self):
  quote=self.s[self.i];start=self.i;self.i+=1;out=''
  while self.i<len(self.s):
   c=self.s[self.i];self.i+=1
   if c==quote:return out
   if c=='\\':
    c=self.s[self.i];self.i+=1
    if c=='u':out+=chr(int(self.s[self.i:self.i+4],16));self.i+=4
    elif c=='x':out+=chr(int(self.s[self.i:self.i+2],16));self.i+=2
    else:out+= {'n':'\n','r':'\r','t':'\t'}.get(c,c)
   else:out+=c
  raise ValueError('String incompleta')
 def value(self,depth=0):
  if depth>80:raise ValueError('Profundidade excedida')
  self.ws();c=self.s[self.i]
  if c in '\"\'':return self.string()
  if c in '{[':
   self.i+=1;obj={} if c=='{' else [];closing='}' if c=='{' else ']'
   self.ws()
   while self.s[self.i]!=closing:
    if c=='{':
     self.ws()
     if self.s[self.i] in '\"\'':k=self.string()
     else:
      m=re.match(r'[\w$]+',self.s[self.i:]);
      if not m:raise ValueError('Chave inválida')
      k=m.group();self.i+=len(k)
     self.ws()
     if self.s[self.i]!=':':raise ValueError('Esperado dois pontos')
     self.i+=1;obj[k]=self.value(depth+1)
    else:obj.append(self.value(depth+1))
    self.ws()
    if self.s[self.i]==',':self.i+=1;self.ws()
    elif self.s[self.i]!=closing:raise ValueError('Expressão não literal')
   self.i+=1;return obj
  for token,v in [('!0',True),('!1',False),('true',True),('false',False),('null',None)]:
   if self.s.startswith(token,self.i):self.i+=len(token);return v
  m=re.match(r'-?\d+(?:\.\d+)?(?:[eE][+-]?\d+)?',self.s[self.i:])
  if m:self.i+=len(m.group());return float(m.group()) if any(c in m.group() for c in '.eE') else int(m.group())
  raise ValueError('Expressão JS não suportada')

def walk(x,path=''):
 yield path,x
 if isinstance(x,dict):
  for k,v in x.items():yield from walk(v,path+'/'+k)
 elif isinstance(x,list):
  for i,v in enumerate(x):yield from walk(v,path+'/'+str(i))

def player_configs(script):
 found=[];errors=[];covered_until=-1
 for m in re.finditer(r'\bconfig\s*:\s*(?=\{)',script):
  if m.start()<covered_until:continue
  try:
   parser=LiteralParser(script[m.end():]);value=parser.value()
   if isinstance(value,dict) and ('children' in value or 'video' in value):
    found.append({'config':value,'offset':m.start()});covered_until=m.end()+parser.i
  except (ValueError,IndexError) as e:errors.append(str(e))
 if not found:raise ValueError('Configuração não reconhecida: '+('; '.join(errors[:2]) or 'nenhum literal'))
 return found,errors

def player_config(script):return player_configs(script)[0][0]['config']

def inventory(config,source):
 rows=[]
 for path,node in walk(config):
  if not isinstance(node,dict):continue
  if 'headlines' in node or 'video' in node:
   player=node.get('id');video=node.get('video',{})
   for typ,key in [('headline','headlines'),('cta','callActions'),('autoplay','smartAutoPlay')]:
    section=node.get(key) or {}
    for item in section.get('items',[]):rows.append({'tipo':typ,'player_id':player,'video_id':video.get('id'),'caminho_config':path+'/'+key,'fonte':source,'dados':item,'secao_ativa':section.get('active')})
   if video:rows.append({'tipo':'video','player_id':player,'video_id':video.get('id'),'caminho_config':path+'/video','fonte':source,'dados':video,'diferenca_conteudo':'não determinada; ID distinto não prova microlead distinta'})
   for key in ('playerInit','resume','playback'):
    if key in node:rows.append({'tipo':key,'player_id':player,'video_id':video.get('id'),'caminho_config':path+'/'+key,'fonte':source,'dados':node[key]})
  if isinstance(node.get('children'),list):
   for child in node['children']:rows.append({'tipo':'ramo_teste','caminho_config':path+'/children','fonte':source,'id':child.get('id'),'peso':child.get('weight'),'step':child.get('step')})
 return rows

def hls_duration(url,fetch,depth=0,seen=None):
 seen=set() if seen is None else seen
 if depth>4 or url in seen:raise ValueError('Playlist recursiva ou profundidade excedida')
 seen.add(url);s,final=fetch(url)
 if not s.lstrip().startswith('#EXTM3U'):raise ValueError('Resposta não é playlist HLS')
 lines=[x.strip() for x in s.splitlines() if x.strip()]
 if '#EXT-X-ENDLIST' in lines:
  values=[float(x.split(':',1)[1].split(',')[0]) for x in lines if x.startswith('#EXTINF:')]
  if not values:raise ValueError('Playlist sem segmentos medidos')
  if any(not __import__('math').isfinite(v) or v<=0 for v in values) or not __import__('math').isfinite(sum(values)):
   raise ValueError('Playlist com duração inválida')
  return {'segundos':sum(values),'fonte':final,'metodo':'soma_EXTINF_com_ENDLIST','segmentos_baixados':0,'formato':'longa' if sum(values)>=900 else 'mini'}
 for i,line in enumerate(lines[:-1]):
  if line.startswith('#EXT-X-STREAM-INF:') and not lines[i+1].startswith('#'):
   return hls_duration(urljoin(final,lines[i+1]),fetch,depth+1,seen)
 raise ValueError('Playlist sem duração total comprovável; transmissão aberta/incompleta')

def inspect_resources(url,fetch=None):
 f=PublicFetcher();fetch=fetch or f.get
 html,final=fetch(url)
 scripts=list(dict.fromkeys(re.findall(r'https://scripts\.(?:converteai\.net|vturb\.[a-z.]+)/[^\s\"\x27<>]+?\.js',html.replace('\\/','/'))))
 configs=[];rows=[];errors=[];durations=[]
 for src in scripts:
  try:
   s,_=fetch(src);parsed,parse_errors=player_configs(s);variants=[]
   for entry in parsed:
    configs.append({'fonte':src,**entry});variants.extend(inventory(entry['config'],src))
   rows.extend(variants)
   if parse_errors:errors.append({'fonte':src,'erro':'Configuração parcialmente reconhecida; expressões dinâmicas não interpretadas','detalhes':parse_errors[:2]})
   account=urlsplit(src).path.split('/')[1]
   for v in variants:
    if v['tipo']!='video' or not v.get('video_id'):continue
    media=f"https://cdn.converteai.net/{account}/{v['video_id']}/main.m3u8"
    try:durations.append({'video_id':v['video_id'],**hls_duration(media,fetch)})
    except Exception as e:durations.append({'video_id':v['video_id'],'estado':'pendente','erro':str(e)[:180]})
  except Exception as e:errors.append({'fonte':src,'erro':str(e)[:180]})
 return {'url_original':url,'url_final':final,'scripts':scripts,'variantes':rows,'configuracoes':configs,'duracoes':durations,'falhas':errors,'bytes_lidos':f.bytes,'requisicoes':f.count,'observacao':'Inventário das configurações recuperáveis; não garante descobrir variantes ocultas no servidor. Headlines em imagem exigem leitura visual. Não atribuir microlead a vídeo sem comparação de conteúdo.'}
