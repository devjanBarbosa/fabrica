from pathlib import Path
import ast,hashlib,json,re,yaml

def frontmatter(txt):
 if not txt.splitlines() or txt.splitlines()[0].strip()!='---':return None,txt
 header=re.match(r'\A---[^\S\r\n]*\r?\n(.*?)^---[^\S\r\n]*(?:\r?\n|$)',txt,re.S|re.M)
 if not header:raise ValueError('Cabeçalho de SKILL.md não foi fechado.')
 try:meta=yaml.safe_load(header.group(1))
 except yaml.YAMLError as exc:raise ValueError('Cabeçalho YAML inválido em SKILL.md.') from exc
 if not isinstance(meta,dict):raise ValueError('Cabeçalho de SKILL.md precisa ser um objeto.')
 return meta,txt[header.end():]

def metadata(skill_file):
 """Read identity without allowing one malformed package to corrupt the catalog."""
 p=Path(skill_file);txt=p.read_text(encoding='utf-8')
 manifest_path=p.parent/'manifest.json'
 manifest=json.loads(manifest_path.read_text(encoding='utf-8')) if manifest_path.exists() else {}
 if not isinstance(manifest,dict):raise ValueError('manifest.json precisa ser um objeto.')
 meta,_=frontmatter(txt)
 if meta is None:
  procedure=manifest.get('procedure',{})
  if not isinstance(procedure,dict) or procedure.get('path')!='SKILL.md' or procedure.get('sha256')!=hashlib.sha256(p.read_bytes()).hexdigest():raise ValueError('SKILL.md sem cabeçalho exige procedimento íntegro no manifest.')
  meta={'name':manifest.get('name') or manifest.get('id'),'description':manifest.get('description'),'version':manifest.get('version')}
 if any(not isinstance(meta.get(key),str) or not meta[key].strip() for key in ('name','description')):raise ValueError('Preencha name e description com texto no pacote.')
 if not isinstance(meta.get('metadata',{}),dict):raise ValueError('metadata precisa ser um objeto.')
 for field,value in [('version',meta.get('version')),('metadata.versao',meta.get('metadata',{}).get('versao'))]:
  if value is not None and (not isinstance(value,str) or not value.strip()):raise ValueError(f'{field} precisa ser texto no cabeçalho.')
 for key in ('id','skill_id','version'):
  if key in manifest and (not isinstance(manifest[key],str) or not manifest[key].strip()):raise ValueError(f'{key} precisa ser texto no manifesto.')
 return meta,manifest,txt

def verify_files(skill_file,manifest):
 base=Path(skill_file).parent.resolve()
 entries=[]
 if 'procedure' in manifest:entries.append(manifest['procedure'])
 for key in ('resources','templates'):
  group=manifest.get(key,[])
  if not isinstance(group,list):raise ValueError(f'{key} precisa ser uma lista.')
  entries.extend(group)
 for item in entries:
  if not isinstance(item,dict) or not isinstance(item.get('path'),str):raise ValueError('Recurso precisa declarar path.')
  target=(base/item['path']).resolve()
  if not target.is_relative_to(base) or not target.is_file():raise ValueError('Recurso fora do pacote ou ausente: '+item['path'])
  expected=item.get('sha256')
  if expected is not None:
   if not isinstance(expected,str) or not re.fullmatch(r'[a-fA-F0-9]{64}',expected):raise ValueError('SHA-256 inválido: '+item['path'])
   if hashlib.sha256(target.read_bytes()).hexdigest()!=expected.lower():raise ValueError('Conteúdo diverge do SHA-256 declarado: '+item['path'])

def capabilities(root):
 tree=ast.parse((root/'local_tools.py').read_text(encoding='utf-8'))
 return sorted(n.name for n in tree.body if isinstance(n,(ast.FunctionDef,ast.AsyncFunctionDef)) and any(isinstance(d,ast.Call) and isinstance(d.func,ast.Attribute) and d.func.attr=='tool' for d in n.decorator_list))

def validate(skill_file,available):
 meta,manifest,_=metadata(skill_file)
 verify_files(skill_file,manifest)
 capability=manifest.get('capabilities',{})
 if not isinstance(capability,dict):raise ValueError('capabilities precisa ser um objeto.')
 required=capability.get('required',meta.get('tools',[]))
 if not isinstance(required,list):raise ValueError('Ferramentas obrigatórias precisam ser uma lista.')
 names=[]
 for item in required:
  name=item if isinstance(item,str) else (item.get('id') or item.get('name')) if isinstance(item,dict) else None
  if not isinstance(name,str) or not name.strip():raise ValueError('Ferramenta obrigatória precisa de um nome.')
  names.append(name)
 missing=[x for x in names if x not in available]
 if missing:raise ValueError('Ferramentas necessárias ainda indisponíveis: '+', '.join(missing))
 return {'name':meta['name'],'description':meta['description'],'version':str(meta.get('version') or manifest.get('version') or meta.get('metadata',{}).get('versao') or '1.0.0'),'required_tools':names,'valid':True}
