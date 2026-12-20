# Padrão de edição · Mininovela Pixar em música · v1

Primeiro caso: `ed-diabetico-mininovela-melhor-amigo-01`. Referências do roteiro: Primal Storm 202291413 (Pixar) e 201512272 (traição com mentor).

## Decisões do Derick (14/11/2026)

- **Formato de música**, não narração falada: "essa aí tem que ser em formato de música". A história vira letra rimada (cerca de 3 a 3,5 min) adaptada do roteiro, com todos os momentos e a oferta no fim.
- **Gancho com a frase exata do roteiro**, sem suavizar (ele cobrou quando eu suavizei). Na legenda, palavrão com asterisco (c*mming, sh*t).
- **A música começa direto na voz**, sem introdução instrumental (cortar o começo até a primeira palavra).
- **Música na velocidade original** (sem 1,2x); os cortes seguem a batida.

## Como fazer

1. Letra em `musica/letra-vN.txt` com [Intro]/[Verse]/[Chorus]/[Bridge]/[Outro].
2. Música: **Suno V6 no KieAI** (`ai-music-api/generate`, custom_mode, lyrics até 5.000 caracteres, duration até 360 s, cerca de 12 créditos KieAI por par de versões). ElevenLabs Music só aceita letra própria até 120 s.
3. Conferir a letra cantada com `transcrever.py` + `conferir_narracao.py`. O Whisper às vezes falha em trechos cantados: transcrever o trecho separado e juntar.
4. Uma cena por verso (versos longos em 2), corte encaixado na batida mais próxima (até 0,3 s).
5. Folhas de personagem e de objetos (Nano Banana Pro, a partir dos frames aprovados e da foto real do frasco).
6. Imagens das cenas: em cenas sem personagem (animação dentro do corpo, objetos), escrever "no people" e não mandar as folhas: senão o modelo inventa pessoas. Conferir imagens giradas/de cabeça para baixo.
7. Animação: Kling 3.0 pro sem som. Cenas com o rótulo do frasco em destaque ficam como imagem parada com zoom lento (o Kling deforma texto).
8. Edição: `editar_entrevista.py` com `pasta_broll: planos-videos`, `tremida.amplitude_px: 0`, título-meme (faixa branca, texto preto, só 0 a 5 s), tarjas brancas arredondadas (DAY/WEEK), legenda da letra (`legenda.texto`), censura, selos de oferta e garantia na cena dos frascos.

**Custo da v1 (208 s):** cerca de 63 imagens + 14 refeitas + 4 folhas (~165 créditos Higgsfield), 63 animações Kling (~550), 2 gerações de música (~24 créditos KieAI).

## Batch 2 (`bs-video-novela-pixar-01`, 14/11/2026): narrada foi reprovada, virou música

A v1 saiu **narrada** (o agente seguiu o roteiro e as referências True Nutra, que são voz off). O Derick: "essa aí devia ser música". **Regra: novela Pixar é sempre em música**, mesmo quando a referência é narrada; o roteiro vira letra.
- **v2 em música:** letra com 70 linhas tirada do roteiro inteiro (gancho exato na 1ª linha, mecanismo no refrão, semanas na ponte, oferta e fecho no final), Suno V6 soul gospel sulista com voz feminina madura (12 créditos KieAI pelo par; a versão 2 saiu completa, a 1 com buracos). Ficou 4:26.
- **Reaproveitar vídeos:** `letra-vN-mapa.txt` (seção | linha | planos) diz que vídeo já animado entra em cada linha; `scripts-locais/planos_musica.py` corta a intro, acha as linhas (difflib com o Whisper) e as batidas (fluxo espectral, sem librosa), divide a linha entre os vídeos (mínimo 1,4 s cada) e cria links em `planos-videos-musica/`. Custo de imagem e animação zero.
- Sem 1,2x, sem trilha nem efeitos; legenda com a letra (`musica/letra-v1-texto.txt`).

Notas da v1 narrada (descartada), que ainda valem para a produção das cenas:
- **Voz:** Higgsfield `text2speech_v2`/elevenlabs, uma fala por linha do roteiro, juntadas e com pausas encurtadas para 0,3 s. Escolha: Tallulah (grave e madura, a mais expressiva das 6 amostras). Vídeo final a 1,2x.
- **Trilha longa:** o ElevenLabs Music cortou um pedido de 465 s para 74 s. Gerar **uma parte por ato** (130 a 180 s cada) e juntar com `acrossfade` de 3 s.
- **Ritmo:** cerca de 115 planos para 384 s (um por frase, 2 a 5 s). Imagens 2k, Kling 3.0 pro sem som.
- **Personagem que muda:** conferir cabelo e roupa da protagonista em toda imagem (um plano saiu com ela de cabelo todo grisalho e foi refeito com a folha dela).
- **Bloqueios:** a silhueta translúcida do corpo (açúcar acendendo na barriga) foi "nsfw" no Kling e virou imagem parada. Dois planos inofensivos (fruta cortada, aliança girando) ficaram "em andamento" por mais de 30 min e também viraram imagem parada.
- **Disco:** com o disco quase cheio, converter os PNG 2k de `planos-imagens/` para JPG (90%) depois de animar (cerca de 7 MB → 1 MB cada) e apagar os clipes intermediários da edição logo depois de juntar (`scripts-locais/editar_entrevista_disco.py`).
