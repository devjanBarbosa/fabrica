"""Prepara a pasta de efeitos: cria o pop e o clique de peça e nivela todos os efeitos.

Uso: python3 sons_basicos.py <pasta audio/efeitos>

- Gera pop.wav e clique-peca.wav no próprio ffmpeg (os gerados por IA vieram mudos no LEGO).
- Converte todo .mp3 da pasta para .wav 48 kHz nivelado (loudnorm -18 LUFS, pico -2 dB)
  e move o .mp3 original para ../originais/.
- Avisa se algum efeito ficou praticamente mudo (pico abaixo de -30 dB).
"""
import subprocess
import sys
from pathlib import Path

pasta = Path(sys.argv[1])
orig = pasta.parent / "originais"
orig.mkdir(exist_ok=True)


def ff(*a):
    subprocess.run(["ffmpeg", "-hide_banner", "-loglevel", "error", "-y", *a], check=True)


ff("-f", "lavfi", "-i", "aevalsrc='0.9*sin(2*PI*(260*t+3200*(1-exp(-t/0.02))*0.02))*exp(-t/0.035)':s=48000:d=0.18",
   "-af", "highpass=f=120,alimiter=limit=0.9", str(pasta / "pop.wav"))
ff("-f", "lavfi", "-i", "anoisesrc=d=0.03:c=white:r=48000:a=0.8",
   "-f", "lavfi", "-i", "aevalsrc='0.5*sin(2*PI*2400*t)*exp(-t/0.006)':s=48000:d=0.03",
   "-filter_complex", "[0]bandpass=f=3500:w=2500,afade=t=out:st=0:d=0.03[n];[1][n]amix=inputs=2:normalize=0,apad=pad_dur=0.12",
   str(pasta / "clique-peca.wav"))

def pico(path):
    err = subprocess.run(["ffmpeg", "-hide_banner", "-i", str(path), "-af", "volumedetect", "-f", "null", "-"],
                         capture_output=True, text=True).stderr
    return float([l for l in err.splitlines() if "max_volume" in l][0].split(":")[1].split()[0])


mudos = []
for mp3 in sorted(pasta.glob("*.mp3")):
    wav = mp3.with_suffix(".wav")
    p = pico(mp3)  # medido ANTES de nivelar: o nivelamento amplificaria o ruído de um efeito mudo
    if wav.name in ("pop.wav", "clique-peca.wav"):
        mp3.rename(orig / mp3.name)
        continue
    if p < -30:
        mudos.append(f"{mp3.stem} (pico {p:.1f} dB)")
        mp3.rename(orig / mp3.name)
        continue
    ff("-i", str(mp3), "-af", "loudnorm=I=-18:TP=-2:LRA=7", "-ar", "48000", str(wav))
    mp3.rename(orig / mp3.name)

for wav in sorted(pasta.glob("*.wav")):
    print(f"{wav.name:22s} pico {pico(wav):6.1f} dB")
if mudos:
    print("MUDOS, não usados (gerar de novo ou trocar por outro efeito): " + ", ".join(mudos))
