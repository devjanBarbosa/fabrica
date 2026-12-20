from urllib.parse import urlsplit, parse_qs, urlencode

def comments_markdown(data):
 rows=data.get('itens',[]);parts=['# Comentários do YouTube',f'{len(rows)} comentários coletados. Esta é a coleta original; não equivale à seleção de comentários úteis.']
 for i,row in enumerate(rows,1):
  source=row.get('inputSource') or row.get('url','');author=row.get('author') or {};name=author.get('name','Autor não informado') if isinstance(author,dict) else str(author)
  if source and row.get('id'):source+=('&' if '?' in source else '?')+urlencode({'lc':row['id']})
  parts.extend([f'## {i}. {name}', '\n'.join('> '+line for line in str(row.get('text','')).splitlines()),f'[Ver comentário no YouTube]({source})' if source else 'Fonte não informada.'])
 return '\n\n'.join(parts)+'\n'
