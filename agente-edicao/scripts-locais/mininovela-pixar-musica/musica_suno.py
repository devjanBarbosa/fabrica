"""Gera a música da novela no Suno V6 (KieAI). Uso: python3 scripts-locais/musica_suno.py vN duracao"""
import json, sys
from pathlib import Path
sys.path.insert(0, str(Path(__file__).resolve().parents[4] / "agente-edicao/scripts/legado"))
from kie import _req, download, run_task
v, d = sys.argv[1], int(sys.argv[2])
inp = {"custom_mode": True, "instrumental": False, "model": "V6", "duration": d,
       "title": "Turns Out My Body Works",
       "style": "Southern soul gospel storytelling ballad, mature soulful Black female alto lead vocal, warm and raspy, "
                "piano, Hammond organ, bass and soft drums, heartbroken and wounded verses, rising hope after the chorus, "
                "big triumphant gospel final chorus with choir backing, clear diction, every word understandable, 80 bpm",
       "negative_tags": "male vocals, autotune, rap, long instrumental intro",
       "lyrics": Path(f"musica/letra-{v}.txt").read_text()}
antes = _req("GET", "/chat/credit")["data"]
r = run_task("ai-music-api/generate", inp, poll=10, timeout=1500)
Path(f"musica/musica-{v}.json").write_text(json.dumps(r, indent=1, ensure_ascii=False))
for k, it in enumerate(r["result"]["data"], 1):
    download(it["audio_url"], Path(f"musica/musica-{v}-{k}.mp3"))
    print(k, it.get("duration"))
print("créditos KieAI:", antes - _req("GET", "/chat/credit")["data"])
