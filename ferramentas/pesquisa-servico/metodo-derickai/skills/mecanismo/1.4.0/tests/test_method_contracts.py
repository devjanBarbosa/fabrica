"""Run: python test_method_contracts.py ROOT [STAGED_PACKAGES]. Synthetic fixtures only."""
import copy,importlib.util,json,sys,unittest
from pathlib import Path
ROOT=Path(sys.argv.pop(1));STAGE=Path(sys.argv.pop(1)) if len(sys.argv)>1 else None
sys.path.insert(0,str(ROOT))
if STAGE:sys.path.insert(0,str(STAGE.parent))
from skill_guard import SkillGuard
from jsonschema import Draft202012Validator,ValidationError
from method_decisions import validate_method_decisions
M=(STAGE/'mecanismo') if STAGE else ROOT/'skills/mecanismo/1.4.0'
A=(STAGE/'avatar') if STAGE else ROOT/'skills/pesquisar-e-consolidar-avatar/1.4.0'
MS=json.loads((M/'schemas/saida.schema.json').read_text())
AM=json.loads((A/'manifest.json').read_text());AS=AM['output_schema']

def skeleton(s,root):
 if '$ref' in s:return skeleton(root['$defs'][s['$ref'].split('/')[-1]],root)
 if 'const' in s:return s['const']
 if 'enum' in s:return s['enum'][0]
 if 'anyOf' in s:return skeleton(s['anyOf'][0],root)
 t=s.get('type')
 if isinstance(t,list):
  if 'null' in t:return None
  t=t[0]
 if t=='object':return {k:skeleton(s['properties'][k],root) for k in s.get('required',[])}
 if t=='array':return [skeleton(s['items'],root) for _ in range(s.get('minItems',0))]
 if t=='string':return 'fixture'
 if t=='integer':return s.get('minimum',0)
 if t=='number':return s.get('minimum',0)
 if t=='boolean':return False
 return None

def mechanism(mp=5,ms=5):
 d=skeleton(MS,MS);d['escopo']='revisao'
 d['publico'].update(status='definida',origem='usuario',clusters=['C1'],tipo_desejo='resolucao',base_comercial='nao_se_aplica')
 p=skeleton(MS['properties']['propostas']['items'],MS)
 p.update(id='P1',score_mp=mp,score_ms=ms,tipo_tese='causa_raiz')
 p['cadeia']['mp']={'nucleo':'o núcleo fictício','forma_causa':'sequencial','cadeia_causal':['elo 1','elo 2','sintoma'],'pontos_falhos':[]}
 p['cadeia']['mf']['acoes']=['ação 1','ação 2'];p['cadeia']['mf']['razao_da_ordem']='a 1 abre caminho para a 2'
 for i,c in enumerate(p['criterios'].values()):
  c['mp']['ponto']=int(i<mp);c['ms']['ponto']=int(i<ms)
 d['propostas']=[p];d['recomendacao']['proposta_id']='P1'
 d['decisao'].update(status='aguardando_escolha',proposta_id=None,origem='sem_escolha',registro_aprovacao='')
 return d

def avatar():
 d=skeleton(AS,AS);d['avatar']=None
 c=skeleton(AS['$defs']['cluster'],AS);c['chave']='C1';d['clusters']=[c]
 campaign=skeleton(AS['$defs']['campanha'],AS);campaign['campanha_id']='V1';d['campanhas']=[campaign]
 d['decisao_publico'].update(status='definida',origem='delegada',clusters=['C1'],tipo_desejo='resolucao',referencias=['V1'],base_comercial='qualificada')
 d['mapa_vsl_clusters']=[{'campanha_id':'V1','clusters':['C1'],'base_comercial':'relatório fictício de vendas','sustentacao_clusters':'trecho fictício integralmente fornecido','papel_na_decisao':'prioritaria'}]
 return d

def check(sid,d):
 Draft202012Validator(MS if sid=='mecanismo' else AS).validate(d)
 validate_method_decisions(sid,d)

class Contracts(unittest.TestCase):
 def test_cadeia_da_ontologia(self):
  d=mechanism();check('mecanismo',d)
  bad=copy.deepcopy(d);bad['propostas'][0]['cadeia']['mp']=None
  with self.assertRaises(ValidationError):check('mecanismo',bad)
  bad=copy.deepcopy(d);bad['propostas'][0]['cadeia']['base']='oportunidade'
  with self.assertRaises(ValidationError):check('mecanismo',bad)
  ok=copy.deepcopy(bad);ok['propostas'][0]['cadeia']['oportunidade']={'contexto':'c','acontecimento':'a','oportunidade':'o','por_que_alternativas_perdem_forca':''}
  check('mecanismo',ok)
  bad=copy.deepcopy(d);bad['propostas'][0]['cadeia']['ms']['etapas']=[]
  with self.assertRaises(ValidationError):check('mecanismo',bad)
  bad=copy.deepcopy(d);del bad['caminho']
  with self.assertRaises(ValidationError):check('mecanismo',bad)
 def test_valid_proposals(self):
  for pair in [(5,5),(6,3),(4,4),(5,2),(4,2)]:
   with self.subTest(pair=pair):check('mecanismo',mechanism(*pair))
 def test_score_must_equal_criteria(self):
  d=mechanism();d['propostas'][0]['score_mp']=6
  with self.assertRaises(ValueError):check('mecanismo',d)
 def test_unresearched_not_zero(self):
  d=mechanism();d['propostas'][0]['criterios']['prova']['mp']['ponto']=None
  with self.assertRaises(ValueError):check('mecanismo',d)
  d['propostas'][0]['score_mp']=None;d['recomendacao']['proposta_id']=None;d['estado']='parcial';check('mecanismo',d)
 def test_no_separate_mf_score(self):
  d=mechanism();d['propostas'][0]['score_mf']=7
  with self.assertRaises(ValidationError):check('mecanismo',d)
 def test_weak_both_not_recommended(self):
  for pair in [(2,2),(3,2),(3,3)]:
   with self.subTest(pair=pair),self.assertRaises(ValueError):check('mecanismo',mechanism(*pair))
 def test_user_can_choose_lower_score(self):
  d=mechanism();low=mechanism(3,2)['propostas'][0];low['id']='P2';d['propostas'].append(low)
  d['decisao'].update(status='aprovado',proposta_id='P2',origem='usuario',registro_aprovacao='usuário: escolho P2')
  check('mecanismo',d)
 def test_choice_must_exist(self):
  d=mechanism();d['decisao'].update(status='aprovado',proposta_id='P9',origem='usuario',registro_aprovacao='escolho')
  with self.assertRaises(ValueError):check('mecanismo',d)
 def test_approval_not_automatic(self):
  d=mechanism();d['decisao']['status']='aprovado'
  with self.assertRaises(ValidationError):check('mecanismo',d)
 def test_no_isolated_superiority(self):
  d=mechanism();d['propostas'][0]['tipo_tese']='solucao_superior'
  with self.assertRaises(ValidationError):check('mecanismo',d)
 def test_hybrid_conditions(self):
  d=mechanism();p=d['propostas'][0];p['tipo_tese']='causa_raiz_com_solucao_superior'
  with self.assertRaises(ValidationError):check('mecanismo',d)
  p['contexto_tese'].update(conviccao_publico=True,vantagem='vantagem operacional descrita',uso_superioridade='presente',referencias=['V1'])
  check('mecanismo',d)
  for key,value in [('conviccao_publico',False),('uso_superioridade','ausente'),('uso_superioridade','nao_verificado'),('referencias',[])]:
   bad=copy.deepcopy(d);bad['propostas'][0]['contexto_tese'][key]=value
   with self.subTest(key=key,value=value),self.assertRaises(ValidationError):check('mecanismo',bad)
 def test_desire_and_thesis(self):
  # R-OPPORTUNITYMECHANISM-03 (1.0.50): realização com causa_raiz passa quando a cadeia está na base problema;
  # na base oportunidade, a realização pede nova_oportunidade.
  d=mechanism();d['publico']['tipo_desejo']='realizacao'
  self.assertEqual(d['propostas'][0]['cadeia']['base'],'problema');check('mecanismo',d)
  op=copy.deepcopy(d);c=op['propostas'][0]['cadeia'];c['base']='oportunidade'
  c['oportunidade']={'contexto':'c','acontecimento':'a','oportunidade':'o','por_que_alternativas_perdem_forca':''}
  with self.assertRaises(ValueError):check('mecanismo',op)
  op['propostas'][0]['tipo_tese']='nova_oportunidade';check('mecanismo',op)
  d['publico']['tipo_desejo']='resolucao';d['propostas'][0]['tipo_tese']='nova_oportunidade'
  with self.assertRaises(ValueError):check('mecanismo',d)
 def test_six_to_eight_not_two_limit(self):
  d=mechanism();d['escopo']='formulacao';d['justificativa_quantidade']=''
  p=d['propostas'][0];d['propostas']=[dict(copy.deepcopy(p),id=f'P{i}') for i in range(1,9)]
  check('mecanismo',d)
  d['propostas']=d['propostas'][:2]
  with self.assertRaises(ValidationError):check('mecanismo',d)
  d['justificativa_quantidade']='Somente duas distintas sustentadas após exploração; demais descartadas.';check('mecanismo',d)
 def test_both_methods_or_partial(self):
  d=mechanism();d['escopo']='formulacao';d['metodologias']['combinacao']['estado']='pendente'
  with self.assertRaises(ValidationError):check('mecanismo',d)
  d['estado']='parcial';check('mecanismo',d)
 def test_comparison_references(self):
  d=mechanism();d['comparacao']=[{'propostas':['P1','P2'],'preferida':'P1','ganhos_perdas':'exemplo'}]
  with self.assertRaises(ValueError):check('mecanismo',d)
 def test_valid_delegation(self):check('pesquisar-e-consolidar-avatar',avatar())
 def test_delegation_must_have_commercial_base(self):
  d=avatar();d['decisao_publico']['base_comercial']='insuficiente'
  with self.assertRaises(ValidationError):check('pesquisar-e-consolidar-avatar',d)
 def test_delegation_preserves_all_priority_clusters(self):
  d=avatar();c=copy.deepcopy(d['clusters'][0]);c['chave']='C2';d['clusters'].append(c);d['mapa_vsl_clusters'][0]['clusters'].append('C2')
  with self.assertRaises(ValueError):check('pesquisar-e-consolidar-avatar',d)
  d['decisao_publico']['clusters'].append('C2');check('pesquisar-e-consolidar-avatar',d)
 def test_user_choice_overrides_commercial_selection(self):
  d=avatar();c=copy.deepcopy(d['clusters'][0]);c['chave']='C3';d['clusters'].append(c)
  d['decisao_publico'].update(origem='usuario',clusters=['C3']);check('pesquisar-e-consolidar-avatar',d)
 def test_no_invented_cluster(self):
  d=avatar();d['decisao_publico']['clusters']=['missing']
  with self.assertRaises(ValueError):check('pesquisar-e-consolidar-avatar',d)
 def test_no_invented_campaign(self):
  d=avatar();d['mapa_vsl_clusters'][0]['campanha_id']='missing'
  with self.assertRaises(ValueError):check('pesquisar-e-consolidar-avatar',d)
 def test_partial_scope_does_not_force_public_choice(self):
  d=avatar();d['clusters']=[];d['campanhas']=[];d['mapa_vsl_clusters']=[];d['decisao_publico'].update(status='nao_solicitada',origem='nao_definida',clusters=[],referencias=[],tipo_desejo='indeterminado',base_comercial='nao_se_aplica')
  check('pesquisar-e-consolidar-avatar',d)
 def test_legacy_untouched(self):
  validate_method_decisions('mecanismo',{'status':'legado'})
  validate_method_decisions('pesquisar-e-consolidar-avatar',{'schema_version':2})
 def test_runtime_read_validate_save_contract(self):
  root=M.parent if STAGE else ROOT
  entry={'id':'mecanismo','version':'1.2.0','caminho':str((M/'SKILL.md').relative_to(root)),'manifest':{}}
  g=SkillGuard(root,lambda _:None);g.load(entry,'revisão de mecanismo',[])
  d=mechanism();md='Ficha sintética de teste. Não é pesquisa real.'
  with self.assertRaises(ValueError):g.validate_output('teste',d,md)
  for r in g.skills['mecanismo']['required']:
   p=g.resource(entry,r);text=p.read_text();g.record_read(p,text,0,len(text))
  g.validate_output('teste',d,md);g.before_save('teste',md,'concluido')
  bad=copy.deepcopy(d);bad['propostas'][0]['score_mp']=7
  with self.assertRaises(ValueError):g.validate_output('errado',bad,md)
  with self.assertRaises(ValueError):g.before_save('teste',md+'alterado','concluido')
if __name__=='__main__':unittest.main(verbosity=2)
