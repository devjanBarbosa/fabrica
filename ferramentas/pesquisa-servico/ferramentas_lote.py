"""Etapa B do serviço de pesquisa: lote, escala e orgânico.

coletar_anuncios_lote, medir_sinais_campanhas, ler_reclamacao_pesquisa, priorizar_consultas_pesquisa, selecionar_videos_organicos,
selecionar_comentarios_organicos, pesquisar_organico_youtube, coletar_comentarios_organicos, coletar_comentarios_youtube,
minerar_youtube, minerar_tiktok e minerar_instagram.

O corpo de cada uma é o de client/local_tools.py do DerickAI 2.0.1, com o mesmo nome, a mesma descrição e os mesmos parâmetros (o teste
confere contra a origem), e estas trocas (lista completa no ORIGEM.md):
- CID, PID, EID e DATA viram _cid(), _pid(), _eid() e dados(), da chamada que está rodando;
- o que ia ao servidor de acesso (`signed('POST','/research/…')`, `/research/meta/lote`) roda no mesmo processo: pesquisa_gateway.py
  (os mineradores e o Similarweb) e mineracao_servidor.py (o lote);
- as threads que a origem abre (o lote, os provedores do medir_sinais_campanhas) levam a conta e a conversa de quem chamou;
- a espera dentro de uma chamada fica abaixo do corte de 5 minutos do central (PESQUISA_ESPERA_MAXIMA_S, padrão 240 s): o lote e a
  medição em andamento se retomam sem pagar de novo (o mesmo pedido, ou o lote_id);
- ler_reclamacao_pesquisa chamava /research-v2/reclamacao_pagina, rota que não existe no servidor de acesso; o Reclame Aqui vai pela
  busca na web (decisão de Derick, 30/11), e a ferramenta responde isso, com o caminho validado (buscar_web com site:).
"""
import re
from core import *
from local_tools import mcp, logged, _cid, _pid, _eid, _LIMITE_RESPOSTA
import contexto

# A espera mais longa dentro de uma chamada. O central espera o serviço até GARYBOT_PESQUISA_TEMPO_MS (480 s), mas a borda do Railway
# fecha o pedido da máquina depois de 5 minutos sem nenhum byte; o servidor.py responde de qualquer jeito até PESQUISA_TETO_RESPOSTA_S.
ESPERA_MAXIMA_S = int(os.environ.get('PESQUISA_ESPERA_MAXIMA_S', '240'))


def _com_a_chamada(fn):
    """A função roda em outra thread (pool da origem) com a conta e a conversa de quem chamou a ferramenta."""
    chamada = contexto.atual()
    def rodar(*a, **k):
        marca = contexto.definir(chamada)
        try:
            return fn(*a, **k)
        finally:
            contexto.voltar(marca)
    return rodar


def _research(op, args):
    """O _research da origem (local_tools.py), com o servidor de acesso no mesmo processo (pesquisa_gateway.pesquisar). Inclui o ramo
    dos comentários orgânicos (documento legível e original guardado), que o _research da Etapa A não precisava."""
    # No DerickAI: signed('POST','/research/'+op, …) e raise_for_status. Aqui, ErroDoServico, com o código e a mensagem.
    from pesquisa_gateway import pesquisar
    data = pesquisar(op, args)
    if data.get('erro') or data.get('error'): return data
    if data.get('coleta_id') and data.get('estado') not in ('SUCCEEDED', 'FAILED', 'ABORTED', 'TIMED-OUT'):
        return {**data, 'proximo_passo': 'Repita esta mesma ferramenta com coleta_id para consultar, sem iniciar nova coleta paga.'}
    if op != 'imagem':
        text = '# Resultado de coleta\n\n' + json.dumps(data, ensure_ascii=False, indent=2)
        if op == 'comentarios_organicos':
            from collection_document import comments_markdown
            atomic(dados() / 'receipts' / ('coleta-original-' + uid() + '.json'), data)
            text = comments_markdown(data)
        doc = save_doc(_cid(), _pid(), 'coleta-' + op + '-' + uid()[:8] + '.md', text, 'Comentários do YouTube' if op == 'comentarios_organicos' else 'Coleta de ' + op, 'parcial')
        event(_eid(), 'artefato', doc)
        items = data.get('itens', data.get('noticias', []))
        return {'estado': data.get('estado', 'concluido'), 'total': len(items), 'amostra': items[:100] if op == 'comentarios_organicos' else items[:15], 'documento': doc, **{k: data[k] for k in ('coleta_id', 'inicio', 'proximo_inicio', 'total_coletado', 'completo') if k in data}, 'observacao': 'Resultado bruto desta página salvo integralmente; leia por partes e use proximo_inicio quando presente. Dataset concluído não prova esgotamento do YouTube. Métricas ausentes não equivalem a zero.'}
    return data

# ------------------------------------------------------------------ mineradores e comentários (Apify)

@mcp.tool()
def minerar_tiktok(keywords:list[str]|None=None,pais:str='BR',limite:int=10,coleta_id:str='')->dict:
 """Busca TikTok por até 5 palavras-chave, até 30 resultados por busca. Sem lista fixa de perfis. Para acompanhar use coleta_id."""
 return logged('minerar_tiktok',{},lambda:_research('tiktok',{'keywords':keywords or [],'pais':pais,'limite':limite,'coleta_id':coleta_id}))

@mcp.tool()
def minerar_youtube(canais:list[str]|None=None,keywords:list[str]|None=None,pais:str='BR',limite:int=10,coleta_id:str='',idioma:str='')->dict:
 """Minera vídeos por canais (@handle/URL) e/ou termos de busca, até 5 de cada e 30 por fonte. Métricas retornadas precisam de análise de relevância. Consulte depois com coleta_id. idioma: o do país (de, it, fr…); vazio = português no Brasil e inglês nos outros países."""
 return logged('minerar_youtube',{'keywords':keywords or [],'coleta_id':coleta_id},lambda:_research('youtube',{'canais':canais or [],'keywords':keywords or [],'pais':pais,'limite':limite,'coleta_id':coleta_id,**({'idioma':idioma} if idioma else {})}))

@mcp.tool()
def pesquisar_organico_youtube(keywords:list[str]|None=None,pais:str='BR',limite:int=30,coleta_id:str='',inicio:int=0)->dict:
 """Skill04: até 5 keywords por chamada, filtro nativo Este ano, ordem views. Limite bruto 1–300 por termo; seis úteis são selecionados depois. País é recorte editorial a conferir, não filtro geográfico garantido pelo actor. Com coleta_id/inicio apenas consulta dataset; para aprofundar iniciar nova coleta com limite maior e deduplicar IDs."""
 return logged('pesquisar_organico_youtube',{'keywords':keywords or [],'coleta_id':coleta_id},lambda:_research('youtube_organico',{'keywords':keywords or [],'pais':pais,'limite':limite,'coleta_id':coleta_id,'inicio':inicio}))

@mcp.tool()
def coletar_comentarios_organicos(video_urls:list[str]|None=None,limite:int=20,coleta_id:str='',inicio:int=0)->dict:
 """Skill04: Apidojo, comentários principais de UM vídeo por chamada, 1–1000 brutos. Guardar dez úteis; descartar ruído. Se faltarem, nova coleta com limite maior e deduplicar IDs (não há cursor YouTube). coleta_id/inicio pagina dataset já pago. Não confundir término do actor com todos os comentários existentes."""
 return logged('coletar_comentarios_organicos',{'video_urls':video_urls or [],'coleta_id':coleta_id},lambda:_research('comentarios_organicos',{'video_urls':video_urls or [],'limite':limite,'coleta_id':coleta_id,'inicio':inicio}))

@mcp.tool()
def selecionar_videos_organicos(buscas:list[dict])->dict:
 """Aplica limites da Skill04 às 20 buscas revisadas. Cada busca: keyword, estado, esgotada (YouTube, não dataset), videos. Vídeo: id, views, pertinente, periodo_valido, mercado_compativel, motivo com evidência. Retorna até seis novos por keyword e todas as origens. Não substitui revisão editorial."""
 from organic_youtube import select_videos
 return logged('selecionar_videos_organicos',{},lambda:select_videos(buscas))

@mcp.tool()
def selecionar_comentarios_organicos(comentarios:list[dict],revisoes:dict,grupos:list[dict]|None=None)->dict:
 """Comentários brutos em ordem TOP: id, video_id, text, author_id, fonte. revisoes por ID: util boolean e motivo concreto. Seleciona dez únicos úteis/vídeo. grupos opcionais: ideia e comentario_ids aceitos; conta ocorrências/autores/vídeos sem inventar fontes."""
 from organic_youtube import select_comments,summarize_groups,normalize_comments
 def run():
  rows=normalize_comments(comentarios) if comentarios and 'inputSource' in comentarios[0] else comentarios
  out=select_comments(rows,revisoes)
  out['grupos']=summarize_groups(out['comentarios'],grupos or [])
  return out
 return logged('selecionar_comentarios_organicos',{},run)

@mcp.tool()
def minerar_instagram(perfis:list[str]|None=None,janela_dias:int=7,limite:int=10,coleta_id:str='')->dict:
 """Coleta posts públicos de até 5 perfis informados ou encontrados na pesquisa; janela padrão 7 dias. Não há perfis pré-cadastrados. Até 30 posts por perfil. Consulte depois com coleta_id."""
 return logged('minerar_instagram',{},lambda:_research('instagram',{'perfis':perfis or [],'janela_dias':janela_dias,'limite':limite,'coleta_id':coleta_id}))

@mcp.tool()
def coletar_comentarios_youtube(video_urls:list[str]|None=None,limite:int=5,pais:str='BR',coleta_id:str='',idioma:str='')->dict:
 """Coleta comentários públicos de 1 a 10 vídeos específicos, até 100 por vídeo. URLs podem vir do usuário ou da mineração anterior. Consulte depois com coleta_id. idioma: o do país (de, it, fr…); vazio = português no Brasil e inglês nos outros países."""
 return logged('coletar_comentarios_youtube',{},lambda:_research('comentarios_youtube',{'video_urls':video_urls or [],'limite':limite,'pais':pais,'coleta_id':coleta_id,**({'idioma':idioma} if idioma else {})}))

# ------------------------------------------------------------------ Reclame Aqui: a página da reclamação

_SEM_NAVEGADOR=('Abrir a página da reclamação do Reclame Aqui não faz parte do ScaleBrain: por decisão, o Reclame Aqui vai pela busca '
                'na web (o site barra robô de nuvem). Nada foi aberto nem cobrado. Use o caminho validado: '
                'buscar_web(\'site:www.reclameaqui.com.br "<produto>"\') e o mesmo com o expert, confira no título e no trecho o vínculo '
                'e a data, e conte com contar_reclamacoes_pesquisa (origem google). Registre como pendência o que só a página confirmaria.')

@mcp.tool()
def ler_reclamacao_pesquisa(url:str,identificadores:list[str],ano:int|None=None)->dict:
 """Abre reclamação e extrai data de publicação/contexto. Exige conferir vínculo com produto ou mecanismo; correspondência de nome sozinho não comprova identidade. Bloqueio deve ser registrado como pendência."""
 # No DerickAI: _research_v2('reclamacao_pagina', …) → /research-v2/reclamacao_pagina, rota que não existe no código do servidor de
 # acesso (pelo código, a chamada falhava). O Reclame Aqui vai pela busca na web (Derick, 30/11; REN-E021). Responde como a origem
 # responde a ferramenta não configurada: {'erro': …}, sem exceção, para o modelo seguir pelo caminho validado.
 return logged('ler_reclamacao_pesquisa',{'url':url,'ano':ano},lambda:{'erro':_SEM_NAVEGADOR,'url':url,'pendencia':'leitura da página da reclamação (o que só a página confirmaria)'})

# ------------------------------------------------------------------ medir_sinais_campanhas (1.0.52, sinais_em_lote)
# Os provedores reais da medição em lote (connectors/sinais_lote.py). Erro de acesso, crédito ou limite (401, 402, 403, 429) vira
# Parar: nenhuma chamada paga nova começa depois dele. O 429 de "Aguarde as operações em andamento" era o limite de 4 chamadas
# simultâneas por membro no servidor de acesso (que o serviço não tem): o código continua igual, esperando e tentando de novo.
_SINAIS_OCUPADO='operações em andamento'
def _sinais_parar(exc):
 from connectors.sinais_lote import Parar
 status=getattr(exc,'status_code',None) or (int(m.group(1)) if (m:=re.search(r'HTTP (\d{3})',str(exc))) else None)
 if _SINAIS_OCUPADO in str(exc):return exc
 return Parar(str(exc)[:240]) if status in (401,402,403,429) else exc
def _sinais_com_espera(fn,tentativas=5,dormir=time.sleep):
 for i in range(tentativas):
  try:return fn()
  except Exception as exc:
   if _SINAIS_OCUPADO not in str(exc) or i==tentativas-1:raise _sinais_parar(exc) from None
   dormir(2*(i+1))
def _trafego_do_servidor(args):
 """No DerickAI: signed('POST','/research/trafego',…).json(): a resposta do servidor de acesso, ou o GatewayError (a mensagem do
 servidor e o código) quando ele respondia erro. Aqui, a mesma operação no mesmo processo, com o mesmo erro."""
 from pesquisa_gateway import pesquisar,ErroDoServico
 from mineracao_servidor import ErroDoAcesso
 try:return pesquisar('trafego',args)
 except ErroDoServico as e:raise ErroDoAcesso(e.detail,e.status_code) from None
def _sinais_trafego(args):
 return _sinais_com_espera(lambda:_trafego_do_servidor(args))
def _sinais_trends(termo,geo,tipo='TIMESERIES',periodo='today 12-m'):
 from serpapi_trends import query
 key=os.getenv('SERPAPI_KEY') or os.getenv('SERPAPI_API_KEY')
 if not key:raise ValueError('Google Trends indisponível neste computador (sem chave); não é interesse zero.')
 result=_sinais_com_espera(lambda:query(key,consulta=termo,geo=geo,periodo=periodo,tipo=tipo,idioma='pt' if geo=='BR' else 'en'))
 receipt={'id':uid(),'fonte':'Google Trends via SerpAPI','em':now(),'conversa_id':_cid(),'execucao_id':_eid(),'origem':'medir_sinais_campanhas',**result}
 # O mesmo formato de consultar_google_trends (detectar_picos_trends lê dados) e legível por ler_resultado_ferramenta.
 put('receipts',receipt['id'],{**receipt,'ferramenta':'consultar_google_trends','resultado_integral':result})
 return receipt
def _sinais_inventario(url):
 from research_inspection import inspect_resources,PublicFetcher
 return inspect_resources(url,PublicFetcher(deadline=40).get)
def _sinais_duracao(url):
 from research_inspection import PublicFetcher,hls_duration
 return hls_duration(url,PublicFetcher(deadline=30).get)
def _sinais_provedores():
 from connectors.sinais_lote import Provedores
 # Serviço: cada provedor roda nas threads do sinais_lote com a conta e a conversa de quem chamou.
 return Provedores(trafego_iniciar=_com_a_chamada(lambda dominios:_sinais_trafego({'dominios':dominios})),
                   trafego_consultar=_com_a_chamada(lambda coleta,inicio:_sinais_trafego({'coleta_id':coleta,'inicio':inicio})),
                   trends=_com_a_chamada(lambda termo,geo:_sinais_trends(termo,geo)),
                   relacionadas=_com_a_chamada(lambda termo,geo:_sinais_trends(termo,geo,'RELATED_QUERIES','today 1-m')),
                   inventario=_com_a_chamada(_sinais_inventario),duracao=_com_a_chamada(_sinais_duracao))

@mcp.tool()
def medir_sinais_campanhas(campanhas:list[dict],periodo:str,espera_maxima_segundos:int=240,lote_id:str='')->dict:
 """Mede numa chamada só os sinais de escala de todas as campanhas e já devolve a classe de cada uma, pela mesma regra de classificar_campanha_pesquisa. Cada campanha: {id, url (a URL exata da VSL), dominio (o do sinal de anúncios e tráfego; padrão = o domínio registrável da url), elegibilidade (as chaves de classificar_campanha_pesquisa: pais_correto, mercado_correto, player_aceito, compra_oculta, e_vsl, duracao_segundos, pais), identidade_atual_confirmada, anuncios (anúncios ativos do domínio, da tabela do coletar_anuncios_lote) e fonte_anuncios, termos_trends (até 3: produto, expert, nome chiclete), url_m3u8 (opcional), sinais (os já conferidos no formato de classificar_campanha_pesquisa: reclame_aqui, usuario, trends confirmado)}. Em código e em paralelo: primeiro player, variantes e duração (sem custo; a duração medida entra na elegibilidade quando faltar); depois, só nas elegíveis, Similarweb (sinal de domínio, só com identidade confirmada) e Trends (série de 12 meses por termo, pico candidato nos últimos 30 dias e pesquisas relacionadas). Espera as coletas por dentro até espera_maxima_segundos (máximo 480); o que não chegar volta como pendência, nunca como zero. Trends nunca conta sozinho: confira as relacionadas e, se ligadas à oferta, passe o sinal de trends em sinais e chame de novo com o lote_id (nada medido é pago de novo; a coleta em andamento é retomada). Devolve a tabela (classe, sinais com valor, fonte e data, faltantes, pendências) e o lote_id, que é também o recibo com o detalhe (ler_resultado_ferramenta). Confira a tabela antes de escrever a classe."""
 def run():
  from connectors import sinais_lote as sl
  CID,EID=_cid(),_eid()
  validas=sl.validar(campanhas)
  estado=None;ident=str(lote_id or '').strip()
  if ident:
   anterior=get('receipts',ident)
   if not anterior or anterior.get('conversa_id')!=CID or anterior.get('ferramenta')!='medir_sinais_campanhas':
    raise ValueError('lote_id ausente ou de outra conversa.')
   estado=anterior.get('resultado_integral')
  else:ident=uid()
  def gravar(e):put('receipts',ident,{'id':ident,'conversa_id':CID,'execucao_id':EID,'ferramenta':'medir_sinais_campanhas','em':now(),'resultado_integral':e})
  # Serviço: a espera fica abaixo do corte de 5 minutos do central (a origem aceitava até 480 s). O que não chegar volta como
  # pendência, e a chamada seguinte com o lote_id retoma sem pagar de novo, como na origem.
  # Correções de 30/11: 30 s de folga para o Trends e a tabela, que rodam depois ou junto da espera do Similarweb.
  espera=max(0,min(int(espera_maxima_segundos),ESPERA_MAXIMA_S-30))
  r=sl.medir(validas,periodo,_sinais_provedores(),_com_a_chamada(gravar),estado=estado,aviso=_com_a_chamada(lambda texto:event(EID,'andamento',texto)),
             espera_s=espera,lote_id=ident)
  r=sl.para_resposta(r,_LIMITE_RESPOSTA-1500)
  return {**r,'recibo_id':ident}
 return logged('medir_sinais_campanhas',{'campanhas':len(campanhas) if isinstance(campanhas,list) else 0,'periodo':periodo,'lote_id':lote_id},run)

@mcp.tool()
def priorizar_consultas_pesquisa(cobertura:list[dict])->dict:
 """Ordena consultas que trouxeram novos destinos e ainda permitem aprofundamento. Não afirma exaustividade nem inicia cobrança. Exige contagens medidas por coleta."""
 from research_rules import next_queries
 return logged('priorizar_consultas_pesquisa',{},lambda:next_queries(cobertura))

# ------------------------------------------------------------------ coletar_anuncios_lote (1.0.50, mineracao_lote)

@mcp.tool()
def coletar_anuncios_lote(consultas:list[dict],limite_por_consulta:int=100)->dict:
 """Coleta de uma vez o plano de buscas inteiro na biblioteca de anúncios: até 30 buscas, cada uma {url: a URL da biblioteca com os filtros (como planejar_buscas_vsl devolve), pais, rotulo} ou {consulta, pais}. As buscas rodam ao mesmo tempo no servidor e cada busca pronta aparece na tela na hora. Devolve a tabela consolidada curta (anunciante, domínio, anúncios únicos, buscas) e o recibo_id com o detalhe integral (ler_resultado_ferramenta), mais um recibo por busca para consolidar_anuncios_pesquisa. Uma chamada substitui a coleta página por página; não repita as buscas. Ausência no resultado não prova que o anunciante parou."""
 def run():
  from connectors import mineracao_lote as lote
  CID,EID=_cid(),_eid()
  validas=lote.validar(consultas,limite_por_consulta)
  rotulos={i:c.get('rotulo') or c.get('consulta') or c.get('url') for i,c in enumerate(validas)}
  event(EID,'andamento',f'Disparando {len(validas)} buscas ao mesmo tempo')
  def mostrar(busca,itens):
   # O mesmo evento da coleta antiga: o painel mostra os anúncios da busca na hora, em partes de 20.
   ident=str(busca.get('coleta_id') or f"lote-{busca['indice']}")
   for i in range(0,max(1,len(itens)),20):
    event(EID,'pesquisa_resultado',{'ferramenta':'coletar_anuncios_lote','resultado':{'coleta_id':ident,'estado':'SUCCEEDED','itens':itens[i:i+20],
          'inicio':i,'completo':i+20>=len(itens),'consulta':rotulos.get(busca['indice'])}})
  # Serviço: o acompanhamento termina antes do corte de 5 minutos do central (na origem, até 15 minutos); o lote continua rodando
  # no serviço, e a mesma chamada de novo retoma o lote, sem pagar outra vez (mineracao_servidor.iniciar).
  # Correções de 30/11: o acompanhamento para 40 s antes do teto e a leitura das buscas prontas 20 s antes (a leitura das páginas
  # de várias buscas de 100 anúncios, depois do prazo, podia passar do corte); as que faltarem vêm na próxima chamada.
  final,itens=lote.coletar(validas,limite_por_consulta,lambda texto:event(EID,'andamento',texto),mostrar,prazo_s=max(1,ESPERA_MAXIMA_S-40),
                           leitura_ate_s=max(1,ESPERA_MAXIMA_S-20))
  if final.get('estado')=='pronto':
   import mineracao_servidor
   mineracao_servidor.marcar_entregue(final['lote_id'])  # entregue: o mesmo pedido de novo é um lote novo, como na origem
  recibos=[]
  for i,lista in sorted(itens.items()):
   rid=uid();put('receipts',rid,{'id':rid,'conversa_id':CID,'ferramenta':'coletar_anuncios_meta','origem':'coletar_anuncios_lote','em':now(),
       'resultado_integral':{'coleta_id':f"{final['lote_id']}-{i}",'consulta':rotulos.get(i),'itens':lista,'completo':True}})
   recibos.append({'indice':i,'rotulo':rotulos.get(i),'recibo_id':rid,'anuncios':len(lista)})
  tabela,unicos,repetidos=lote.tabela_local(itens,rotulos)
  if isinstance(final.get('tabela'),list) and final['tabela']:tabela=final['tabela']
  buscas=[{k:b.get(k) for k in ('indice','rotulo','estado','coletados','erro') if b.get(k) is not None} for b in final.get('buscas') or [] if isinstance(b,dict)]
  rid=uid();put('receipts',rid,{'id':rid,'conversa_id':CID,'ferramenta':'coletar_anuncios_lote','em':now(),
      'resultado_integral':{'lote_id':final['lote_id'],'estado':final.get('estado'),'buscas':buscas,'tabela':tabela,'recibos_por_busca':recibos,
                            'itens_por_busca':{str(k):v for k,v in itens.items()}}})
  return {'lote_id':final['lote_id'],'estado':final.get('estado'),'buscas_prontas':sum(1 for b in buscas if b.get('estado')=='pronta') or len([i for i in itens if itens[i]]),
          'buscas_total':len(validas),'buscas':buscas,'anuncios_unicos':unicos,'repetidos_removidos':repetidos,'anunciantes':len(tabela),
          'tabela':tabela[:80],'tabela_completa':len(tabela)<=80,'recibo_id':rid,'recibos_por_busca':recibos,
          **({'erro':'O lote terminou com erro: '+str(final.get('erro'))[:300]} if final.get('estado')=='erro' else {}),
          **({'continuar':'O lote ainda roda no servidor (esta resposta sai antes do corte de ~4 minutos de uma chamada; não é falha). As buscas já lidas estão nos recibos; as outras vêm na próxima chamada. Chame coletar_anuncios_lote de novo com as mesmas buscas e o mesmo limite, até estado=pronto: é o mesmo lote, sem pagar outra vez. Não feche a tabela nem descarte anunciante antes disso.'} if final.get('estado')=='rodando' else {}),
          'observacao':'Tabela consolidada por anunciante e domínio; o detalhe de cada anúncio está nos recibos. Total coletado não é o total da biblioteca.'}
 return logged('coletar_anuncios_lote',{'buscas':len(consultas) if isinstance(consultas,list) else 0,'limite_por_consulta':limite_por_consulta},run)
