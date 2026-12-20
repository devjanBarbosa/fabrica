"""6 quadros espalhados por clipe, em grade 3x2 (420 px de largura cada). Uso: seis_quadros.py <video> <saida.jpg> [ini] [fim]"""
import subprocess, sys
v, out = sys.argv[1], sys.argv[2]
d = float(subprocess.run(['ffprobe','-v','error','-show_entries','format=duration','-of','csv=p=0',v],capture_output=True,text=True).stdout)
a = float(sys.argv[3]) if len(sys.argv) > 3 else 0; b = float(sys.argv[4]) if len(sys.argv) > 4 else d
ts = [a + (b - a) * (k + 0.5) / 6 for k in range(6)]
args = []
for t in ts: args += ['-ss', f'{t:.2f}', '-i', v]
f = ''.join(f'[{k}]scale=420:-2,drawtext=text=dummy:enable=0[x{k}];' for k in range(0))
f = ''.join(f'[{k}]scale=420:-2[x{k}];' for k in range(6)) + '[x0][x1][x2]hstack=3[r1];[x3][x4][x5]hstack=3[r2];[r1][r2]vstack=2'
subprocess.run(['ffmpeg','-v','error','-y',*args,'-filter_complex',f,'-frames:v','1',out],check=True)
print(out, ' '.join(f'{t:.1f}' for t in ts))
