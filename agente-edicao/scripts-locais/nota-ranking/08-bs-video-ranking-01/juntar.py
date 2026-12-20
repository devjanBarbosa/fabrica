"""Junta as falas: corta silêncio das pontas, encurta pausas internas (>0,3 s), acelera, e grava
narracao/narracao.wav (mix), narracao/pai.wav (só o pai, filha em silêncio) e narracao/tempos-falas.json."""
import json, subprocess, sys, wave
from pathlib import Path
vel = float(sys.argv[1]) if len(sys.argv) > 1 else 1.0
n = Path('narracao'); tmp = n / 'tmp'; tmp.mkdir(exist_ok=True)
falas = json.loads((n / 'falas.json').read_text())
SR = 44100
tr = "silenceremove=start_periods=1:start_threshold=-45dB:start_silence=0.03"
def dur(f): return float(subprocess.run(['ffprobe','-v','error','-show_entries','format=duration','-of','csv=p=0',str(f)],capture_output=True,text=True).stdout)
t = 0.0; partes = []; tempos = []
for i, f in enumerate(falas):
    src = n / 'falas' / f"{f['id']}.mp3"; out = tmp / f"{f['id']}.wav"
    ganho = 'volume=1.5' if f['quem'] == 'D' else 'anull'
    af = f"{tr},areverse,{tr},areverse,silenceremove=stop_periods=-1:stop_duration=0.3:stop_threshold=-42dB:stop_silence=0.28,atempo={vel},{ganho}"
    subprocess.run(['ffmpeg','-y','-loglevel','error','-i',str(src),'-af',af,'-ar',str(SR),'-ac','1',str(out)],check=True)
    d = dur(out)
    if i > 0:
        prev = falas[i-1]
        gap = 1.0 if prev['id'] == 'F19' else (0.25 if prev['quem'] == f['quem'] else 0.3)
        partes.append(('gap', gap)); t += gap
    partes.append((f, out)); tempos.append({'id': f['id'], 'quem': f['quem'], 'cena': f['cena'], 'inicio_s': round(t,3), 'fim_s': round(t+d,3)}); t += d
def monta(nome, so_pai):
    lst = []
    for k, (a, b) in enumerate(partes):
        if a == 'gap':
            g = tmp / f'gap{k}.wav'; subprocess.run(['ffmpeg','-y','-loglevel','error','-f','lavfi','-i',f'anullsrc=r={SR}:cl=mono','-t',f'{b}',str(g)],check=True); lst.append(g)
        elif so_pai and a['quem'] == 'D':
            g = tmp / f"mudo-{a['id']}.wav"; subprocess.run(['ffmpeg','-y','-loglevel','error','-f','lavfi','-i',f'anullsrc=r={SR}:cl=mono','-t',f'{dur(b)}',str(g)],check=True); lst.append(g)
        else: lst.append(b)
    (tmp / f'{nome}.txt').write_text(''.join(f"file '{x.resolve()}'\n" for x in lst))
    subprocess.run(['ffmpeg','-y','-loglevel','error','-f','concat','-safe','0','-i',str(tmp/f'{nome}.txt'),'-c:a','pcm_s16le',str(n/f'{nome}.wav')],check=True)
monta('narracao', False); monta('pai', True)
(n / 'tempos-falas.json').write_text(json.dumps(tempos, indent=1))
(n / 'fala.txt').write_text(' '.join(f['texto'] for f in falas) + '\n')
print('total', round(t,2), 'car/s', round(sum(len(f['texto']) for f in falas)/t,2))
for x in tempos: print(x)
