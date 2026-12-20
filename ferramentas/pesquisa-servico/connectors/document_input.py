"""Explicit extraction status; no empty-file inference from absent text."""
from pathlib import Path
import zipfile,xml.etree.ElementTree as ET

def extract(path):
 p=Path(path);ext=p.suffix.lower();text='';status='sem_extrator';note='Formato sem extrator textual. O original foi preservado.'
 if ext in ('.md','.markdown','.txt','.text','.csv','.json','.html'):
  raw=p.read_bytes()
  if raw.startswith((b'\xff\xfe',b'\xfe\xff')):text=raw.decode('utf-16')
  else:
   try:text=raw.decode('utf-8-sig')
   except UnicodeDecodeError:text=raw.decode('cp1252')
  status='texto_extraido';note=''
 elif ext=='.docx':
  with zipfile.ZipFile(p) as z:
   doc=ET.fromstring(z.read('word/document.xml'));ns={'w':'http://schemas.openxmlformats.org/wordprocessingml/2006/main'}
   text='\n'.join(''.join(t.text or '' for t in para.findall('.//w:t',ns)) for para in doc.findall('.//w:p',ns))
  status='texto_extraido';note='Inclui parágrafos e tabelas; imagens incorporadas não analisadas.'
 elif ext in ('.pptx','.pptm','.ppsx','.ppsm'):
  import re
  with zipfile.ZipFile(p) as z:
   names=sorted((n for n in z.namelist() if re.fullmatch(r'ppt/slides/slide\d+\.xml',n)),key=lambda n:int(re.search(r'(\d+)\.xml',n)[1]))
   text='\n\n'.join('Slide '+str(i+1)+'\n'+'\n'.join(t.text or '' for t in ET.fromstring(z.read(n)).iter() if t.tag.endswith('}t')) for i,n in enumerate(names))
  status='texto_extraido';note='Texto dos slides; imagens, diagramas e notas não analisados.'
 elif ext=='.pdf':
  from pypdf import PdfReader
  reader=PdfReader(p)
  text='\n\n'.join('[Página '+str(i+1)+']\n'+(page.extract_text() or '') for i,page in enumerate(reader.pages))
  empty=all(not (page.extract_text() or '').strip() for page in reader.pages)
  status='leitura_visual_necessaria' if empty else 'texto_extraido'
  note='Use visualizar_paginas_pdf para páginas escaneadas, imagens, gráficos e layout. Texto extraído não comprova leitura visual.'
 elif ext=='.ppt':note='PPT binário antigo: converter para PPTX ou PDF para leitura; não foi extraído.'
 elif ext in ('.png','.jpg','.jpeg','.gif','.bmp','.webp','.tif','.tiff'):status='leitura_visual_necessaria';note='Use visualizar_imagem; ausência de OCR não significa imagem vazia. GIF/TIFF: leitura inicial mostra somente o primeiro quadro/página.'
 elif ext in ('.mp4','.mov','.webm','.m3u8','.mp3','.wav','.m4a'):status='leitura_midia_necessaria';note='Use ver_quadros_video para imagem e transcrever_video para fala. Quadros são amostras, não vídeo integral.'
 return text,{'estado_extracao':status,'observacao_extracao':note}
