# Padrão de edição · Pé examinado na clínica + voz off de alerta (Year 1/3/5) · v1

Formato do grupo 5 do batch 3: "Pé examinado na clínica + voz off de alerta de progressão". O primeiro caso foi `ads/batch-3/criativos/np-video-pe-clinica-01` (15/11/2026).

**Referências medidas** (`medir_referencia.py` com os dados do beat-video):

| Anúncio | Duração | Planos | Mediana | Cortes/10 s | Palavras/s | Loudness |
|---|---:|---:|---:|---:|---:|---:|
| Noverly 205910412 (= Mama Bear 173052666) | 59,0 s | 28 | 1,78 s | 4,7 | 3,18 | -14,1 LUFS |
| Root of Nature 221425832 | 95,4 s | 29 | 2,27 s | 3,0 | 2,96 | -14,0 LUFS |

## Regras

| Item | Regra |
|---|---|
| Gancho | Um plano contínuo de 6 a 8 s com cara de clipe cru de podologia filmado no celular: luvas azuis apertando um pé rachado e uma gaze com sangue. O Kling 3.0 pro (8 s) passou no filtro com o gancho-a. A frase do gancho fica sobre esse plano inteiro. |
| Linha do tempo | Cartão branco escrito à mão "Year 1 / 3 / 5" por 0,7 a 1 s no começo de cada bloco. O Nano Banana escreve "Year 1" certo, mas a imagem fica **parada** com zoom, porque o Kling deforma texto. Depois vem um idoso diferente por frase (cama à noite, banheiro, porta-toalha, médica com raio-X, andador, cama de hospital vazia). |
| Ritmo | Um plano por frase, de 1,2 a 3,5 s. 41 planos em 97 s (4,2 cortes a cada 10 s), entre a Noverly e a Root. |
| 3D | Fundo azul-marinho: perna e pé translúcidos com nervos em brasa e raios, mitocôndrias soltando faíscas, sinal azul apagando, cérebro ligado ao pé. Na solução, partículas turquesa apagando a brasa e o pé calmo em azul. Corte o fim do clipe quando a animação contradiz a fala (o sinal que "chega ao pé" no plano de "o cérebro não sabe onde estão os pés"). |
| Legenda | Igual ao frame da Noverly: frases de até 4 palavras em **minúsculas**, **Arial Narrow Bold Italic** (sem serifa), palavra a palavra acumulando dentro da frase, branca com sombra preta e contorno fino. Vermelho (236, 38, 38) no dano ("neuropathy", "burn", "severe", "falls", o palavrão) e amarelo (255, 212, 0) em anos, números e palavras-chave. Altura da maiúscula de 64 px, centro a 1080 px, até 2 linhas de 880 px. Script: `scripts-locais/editar_pe.py` do criativo (cópia do `editar.py` com essa legenda). |
| Produto | Só depois do mecanismo (~55 s): o frasco na mesinha ao lado de quem massageia o pé, e depois na mão. Os planos com rótulo legível ficam parados. O close do rótulo usa a foto real (recorte do `P01-packshot-real.png`). |
| Prova | **Cartão compacto sobre a clínica escura desfocada**, como a tabela da Root 221425832 (v2): faixa verde-escura "CLINICAL STUDY", linha "600 mg alpha lipoic acid a day · 5 weeks", barras 51% e 32%. Três passos: cartão sem barras, barra 51%, barra do placebo. Legenda abaixo do cartão (centro a 1500 px). A tela cinza cheia da v1 ficava vazia e destoava das duas referências. |
| Oferta e CTA | Nenhuma referência usa selo grande no centro. v2: os 5 frascos com selo **pequeno marrom no canto** "BUY 3 / GET 2 FREE" (a mesma peça da simulação v5) e o frasco real com selo **dourado pequeno no canto** "90-DAY / MONEY-BACK" em Ubuntu Bold (`scripts-locais/graficos_v2.py`). Legenda abaixo do frasco, nunca no topo. Card bege final (Noverly/Mama Bear) com o título "Stop the Burning / Before Year 5" e 3 linhas com ícone de check. |
| Áudio | Locução de documentário TTS (Harrison, Higgsfield/ElevenLabs), pausas de 0,3 s e voz a 1,06x. Trilha tensa até ~55 s e depois leve, 18 dB abaixo da voz. Sem efeitos e sem som ambiente, porque nenhuma referência usa. -14 LUFS. |

## Etapas

1. `fala.txt` → 2 vozes com o texto inteiro → escolher a de menos pausas → `transcrever.py` → `encurtar_pausas.py 0.3` → atempo até o ritmo do roteiro → transcrever de novo.
2. Planos por palavra de início (`scripts-locais/montar_planos.py`) → imagens (Nano Banana Pro, 9:16) → Kling 3.0 pro sem som, 3 a 4 s (8 s no gancho).
3. Gráficos em Pillow (`scripts-locais/graficos.py`): rótulo, estudo, oferta, garantia, card.
4. `editar_pe.py` → conferir **6 quadros por plano** (mãos, pés, rótulo, mesma pessoa entre planos, imagem × fala) → folha "referência × nossa" (Mama Bear 173052666 / Root 221425832; o vídeo da Noverly não está baixado, a Mama Bear é o mesmo) → cópia leve com menos de 30 MB.

## Defeitos que a v1 teve (v2 corrigiu)

- Kling põe gente atrás do vidro do box: a mulher que segura o porta-toalha aparece do outro lado do vidro a partir de 1,2 s. Use `trechos` só no começo.
- "Four hands" no prompt da clínica escura saiu com uma mão sem braço. Prefira "exactly two gloved hands, each attached to its lab-coat sleeve"; a v2 editou a imagem tirando a terceira mão.
- 3D de perna inteira: o Kling mostrou as mãos do corpo translúcido entrando pelo topo. Recorte o topo (`crop=iw*0.84:ih*0.84:iw*0.08:ih*0.16`).
- A mulher de blusa vermelha mudou de rosto e de roupa entre os planos 26, 27 e 29. Gere os planos seguintes com a imagem do primeiro como `image_references` ("the exact same woman").
