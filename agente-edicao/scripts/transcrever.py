"""Transcreve um áudio com o Whisper v3 Turbo pelo OpenRouter e salva o tempo de cada palavra.

Uso: python3 transcrever.py <audio.mp3> [<audio2.mp3> ...]
Gera, ao lado de cada áudio, um <nome>.palavras.json com:
  {"texto", "duracao_s", "palavras_por_s", "palavras": [{"palavra", "inicio", "fim"}]}
"""
import base64
import json
import os
import subprocess
import sys
import urllib.request
from pathlib import Path

# ScaleBrain (28/11): na máquina ligada ao central, a chamada passa pelo repasse (fabrica/ORIGEM.md, troca 5).
URL = os.environ.get("PESQUISA_OPENROUTER_API", "https://openrouter.ai/api/v1") + "/audio/transcriptions"
MODELO = "openai/whisper-large-v3-turbo"


def _chave():
    # ScaleBrain (28/11): a chave vem só do ambiente, sem .env nem Keychain (fabrica/ORIGEM.md, troca 7).
    k = os.environ.get("OPENROUTER_API_KEY")
    if k:
        return k
    sys.exit("A chave OPENROUTER_API_KEY não está no ambiente desta ferramenta; ligue o conector ou peça ao usuário.")


def duracao(path):
    out = subprocess.run(["ffprobe", "-v", "error", "-show_entries", "format=duration",
                          "-of", "csv=p=0", str(path)], capture_output=True, text=True)
    return float(out.stdout.strip())


PEDACO_S = 25  # áudios longos são divididos: inteiro, o Whisper pula frases e inventa palavras no fim


def _whisper(dados, formato):
    corpo = {
        "model": MODELO,
        "input_audio": {"data": base64.b64encode(dados).decode(), "format": formato},
        "response_format": "verbose_json",
        "timestamp_granularities": ["word", "segment"],
        "language": "en",
    }
    req = urllib.request.Request(URL, data=json.dumps(corpo).encode(), method="POST",
                                 headers={"Authorization": f"Bearer {_chave()}",
                                          "Content-Type": "application/json"})
    for tentativa in range(3):
        try:
            with urllib.request.urlopen(req, timeout=300) as r:
                return json.loads(r.read())
        except Exception:  # noqa: BLE001
            if tentativa == 2:
                raise


def _cortes(path, dur):
    """Pontos de corte perto de cada PEDACO_S segundos, no meio de um trecho quieto."""
    err = subprocess.run(["ffmpeg", "-hide_banner", "-i", str(path), "-af", "silencedetect=n=-32dB:d=0.12",
                          "-f", "null", "-"], capture_output=True, text=True).stderr
    ini = [float(l.split("silence_start:")[1]) for l in err.splitlines() if "silence_start:" in l]
    fim = [float(l.split("silence_end:")[1].split("|")[0]) for l in err.splitlines() if "silence_end:" in l]
    quietos = [(a + b) / 2 for a, b in zip(ini, fim)]
    cortes, alvo = [0.0], PEDACO_S
    while alvo < dur - 8:
        perto = [q for q in quietos if alvo - 8 < q < alvo + 8]
        c = min(perto, key=lambda q: abs(q - alvo)) if perto else alvo
        cortes.append(c)
        alvo = c + PEDACO_S
    cortes.append(dur)
    return cortes


def transcrever(path):
    path = Path(path)
    dur = duracao(path)
    palavras = []
    texto = []
    cortes = _cortes(path, dur) if dur > PEDACO_S + 8 else [0.0, dur]
    for a, b in zip(cortes, cortes[1:]):
        dados = subprocess.run(["ffmpeg", "-hide_banner", "-loglevel", "error", "-ss", f"{a:.3f}", "-to", f"{b:.3f}",
                                "-i", str(path), "-f", "mp3", "-"], capture_output=True).stdout
        d = _whisper(dados, "mp3")
        texto.append((d.get("text") or "").strip())
        for w in d.get("words") or []:
            p = (w.get("word") or "").strip()
            if p:
                palavras.append({"palavra": p, "inicio": round(a + float(w.get("start", 0)), 3),
                                 "fim": round(a + float(w.get("end", 0)), 3)})
    fala = (palavras[-1]["fim"] - palavras[0]["inicio"]) if palavras else 0
    res = {"texto": " ".join(texto), "duracao_s": round(dur, 2), "pedacos": len(cortes) - 1,
           "palavras_por_s": round(len(palavras) / fala, 2) if fala else None,
           "palavras": palavras}
    out = path.with_suffix(".palavras.json")
    out.write_text(json.dumps(res, indent=2, ensure_ascii=False))
    return out, res


if __name__ == "__main__":
    for a in sys.argv[1:]:
        out, res = transcrever(a)
        print(f"{Path(a).name}: {res['duracao_s']} s, {len(res['palavras'])} palavras, "
              f"{res['palavras_por_s']} palavras/s -> {out.name}")
