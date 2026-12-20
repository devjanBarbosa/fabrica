"""Rendered-page evidence. No claim of visibility is inferred from raw HTML."""
import asyncio,base64,ipaddress,socket,time
from urllib.parse import urlsplit

async def public_url(url):
 p=urlsplit(url)
 if p.scheme not in ('http','https') or not p.hostname or p.username or p.password or p.port not in (None,80,443):
  raise ValueError('URL pública HTTP(S) necessária')
 addresses=await asyncio.get_running_loop().getaddrinfo(p.hostname,p.port or (443 if p.scheme=='https' else 80),type=socket.SOCK_STREAM)
 if not addresses or any(not ipaddress.ip_address(a[4][0]).is_global for a in addresses):raise ValueError('Destino não público')

DOM_PROBE=r'''() => {
 const nodes=[]; const visit=root=>{for(const e of root.querySelectorAll('*')){nodes.push(e);if(e.shadowRoot)visit(e.shadowRoot)}};visit(document);
 const visible=e=>{let n=e;while(n){const s=getComputedStyle(n);if(s.clipPath==='inset(100%)'||s.display==='none'||s.visibility==='hidden'||s.visibility==='collapse'||Number(s.opacity)===0||n.hidden)return false;n=n.parentElement||(n.getRootNode().host||null)}const r=e.getBoundingClientRect();return r.width>0&&r.height>0&&e.getClientRects().length>0};
 const buy=/comprar|quero (?:garantir|comprar|adquirir)|garantir (?:minha|meu)|buy now|add to cart|comprar ahora|order now/i;
 const checkout=/pay\.hotmart\.com|checkout\.|pay\.kiwify|payt\.com|pay\.kirvano|pay\.eduzz|cartpanda|samcart|clickbank/i;
 const ctas=nodes.filter(e=>['A','BUTTON','INPUT'].includes(e.tagName)&& (checkout.test(e.href||'')||buy.test((e.textContent||e.value||'').trim()))).map(e=>({texto:(e.textContent||e.value||'').trim().slice(0,180),url:e.href||null,visivel:visible(e)}));
 const players=nodes.filter(e=>e.tagName==='VIDEO'||/VTURB|SMARTPLAYER/.test(e.tagName)||e.tagName==='IFRAME'&&/converteai|vturb|wistia|vidalytics/.test(e.src||''));
 return {ctas,player_visivel:players.some(visible),players:players.length,altura:document.documentElement.scrollHeight,texto_visivel:(document.body.innerText||'').slice(0,2000),iframes: nodes.filter(e=>e.tagName==='IFRAME'&&visible(e)).length};
}'''

async def inspect(url,origin='servidor',channel=None):
 """Fresh context, bounded navigation, no downloads, private-network requests denied."""
 result={'origem':origin,'url_solicitada':url,'estado':'inconclusivo','em':time.time()}
 try:
  await public_url(url)
  from playwright.async_api import async_playwright
  async with asyncio.timeout(55):
   async with async_playwright() as p:
    browser=await p.chromium.launch(headless=True,channel=channel,args=['--disable-dev-shm-usage','--disable-quic'])
    try:
     context=await browser.new_context(viewport={'width':1366,'height':900},service_workers='block',accept_downloads=False)
     async def route(r):
      try:await public_url(r.request.url)
      except Exception:await r.abort();return
      await r.continue_()
     await context.route('**/*',route)
     async def close_socket(ws):await ws.close()
     await context.route_web_socket('**/*',close_socket)
     page=await context.new_page()
     response=await page.goto(url,wait_until='domcontentloaded',timeout=25000)
     result.update(url_final=page.url,http_status=response.status if response else None)
     if not response or response.status>=400:return result
     await page.wait_for_timeout(3000)
     first=await page.evaluate(DOM_PROBE)
     # Scroll to reveal ordinary below-fold/lazy-loaded sections; do not play/seek.
     for _ in range(8):
      await page.mouse.wheel(0,800);await page.wait_for_timeout(150)
     last=await page.evaluate(DOM_PROBE)
     frames=[];frame_error=False
     for frame in page.frames[1:]:
      try:
       element=await frame.frame_element()
       if await element.is_visible():frames.append(await frame.evaluate(DOM_PROBE))
      except Exception:frame_error=True
     ctas=first['ctas']+last['ctas']+[c for f in frames for c in f['ctas']]
     blocked=any(t in last['texto_visivel'].lower() for t in ('verify you are human','access denied','just a moment','verifique se você é humano'))
     state='inconclusivo'
     if not blocked and (first['player_visivel'] or last['player_visivel']) and (any(c['visivel'] for c in ctas) or (not frame_error and last['altura']<=7200)):
      state='compra_visivel' if any(c['visivel'] for c in ctas) else 'compra_oculta' if ctas else 'compra_nao_localizada'
     await page.mouse.wheel(0,-15000)
     shot=await page.screenshot(type='jpeg',quality=55,full_page=last['altura']<=7200)
     result.update(estado=state,inicial=first,apos_rolagem=last,frames=frames,frames_inacessiveis=frame_error,captura_base64=base64.b64encode(shot).decode(),captura_mime='image/jpeg',temporizacao_segundos=None,observacao='Estado sem avançar o vídeo; não prova momento de liberação. Iframes e sobreposições podem exigir revisão visual.')
    finally:await browser.close()
 except Exception as e:result['erro']=type(e).__name__+': '+str(e)[:220]
 return result
