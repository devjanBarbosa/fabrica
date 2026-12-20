"""Bounded media subprocesses; output files avoid inherited-pipe hangs."""
import os,signal,subprocess,tempfile,time,sys,json,importlib.util
from pathlib import Path

def run_bounded(cmd,timeout=600):
 with tempfile.TemporaryFile() as out,tempfile.TemporaryFile() as err:
  p=subprocess.Popen(cmd,stdin=subprocess.DEVNULL,stdout=out,stderr=err,**({'creationflags':subprocess.CREATE_NEW_PROCESS_GROUP} if os.name=='nt' else {'start_new_session':True}))
  try:p.wait(timeout=timeout)
  except subprocess.TimeoutExpired:
   if os.name=='nt':
    try:subprocess.run(['taskkill','/PID',str(p.pid),'/T','/F'],stdout=subprocess.DEVNULL,stderr=subprocess.DEVNULL,timeout=10)
    except (OSError,subprocess.TimeoutExpired):p.kill()
   else:
    try:os.killpg(p.pid,signal.SIGKILL)
    except ProcessLookupError:pass
   try:p.wait(timeout=5)
   except subprocess.TimeoutExpired:pass
   raise TimeoutError('Download excedeu o limite de tempo; encerramento da árvore de processos solicitado. Tente novamente ou informe outra URL.') from None
  out.seek(0,2);size=out.tell();out.seek(max(0,size-16000));stdout=out.read().decode('utf-8',errors='replace')
  err.seek(0,2);size=err.tell();err.seek(max(0,size-16000));stderr=err.read().decode('utf-8',errors='replace')
  return subprocess.CompletedProcess(cmd,p.returncode,stdout,stderr)

def downloader():
 return [sys.executable,'-m','yt_dlp'] if importlib.util.find_spec('yt_dlp') else ['yt-dlp']

def maintain(root):
 # Only called before starting server, never while a download is running.
 if sys.prefix==sys.base_prefix:return
 marker=Path(root)/'runtime/ytdlp-maintenance.json'
 try:
  if time.time()-json.loads(marker.read_text()).get('attempt',0)<86400:return
 except (OSError,ValueError):pass
 marker.parent.mkdir(parents=True,exist_ok=True)
 status={'attempt':time.time(),'success':False}
 try:
  r=run_bounded([sys.executable,'-m','pip','install','--disable-pip-version-check','--no-input','--index-url','https://pypi.org/simple','--upgrade','--no-deps','yt-dlp'],90)
  status['success']=r.returncode==0
 except (OSError,TimeoutError):pass
 marker.write_text(json.dumps(status))
 print('Ferramenta de download atualizada.' if status['success'] else 'Não foi possível atualizar a ferramenta de download; versão anterior mantida.')
