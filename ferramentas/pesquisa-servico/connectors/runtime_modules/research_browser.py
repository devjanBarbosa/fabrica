"""Conversation-local browser sessions; quiz steps retain cookies and selected variants.

Serviço de pesquisa do ScaleBrain, Etapa C: cópia de client/connectors/runtime_modules/research_browser.py do DerickAI 2.0.1, com
estas mudanças (lista completa no ORIGEM.md; o resto é igual, linha a linha):
- vagas: as sessões abertas contam também num limite do serviço inteiro (navegador.py, PESQUISA_NAVEGADOR_SESSOES), além das duas
  por conversa de antes. Toda sessão que sai (fechada, expirada, com falha ao abrir) devolve a vaga (_soltar);
- self.sessions: as sessões ficam num atributo, para o navegador.py saber se a conversa ainda tem sessão aberta;
- canal e args: o Chromium sobe com o canal e os argumentos do serviço (no Railway, o Chromium do Playwright com
  --disable-dev-shm-usage; nos testes deste Mac, o Chrome instalado);
- close_all fecha também as sessões abertas e devolve as vagas;
- correções de 04/12: abrir com as duas sessões da conversa já abertas fecha a parada há mais de PESQUISA_SESSAO_PARADA_S segundos
  (padrão 120; sessoes_fechadas na resposta); sem nenhuma assim, o erro "Feche uma das duas sessões" lista as sessões abertas.
"""
import queue,threading,time,uuid,re,socket,ipaddress,logging,os
from datetime import datetime,timezone
from pathlib import Path
from urllib.parse import urlsplit

class ResearchBrowser:
 CALL_TIMEOUT=80
 def __init__(self,root,allow_local_test=False,vagas=None,canal=None,args=None):
  self.root=Path(root);self.root.mkdir(parents=True,exist_ok=True);self.allow_local_test=allow_local_test
  self.vagas=vagas;self.canal=canal or None;self.args=list(args or []);self.sessions={}
  self.q=queue.Queue();self.thread=threading.Thread(target=self._worker,daemon=True);self.thread.start()
 def call(self,op,**args):
  if op not in ('open','act','snapshot','close','close_all','walk'):raise ValueError('Operação de pesquisa desconhecida')
  # 1.0.51 (quiz_em_lote): o percurso inteiro roda numa chamada; o prazo cresce com o número de passos.
  timeout=min(420,30+12*max(1,int(args.get('max_steps') or 1))) if op=='walk' else self.CALL_TIMEOUT
  # Serviço (correções de 30/11): o percurso pode ter um prazo menor (prazo_s), para a resposta sair antes do corte do repasse; o
  # percurso para em "prazo" na mesma sessão, e o navegador.py devolve o que já foi feito e o "continuar".
  if op=='walk' and args.get('prazo_s'):timeout=min(timeout,float(args['prazo_s']))
  reply=queue.Queue();cancelled=threading.Event();deadline=time.monotonic()+timeout
  self.q.put((op,args,reply,cancelled,deadline))
  try:ok,value=reply.get(timeout=timeout)
  except queue.Empty:
   cancelled.set()
   raise ValueError('A operação não foi confirmada a tempo. Se a ação já começou, ela pode ter ocorrido; consulte a captura da sessão antes de repetir.') from None
  if not ok:raise ValueError(value)
  return value
 def _soltar(self,sid):
  # Serviço: tira a sessão, fecha o contexto e devolve a vaga do serviço (na origem, sessions.pop(sid)['context'].close()).
  s=self.sessions.pop(sid,None)
  if not s:return
  try:s['context'].close()
  finally:
   if s.get('vaga') and self.vagas:self.vagas.soltar()
 def _worker(self):
  sessions=self.sessions;pw=None;browser=None
  while True:
   try:op,args,reply,cancelled,deadline=self.q.get(timeout=30)
   except queue.Empty:
    for sid in list(sessions):
     if time.monotonic()-sessions[sid]['time']>900:
      try:self._soltar(sid)
      except Exception:logging.getLogger(__name__).warning('Falha ao fechar sessão expirada de pesquisa')
    continue
   sid=None;fechadas=[]
   try:
    if op=='close_all':
     try:
      for aberta in list(sessions):
       try:self._soltar(aberta)
       except Exception:pass
      if browser:browser.close()
     finally:
      if pw:pw.stop()
     reply.put((True,{}));return
    if cancelled.is_set() or time.monotonic()>=deadline:continue
    if browser is None:
     from playwright.sync_api import sync_playwright
     pw=sync_playwright().start()
     try:browser=pw.chromium.launch(headless=True,channel=self.canal,args=self.args)
     except Exception:
      pw.stop();pw=None;raise
    # Launch itself can outlive the caller. Do not start a page or action
    # after that timeout, including jobs which spent their lifetime queued.
    if cancelled.is_set() or time.monotonic()>=deadline:continue
    for expired in list(sessions):
     if time.monotonic()-sessions[expired]['time']>900:self._soltar(expired)
    if op=='open':
     url=args['url'];self._public(url)
     if cancelled.is_set() or time.monotonic()>=deadline:continue
     # Serviço (correções de 04/12): 48 falhas "Feche uma das duas sessões antes de abrir outra" de 27/11 a 04/12, quase sempre sem o
     # sessao_id à mão. Com as duas abertas, a terceira fecha a parada há mais de SESSAO_PARADA_S segundos (a mais antiga) e diz qual.
     # Sem nenhuma parada assim (o trabalho avulso de um Brain divide a mesma conversa entre chats e subagentes), o erro continua, agora
     # com as sessões abertas, para fechar a certa.
     if len(sessions)>=2:
      parada=float(os.environ.get('PESQUISA_SESSAO_PARADA_S','120'))
      agora=time.monotonic();velha=min(sessions,key=lambda k:sessions[k]['time'])
      if agora-sessions[velha]['time']<parada:
       abertas='; '.join(f"{k} ({sessions[k]['history'][-1][:90]}, parada há {int(agora-sessions[k]['time'])} s)" for k in sessions)
       raise ValueError('Feche uma das duas sessões antes de abrir outra: as duas estão em uso agora. Abertas: '+abertas+'. Feche a que não for mais usar com fechar_pagina_pesquisa(sessao_id).')
      fechadas.append({'sessao_id':velha,'url':sessions[velha]['history'][-1],'parada_s':int(agora-sessions[velha]['time'])})
      self._soltar(velha)
     if cancelled.is_set() or time.monotonic()>=deadline:continue
     # Serviço: a vaga no limite do serviço inteiro, antes de criar o contexto.
     if self.vagas:self.vagas.pegar()
     try:ctx=browser.new_context(viewport={'width':1280,'height':900},locale=args.get('locale','pt-BR'),service_workers='block')
     except Exception:
      if self.vagas:self.vagas.soltar()
      raise
     sid=uuid.uuid4().hex
     sessions[sid]={'context':ctx,'page':None,'time':time.monotonic(),'actions':{},'history':[url],'vaga':bool(self.vagas)}
     def route(r):
      u=r.request.url;p=urlsplit(u)
      if p.scheme not in ('http','https'):return r.continue_()
      try:self._public(u)
      except Exception:return r.abort()
      return r.continue_()
     ctx.route('**/*',route);page=ctx.new_page();sessions[sid]['page']=page
     try:response=page.goto(url,wait_until='domcontentloaded',timeout=25000)
     except Exception as exc:
      if page.url.startswith('http') and page.locator('body').count() and page.locator('body').inner_text(timeout=2000).strip():
       response=None;sessions[sid]['navigation_warning']='Carregamento parcial: '+type(exc).__name__
      else:
       self._soltar(sid);raise ValueError('Navegação indisponível ('+type(exc).__name__+'); não classificar como ausência de VSL')
     sessions[sid]['http']=response.status if response else None
    else:
     sid=args.get('session_id');s=sessions.get(sid)
     if not s:raise ValueError('Sessão ausente ou expirada; reabra e registre nova observação')
     if time.monotonic()-s['time']>900:self._soltar(sid);raise ValueError('Sessão expirada')
     if op=='close':self._soltar(sid);reply.put((True,{'fechada':True}));continue
     if op=='walk':
      from research_quiz import walk
      reply.put((True,walk(self,sid,s,args,cancelled,deadline)));continue
     if op=='act':
      a=s['actions'].get(args.get('action_id'))
      if not a:raise ValueError('Ação obsoleta; use a captura atual')
      locator,info=a
      if info['restrita']:raise ValueError('Pagamento, documento, autenticação ou CAPTCHA: interromper este caminho')
      value=args.get('value','')
      if cancelled.is_set() or time.monotonic()>=deadline:continue
      if info['tipo'] in ('text','email','tel'):
       identity=args.get('identity',{})
       if not value or value not in identity.values():raise ValueError('Use somente identidade de pesquisa configurada')
       locator.fill(value,timeout=5000)
      elif info['tag']=='select':locator.select_option(value,timeout=5000)
      else:locator.click(timeout=8000)
      s['history'].append(s['page'].url)
    s=sessions[sid];s['time']=time.monotonic();s['page'].wait_for_timeout(3000)
    result=self._snapshot(sid,s)
    if fechadas:result.update(sessoes_fechadas=fechadas,aviso_sessoes='A conversa tem no máximo 2 sessões abertas: para abrir esta, a sessão parada há mais tempo foi fechada (sessoes_fechadas). Para voltar a ela, abra a página de novo.')
    if op=='open' and (cancelled.is_set() or time.monotonic()>=deadline):
     self._soltar(sid)
    reply.put((True,result))
   except Exception as e:
    # An open which never returns its ID must not consume one of the two slots.
    if op=='open' and sid in sessions:
     try:self._soltar(sid)
     except Exception:pass
    msg=str(e)[:700]  # serviço (04/12): 700, para caber a lista das sessões abertas (na origem, 300)
    if fechadas:msg+=' A sessão parada '+', '.join(f["sessao_id"] for f in fechadas)+' foi fechada para abrir esta.'
    reply.put((False,msg))
    if op=='close_all':return
 def _public(self,url):
  p=urlsplit(url)
  if p.scheme not in ('http','https') or not p.hostname or p.username or p.password:raise ValueError('URL pública obrigatória')
  if self.allow_local_test and p.hostname in ('127.0.0.1','localhost'):return
  if p.port not in (None,80,443):raise ValueError('Porta inválida')
  addresses=socket.getaddrinfo(p.hostname,None)
  if not addresses or any(not ipaddress.ip_address(x[4][0]).is_global for x in addresses):raise ValueError('Rede privada ou endereço indisponível')
 def _snapshot(self,sid,s,light=False,extra=''):
  # light (1.0.51, quiz_em_lote): um passo intermediário do percurso; sem rolagem, captura nem imagens, com as opções do quiz
  # feitas de div/label (extra) além dos botões.
  page=s['page'];s['actions']={};actions=[];frames=[]
  height=page.evaluate('document.documentElement.scrollHeight')
  if not light:
   for y in range(0,min(height,12000),800):page.evaluate('(y)=>window.scrollTo(0,y)',y);page.wait_for_timeout(80)
   page.evaluate('window.scrollTo(0,0)')
  observed_frames=page.frames[:20]
  for fi,frame in enumerate(observed_frames):
   try:
    body=frame.locator('body').evaluate('(e)=>{const t=e.innerText;return {texto:t.slice(0,14000),truncado:t.length>14000}}',timeout=3000)
    text=body['texto']
    rows=frame.locator('a,button,input,select,[role="button"]'+extra)
    for i in range(min(rows.count(),max(0,300-len(actions)))):
     loc=rows.nth(i)
     if not loc.is_visible():continue
     info=loc.evaluate('''e=>({tag:e.tagName.toLowerCase(),tipo:e.type||'',texto:(e.innerText||e.getAttribute('aria-label')||e.placeholder||e.name||'').slice(0,180),href:e.href||'',opcoes:e.tagName==='SELECT'?[...e.options].slice(0,100).map(o=>({valor:o.value,texto:o.text.slice(0,180)})):[]})''')
     if extra and not info['texto'].strip() and info['tag'] not in ('input','select'):continue
     info['restrita']=bool(re.search(r'comprar|finalizar compra|pagar|checkout|cpf|cnpj|password|senha|captcha|c[oó]digo.*verifica|cart[aã]o',info['texto']+' '+info['href']+' '+info['tipo'],re.I))
     aid=uuid.uuid4().hex[:12];s['actions'][aid]=(loc,info);actions.append({'id':aid,**info})
    if light:
     frames.append({'url':frame.url,'texto':text,'players':frame.locator('iframe,vturb-smartplayer,smartplayer,wistia-player').evaluate_all('(es)=>es.slice(0,100).map(e=>({tag:e.tagName,id:e.id,src:e.src||null,mediaId:e.getAttribute("media-id")}))'),'videos':frame.locator('video').evaluate_all('(es)=>es.slice(0,100).map(e=>({src:e.currentSrc,duration:Number.isFinite(e.duration)?e.duration:null}))')})
     continue
    images=frame.locator('img')
    frames.append({'url':frame.url,'texto':text,'texto_truncado':body['truncado'],'players':frame.locator('iframe,vturb-smartplayer,smartplayer,wistia-player').evaluate_all('(es)=>es.slice(0,100).map(e=>({tag:e.tagName,id:e.id,src:e.src||null,mediaId:e.getAttribute("media-id")}))'),'imagens':images.evaluate_all('(es)=>es.slice(0,200).map(e=>({src:e.currentSrc,alt:e.alt.slice(0,300),visivel:!!e.getClientRects().length}))'),'imagens_truncadas':images.count()>200,'videos':frame.locator('video').evaluate_all('(es)=>es.slice(0,100).map(e=>({src:e.currentSrc,duration:Number.isFinite(e.duration)?e.duration:null}))')})
   except Exception:frames.append({'url':frame.url,'estado':'frame_inacessivel'})
  if light:return {'sessao_id':sid,'url_atual':page.url,'acoes':actions,'frames':frames}
  dimensions=page.evaluate('({width:document.documentElement.scrollWidth,height:document.documentElement.scrollHeight})')
  capture_height=max(1,min(dimensions['height'],12000));capture_width=max(1,min(dimensions['width'],1280))
  path=self.root/(sid+'-'+uuid.uuid4().hex[:8]+'.png')
  page.screenshot(path=str(path),clip={'x':0,'y':0,'width':capture_width,'height':capture_height},timeout=10000)
  return {'observado_em':datetime.now(timezone.utc).isoformat(),'rolagem_cobertura_pixels':min(height,12000),'rolagem_parcial':height>12000,'sessao_id':sid,'url_atual':page.url,'http_inicial':s.get('http'),'aviso_navegacao':s.get('navigation_warning'),'historico':s['history'],'acoes':actions,'frames':frames,'captura':str(path),'captura_parcial':dimensions['height']>capture_height or dimensions['width']>capture_width,'frames_truncados':len(page.frames)>len(observed_frames),'limites':{'frames':20,'acoes':300,'texto_por_frame':14000,'imagens_por_frame':200,'players_videos_por_frame':100,'opcoes_por_select':100},'observacao':'Leia os pixels para headline/CTA. Screenshot e texto são uma observação desta variante, não todas as variantes. A navegação pode carregar mídia do player; não é download integral do vídeo. Não clique CTA de compra. CAPTCHA/403 implica pendência.'}
