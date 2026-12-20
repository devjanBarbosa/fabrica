# Padrão de edição · Médico em green screen (PIP sobre b-roll) · v1

Formato "médico recortado no canto falando sobre b-roll de IA" (grupo 6 do batch 2, "Médico em green screen ou PIP sobre b-roll"). Primeiro caso: `ads/batch-2/criativos/bs-video-medico-green-screen-01` (14/11/2026).

**Referências do roteiro:** Primal Remedies 211333850 (POV do jato no vaso com o médico no canto inferior direito, fundo trocando a cada frase, legenda caixa alta com palavra ativa amarela, médico em tela cheia no fim) e Aurivita 208913730 (banner vermelho fixo do 0 ao fim, 3D anatômico literal para cada palavra, caixa de metformina, semana 2/4/8).

## Regras

| Item | Regra |
|---|---|
| Personagem | Gerado **já em fundo verde chapado** (Nano Banana: "flat, perfectly uniform chroma-key green background #00B140, evenly lit"). Uma imagem por pose: apontando com o polegar (gancho), explicando, com o frasco ao lado do rosto. Se a referência tiver cenário, o verde vaza: refaça usando a pose verde limpa como referência. |
| Lip-sync | OmniHuman 2.0 (KieAI), um trecho por cena do roteiro, com a fala já acelerada 1,1x (aprovado). Confira a duração de cada trecho contra o áudio: na v1, as cenas 1 e 2 saíram com a fala de outro criativo (upload com nome repetido) e o Derick reprovou. |
| Recorte | Chroma key no ffmpeg (`editar_falado.py`, `"chroma": {"cor": "0x0EB04A", "similaridade": 0.08, "mistura": 0.05}` + despill). Com similaridade 0,16 o jaleco e o rosto ficam semitransparentes. Mantém o frasco na mão (a remoção de fundo de vídeo apagava objetos). |
| PIP | Canto inferior direito, cortado na borda de baixo, `"pip": {"largura_frac": 0.52}` (≈ 45% da altura), sem moldura. |
| Tela cheia | Médico recortado sobre a foto de um consultório vazio (`"estudio": {"fundo": ...}`) nas cenas que o roteiro pede (caso, produto, CTA). |
| Ritmo | Um b-roll por frase: cerca de 3,2 a 3,5 cortes a cada 10 s. Cada palavra do mecanismo tem seu 3D (bexiga, rim, porta da célula, radicais livres). |
| B-roll | Nano Banana 9:16 + Kling 3.0 pro sem som (4 s). Imagem parada com zoom: exame com número, caixa de metformina, medidor, relógio digital, frascos com rótulo, jato de líquido (o Kling some com ele). |
| Banner | Faixa vermelha (215, 38, 30) fixa do 0 ao fim, 2 linhas: "UP 3 TIMES A NIGHT TO PEE?" (Black) e "It's not your BLADDER" (BLADDER em amarelo). A fonte encolhe sozinha para caber na largura. |
| Legenda | Karaokê (`"karaoke": true`): 2 a 3 palavras, caixa alta, Montserrat ExtraBold, branca com contorno preto grosso, palavra falada e palavras-chave do roteiro em amarelo (255, 221, 0). Centro a 1110 px durante o PIP (acima do médico) e 1478 px em tela cheia. Palavrão sem censura. |
| Produto | O lip-sync deforma o rótulo. `corrigir_rotulo.py` só segura enquanto o frasco fica parado (os primeiros 2 a 3 s). Depois disso, use PIP sobre o packshot montado com a foto real do frasco (`P01-packshot-real.png`). |
| Oferta | Cinco frascos (imagem parada) + selos do batch 1 (BUY 3 GET 2 FREE, 90-DAY) + tarja "LIMITED TIME". Semanas em tarjas brancas "WEEK 2/4/8" no topo. |
| Áudio | Voz do médico + trilha leve de piano (ElevenLabs Music) 20 dB abaixo da voz. Sem efeitos. -14 LUFS. |

## Etapas

1. Falas por cena (`narracao/cenas.json`), voz no Higgsfield, `montar_narracao.py <pasta> 1.0`, `tempos_cenas.py`.
2. Poses do médico em fundo verde + consultório vazio + folha dos personagens do b-roll.
3. Lip-sync por cena (`lipsync_trechos.py`), conferido a olho (boca redonda em O/U, fechada em M/B/P e nas pausas).
4. `planos.txt` → `planos_por_ancora.py`; b-rolls; `corrigir_rotulo.py` nos trechos com frasco.
5. `editar_falado.py`; conferir quadros, duração, -14 LUFS; cópia leve (< 30 MB) para o celular.
