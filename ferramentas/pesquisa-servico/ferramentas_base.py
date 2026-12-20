"""Etapa B do serviço de pesquisa: as ferramentas de base do método, que na máquina vinham do programa do DerickAI 2.0.1.

listar_skills, carregar_skill_v2, consultar_metodo, ler_arquivo, listar_arquivos, salvar_artefato, salvar_resultado_estruturado,
editar_artefato, atualizar_tarefa, salvar_memoria, buscar_artefatos, visualizar_imagem e visualizar_paginas_pdf.

O corpo de cada uma é o de client/local_tools.py da origem, com o mesmo nome, a mesma descrição e os mesmos parâmetros (o teste confere
contra a origem), e estas trocas (lista completa no ORIGEM.md):
- CID, PID, EID e DATA viram _cid(), _pid(), _eid() e dados(), da chamada que está rodando (como na Etapa A);
- GUARD (uma por processo no DerickAI) vira guarda(), uma por conversa, com as leituras feitas na máquina (guarda.py);
- as skills são as cópias do ScaleBrain (core.SKILLS_RAIZ/skills, montadas por skills_do_servico.py), não client/skills/;
- consultar_metodo lê as 192 peças que o servidor de acesso serve, baixadas dele para metodo-derickai/metodo/ (os mesmos arquivos e o
  mesmo índice; correções de 30/11), em vez de pedir ao servidor; sem o limite diário de leituras (o uso fica no central);
- as skills são as 5 de pesquisa de fabrica/skills/ e as outras do DerickAI, copiadas como estão (metodo-derickai/skills/; correções
  de 30/11), montadas juntas por skills_do_servico.py;
- ler_arquivo não lê os resultados de ferramenta do Claude Code na máquina (runtime/claude/projects/…/tool-results): o serviço não
  tem essa pasta; o Brain lê esses arquivos com o Read;
- os recursos liga-desliga ficaram todos ligados: as versões trocadas no fim da origem (salvar_artefato enxuto, salvar_resultado_
  estruturado por partes, consultar_metodo em lote) são as que entram.
"""
import re
from core import *
from local_tools import mcp, logged, _cid, _pid, _eid, recurso_ligado
from guarda import guarda
from connectors import limites

# ------------------------------------------------------------------ auxiliares da origem (também usados pela VSL e pelo repertório)

def media_path(ref):
 from connectors.project_media import resolve_media
 return resolve_media(ROOT,dados(),ref,_cid(),_pid(),all_items('uploads'))

def _meu_documento(documento_id):
 d=get('documents',safe_part(documento_id)) if documento_id else None
 if not d or d.get('media_only') or not (d.get('conversa_id')==_cid() or (_pid() and d.get('project_id')==_pid())):
  raise ValueError('Documento não encontrado nesta conversa ou projeto: '+str(documento_id))
 return d

def allowed_file(caminho):
 CID,PID=_cid(),_pid()
 p=(SKILLS_RAIZ/caminho).resolve()
 if p.is_relative_to((SKILLS_RAIZ/'skills').resolve()) and p.is_file():return p
 # No DerickAI: runtime/claude/projects/<conversa>/tool-results (arquivos do Claude Code na máquina). O serviço não tem essa pasta.
 for d in all_items('documents'):
  f=(dados()/'docs'/d['pid']/d['arquivo']).resolve()
  if (p==f or caminho in (d['referencia'],d['id'])) and (d['conversa_id']==CID or (PID and d.get('project_id')==PID)):return f
 c=get('conversations',CID) or {}
 uploads=[get('uploads',i) for i in c.get('uploads',[])]+((get('projects',PID) or {}).get('arquivos',[]) if PID else [])
 for u in uploads:
  if u and u.get('texto_path') and p in ((ROOT/u['texto_path']).resolve(),(ROOT/u['caminho']).resolve()):
   target=(ROOT/u['texto_path']).resolve()
   if not u.get('estado_extracao'):
    from connectors.document_input import extract
    text,meta=extract((ROOT/u['caminho']).resolve());target.write_text(text,encoding='utf-8');u.update(meta,chars_total=len(text));put('uploads',u['id'],u)
   return target
 raise ValueError('Arquivo fora do contexto. Para recuperar outra conversa, use buscar_artefatos com um pedido explícito do usuário.')

_MIDIA=('.mp4','.mov','.webm','.m4v','.mkv','.avi','.mp3','.m4a','.wav','.aac','.ogg','.opus','.flac')

def _texto_da_fonte(fonte):
 """Peça só em texto (como na 1.3.0): texto colado, documento desta conversa ou arquivo de texto anexado. None se é mídia."""
 CID,PID=_cid(),_pid()
 ref=fonte.strip()
 if ref.startswith(('http://','https://')):return None
 if '\n' in ref or len(ref)>600:return fonte
 d=get('documents',ref) if re.fullmatch(r'[A-Za-z0-9_-]{1,80}',ref) else None
 if d and not d.get('media_only') and (d.get('conversa_id')==CID or (PID and d.get('project_id')==PID)):return doc_text(d)
 c=get('conversations',CID) or {}
 anexos=[get('uploads',i) for i in c.get('uploads',[])]+(((get('projects',PID) or {}).get('arquivos',[])) if PID else [])
 for u in [a for a in anexos if a]:
  if ref not in (u.get('id'),u.get('caminho'),u.get('nome'),u.get('url'),u.get('texto_path')):continue
  if Path(str(u.get('caminho') or u.get('nome') or '')).suffix.lower() in _MIDIA or str(u.get('mime','')).startswith(('video/','audio/')):return None
  return allowed_file(u.get('texto_path') or u['caminho']).read_text(encoding='utf-8')
 if Path(ref).suffix.lower() in ('.txt','.md','.docx','.pdf','.doc','.rtf'):
  return allowed_file(ref).read_text(encoding='utf-8')
 return None

# ------------------------------------------------------------------ skills

@mcp.tool()
def listar_skills()->list:
 """Catálogo local de métodos. Leia a skill correta antes de executar."""
 return [{**{k:v for k,v in s.items() if k!='manifest'}, 'recursos_do_metodo': [{'path':r.get('path'),'required':r.get('required',False)} for r in s.get('manifest',{}).get('resources',[]) if r.get('required') or r.get('on_unavailable')=='block']} for s in catalog()]

@mcp.tool()
def carregar_skill_v2(skill_id:str,escopo:str="",recursos_necessarios:list[str]|None=None)->dict:
 """Carrega a especialista desta etapa. Declare escopo e módulos pertinentes em recursos_necessarios (relativos ao pacote). Obrigatórios entram automaticamente. Leia-os com ler_arquivo antes de concluir. Não usar orquestradora como substituição de especialista."""
 def run():
  entries=catalog()
  matches=[s for s in entries if s['id']==skill_id] or [s for s in entries if s['nome']==skill_id]
  if not matches:return {'erro':'Skill não encontrada. Consulte listar_skills; não substitua a tarefa por outra skill.'}
  if len(matches)>1:return {'erro':'Mais de uma skill usa esse nome. Escolha o id exato de listar_skills.','opcoes':[{'id':s['id'],'nome':s['nome'],'origem':s.get('origem')} for s in matches]}
  s=matches[0];p=SKILLS_RAIZ/s['caminho']
  protocolo=guarda().load(s,escopo,recursos_necessarios,record_skill=False)
  resources=[{'caminho':str(f.relative_to(SKILLS_RAIZ)),'bytes':f.stat().st_size,'sha256':hashlib.sha256(f.read_bytes()).hexdigest()} for f in p.parent.rglob('*') if f.is_file()]
  event(_eid(),'andamento',f"Método carregado: {s['nome']} · {s['version']}")
  mutate('conversations',_cid(),lambda c:c.update(active_skill={'id':s['id'],'version':s['version'],'sha256':s['sha256']}))
  return {**{k:v for k,v in s.items() if k!='manifest'},'protocolo_verificacao':protocolo,'conteudo':p.read_text(encoding='utf-8'),'recursos':resources,'observacao':'IDs/caminhos são internos. Leia todos os recursos obrigatórios com ler_arquivo. Use as ferramentas disponíveis; declare dependências ausentes.'}
 result=logged('carregar_skill',{'skill_id':skill_id},run)
 if isinstance(result,dict) and 'conteudo' in result:
  text=result['conteudo'];guarda().record_read(SKILLS_RAIZ/result['caminho'],text,0,len(text))
 return result

@mcp.tool()
def listar_arquivos(busca:str="")->dict:
 """Lista materiais já importados nesta conversa/projeto, sem reenviar. Filtre por nome ou pasta de origem com busca. Subpastas selecionadas pelo usuário ficam em origem_relativa. Não é uma busca irrestrita no computador."""
 CID,PID=_cid(),_pid()
 c=get('conversations',CID) or {}
 docs=[d for d in all_items('documents') if d['conversa_id']==CID or (PID and d.get('project_id')==PID)]
 anexos=[get('uploads',i) for i in c.get('uploads',[])]
 if PID:anexos+=((get('projects',PID) or {}).get('arquivos',[]))
 anexos=[a for a in anexos if a]
 if busca:
  q=busca.casefold()
  anexos=[a for a in anexos if q in (a.get('nome','')+' '+a.get('origem_relativa','')).casefold()]
  docs=[d for d in docs if q in (d.get('titulo','')+' '+d.get('arquivo','')).casefold()]
 return {'anexos':anexos,'documentos':docs,'projeto':get('projects',PID) if PID else None}

@mcp.tool()
def ler_arquivo(caminho:str,inicio:int=0,limite:int=50000)->dict:
 """Lê um arquivo textual autorizado. Retorna total e próximo offset para leitura integral, sem corte silencioso."""
 def run():
  p=allowed_file(caminho);txt=p.read_text(encoding='utf-8')
  if inicio<0 or inicio>len(txt):raise ValueError('Offset fora do arquivo')
  end=min(len(txt),inicio+max(1000,min(limite,45000)))
  if p.is_relative_to((SKILLS_RAIZ/'skills').resolve()):guarda().record_read(p,txt,inicio,end)
  return {'caminho':caminho,'texto':txt[inicio:end],'inicio':inicio,'fim':end,'total':len(txt),'completo':end==len(txt),'proximo_inicio':end if end<len(txt) else None}
 # This response is already an explicit bounded slice. A second receipt wrapper
 # would certify reading characters that the model never actually received.
 return write_tool_result(_eid(),'ler_arquivo',{'caminho':caminho},run)

# ------------------------------------------------------------------ documentos

@mcp.tool()
def salvar_artefato(nome_arquivo:str,conteudo:str,titulo:str='',estado:str='concluido',skill_id:str='')->dict:
 """Salva documento e versão. Conclusão exige leituras e salvar_resultado_estruturado prévio com mesmo nome_arquivo, skill_id e conteudo_markdown idêntico. Use parcial para preservar trabalho ainda incompleto. Não exponha dados técnicos no texto."""
 def run():
  guarda().before_save(slug(Path(nome_arquivo).stem),conteudo,estado,skill_id)
  d=save_doc(_cid(),_pid(),nome_arquivo,conteudo,titulo,estado)
  d=mutate('documents',d['id'],lambda row:row.update(tipo='documento'))
  event(_eid(),'artefato',d)
  return {**d,'salvo':True,'url':f"/#/conversa/{_cid()}/doc/{d['pid']}/{d['arquivo']}"}
 return logged('salvar_artefato',{'nome_arquivo':slug(Path(nome_arquivo).stem)+'.md'},run)

@mcp.tool()
def buscar_artefatos(pedido_do_usuario:str,documento_id:str='',inicio:int=0,sha256:str='')->dict:
 """Recupera documentos de outros chats SOMENTE quando o usuário pedir. Sem documento_id lista 20 metadados por página; percorra proximo_inicio. Escolha os IDs pertinentes e repita com documento_id para ler 16000 caracteres por parte. Na continuação envie inicio=proximo_inicio e sha256 retornado, até completo=true. Catálogo não é leitura do conteúdo; relevância é decidida pelo modelo, não por regex. Não envia todos os documentos ao contexto."""
 if not pedido_do_usuario.strip():raise ValueError('Informe o pedido explícito de recuperação do usuário')
 if type(inicio) is not int or inicio<0:raise ValueError('Offset inválido')
 # No serviço, "outros chats" são as outras conversas desta conta (as outras execuções). Outra conta nunca entra.
 if not documento_id:
  docs=sorted(_documentos_da_conta(),key=lambda d:d['id'])
  if inicio>len(docs):raise ValueError('Offset fora do catálogo; consulte a primeira página novamente')
  end=min(inicio+20,len(docs))
  fields=('id','titulo','arquivo','conversa_id','project_id','version','sha256','atualizado_em')
  return {'documentos':[{k:d.get(k) for k in fields} for d in docs[inicio:end]],'inicio':inicio,'total':len(docs),'proximo_inicio':end if end<len(docs) else None,'conteudo_lido':False,'orientacao':'Escolha um documento_id pertinente e leia suas partes nesta mesma ferramenta; o catálogo não inclui o texto.'}
 if inicio and not sha256:raise ValueError('Envie o SHA da primeira parte para continuar a mesma versão')
 achado=next(((d,pasta) for d,pasta in _documentos_da_conta(com_pasta=True) if d['id']==documento_id),None)
 if not achado:raise ValueError('Documento não encontrado')
 d,pasta=achado
 text='' if d.get('media_only') else (pasta/'docs'/d['pid']/d['arquivo']).read_text(encoding='utf-8')
 actual=hashlib.sha256(text.encode('utf-8')).hexdigest()
 if sha256 and sha256!=actual:raise ValueError('Documento alterado; reinicie a leitura para não misturar versões')
 if inicio>len(text):raise ValueError('Offset fora do documento')
 end=min(inicio+16000,len(text))
 return {'documento_id':d['id'],'titulo':d.get('titulo'),'conversa_id':d.get('conversa_id'),'sha256':actual,'version':d.get('version'),'texto':text[inicio:end],'inicio':inicio,'fim':end,'total':len(text),'completo':end==len(text),'proximo_inicio':end if end<len(text) else None}

def _documentos_da_conta(com_pasta=False):
 """No DerickAI, todos os documentos do computador (all_items('documents') de client/data). Aqui, os de todas as conversas da conta."""
 import contexto
 out=[]
 for pasta in sorted(p for p in contexto.pasta_da_conta().iterdir() if p.is_dir() and not p.name.startswith('.')) if contexto.pasta_da_conta().is_dir() else []:
  for f in (pasta/'documents').glob('*.json'):
   d=read(f)
   if isinstance(d,dict) and d.get('id'):out.append((d,pasta) if com_pasta else d)
 return out

@mcp.tool()
def salvar_memoria(fato:str,escopo:str='projeto')->dict:
 """Registra uma decisão explícita do usuário, no projeto ou nesta conversa. Não grave suposições."""
 PID=_pid()
 id=uid();d={'id':id,'fato':fato,'escopo':'projeto' if escopo=='projeto' and PID else 'conversa','projeto_id':PID or None,'conversa_id':_cid(),'em':now()}
 with lock():put('memories',id,d)
 return d

@mcp.tool()
def atualizar_tarefa(etapa:str,feito:str,proximo_passo:str,aguardando_aprovacao:bool=False)->dict:
 """Salva checkpoint real de execução para retomar após falha. Não declare concluído o que ainda falta."""
 c=mutate('conversations',_cid(),lambda c:c.update(tarefa={'etapa':etapa,'feito':feito,'proximo_passo':proximo_passo,'aguardando_aprovacao':aguardando_aprovacao,'atualizado_em':now()}))
 event(_eid(),'andamento',etapa)
 return c['tarefa']

@mcp.tool()
def salvar_resultado_estruturado(nome_arquivo:str,resultado:dict,titulo:str='',conteudo_markdown:str='',skill_id:str='')->dict:
 """Valida o schema da skill carregada e as leituras; guarda JSON privado vinculado ao Markdown exato. Use o MESMO nome_arquivo e conteudo_markdown em salvar_artefato. Validação estrutural não certifica julgamento editorial."""
 def run():
  proof=guarda().validate_output(slug(Path(nome_arquivo).stem),resultado,conteudo_markdown,skill_id)
  raw=dados()/'executions'/f'{_eid()}.{slug(Path(nome_arquivo).stem)}.output.json';atomic(raw,resultado)
  return {'salvo':True,'formato':'json','privado':True,'sha256':hashlib.sha256(raw.read_bytes()).hexdigest(),'verificacao':proof,'observacao':'Contrato verificado. Salve a ficha legível exata com salvar_artefato. Isso não certifica qualidade editorial.'}
 return logged('salvar_resultado_estruturado',{'nome_arquivo':nome_arquivo,'skill_id':skill_id},run)

@mcp.tool()
def editar_artefato(documento_id:str,trocas:list[dict])->dict:
 """Troca trechos exatos de um documento salvo nesta conversa, sem reescrevê-lo: trocas=[{de, para}], cada de copiado letra por letra do documento e presente uma vez só (para um trecho repetido, inclua mais texto em volta). Tudo ou nada: se um de não bate, nada muda e a resposta diz qual. Salva uma versão nova com o mesmo nome e o mesmo estado. Use para corrigir rótulos ou linhas apontadas por finalizar_dissecacao_vsl; nunca regrave o documento inteiro para trocar poucas linhas."""
 def run():
  d=_meu_documento(documento_id)
  if not isinstance(trocas,list) or not trocas or len(trocas)>50:raise ValueError('Envie de 1 a 50 trocas, cada uma {de, para}.')
  texto=doc_text(d);novo=texto;feitas=[]
  for i,x in enumerate(trocas,1):
   de,para=(x or {}).get('de'),(x or {}).get('para')
   if not isinstance(de,str) or not de or not isinstance(para,str):raise ValueError(f'Troca {i}: envie de (o trecho exato, não vazio) e para (o texto novo).')
   vezes=novo.count(de)
   if vezes!=1:
    raise ValueError(f'Troca {i}: o trecho de aparece {vezes} vez(es) no documento; nada foi mudado. '+('Copie o trecho letra por letra do documento (ler_arquivo).' if not vezes else 'Inclua mais texto em volta para ele aparecer uma vez só.'))
   novo=novo.replace(de,para,1);feitas.append({'troca':i,'linha':texto[:texto.find(de)].count('\n')+1 if de in texto else None})
  guarda().before_save(slug(Path(d['arquivo']).stem),novo,d.get('status') or 'parcial')
  salvo=save_doc(d['conversa_id'],d.get('project_id') or '',d['arquivo'],novo,d.get('titulo') or '',d.get('status') or 'parcial')
  event(_eid(),'artefato',salvo)
  return {'documento_id':salvo['id'],'versao':salvo['version'],'trocas_feitas':feitas,'caracteres':len(novo)}
 return logged('editar_artefato',{'documento_id':documento_id,'trocas':len(trocas or [])},run)

# ------------------------------------------------------------------ imagens e PDF anexados

@mcp.tool()
def visualizar_imagem(anexo_id:str):
 """Abre os pixels de uma imagem anexada a esta conversa/projeto. Sem texto extraído NÃO significa imagem vazia."""
 from mcp.server.fastmcp.utilities.types import Image
 from connectors.image_input import pixels
 CID,PID=_cid(),_pid()
 u=get('uploads',anexo_id)
 if not u or not ((CID and u.get('conversa_id')==CID) or (PID and u.get('project_id')==PID)):
  raise ValueError('Imagem não pertence a esta conversa ou projeto.')
 p=(ROOT/u['caminho']).resolve()
 if not p.is_relative_to((dados()/'uploads').resolve()):raise ValueError('Caminho de imagem inválido')
 return Image(data=pixels(p),format='jpeg')

@mcp.tool()
def visualizar_paginas_pdf(anexo_id:str,pagina:int=1,quantidade:int=1):
 """Mostra páginas reais do PDF como imagens. Página começa em 1; até 3 por chamada. Não presume leitura das demais páginas."""
 from mcp.server.fastmcp.utilities.types import Image
 import pypdfium2 as pdfium
 from io import BytesIO
 CID,PID=_cid(),_pid()
 u=get('uploads',anexo_id)
 if not u or not ((CID and u.get('conversa_id')==CID) or (PID and u.get('project_id')==PID)):raise ValueError('PDF não pertence a esta conversa/projeto')
 p=(ROOT/u['caminho']).resolve()
 if not p.is_relative_to((dados()/'uploads').resolve()):raise ValueError('Caminho inválido')
 doc=pdfium.PdfDocument(p);out=[]
 try:
  if pagina<1 or pagina>len(doc):raise ValueError('Página fora do PDF')
  for i in range(pagina-1,min(len(doc),pagina-1+max(1,min(quantidade,3)))):
   page=doc[i]
   try:
    bitmap=page.render(scale=min(2,1800/max(page.get_size())))
    try:
     im=bitmap.to_pil().convert('RGB');buf=BytesIO();im.save(buf,format='JPEG',quality=90)
     out.extend([f'Página {i+1} de {len(doc)}. Somente esta página foi renderizada.',Image(data=buf.getvalue(),format='jpeg')])
    finally:bitmap.close()
   finally:page.close()
 finally:doc.close()
 return out

# ------------------------------------------------------------------ as peças do método (consultar_metodo)
# No DerickAI: connectors.motor_client.metodo(peça) → GET /metodo/<peça> no servidor de acesso (gateway/motor/metodo.py), que lia a
# cópia dele (gateway/metodo/). Aqui: as 192 peças que o servidor serve hoje, baixadas dele para metodo-derickai/metodo/, no mesmo
# arquivo (cada parte de uma peça grande num arquivo, como lá) e com o mesmo índice (testes/metodo_derickai.py; correções de 30/11).
# Até 30/11 o serviço servia só as 63 peças que a fase 1 copiou para fabrica/skills/ (o índice delas está em
# testes/metodo-indice-fase1.json): o texto é o mesmo, conferido pelo sha256 de cada parte.
METODO_DERICKAI=Path(os.environ.get('PESQUISA_METODO_DERICKAI') or (ROOT/'metodo-derickai'/'metodo')).resolve()
_INDICE=None

def _indice_do_metodo():
 """gateway/motor/metodo.py: indice(), com a peça inteira pedida sem a parte valendo a primeira parte."""
 global _INDICE
 if _INDICE is None:
  dados_=json.loads((METODO_DERICKAI/'indice.json').read_text(encoding='utf-8'))
  por_nome={x['peca']:x for x in dados_['pecas']}
  for x in dados_['pecas']:
   if x.get('peca_inteira') and x.get('parte')==1:por_nome.setdefault(x['peca_inteira'],x)
  _INDICE=(dados_,por_nome)
 return _INDICE

def _metodo(peca=''):
 """O que GET /metodo e GET /metodo/<peça> devolviam (gateway/motor/metodo.py: ler_indice e ler_peca), sem o registro por membro.
 O erro sobe com a mensagem do servidor, como o GatewayError do programa (o código fica em status_code)."""
 from pesquisa_gateway import ErroDoServico
 dados_,por_nome=_indice_do_metodo()
 if not peca:
  return {'versao':dados_.get('versao'),'indice':[{'peca':x['peca'],'descricao':x.get('descricao',''),'tamanho':x.get('tamanho',0)} for x in dados_['pecas']]}
 # connectors.motor_client._peca_valida, no programa, antes de ir ao servidor.
 nome=peca.replace('#','~') if isinstance(peca,str) else peca
 if not isinstance(nome,str) or not re.fullmatch(r'[A-Za-z0-9][A-Za-z0-9._/~-]{0,160}',nome) or '..' in nome or '//' in nome:
  raise ValueError('Peça do método inválida. Consulte o índice com consultar_metodo sem peça.')
 m=re.fullmatch(r'(.+)[#~](\d{1,3})',nome)
 chave=f'{m.group(1)}#{int(m.group(2))}' if m and nome not in por_nome else nome
 item=por_nome.get(chave)
 if not item:raise ErroDoServico(404,'Peça do método não encontrada. Peça o índice (sem peça) para ver os nomes.')
 alvo=(METODO_DERICKAI/item['arquivo']).resolve()
 if METODO_DERICKAI not in alvo.parents:raise ErroDoServico(404,'Peça do método não encontrada')
 try:texto=alvo.read_text(encoding='utf-8')
 except OSError:raise ErroDoServico(503,'Peça do método indisponível no servidor') from None
 if item.get('partes'):
  return {'peca':item['peca'],'versao':dados_.get('versao'),'texto':texto,'parte':item['parte'],'partes':item['partes']}
 return {'peca':item['peca'],'versao':dados_.get('versao'),'texto':texto}

def _nome_da_peca(peca):
 """connectors.motor_client.nome_da_peca: as partes de uma peça grande vêm como "nome#2" no índice; o servidor aceita "nome~2"."""
 return peca.replace('#','~') if isinstance(peca,str) else peca

def _registrar_peca(pedida,dado):
 """Conta a peça (ou a parte) entregue ao modelo como consultada; em partes, o nome inteiro só depois de todas lidas."""
 GUARD=guarda()
 # A parte de uma peça vale com "~" ou "#" no manifest (o servidor usa "~").
 nomes={pedida,_nome_da_peca(pedida),pedida.replace('~','#')}
 if isinstance(dado.get('peca'),str):nomes|={dado['peca'],_nome_da_peca(dado['peca']),dado['peca'].replace('~','#')}
 partes,parte=dado.get('partes'),dado.get('parte')
 if type(partes) is int and partes>1 and type(parte) is int:
  # Q01: peça em partes. Cada parte conta com o próprio nome (nome#N e nome~N); o nome inteiro só depois de todas lidas.
  base=re.sub(r'[#~]\d+$','',_nome_da_peca(str(dado.get('peca') or pedida)))
  for nome in (f'{base}#{parte}',f'{base}~{parte}'):GUARD.record_method(nome,dado['texto'],dado.get('versao'))
  lidas=GUARD.all_method_reads()
  faltam=[n for n in range(1,partes+1) if f'{base}#{n}' not in lidas]
  if not faltam:
   for nome in (base,base.replace('~','#')):GUARD.record_method(nome,'',dado.get('versao'))
   dado['partes_lidas']=f'Todas as {partes} partes de {base} foram lidas.'
  else:
   dado['partes_lidas']=f'Parte {parte} de {partes}. Faltam: '+', '.join(f'{base}~{n}' for n in faltam)+f'. Peça cada uma com consultar_metodo; {base} só conta como consultada depois de todas.'
 else:
  for nome in sorted(nomes):GUARD.record_method(nome,dado['texto'],dado.get('versao'))

def _consultar_varias_pecas(pecas,limite=45000):
 """1.0.51 (leitura_em_lote): várias peças numa chamada, cada uma com todas as partes, buscadas em paralelo. Entram inteiras na
 ordem pedida até ~45 mil caracteres; o resto volta em faltam, para pedir de novo. Só conta como consultado o que foi entregue."""
 from concurrent.futures import ThreadPoolExecutor
 import contexto
 chamada=contexto.atual()
 pedidas=[]
 for x in pecas:
  x=str(x or '').strip()
  if x and x not in pedidas:pedidas.append(x)
 pedidas=pedidas[:40]
 limites_429=[]
 def buscar(nome):
  marca=contexto.definir(chamada)  # a thread do pool não herda a chamada (conta e conversa)
  try:return nome,_metodo(nome),None
  except Exception as exc:
   if limites.eh_limite(exc):limites_429.append(str(exc))
   return nome,None,str(exc)[:200]
  finally:contexto.voltar(marca)
 with ThreadPoolExecutor(max_workers=6) as pool:primeiras=list(pool.map(buscar,pedidas))
 # Peça em partes, pedida sem a parte: vêm as outras partes também (a primeira já chegou).
 extras=[]
 for nome,dado,_ in primeiras:
  if isinstance(dado,dict) and type(dado.get('partes')) is int and dado['partes']>1 and dado.get('parte')==1 and not re.search(r'[#~]\d+$',nome):
   base=re.sub(r'[#~]\d+$','',_nome_da_peca(str(dado.get('peca') or nome)))
   extras+=[f'{base}~{n}' for n in range(2,dado['partes']+1)]
 with ThreadPoolExecutor(max_workers=6) as pool:resto={n:(d,e) for n,d,e in pool.map(buscar,extras)}
 ordem=[]
 for nome,dado,erro in primeiras:
  ordem.append((nome,dado,erro))
  if isinstance(dado,dict) and type(dado.get('partes')) is int and dado['partes']>1 and dado.get('parte')==1 and not re.search(r'[#~]\d+$',nome):
   base=re.sub(r'[#~]\d+$','',_nome_da_peca(str(dado.get('peca') or nome)))
   ordem+=[(f'{base}~{n}',*resto[f'{base}~{n}']) for n in range(2,dado['partes']+1)]
 entregues,faltam,erros,total=[],[],[],0
 for nome,dado,erro in ordem:
  if erro or not isinstance(dado,dict) or not isinstance(dado.get('texto'),str):
   erros.append({'peca':nome,'erro':erro or 'peça sem texto'});continue
  if entregues and total+len(dado['texto'])>limite:
   faltam.append(nome);continue
  _registrar_peca(nome,dado);total+=len(dado['texto'])
  entregues.append({k:dado[k] for k in ('peca','versao','texto','parte','partes','partes_lidas') if k in dado})
 saida={'pecas':entregues,'total_caracteres':total}
 if faltam:saida.update(faltam=faltam,instrucao='Peça o que falta com consultar_metodo(pecas=faltam); só conta como consultado o que já foi entregue.')
 if erros:saida['erros']=erros
 # 1.0.54 (conferencias_da_dissecacao): o limite diário do método numa das peças para a tarefa, com o motivo.
 if limites_429 and recurso_ligado('conferencias_da_dissecacao'):
  saida.pop('instrucao',None);saida['erro']=limites.para_o_modelo(limites_429[0])
 return saida

@mcp.tool()
def consultar_metodo(peca:str='')->dict:
 """Peças do método (modelos da ficha, briefs e regras dos conceitos), servidas na hora pelo servidor; nada fica salvo no computador. Sem peca, devolve o índice (peça, descrição e tamanho). Com peca (por exemplo modelos/03.1-mecanismo), devolve o texto. Peça grande vem em partes (parte e partes na resposta; no índice, nome#1, nome#2…): leia todas, pedindo nome~2, nome~3… A peça só conta como consultada depois de lidas todas as partes. Consulte as peças que a skill pede antes de concluir."""
 def run():
  pedida=(peca or '').strip()
  dado=_metodo(pedida)
  if isinstance(dado,list):dado={'indice':dado}
  if pedida and isinstance(dado,dict) and isinstance(dado.get('texto'),str):_registrar_peca(pedida,dado)
  return dado
 # Sem recibo do conteúdo: a peça vai para o modelo e não fica em disco.
 return write_tool_result(_eid(),'consultar_metodo',{'peca':peca},run)

# ------------------------------------------------------------------ as versões trocadas no fim da origem (recursos ligados)

def _aplicar_correcoes(base,correcoes):
 """Correção por campo: [{campo:'a/b/0/c', valor:...}] ou [{campo, remover:true}], sobre uma cópia do rascunho."""
 import copy
 atual=copy.deepcopy(base)
 if not isinstance(correcoes,list) or not correcoes:raise ValueError('Informe correcoes=[{campo, valor}]')
 for item in correcoes:
  if not isinstance(item,dict) or not isinstance(item.get('campo'),str) or not item['campo'].strip('/'):raise ValueError('Cada correção precisa de campo (caminho como a/b/0/c)')
  partes=[x for x in item['campo'].strip('/').split('/')]
  alvo=atual
  for i,parte in enumerate(partes[:-1]):
   prox=partes[i+1]
   if isinstance(alvo,list):
    if not parte.isdigit() or int(parte)>=len(alvo):raise ValueError('Índice inexistente em '+item['campo'])
    alvo=alvo[int(parte)]
   elif isinstance(alvo,dict):
    if parte not in alvo or not isinstance(alvo[parte],(dict,list)):alvo[parte]=[] if prox.isdigit() and prox=='0' else {}
    alvo=alvo[parte]
   else:raise ValueError('Caminho inválido em '+item['campo'])
  ultima=partes[-1]
  if isinstance(alvo,list):
   if not ultima.isdigit() or int(ultima)>len(alvo):raise ValueError('Índice inexistente em '+item['campo'])
   if item.get('remover'):
    if int(ultima)<len(alvo):alvo.pop(int(ultima))
   elif int(ultima)==len(alvo):alvo.append(item.get('valor'))
   else:alvo[int(ultima)]=item.get('valor')
  elif isinstance(alvo,dict):
   if item.get('remover'):alvo.pop(ultima,None)
   else:alvo[ultima]=item.get('valor')
  else:raise ValueError('Caminho inválido em '+item['campo'])
 return atual

def _expandir_curingas(base,correcoes):
 """1.0.51 (salvamento_enxuto): "fontes/*/registro/revisao" vale para todos os itens que já existem na lista."""
 saida=[]
 for item in correcoes if isinstance(correcoes,list) else []:
  campo=item.get('campo') if isinstance(item,dict) else None
  if not isinstance(campo,str) or '*' not in campo.split('/'):
   saida.append(item);continue
  caminhos=[[]];partes=campo.strip('/').split('/')
  for i,parte in enumerate(partes):
   novos=[]
   for caminho in caminhos:
    no=base
    for x in caminho:no=no[int(x)] if isinstance(no,list) else no.get(x) if isinstance(no,dict) else None
    if parte=='*':novos+=[caminho+[str(k)] for k in range(len(no))] if isinstance(no,list) else []
    else:novos.append(caminho+[parte])
   caminhos=novos
  if not caminhos:raise ValueError('Nenhum item da lista casa com '+campo)
  saida+=[{**item,'campo':'/'.join(c)} for c in caminhos]
 return saida

def _erros_agrupados(erros,esqueleto,limite=18000):
 """1.0.51 (salvamento_enxuto): os erros do schema agrupados por campo (índices viram *), para a resposta nunca virar recibo.
 Com 521 erros, a resposta da 1.0.50 passava de 24 mil caracteres, virava recibo, e o modelo reescrevia o resultado inteiro."""
 grupos={}
 for e in erros:
  chave=(re.sub(r'/\d+(?=/|$)','/*',e.get('campo','')),e.get('problema',''))
  g=grupos.setdefault(chave,{'campo':chave[0],'problema':chave[1],'ocorrencias':0,'exemplos':[],**{k:e[k] for k in ('nome_certo','campos_previstos') if k in e}})
  g['ocorrencias']+=1
  if len(g['exemplos'])<3:g['exemplos'].append(e.get('campo'))
 lista=sorted(grupos.values(),key=lambda g:(-g['ocorrencias'],g['campo']))
 for g in lista:
  if 'nome_certo' in g:g['nome_certo']=re.sub(r'/\d+(?=/|$)','/*',g['nome_certo'])
  if g['ocorrencias']==1:g.pop('exemplos')
 esq=json.dumps(esqueleto,ensure_ascii=False) if esqueleto is not None else ''
 saida={'erros':lista,'total_erros':len(erros),'grupos':len(lista)}
 if esq and len(esq)<=6000:saida['esqueleto_preenchivel']=esqueleto
 elif esq:saida['esqueleto']='grande demais para a resposta: os campos e valores certos estão nos erros e no schema da skill (schemas/ do pacote, com ler_arquivo).'
 tamanho=lambda:len(json.dumps(saida,ensure_ascii=False))
 # Enxuga do menos útil para o mais útil: listas de campos, exemplos, textos longos, esqueleto; grupos só por último.
 for passo in ('campos_previstos','exemplos','problema','esqueleto'):
  if tamanho()<=limite:break
  if passo=='esqueleto' and 'esqueleto_preenchivel' in saida:
   saida.pop('esqueleto_preenchivel');saida['esqueleto']='omitido para caber na resposta: os campos e valores certos estão nos erros e no schema da skill.'
  for g in saida['erros']:
   if passo=='problema':g['problema']=g['problema'][:160]
   elif passo!='esqueleto':g.pop(passo,None)
 while tamanho()>limite and len(saida['erros'])>5:
  saida['erros']=saida['erros'][:max(5,len(saida['erros'])*4//5)]
  saida['grupos_omitidos']=len(lista)-len(saida['erros'])
  saida['instrucao_grupos']='Há mais grupos: corrija estes e reenvie só as correcoes; a resposta seguinte traz o resto.'
 return saida

def salvar_resultado_estruturado_por_partes(nome_arquivo:str,resultado:dict|None=None,titulo:str='',conteudo_markdown:str='',skill_id:str='',correcoes:list[dict]|None=None)->dict:
 """Valida o schema da skill carregada e as leituras; guarda JSON privado vinculado ao Markdown exato. Use o MESMO nome_arquivo e conteudo_markdown em salvar_artefato. Fora do schema, devolve TODOS os erros de uma vez, com os nomes certos dos campos e um esqueleto preenchível, e guarda o rascunho: corrija só o que falta com correcoes=[{campo:'a/b/0/c',valor:...}] (ou {campo,remover:true}), sem reenviar o resultado inteiro; conteudo_markdown omitido reaproveita o do rascunho. Validação estrutural não certifica julgamento editorial."""
 def run():
  from skill_guard import SchemaErrors
  CID,EID=_cid(),_eid()
  nome=slug(Path(nome_arquivo).stem)
  rascunho_path=dados()/'executions'/f'rascunho-{safe_part(CID or EID or "local")}-{nome}.json'
  if correcoes is not None:
   rascunho=read(rascunho_path,{}) or {}
   if not isinstance(rascunho.get('resultado'),dict):raise ValueError('Não há rascunho deste nome_arquivo nesta conversa; envie o resultado inteiro uma vez.')
   itens=_expandir_curingas(rascunho['resultado'],correcoes) if recurso_ligado('salvamento_enxuto') else correcoes
   atual=_aplicar_correcoes(rascunho['resultado'],itens);markdown=conteudo_markdown or rascunho.get('conteudo_markdown','')
  else:
   if not isinstance(resultado,dict):raise ValueError('Envie resultado (ou correcoes sobre o último rascunho).')
   atual=resultado;markdown=conteudo_markdown
  atomic(rascunho_path,{'resultado':atual,'conteudo_markdown':markdown,'skill_id':skill_id,'em':now()})
  try:proof=guarda().validate_output(nome,atual,markdown,skill_id,todos=True)
  except SchemaErrors as exc:
   if recurso_ligado('salvamento_enxuto'):
    return {'erro':f'Saída fora do schema: {len(exc.erros)} problema(s); o rascunho foi guardado.','salvo':False,**_erros_agrupados(exc.erros,exc.esqueleto),
            'instrucao':'Não reenvie o resultado inteiro. Corrija todos de uma vez com correcoes=[{campo,valor}] e o mesmo nome_arquivo; * no campo vale para todos os itens da lista (por exemplo fontes/*/registro/revisao).'}
   return {'erro':f'Saída fora do schema: {len(exc.erros)} problema(s); o rascunho foi guardado.','salvo':False,'erros':exc.erros,'total_erros':len(exc.erros),
           'esqueleto_preenchivel':exc.esqueleto,'instrucao':'Corrija todos de uma vez com correcoes=[{campo,valor}] e o mesmo nome_arquivo, sem reenviar o resultado inteiro.'}
  raw=dados()/'executions'/f'{EID}.{nome}.output.json';atomic(raw,atual)
  observacao=('Contrato verificado. Salve a ficha com salvar_artefato(nome_arquivo, titulo, skill_id) SEM conteudo: o Markdown validado é reaproveitado. Isso não certifica qualidade editorial.'
              if recurso_ligado('salvamento_enxuto') else 'Contrato verificado. Salve a ficha legível exata com salvar_artefato. Isso não certifica qualidade editorial.')
  return {'salvo':True,'formato':'json','privado':True,'sha256':hashlib.sha256(raw.read_bytes()).hexdigest(),'verificacao':proof,'observacao':observacao}
 return logged('salvar_resultado_estruturado',{'nome_arquivo':nome_arquivo,'skill_id':skill_id},run)

def consultar_metodo_em_lote(peca:str='',pecas:list[str]|None=None)->dict:
 if not pecas:return consultar_metodo(peca)
 # Sem recibo do conteúdo, como a peça única: o método vai para o modelo e não fica em disco.
 return write_tool_result(_eid(),'consultar_metodo',{'pecas':[str(x)[:160] for x in pecas][:40]},lambda:_consultar_varias_pecas(pecas))

def salvar_artefato_enxuto(nome_arquivo:str,conteudo:str='',titulo:str='',estado:str='concluido',skill_id:str='')->dict:
 if not conteudo:
  nome=slug(Path(nome_arquivo).stem)
  rascunho=read(dados()/'executions'/f'rascunho-{safe_part(_cid() or _eid() or "local")}-{nome}.json',{}) or {}
  conteudo=rascunho.get('conteudo_markdown') or ''
  if not conteudo.strip():raise ValueError('Não há Markdown validado com este nome_arquivo nesta conversa; envie conteudo ou valide antes com salvar_resultado_estruturado.')
 return salvar_artefato(nome_arquivo,conteudo,titulo,estado,skill_id)

def _trocar_ferramenta(nome,fn,descricao=None):
 mcp.remove_tool(nome);mcp.tool(name=nome,description=descricao)(fn)

if recurso_ligado('leitura_em_lote'):
 _trocar_ferramenta('consultar_metodo',consultar_metodo_em_lote,consultar_metodo.__doc__+' Com pecas=[...], várias peças numa chamada só, cada uma com todas as partes (até ~45 mil caracteres por resposta; o que passar volta em faltam). Prefira pedir de uma vez as peças da etapa.')
if recurso_ligado('salvamento_por_partes') or recurso_ligado('salvamento_enxuto'):
 _trocar_ferramenta('salvar_resultado_estruturado',salvar_resultado_estruturado_por_partes)
if recurso_ligado('salvamento_enxuto'):
 _trocar_ferramenta('salvar_artefato',salvar_artefato_enxuto,salvar_artefato.__doc__+' Depois de salvar_resultado_estruturado validar, envie sem conteudo: o Markdown validado com o mesmo nome_arquivo é reaproveitado (não reescreva a ficha).')
