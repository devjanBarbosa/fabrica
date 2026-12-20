"""Escreve planos.json a partir da lista de planos (palavra de início + fonte)."""
import json
from pathlib import Path
R = Path(__file__).resolve().parents[1]
pal = json.loads((R / "narracao/narracao-v2.palavras.json").read_text())["palavras"]
V, I = "video", "imagem"
L = [  # id, palavra inicial, tipo, arquivo, bloco, obs
 (1, 0, V, "planos-videos/plano-01.mp4", "Gancho", "gancho-a animado, plano contínuo de podologia"),
 (2, 19, I, "planos-imagens/plano-02.png", "Ano 1", "cartão Year 1 (texto legível: imagem parada)"),
 (3, 21, V, "planos-videos/plano-03.mp4", "Ano 1", ""),
 (4, 29, V, "planos-videos/plano-04.mp4", "Ano 1", ""),
 (5, 34, V, "planos-videos/plano-05.mp4", "Ano 1", "imagem recortada para tirar o carimbo REC falso"),
 (6, 39, I, "planos-imagens/plano-06.png", "Ano 3", "cartão Year 3 (imagem parada)"),
 (7, 41, V, "planos-videos/plano-07.mp4", "Ano 3", ""),
 (8, 46, V, "planos-videos/plano-08.mp4", "Ano 3", ""),
 (9, 56, V, "planos-videos/plano-09.mp4", "Ano 3", ""),
 (10, 60, I, "variacao-1-pe-maca-cartao-year-5-9x16.jpg", "Ano 5", "variação 1 do roteiro: cartão Year 5 ao lado do pé (imagem parada)"),
 (11, 62, V, "planos-videos/plano-11.mp4", "Ano 5", ""),
 (12, 67, V, "planos-videos/plano-12.mp4", "Ano 5", ""),
 (13, 75, V, "planos-videos/plano-13.mp4", "Ano 5", ""),
 (14, 81, V, "planos-videos/plano-14.mp4", "Ano 5", ""),
 (15, 83, V, "planos-videos/plano-15.mp4", "Quebra de objeção", ""),
 (16, 88, V, "planos-videos/plano-16.mp4", "Quebra de objeção", "gancho-b animado"),
 (17, 98, V, "planos-videos/plano-17.mp4", "Mecanismo do problema", "3D"),
 (18, 104, V, "planos-videos/plano-18.mp4", "Mecanismo do problema", "3D mitocôndrias"),
 (19, 115, V, "planos-videos/plano-19.mp4", "Mecanismo do problema", "3D radicais livres; só o começo (a bainha se desfaz no fim)"),
 (20, 122, V, "planos-videos/plano-20.mp4", "Mecanismo do problema", "3D"),
 (21, 134, V, "planos-videos/plano-21.mp4", "Sinais errados", "3D perna em brasa com raios"),
 (22, 142, V, "planos-videos/plano-22.mp4", "Sinais errados", "3D sinal apagando"),
 (23, 149, V, "planos-videos/plano-23.mp4", "Sinais errados", "3D cérebro-pé; só o começo (no fim o sinal chega ao pé)"),
 (24, 157, V, "planos-videos/plano-24.mp4", "Sinais errados", ""),
 (25, 162, V, "planos-videos/plano-25.mp4", "Sinais errados", ""),
 (26, 166, V, "planos-videos/plano-26.mp4", "Produto", "primeira aparição do frasco (~54 s)"),
 (27, 172, I, "planos-imagens/plano-27.png", "Produto", "frasco na mão com rótulo: imagem parada"),
 (28, 178, I, "planos-imagens/plano-28.png", "Critérios", "close do rótulo: imagem parada"),
 (29, 184, V, "planos-videos/plano-29.mp4", "Critérios", ""),
 (30, 192, I, "planos-imagens/plano-30.png", "Modo de uso", "softgels e frasco: imagem parada (rótulo)"),
 (31, 200, V, "planos-videos/plano-31.mp4", "Mecanismo da solução", "3D partículas turquesa"),
 (32, 211, I, "planos-imagens/plano-32.png", "Mecanismo da solução", "close do rótulo real (foto do frasco) em 'prickly pear'"),
 (33, 221, V, "planos-videos/plano-33.mp4", "Mecanismo da solução", "3D pé calmo"),
 (34, 223, I, "planos-imagens/plano-34-0.png", "Prova", "tabela do estudo (Pillow, Arial)"),
 (35, 234, I, "planos-imagens/plano-34a.png", "Prova", "barra 51%"),
 (36, 239, I, "planos-imagens/plano-34b.png", "Prova", "barra do placebo 32%"),
 (37, 243, V, "planos-videos/plano-35.mp4", "Urgência", "mulher com o frasco ao ar livre"),
 (38, 248, I, "planos-imagens/plano-36.png", "Oferta", "5 frascos + selo BUY 3 GET 2 FREE do batch 1"),
 (39, 256, I, "planos-imagens/plano-37.png", "Garantia", "frasco real + selo 90-DAY dourado (Root 221425832)"),
 (40, 269, V, "planos-videos/plano-38.mp4", "Garantia", ""),
 (41, 280, I, "planos-imagens/plano-39.png", "CTA", "card bege final (Noverly)"),
]
planos = []
for pid, w, tipo, arq, bloco, obs in L:
    planos.append({"id": pid, "bloco": bloco, "inicio_palavra": w, "inicio_s": pal[w]["inicio"] if pid > 1 else 0.0,
                   "fonte": {"tipo": tipo, "arquivo": arq, "modelo": "kling3_0 pro, sem som" if tipo == V else "imagem parada com zoom lento"},
                   "obs": obs})
for i, p in enumerate(planos):
    ini_w, fim_w = p["inicio_palavra"], (planos[i + 1]["inicio_palavra"] if i + 1 < len(planos) else len(pal))
    p["fala"] = " ".join(x["palavra"] for x in pal[ini_w:fim_w])
    p["fim_s"] = planos[i + 1]["inicio_s"] if i + 1 < len(planos) else None
doc = {"anuncio": "np-video-pe-clinica-01", "narracao": "narracao/narracao-v2.wav", "palavras": "narracao/narracao-v2.palavras.json",
       "voz": {"modelo": "Higgsfield text2speech_v2/elevenlabs", "voz": "Harrison (573e5163-59b3-4926-aab1-951ef2985f81)",
               "motivo": "entre Sterling e Harrison (texto inteiro), Harrison teve 13 pausas > 0,4 s contra 37 do Sterling; grave e cadenciado"},
       "ritmo": "pausas encurtadas para 0,3 s e voz acelerada 1,06x: 96,7 s ≈ 16,8 car/s (roteiro 16,6)",
       "planos": planos}
(R / "planos.json").write_text(json.dumps(doc, ensure_ascii=False, indent=1))
d = [ (p["id"], round((p["fim_s"] or 96.74) - p["inicio_s"], 2)) for p in planos]
print(len(planos), "planos", d)
