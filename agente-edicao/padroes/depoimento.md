# Padrão de edição · Depoimento "larguei o remédio" com diário de resultados · v1

Grupo "Depoimento 'larguei o remédio' com diário de resultados" do batch 4. Primeiro caso: `ads/batch-4/para-edicao/09-bs-video-depoimento-01` (glicemia, Earl, caminhoneiro aposentado, 15/11/2026). Base: `entrevista-celular-ia.md` (lip-sync por trecho) e a selfie de neuropatia do batch 3 (`np-video-selfie-insider-01`, plano único com OmniHuman 2.0).

**Referências medidas** (`scripts/medir_referencia.py <video> <beat-video/data>`):
- **Noverly 177910863** (41,6 s, neuropatia) · molde visual: [vídeo](../../batch-4/research/swipe-file/noverly.shop/videos/177910863.mp4) · [análise](../../batch-4/research/swipe-file/noverly.shop/analise-video/177910863.md)
- **Metabolae 228605035** (259,1 s, glicemia) · só o diário numérico (é montagem de b-roll com voz off, não talking head): [vídeo](../../batch-4/research/swipe-file/metabolae.com/videos/228605035.mp4) · [análise](../../batch-4/research/swipe-file/metabolae.com/analise-video/228605035.md)

## 1. Números das referências

| Medida | Noverly 177910863 | Metabolae 228605035 | Regra |
|---|---|---|---|
| Resolução | 720×1280 | 720×1280 | 1080×1920 na saída; o lip-sync sai em 720×1280 e é só ampliado |
| "Planos" | 11 (mediana 2,87 s, 2,6 cortes a cada 10 s) | 52 (mediana 4,35 s, 2,0 / 10 s) | Na Noverly não são cortes de cena: é o **mesmo plano fixo** com pulos de pose/enquadramento leves (clipes de IA emendados). Nosso: um trecho de lip-sync por mudança de prop + **jump cut de zoom leve (1,00 ↔ 1,07)** a cada 4 a 8 s em fim de frase, para ficar em ~1,5 a 2,5 "cortes" a cada 10 s |
| Fala | 4,03 palavras/s, 1 pausa > 0,4 s | 2,69 palavras/s, 3 pausas | Roteiro manda o ritmo (o do 09 pede 20,3 car/s); pausas internas encurtadas para 0,3 s, pausas dramáticas do roteiro mantidas |
| Volume | -14,1 LUFS | -14,2 LUFS | -14 LUFS, pico -1 dBTP |
| Trilha | nenhuma | leve | **Sem trilha e sem efeitos.** Só voz + ambiente de cozinha muito baixo (-50 dB) |

## 2. Imagem (Noverly)

- **Idoso na mesa redonda de madeira da cozinha**, celular apoiado na mesa à altura do rosto, plano fixo do peito para cima com a mesa no rodapé. Sem b-roll, sem insert, sem PNG flutuando.
- **Gancho (0 a ~7 s):** palma estendida para a lente com as cápsulas do remédio largado + o produto novo na outra mão, rótulo para a câmera, desde o frame 0.
- **Depois do gancho:** cápsulas espalhadas na mesa (ele toca nelas) e o produto ou na mão ou em pé na mesa, sempre visível. A Noverly tem só 2 poses no vídeo todo. Nosso: uma imagem inicial por mudança de prop (palma → mesa → caderno aberto → frasco ao lado do rosto → caderno erguido → frasco sobre o caderno), todas geradas a partir do frame do gancho com "change only his pose" (Nano Banana Pro + foto real do produto), para manter rosto, roupa e cozinha.
- Lip-sync: OmniHuman 2.0 (KieAI) por trecho (`lipsync_trechos.py`), trechos de 4 a 30 s. Em trecho longo, auditar quadro a quadro em volta de qualquer pulo (o OmniHuman pode trocar o frasco de mão).

## 3. Texto na tela

| Item | Regra (medida na Noverly, convertida para 1080×1920) |
|---|---|
| Selo fixo do gancho | 2 linhas centralizadas, centro em **~71% da altura** (≈1360 px): (1) caixa branca arredondada (raio ~18 px), justa ao texto, texto preto bold ~50 px com o nome do remédio antigo em **vermelho (225, 30, 40)**; (2) logo abaixo, linha em branco com contorno/sombra preta, sem caixa. Fica **só durante o plano do gancho** (na Noverly some no 1º corte, aos 7,1 s, quando a palma sai) |
| Legenda karaokê | **Caixa alta, 2 a 3 palavras por bloco**, fonte pesada (Arial Black; maiúscula ~44 px, corpo ~60 px), branca com contorno preto de ~5 px, **a palavra que está sendo dita em vermelho (235, 30, 30)**. Centro em **~60% da altura** (≈1150 px), acima do selo; não muda de lugar no vídeo |
| Número do diário (Metabolae + roteiro) | **Nenhuma das duas põe carimbo ou número grande por cima do vídeo.** A Noverly diz o marco na própria legenda ("BY DAY THREE", "DAY FIVE I") e a Metabolae mostra o número no objeto da cena (glicosímetro "156", laudo "A1C 7.1"). Regra (gostos do Derick: o que a referência não usa não entra): o marco e o número vão **na legenda karaokê, em algarismo** ("NIGHT 1", "238", "A1C 6.4"), sem carimbo extra. Se o roteiro pedir carimbo grande, registre a troca nas notas |
| Oferta | **Só falada e na legenda**, sem overlay de preço, sem selo de oferta, sem seta "link below" (nenhuma das duas usa). O produto na mão faz o papel de packshot |
| Fecho | Personagem com o produto na mão/na mesa, corte seco. Sem cartela final |

## 4. Áudio

- Uma voz de homem idoso americano, grave e calma (Higgsfield `text2speech_v2` elevenlabs ou seed_audio), gerada **cena por cena** e juntada com `montar_narracao.py` (pausa de 0,3 s entre cenas).
- Acelerar antes do lip-sync se precisar bater o car/s do roteiro.
- Loudness: medir depois do `loudnorm` e corrigir para -14 LUFS (voz sem dinâmica sai ~1 dB abaixo numa passada).

## 5. Conferência

- 6 quadros por trecho de lip-sync: mãos (5 dedos), rótulo do frasco GoodHerb e do pouch do concorrente legíveis, prop na mão certa, boca × áudio (O/U, M/B/P, pausas).
- Folha "referência × nossa" com 5 linhas: gancho, pessoa, diário/número, oferta, fecho.
