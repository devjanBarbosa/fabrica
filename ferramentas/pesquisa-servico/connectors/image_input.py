"""Decode pixels, never equate missing OCR with an empty image."""
from io import BytesIO
from pathlib import Path

def pixels(path):
 from PIL import Image,ImageOps
 with Image.open(path) as image:
  image.load()
  image=ImageOps.exif_transpose(image).convert('RGBA')
  background=Image.new('RGBA',image.size,'white')
  image=Image.alpha_composite(background,image).convert('RGB')
  image.thumbnail((2000,2000))
  out=BytesIO();image.save(out,format='JPEG',quality=90)
  return out.getvalue()

def tool_messages(result):
 """OpenAI-compatible tool text plus actual multimodal user content."""
 texts=[];images=[]
 for block in getattr(result,'content',[]):
  if block.type=='image':images.append({'type':'image_url','image_url':{'url':'data:'+block.mimeType+';base64,'+block.data}})
  elif block.type=='text':texts.append(block.text)
 if not images and hasattr(result,'model_dump_json'):return result.model_dump_json(exclude_none=True),[]
 if getattr(result,'isError',False):texts.insert(0,'Erro da ferramenta:')
 return '\n'.join(texts) or ('Imagem anexada para inspeção visual.' if images else 'Ferramenta sem conteúdo.'),images
