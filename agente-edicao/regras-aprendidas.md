# Regras aprendidas · anúncios gerados por IA

Tudo aqui saiu de problemas reais do primeiro anúncio (`ed-diabetico-video-lego-01`, 14/11/2026). O agente segue estas regras sem precisar perguntar de novo.

## Limites (não negociáveis)

- **Nunca contornar o filtro de conteúdo** de um serviço (Higgsfield, Kling, Nano Banana etc.). Se um plano é bloqueado ("nsfw"), não reescrever a descrição para enganar o filtro. Saídas aceitas: testar **outro modelo** com a **mesma descrição** (cada empresa tem a sua política), usar uma opção que a própria ferramenta oferece e documenta (como o `nsfw_checker` do Flux, que já vem desligado), usar a imagem parada com zoom, uma versão anterior que já passou, ou mudar a ideia da cena com o Derick. Critério do Derick (14/11/2026): "sou contra contornar as regras das ferramentas, apenas".
- **Sempre responder ao Derick em português.**
- **Fontes só sem serifa** em tudo o que o agente desenha (legenda, títulos, balões).

## Ferramentas que funcionaram

| Etapa | Ferramenta | Observação |
|---|---|---|
| Voz | Higgsfield `text2speech_v2`, variante `elevenlabs` | O KieAI (ElevenLabs) deu "Internal Error" em tudo em 14/11/2026. Amostra do gancho: 0,6 crédito |
| Tempo de cada palavra | Whisper v3 Turbo pelo OpenRouter (`transcrever.py`) | A chave fica no Keychain, serviço `openrouter-api`. O script busca sozinho |
| Imagens | Higgsfield `nano_banana_pro`, 9:16, 2k | Cerca de 2 créditos. O sistema registra como `nano_banana_2` |
| Vídeo | Higgsfield `kling3_0`, `mode: pro`, `sound: off`, 9:16 | 5,25 créditos por 3 s. Mais barato e bom. Duração mínima de 3 s; o plano é cortado na edição |
| Trilha | Higgsfield `elevenlabs_music_v2_5`, instrumental | Cerca de 23 créditos por 80 s (2 versões) |
| Efeitos | Higgsfield `mirelo_text_to_audio` | 0,25 crédito cada. Limite de pedidos: mande no máximo uns 8 por vez |
| Lip-sync (personagem falando) | KieAI `omnihuman-2-0` (imagem + áudio), `enable_watermark: false` | Escolhido pelo Derick em 14/11/2026: a melhor sincronia "por muito". Sai sempre em 720×1280, sem opção de resolução. **Não fazer upscale**: é a mesma proporção 9:16 e as referências também são 720p. Áudio de 4 a 300 s. Recebe a imagem e o áudio por URL (os links do Higgsfield servem) |

### Lip-sync: o que não funcionou (teste do gancho da enfermeira, 14/11/2026)

- **Wan 2.7** (Higgsfield, 25 créditos por 10 s): passou no filtro, mas a boca ficou "zero sincronizada". O áudio não estava deslocado; o modelo simplesmente não sincroniza.
- **Grok Video 1.5** (Higgsfield): falhou duas vezes sem dizer o motivo. Ele não aceita imagem inicial junto com áudio de referência (só a imagem como referência).
- **OmniHuman 1.5 e Kling Avatar Pro** (KieAI): passaram e ficaram bons, mas pior que o OmniHuman 2.0. Os três testes juntos custaram 512,5 créditos do KieAI.
- **Volcengine lip-sync de vídeo para vídeo** (KieAI): "servidor ocupado". Não testado de verdade.
- O upscale de vídeo do Higgsfield não pode ser cancelado depois de enviado (custou 6,8 créditos os dois).

### O que o filtro bloqueia no formato com prop

- **Modelo anatômico mole, na mão da personagem:** passa (imagem no Nano Banana e vídeo no OmniHuman 2.0).
- **Modelo anatômico "firme / ereto":** bloqueado no Nano Banana (Google), com 2 "nsfw" no Higgsfield e "Google declined" no KieAI, no Flux-2 Pro ("violating content policies") e no GPT Image 2.6 ("flagged as sensitive"). Passou no Seedream 5.5 (KieAI), mas saiu **realista demais, sem cara de prop**, e o Derick vetou: "não vou rodar nem ferrando". **Decisão:** usar a versão "em pé, meio curvada" da primeira folha de objetos (`referencias/3-modelo-firme.png`, recortada de `2-objetos.png`), que tem cara de modelo de borracha. Regra geral: o prop tem que parecer prop (borracha, veias pintadas, sem detalhe anatômico realista), mesmo que fique menos "firme" (14/11/2026).
- No Higgsfield, um pedido bloqueado pode ficar vários minutos "em andamento" antes de virar "nsfw". Demora fora do normal num tema sensível costuma ser bloqueio.

### Personagem recortada sobre o b-roll

- **Remoção de fundo de vídeo do Higgsfield** (`remove_background`, `media_type: video`) funciona no clipe do lip-sync, mas devolve **fundo preto, sem transparência**. A máscara sai comparando o vídeo original com o recortado: onde os dois são iguais é a pessoa; onde o recortado ficou preto e o original não, é fundo (ffmpeg `blend=difference` + limiar + `alphamerge`). Luvas pretas e cabelo escuro continuam inteiros com esse método.
- **O recorte apaga objetos que a pessoa segura** (o modelo anatômico e a fita viraram fundo). Por isso, os trechos que vão ter b-roll usam imagem inicial **com a personagem gesticulando, sem nada nas mãos**, como na Aurivita.

## Imagens

- **Folhas de referência primeiro.** Uma folha por personagem (frente, 3/4, lado, costas e expressões) e uma para objetos e produto. Elas entram como referência em todos os planos.
- **Para corrigir uma folha, não passe a própria folha como referência.** O modelo copia demais e repete o erro. Gere a pose problemática separada, só com a imagem original de estilo como referência.
- **Texto pequeno do rótulo** sai errado com frequência ("softpyls"). Recorte e aproveite só as partes da folha que saíram certas.
- **Calendários e contagens:** o modelo erra o número de X e a sequência dos dias. Gere um calendário vazio (1 a 31 em ordem, sem X) e ponha os X na edição.
- **Selos e placas com texto** (oferta, garantia): gere o texto impresso na própria imagem. Texto da edição por cima de um círculo vazio fica estranho.
- **Produto na mão do personagem:** o frasco precisa ter um tamanho que caiba na mão da figura. Se ficar grande demais, o vídeo "solta" o frasco e ele flutua.
- **Nome de marca de terceiros** (ex.: LEGO num pino) não pode aparecer legível.
- **Não escrever "phone on a tripod" na descrição** de cena de talking-head: o modelo desenha o celular e o tripé na frente da pessoa. Usar "filmed from chest height, static camera, nothing between the camera and her" e "no camera, no phone, no tripod visible".

## Vídeo

- **Teste os planos de risco antes** (cenas de tom sexual, toques, líquidos). Animar 3 ou 4 planos primeiro custa pouco e mostra se o filtro bloqueia.
- **Texto na cena deforma no vídeo** (METFORMIN perde o T, rótulos borram). Plano cujo ponto é um texto legível vira imagem parada com zoom lento.
- **Confira cada vídeo por quadros** (`quadros.py`): objeto flutuando, rosto mudando, mão atravessando, texto sumindo, vidro "derretendo" no fim do clipe.
- O fim dos clipes do Kling às vezes deforma. Use o campo `trechos` do `edicao.json` para pegar só a parte boa, ou acelerar um pouco.

## Áudio

- **Narração:** as vozes de IA fazem pausas longas entre frases (21 acima de 0,4 s no LEGO, contra 2 ou 3 nas referências). Rode `encurtar_pausas.py` com 0,3 s e confira os tempos com uma nova transcrição.
- **Efeitos gerados por IA podem vir mudos.** Rode `sons_basicos.py`: ele cria o pop e o clique no ffmpeg, nivela o resto e avisa quem ficou mudo.
- **Loudness:** o loudnorm de uma passada fica uns 0,8 dB abaixo. O `editar.py` já faz a segunda passada.

## Internet instável

- Baixe de 2 em 2, com nova tentativa e arquivo `.part` (`baixar.py`). 30 downloads ao mesmo tempo travaram e não gravaram nada.
- Salve os IDs das tarefas num `jobs-*.json` logo depois de enviar. Os resultados ficam guardados no Higgsfield, então dá para baixar depois.
- No zsh, `set -- $variavel` não separa palavras. Use funções ou Python para listas.

## Edição

- O ffmpeg instalado não tem filtro de texto (`drawtext`). Legenda e textos de cena são desenhados com Pillow no `.venv` do agente.
- **Balão de mensagem** fica ao lado do celular, com a ponta na tela, nunca perto da cabeça de outro personagem (parece que é ele quem fala).
- Posição de texto sobre a imagem (calendário, selo, celular): meça numa cópia da imagem com uma grade de 100 px antes de configurar.

## Lip-sync deforma texto pequeno (14/11/2026, enfermeira v3)
- O OmniHuman borra letras de rótulos e caixas ("METORIIN", "Prink Pear R Alpia"), mesmo com a imagem inicial certa. Refazer o lip-sync não resolve.
- Correção: marcar a caixa do rótulo no trecho (`"rotulo": [x0,y0,x1,y1]` no planos.json, px do vídeo 716x1284) e rodar `scripts/corrigir_rotulo.py <pasta> T4,T11,...` (.venv com OpenCV). Ele segue o objeto e cola o rótulo certo da imagem inicial, sem cobrir a luva. Originais ficam em `trechos-videos/originais/`.
- Se o objeto girar de lado (rastreamento perdido por mais de 20 quadros), o script deixa o original: troque esse plano por b-roll.
- Na geração: prefira objetos com pouco texto ou texto grande; evite closes longos com o frasco girando.

## Música com letra própria (14/11/2026, mininovela)
- ElevenLabs Music só aceita letra própria até 120 s. Para músicas longas: Suno V6 no KieAI (`ai-music-api/generate`, custom_mode true, `lyrics` até 5.000 caracteres, `duration` até 360 s, ~12 créditos por par). Aceitou letra explícita.
- Cortar a introdução instrumental até a primeira palavra (pedido do Derick).
- Nano Banana: em cena sem personagem, escrever "no people" e não mandar folhas de personagem, senão aparecem pessoas aleatórias. Algumas imagens 9:16 saem giradas: conferir.
- Kling às vezes cria faixa escura com legenda falsa no rodapé: recortar a parte de cima e ampliar.

## Batch 2 (blood sugar, 14/11/2026): o que valeu para os 4 vídeos
- **Lip-sync custa 14 créditos KieAI por segundo** (OmniHuman 2.0).
- **Acelerar a fala antes do lip-sync funciona** (`montar_narracao.py <pasta> 1.1`): o Derick aprovou o médico do 0:19 em diante feito assim.
- **Upload na KieAI com nome único.** Com o nome simples (`T01.mp3`), dois criativos rodando ao mesmo tempo usaram o mesmo link e um sobrescreveu o áudio do outro. O médico ficou com as cenas 1 e 2 dubladas com a fala da médica, e o Derick achou "horrível". O `lipsync_trechos.py` agora põe o nome do criativo + um código no arquivo e reprova o trecho cuja duração não bate com o áudio. Antes de montar, confira sempre a duração de cada trecho contra o áudio dele.
- **Narração cena por cena:** gere uma fala por cena (Higgsfield text2speech_v2), junte com `montar_narracao.py` (corta silêncio das pontas, pausa de 0,3 s entre cenas, encurta pausas internas, acelera, transcreve e confere) e ache o tempo de cada cena com `tempos_cenas.py`. Um trecho de lip-sync por cena. O Higgsfield dá "429 rate limit" com mais de ~6 pedidos de voz ao mesmo tempo, e às vezes um pedido fica "queued" para sempre: reenvie depois de 2 min.
- **Planos por âncora de fala:** `planos_por_ancora.py <pasta> planos.txt` (cena | começo da frase | tipo | broll,parada,zoom= | obs) escreve os planos com o tempo exato da palavra.
- **Personagem em green screen:** gere a imagem inicial já em fundo verde chapado (Nano Banana: "flat, perfectly uniform chroma-key green background"). Se a referência tiver cenário, o verde sai com pedaços do cenário: refaça usando uma imagem verde limpa como referência. O chroma key no ffmpeg é muito melhor que a remoção de fundo de vídeo: mantém o frasco na mão. Use `chromakey=0x0EB04A:0.08:0.05` + `despill`; com similaridade 0,16 o jaleco e o rosto ficaram semitransparentes.
- **Rótulo do frasco gerado:** o Nano Banana acerta o título mas erra o texto pequeno ("Niano", "40 caitegels"). Correção barata e boa: edição no próprio Nano Banana com a imagem gerada + a foto real como referências ("edit only the small text of the label so it matches the second image exactly; keep everything else identical"). Colar a foto real por script não encaixa (proporções diferentes).
- **corrigir_rotulo.py:** funciona quando o frasco fica parado na mão (médica, 8 trechos, ECC 0,92). Quando a personagem aproxima/mexe o frasco (médico com o frasco ao lado do rosto), o rastreamento perde em 2-3 s. Nesses planos, use o packshot montado com a foto real do frasco (`broll-imagens/P01-packshot-real.png`) em vez do rótulo deformado. Limiares agora ajustáveis por ambiente (MIN_ECC, RAZAO, ESCALA), mas não resolveram esse caso.
- **Conferir sincronia:** a correlação automática boca × volume não funcionou (falha até nos trechos aprovados). Confira a olho: quadros do rosto em palavras com O/U (boca redonda), M/B/P (boca fechada) e nas pausas (boca fechada).
- **Seedance 2.0 com áudio de referência** (Higgsfield, 4,5 créditos/s) foi testado como lip-sync barato, mas o resultado veio sem áudio e não foi avaliado; com a KieAI recarregada, ficou o OmniHuman 2.0.
- **Disco cheio** parou duas montagens (Mac com 2-3 GB livres). As pastas `edicao-tmp` passam de 500 MB por criativo: o `editar_falado.py` agora apaga os clipes depois de juntar e a pasta no fim. Antes de montar, confira `df -h /System/Volumes/Data`.
- **Envio ao celular (Remote Control): máximo de 30 MB.** Mande sempre também `final/<nome>-vN-leve.mp4` (libx264 ~1,5 Mb/s).
- **Kling:** jato de líquido some na animação (vaso do gancho) e relógio digital deforma os números: imagem parada com zoom. Pessoa da folha de personagem às vezes muda de tom de pele em close de mão: escreva o tom de pele no prompt.
- (da simulação) O Whisper quebra números ("9" + ".4"): junte antes da legenda. "anatomy" no prompt de cena sem gente faz aparecer figura anatômica: use "no people, no bodies". A folha de personagem passa detalhes de estado (pé enfaixado) para cenas depois da cura: confira. Efeitos do Mirelo vieram mudos de novo: gere bip/clique no ffmpeg.
- **Filtro:** o Kling bloqueou 1 plano da simulação (cristais entrando na célula) e travou outro; viraram imagem parada, sem reescrever o prompt.

## Batch 3 (neuropatia, 15/11/2026) · pé na clínica (`np-video-pe-clinica-01`)
- **Gancho de clínica com gaze de sangue passou no filtro:** o Kling 3.0 pro animou 8 s contínuos do pé rachado com as luvas azuis sem bloquear. Plano contínuo longo no gancho: peça `duration: 8`.
- **Nano Banana escreve "Year 1 / Year 3" certo em cartão manuscrito.** Mesmo assim, o plano fica parado, porque o Kling deforma texto.
- **O Nano Banana inventou um carimbo "REC 1998 NOV 14 23:47:32"** numa cena noturna com "film grain" e "stock-footage look". Confira os cantos das imagens e recorte (`crop=iw*0.84:ih*0.84:iw*0.08:0`) antes de animar.
- **Kling no 3D:** o clipe às vezes muda o sentido da fala no fim (a bainha do nervo se desfaz em pedaços; o sinal que devia apagar chega ao pé). Use `trechos` para pegar só o começo.
- **Voz para documentário:** com o texto inteiro, o Harrison fez 13 pausas acima de 0,4 s e o Sterling fez 37. Gerar 2 vozes com o texto completo (cerca de 1.600 caracteres) custa pouco e já mostra qual sai melhor.
- **Legenda em minúsculas e itálico condensado (Noverly):** o `editar.py` só faz caixa alta em Montserrat. A cópia `batch-3/criativos/np-video-pe-clinica-01/scripts-locais/editar_pe.py` desenha frases de até 4 palavras em Arial Narrow Bold Italic, acumulando palavra a palavra, com listas de palavras em vermelho e amarelo no `edicao.json`. Se o formato se repetir, vale levar a opção para o `editar.py`.
- **Selo dourado:** o selo vermelho de garantia do batch 1 vira dourado trocando os pixels vermelhos (`graficos.py`), sem gerar outro.
- **v2 do pé na clínica (comparação com Mama Bear 173052666 / Root 221425832 + 6 quadros por plano):** estudo em cartão sobre a clínica escura (não tela cinza cheia), selos pequenos no canto, legenda nunca no topo. Defeitos que 1 quadro por plano não pegou: rosto atrás do vidro do box no meio do clipe, mãos do corpo 3D entrando pelo topo da perna, a mesma mulher com outro rosto em planos seguidos. Para manter a pessoa, gere os planos seguintes com a imagem do primeiro como referência.

## Batch 3 (neuropatia, 15/11/2026) · montagem UGC com voz off (`np-video-montagem-voz-off-01`)
- **Padrão novo:** `padroes/montagem-ugc-voz-off.md`, medido na Nuubu 194173656 e na Root of Nature 224995904.
- **Rótulos escritos no corpo (STAGE 1 a 4):**
  - A IA erra o texto. Gere o pé só com as linhas e aplique os rótulos em Arial Bold, depois de animar.
  - No vídeo, os rótulos acompanham o pé com rastreio ORB + `cv2.estimateAffinePartial2D` contra o 1º quadro (`scripts-locais/rotular_pe.py`), mascarando a mão.
  - A correlação de fase (`phaseCorrelate`) errou, porque o Kling também muda a escala.
- **Reaproveitar o mesmo clipe:** o plano da "volta ao pé" usa o fim do clipe do gancho (`trechos`), em vez de gerar outro.
- **Mesmo bug do "REC" da clínica:** o prompt "vertical amateur smartphone video frame" gerou uma interface de câmera ("6:32 AM", ícone de gravação) e meias no lugar de pés descalços. A correção foi "realistic candid photo… no user interface, no timestamp, no camera icons".
- **3D consistente:** gere um quadro-base do 3D e passe o job dele como referência (`image_references`) dos outros 6 quadros. O estilo ficou igual em todos.
- **Fonte Ubuntu não instalada:** o roteiro pedia Ubuntu Bold e foi usada Arial (Bold e Black), que está na lista do Derick.
- **Título largo transborda** ("PLACEBO: 32%" com maiúscula de 100 px). O `editar_montagem.py` agora encolhe o título até 88% da largura.
- **Legenda por plano:**
  - Nos planos com rótulo no pé, com rótulo do frasco ou com selos, a posição padrão (50%) cobre o que importa.
  - Use `centro_y_por_plano` para descer a legenda para a bancada ou subir para o topo.
  - Confira numa prancha com um quadro de cada plano (`scripts-locais/conferir_planos.py`).
- **Disco:** `editar_montagem.py` apaga o `edicao-tmp` no fim. Os PNG 2k do Nano Banana pesam ~7 MB cada; o criativo inteiro ficou em ~400 MB.

## Batch 3 (neuropatia, 15/11/2026) · simulação (`np-video-simulacao-corpo-01`)
- **Reaproveite o que não muda entre nichos:** o packshot no pedestal, o frasco "50/50", o frasco com o figo, os 5 frascos (com e sem selo), a molécula R girando e o grupo de pessoas sorrindo vieram da simulação do batch 2 (`bs-video-simulacao-corpo-01`). Foram 8 planos sem gastar crédito. A imagem `planos-imagens/descartadas/plano-41-sem-selo.png` do batch 2 serve de base para colar qualquer selo.
- **Relógio digital no fundo do vídeo:** o Kling troca os números (3:07 → 3:01 → 3:00) mesmo fora de foco. Se o relógio fica parado no começo do clipe, use `trechos` só nessa parte (plano 4: 0 a 1,3 s). Se troca logo, desfoque a região com uma máscara de borda suave (`boxblur` + `alphamerge`), nunca com um retângulo duro. Relógio em close fica como imagem parada, e o número vai grande na edição.
- **Legenda karaokê em grupos com destaque amarelo:** a cópia `batch-3/criativos/np-video-simulacao-corpo-01/scripts-locais/editar_sim.py` desenha grupos de 1 a 3 palavras (quebra na pontuação, em pausa > 0,75 s ou com 13 letras) em Ubuntu Bold, branca com contorno preto grosso, com a lista `legenda.destaques` em amarelo. Ela também faz o título fixo em 2 faixas (`titulo_fixo`: caixa branca + faixa vermelha, da Nuvel 182335719), texto que atravessa vários planos (`plano_fim`, sem piscar no corte), `centro_x` para rótulos lado a lado (split DAY 1 / DAY 90), `seta` e PNG colado (`imagem`).
- **Marcador de fase atravessando um plano de split:** o "DAY 90" no topo encavalou com os rótulos DAY 1 / DAY 90 do split. Interrompa o marcador nesse plano.
- **Nano Banana Pro no `generate_image_batch`:** o papel da referência é `image_references` (o servidor troca sozinho, mas avisa); o job da imagem serve direto como `start_image` do Kling, sem baixar e subir de novo.
- **Mirelo:** o "gloop" veio com -29 dB de pico (não mudo, mas quase). Normalize (+27 dB e limitador) antes de usar.

## Batch 3 (neuropatia, 15/11/2026) · selfie de desabafo (`np-video-selfie-insider-01`)
- **Selfie de plano único (139244138) com lip-sync:** um trecho longo do OmniHuman 2.0 serve para várias cenas (T1 = cenas 1 a 4, 34 s, numa só imagem). Corte só onde a imagem precisa mudar: o frasco aparece (no "this") e as softgels na palma (2 s, completados com silêncio até 4,2 s e cortados na edição). Foram 4 trechos para 72 s. As mãos se mexem bem e o rótulo "GoodHerb" ficou legível com o frasco parado.
- **Imagem com o produto:** Nano Banana Pro com 2 referências (o frame do gancho + `product/imagens/frasco-goodherb.png`) e "Change only her pose" mantém o rosto, a roupa e a sala. Das 2 versões da palma, uma veio com dedos tortos; gere sempre 2.
- **OmniHuman falhou uma vez com "download failed: Network is unreachable"** (erro do lado deles). Basta rodar de novo o trecho (`lipsync_trechos.py . T1`), que não cobra a tentativa que falhou.
- **Confira o áudio de cada trecho por correlação:** a envoltória do áudio do vídeo baixado contra o áudio enviado deu 1,0 nos 4 trechos (áudio certo). É mais seguro que só a duração.
- **Voz:** a Delia (Higgsfield, elevenlabs) tem o tom mais grave (170 Hz) entre as 4 amostras (Mabel 211, Gracie 254, Opal 167) e combina com uma mulher de quase 60. Sai lenta (~13,7 car/s falando); com as pausas cortadas e a aceleração de 1,32x antes do lip-sync, chega a 19,3 car/s (o roteiro pede 19,7).
- **Legenda CapCut com caixa rosa (207604001)** e **sticker azul fixo (139244138):** ficam em `batch-3/criativos/np-video-selfie-insider-01/scripts-locais/editar_selfie.py`.
  - A legenda usa os blocos exatos da coluna "Texto na tela" do roteiro (" · "), e o trecho em negrito vai na caixa rosa. Cada bloco começa na 1ª palavra dele achada na narração: os números (2, 40, 600, 51%) viram palavras antes do difflib.
  - Cada estado (sticker + bloco) é desenhado num PNG, e uma camada transparente é montada com o concat de imagens. Fica mais leve que dezenas de overlays.
  - O sticker usa Arial Bold, com os emojis desenhados com o Apple Color Emoji.
- **Loudness:** com a voz quase sem dinâmica (LRA 2,5), o `loudnorm` de 1 passada deu -15,5 LUFS. Meça e corrija depois (2 passadas ou ganho + limitador).
- **Download do Higgsfield com curl no zsh:** `set -- $p` não separa as palavras no zsh, e o arquivo saiu com o nome errado (111 bytes, 403). Baixe com Python.
- **Camada de texto sumiu num plano inteiro** (o split DAY 1 / DAY 90) na montagem feita com o disco a 98% e outros 3 agentes renderizando. As PNGs estavam certas; refazer só o `overlay` (base.mp4 + camadas.txt + audio.wav) resolveu. Confira um quadro de cada plano no arquivo final, não na prancha das imagens.
- **Auditar pés e mãos com 6 quadros por clipe, não com 1** (Derick reprovou a v1 da simulação: "mão aparecendo em momentos nada a ver, pés incongruentes"). Um quadro por plano não pega o que o Kling faz no meio e no fim do clipe: pés que mudam de forma, solas viradas para a câmera em posição impossível, pés gigantes, mão solta entrando pela borda, rótulo do frasco virando cilindro liso. Antes de montar, rode `scripts-locais/seis_quadros.py` (6 quadros por clipe) em todo plano com gente, pé ou produto, e confira se a imagem bate com a fala ("pull the covers over your feet" com o pé para fora é erro).
- **Prompts com gente:** escreva sempre "feet attached to legs, correct anatomy, normal proportions, exactly two hands, no extra hands" e, quando aparecem os dois pés de frente, "left foot on the left, right foot on the right, both big toes on the inner side". Pés vistos da ponta da cama, lado a lado, saem coerentes; pés vistos de lado, saindo da beira da cama, saíram tortos.
- **Folha de personagem com estado de dor contamina as cenas de cura:** o gancho com os pés em brasa como referência fez o CTA sair com os pés ainda brilhando. Nas cenas de cura, use como referência uma cena já curada (aqui, o plano 31).
- **Imagem bloqueada (nsfw) no CTA:** virou o clipe antigo recortado no rosto (sem os pés), sem reescrever o prompt.
- **Texto sumindo em planos inteiros (de novo na v2):** não era o disco. O `overlay` lendo o concat de PNGs direto perdeu a camada nos planos 30 e 31, e cada montagem errava num lugar diferente. Solução: converter antes a camada num vídeo de quadros fixos (`texto.mov`, qtrle, `fps=30`, mesmo número de quadros) e sobrepor esse vídeo. Já está no `editar_sim.py`. Vale levar para o `editar.py`.
- **Elementos na tela seguem o padrão das referências (v4 da simulação, pedido do Derick: "a edição sempre comparada com a referência").** A v3 tinha marcadores WEEK/MONTH/DAY grandes no topo cobrindo o rosto, números gigantes (4:40, 600 MG/DAY, −51%, 28,000+), rótulos R-ALA/PRICKLY PEAR, seta "LINK BELOW" e selos vermelhos enormes no centro. Nada disso existe na Nuvel 182335719 nem na Olvexa 210051410. O padrão delas: título pequeno em caixa normal, em caixas justas ao texto, só no gancho; o tempo e os números ficam só na legenda, com a palavra em amarelo; selo pequeno e discreto no canto de cima (cor neutra); fecho com o personagem segurando o produto; rótulos DAY 1 / DAY 90 pequenos, em letra condensada, nos cantos do split. Não é copiar a referência, é ter o mesmo padrão de qualidade nos elementos.
- **Comparação com a referência é etapa obrigatória antes de entregar:** monte uma folha "referência × nossa" com pelo menos 6 momentos (gancho com título, plano de pessoa, macro, split ou prova, oferta, fecho) e corrija o que destoar. Exemplo: `batch-3/criativos/np-video-simulacao-corpo-01/final/comparacao-referencia-v4.jpg`.

### Montagem de neuropatia v2 (15/11/2026): legenda some no meio do vídeo

- **Legenda sumiu nos planos 5 e 6 (9,5 a 12,2 s) com o `overlay` lendo o concat de PNGs direto**, o mesmo problema da simulação. As PNGs estavam certas e, sozinho, o concat também saía certo. Forçar `yuv420p` no plano de JPG não resolveu. O que resolveu foi converter antes a camada num `texto.mov` (qtrle, `fps=30`), como no `editar_sim.py`; o `editar_montagem.py` agora faz isso. **Leve isso para todo editor local que ainda sobrepõe o concat direto**, e na conferência procure plano sem legenda onde a fala corre.
- **Kling com pés pisando ou andando:** no plano 34 o pé flutuou, os dedos viraram e uma tornozeleira apareceu no meio do clipe. O quadro do meio parecia normal. Seis quadros pegaram. Voltou para a imagem parada.

### Selfie de neuropatia v2 (15/11/2026): comparação com a referência e auditoria de 6 quadros

- **O OmniHuman 2.0 pode "pular" no meio de um trecho longo:** no T4 (26 s), aos 6,2 s o enquadramento mudou de uma vez e o frasco trocou de mão. O quadro de 1 por plano não pegou. Correção: cortar o trecho logo antes do pulo e gerar o resto como trecho novo a partir da mesma imagem, com "keeps holding the bottle in the same hand, never switches hands" na expressão. Em trecho longo com objeto na mão, confira quadro a quadro em volta de cada mudança brusca (folha a cada 1,5 s).
- **Objeto flutuando na imagem de partida:** na C3 (palma com softgels) o frasco aparecia atrás da palma sem mão nenhuma segurando. Na selfie, uma mão segura o celular: só cabe **uma** mão em cena. Refeita como edição da própria imagem: sem frasco, uma palma só.
- **A legenda não pode cobrir o que a fala mostra:** com a legenda mais baixa (padrão 207604001), ela cobriu as softgels na palma. `centro_y_por_intervalo` no `editar_selfie.py` sobe a legenda só nesse trecho.
- **Padrão das referências da selfie (139244138 e 207604001):** sticker grande, logo acima da cabeça (cerca de 70% da largura do texto da ref., não um selo pequeno no alto do quadro); legenda de 2 a 3 palavras em tamanho fixo, por volta de 77% da altura. Blocos de 4 a 5 palavras encolhiam a fonte; agora são quebrados em 2+2, 3+2.
