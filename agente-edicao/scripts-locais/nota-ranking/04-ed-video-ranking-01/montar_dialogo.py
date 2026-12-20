"""Monta o diálogo pai × filho: corta pontas, encurta pausas internas, acelera para a duração-alvo,
junta com as pausas entre falas e gera narracao/mix.wav (as duas vozes), narracao/pai.wav (só o pai,
filho em silêncio, para o lip-sync), narracao/falas.json (tempo de cada fala) e transcreve o mix.
Uso: montar_dialogo.py <pasta> [velocidade=1.2] [abertura_s=0.1] [pausa_max_s=0.22]
Cada fala é normalizada para o mesmo loudness (-20 LUFS) antes de juntar."""
import json, subprocess, sys
from concurrent.futures import ThreadPoolExecutor
from pathlib import Path
S = Path('/Users/derickcarneiro/Documents/good-herb/ads/agente-edicao/scripts'); PY = sys.executable
pasta = Path(sys.argv[1]).resolve(); VEL = float(sys.argv[2]) if len(sys.argv) > 2 else 1.2
ABERTURA = float(sys.argv[3]) if len(sys.argv) > 3 else 0.1
PMAX = float(sys.argv[4]) if len(sys.argv) > 4 else 0.22
n = pasta / 'narracao'; tmp = n / 'tmp'; tmp.mkdir(exist_ok=True)
F = json.loads((n / 'falas-roteiro.json').read_text())
def run(c): subprocess.run([str(x) for x in c], check=True, capture_output=True)
def dur(f): return float(subprocess.run(['ffprobe','-v','error','-show_entries','format=duration','-of','csv=p=0',str(f)],capture_output=True,text=True).stdout)
tr = "silenceremove=start_periods=1:start_threshold=-45dB:start_silence=0.02"
def prep(f):
    i = f['i']; src = n / 'falas' / f'f{i:02d}.mp3'; a = tmp / f'a{i:02d}.wav'
    run(['ffmpeg','-y','-i',src,'-af',f'{tr},areverse,{tr},areverse','-ar','44100','-ac','1',a])
    # pausas internas por energia (não pelo tempo do whisper, que cortou o começo de "Underdosed")
    b = tmp / f'b{i:02d}.wav'
    run(['ffmpeg','-y','-i',a,'-af',f'silenceremove=stop_periods=-1:stop_duration={PMAX + 0.04}:stop_threshold=-42dB:stop_silence={PMAX}',b]); a = b
    return i, a
with ThreadPoolExecutor(6) as ex: pre = dict(ex.map(prep, F))
gaps = {f['i']: f.get('pausa_antes', 0.25) for f in F}
fala_total = sum(dur(pre[f['i']]) for f in F); gap_total = sum(gaps[f['i']] for f in F[1:])
def lufs(fs, nome):
    l = tmp / f'{nome}.txt'; l.write_text(''.join(f"file '{x}'\n" for x in fs))
    e = subprocess.run(['ffmpeg','-f','concat','-safe','0','-i',str(l),'-af','ebur128','-f','null','-'],capture_output=True,text=True).stderr
    return float([x for x in e.splitlines() if x.strip().startswith('I:')][-1].split()[1])
GANHO = {}
for quem in ('PAI', 'FILHO'):
    I = lufs([pre[f['i']] for f in F if f['quem'] == quem], f'lufs-{quem}')
    GANHO[quem] = -20.0 - I; print(quem, f'{I:.1f} LUFS -> ganho {GANHO[quem]:+.1f} dB')
vel = VEL; print(f'fala bruta {fala_total:.1f} s · velocidade {vel:.3f}')
def atempo(v): return f'atempo={v:.4f}'
out = []; t = ABERTURA; lst_mix = []; lst_pai = []
def sil(d, nome):
    p = tmp / nome; run(['ffmpeg','-y','-f','lavfi','-i','anullsrc=r=44100:cl=mono','-t',f'{d:.3f}',p]); return p
lst_mix.append(sil(ABERTURA,'abre.wav')); lst_pai.append(lst_mix[-1])
for k, f in enumerate(F):
    i = f['i']
    if k:
        g = sil(gaps[i], f'g{i:02d}.wav'); lst_mix.append(g); lst_pai.append(g); t += gaps[i]
    c = tmp / f'c{i:02d}.wav'; run(['ffmpeg','-y','-i',pre[i],'-af',f"volume={GANHO[f['quem']]:.2f}dB,"+atempo(vel),'-ar','44100','-ac','1',c])
    d = dur(c); lst_mix.append(c)
    lst_pai.append(c if f['quem'] == 'PAI' else sil(d, f's{i:02d}.wav'))
    out.append({**f, 'inicio_s': round(t,3), 'fim_s': round(t+d,3)}); t += d
lst_mix.append(sil(0.6,'fim.wav')); lst_pai.append(lst_mix[-1])
for nome, lst in (('mix', lst_mix), ('pai', lst_pai)):
    (tmp/f'{nome}.txt').write_text(''.join(f"file '{x}'\n" for x in lst))
    run(['ffmpeg','-y','-f','concat','-safe','0','-i',tmp/f'{nome}.txt','-c:a','pcm_s16le',n/f'{nome}.wav'])
(n/'falas.json').write_text(json.dumps({'velocidade': vel, 'duracao_s': round(t+0.6,3), 'falas': out}, indent=1, ensure_ascii=False))
run([PY, S/'transcrever.py', n/'mix.wav'])
(n/'fala.txt').write_text(' '.join(f['texto'] for f in F)+'\n')
print(subprocess.run([PY, S/'conferir_narracao.py', n/'mix.palavras.json', n/'fala.txt'],capture_output=True,text=True).stdout)
for o in out: print(o['i'], o['quem'], o['inicio_s'], o['fim_s'])
