"""Monta a prancha HTML de aprovação dos planos (imagem inicial ou vídeo de cada um).

Uso: python3 prancha.py <pasta-do-criativo>

Lê planos.json. Para cada plano usa, nesta ordem: o vídeo da fonte (primeiro quadro),
a imagem da fonte, ou planos-imagens/plano-NN.png. Planos com o campo "revisao" aparecem
com borda amarela e o texto do campo. Gera <pasta>/prancha-planos.html e as miniaturas.
"""
import html
import json
import subprocess
import sys
from pathlib import Path

pasta = Path(sys.argv[1]).resolve()
p = json.loads((pasta / "planos.json").read_text())
mini = pasta / "planos-imagens" / "miniaturas"
mini.mkdir(parents=True, exist_ok=True)

cards = []
for x in p["planos"]:
    i = x["id"]
    fonte = x.get("fonte", {})
    src = pasta / fonte["arquivo"] if fonte.get("arquivo") else pasta / "planos-imagens" / f"plano-{i:02d}.png"
    m = mini / f"m{i:02d}.jpg"
    if src.exists():
        subprocess.run(["ffmpeg", "-hide_banner", "-loglevel", "error", "-y", "-i", str(src), "-frames:v", "1",
                        "-vf", "scale=360:640:force_original_aspect_ratio=increase,crop=360:640", "-q:v", "4", str(m)])
    tipo = {"video": "vídeo", "imagem_parada": "imagem parada"}.get(fonte.get("tipo"), "imagem")
    rev = x.get("revisao")
    cards.append(
        f'<figure class="{"alerta" if rev else ""}"><img src="planos-imagens/miniaturas/{m.name}">'
        f'<figcaption><b>{i}</b> · {x.get("inicio_s", 0):.1f}–{x.get("fim_s", 0):.1f} s · {tipo}<br>'
        f'<span>{html.escape(x.get("fala", ""))}</span>'
        + (f"<em>{html.escape(rev)}</em>" if rev else "") + "</figcaption></figure>")

(pasta / "prancha-planos.html").write_text(f"""<!doctype html><html lang="pt-BR"><head><meta charset="utf-8">
<meta name="viewport" content="width=device-width,initial-scale=1"><title>Prancha de planos</title>
<style>body{{margin:0;padding:16px;background:#111;color:#eee;font-family:Ubuntu,Arial,"Open Sans",sans-serif}}
h1{{font-size:20px}}.g{{display:grid;grid-template-columns:repeat(auto-fill,minmax(160px,1fr));gap:12px}}
figure{{margin:0;background:#1d1d1d;border-radius:8px;overflow:hidden;border:2px solid transparent}}
figure.alerta{{border-color:#e0a800}}img{{width:100%;display:block}}figcaption{{padding:8px;font-size:12px;line-height:1.35}}
span{{color:#bbb}}em{{display:block;margin-top:6px;color:#ffcf4d;font-style:normal}}</style></head>
<body><h1>{html.escape(p.get("anuncio", pasta.name))} · {len(p["planos"])} planos</h1><div class="g">{"".join(cards)}</div></body></html>""")
print(f"prancha: {pasta / 'prancha-planos.html'}")
