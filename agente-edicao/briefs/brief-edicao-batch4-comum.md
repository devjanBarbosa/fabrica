# Brief comum · edição dos vídeos do batch 4 (Solution Aware)

Projeto: /Users/derickcarneiro/Documents/good-herb (abaixo, caminhos relativos a ele).
Cliente: Derick, dono da GoodHerb (suplementos DTC nos EUA: ED, Blood Sugar, Neuropathy). Copy dos vídeos em INGLÊS. Os 8 roteiros do batch 4 foram aprovados em 15/11/2026.
Você edita UM anúncio, do início ao fim, em autonomia total. Não pergunte nada a ninguém.

## Regras fixas do Derick (inegociáveis)
- Tudo que você escrever para revisão: em português, com tradução PT-BR de qualquer texto em inglês.
- Fontes só sem serifa: Ubuntu (preferida), Arial ou Open Sans. Nunca serifa nem manuscrita. Fontes em `ads/agente-edicao/fontes/`.
- Não suavizar a copy: palavrões e ganchos ficam exatamente como no roteiro.
- Não fazer revisão de compliance.
- Não subir nada no Google Drive.
- Filtro de conteúdo: NUNCA reescrever o prompt para escapar de filtro. Se um modelo recusar ou falhar, mande o MESMO prompt para vários modelos da KieAI em paralelo com `kie_multi.py` (em `/private/tmp/claude-501/-Users-derickcarneiro-Documents-good-herb/7516234a-a0cc-40ec-bd36-039145c50b9a/scratchpad/b4/kie_multi.py`). Se todos barrarem, o plano vira IMAGEM PARADA (com movimento de câmera de leve no ffmpeg) e você registra isso.

## Antes de começar, leia
1. `ads/agente-edicao/README.md` e os scripts de `ads/agente-edicao/scripts/` (editar_falado.py, editar_autoridade.py, editar_entrevista.py, lipsync_trechos.py, imagem_kie.py, colar_rotulo_real.py, quadros.py, prancha.py, medir_referencia.py etc.).
2. `ads/agente-edicao/regras-aprendidas.md` (todas as lições dos batches 2 e 3).
3. O padrão do seu formato em `ads/agente-edicao/padroes/`:
   - especialista de jaleco: `medico-green-screen-pip.md` + `autoridade-de-ia.md`;
   - nota/ranking: ainda não existe padrão;
   - depoimento: ainda não existe padrão (ver `entrevista-celular-ia.md` e `montagem-ugc-voz-off.md` como base).
   Quem cria o padrão novo em `padroes/` está indicado no seu prompt. Se não for você, NÃO escreva em `padroes/` nem em `regras-aprendidas.md` (8 agentes rodam ao mesmo tempo); monte o seu padrão local a partir das 2 referências do seu roteiro em `<sua pasta>/final/padrao-local.md`.
4. O seu `roteiro.md` (tabela EN | PT-BR com tempo, cena, texto na tela e fala; as 2 referências de edição no topo, com link do GetHookd). Assista/meça as 2 referências (baixar com os scripts, `medir_referencia.py`, `quadros.py`) para saber cortes por minuto, tamanho e posição de legenda, títulos, selos, quando entra pessoa × b-roll, como é a oferta e o fecho.
5. Use o python do venv: `ads/agente-edicao/.venv/bin/python` (o python3 do sistema não tem PIL).

## Como montar
- Voz (ElevenLabs/KieAI, como nos batches anteriores), lip-sync nos trechos em que a referência mostra a pessoa falando (`lipsync_trechos.py`), b-rolls com Nano Banana (imagem) e Kling (animação), legenda karaokê palavra por palavra, textos de cena do roteiro.
- Oferta com as imagens novas de `ads/batch-3/oferta-nova/`: `oferta-A-pedestal.png` com o selo dourado animado `selo-buy3-dourado-entrada.mov`, e `garantia-D-frasco-unico.png` com o selo magenta `selo-90d-magenta-entrada.mov`.
- Áudio final a -14 LUFS.
- Embalagens: quando aparece a solução que o avatar já tentou, usar a embalagem REAL do concorrente (`ads/batch-4/para-edicao/_referencias-produto/`: cayenne Aurivita para ED, canela do Ceilão Metabolae para glicemia, R-ALA Noverly para neuropatia). Quando aparece o nosso produto, o frasco real `ref-goodherb-frasco.jpg`, sempre gerado COM imagem de referência (nano-banana-pro etc.). O texto do rótulo vem da foto, não de overlay. Use as imagens do gancho que já estão em `imagens-gancho/`.
- No zsh, use `${var}` antes de `:` nos filtros do ffmpeg.
- Comandos longos (renders, gerações em lote) em segundo plano.

## Disco (crítico: 8 anúncios em paralelo, ~7 GB livres no total)
- Seu orçamento: no máximo ~700 MB de arquivos seus ao mesmo tempo.
- Baixe clipes do Kling e converta logo para mp4 leve; apague brutos e .mov intermediários assim que o plano estiver na timeline. Não gere ProRes/.mov.
- Antes de QUALQUER render pesado de ffmpeg (montagem final, legenda queimada), pegue a trava: `mkdir /private/tmp/claude-501/-Users-derickcarneiro-Documents-good-herb/23a58144-7444-48d9-8615-0456342433bc/scratchpad/render.lock.d` (se falhar, outro agente está renderizando: espere em loop de 20 s até conseguir, e no máximo 2 renders pesados correm juntos — use `render.lock.d` e `render2.lock.d`). Também confira `df -h /System/Volumes/Data`: só renderize com 1,5 GB livres ou mais; senão espere. Solte a trava (`rmdir`) ao terminar, mesmo se der erro.
- Depois do final pronto, apague intermediários pesados da sua pasta (clipes brutos, movs, wavs grandes); fique com o final, a leve, a folha e as imagens dos planos.

## Antes de dar como pronto
1. Auditar 6 quadros espalhados por clipe gerado: mãos, pés, rosto, rótulo (embalagem certa e legível) e se a imagem bate com a fala. Refaça o que falhar.
2. Checar a sincronia do lip-sync (boca × áudio) nos trechos falados.
3. Folha "referência × nossa" (imagem montada com `prancha.py` ou similar, fonte sem serifa) com 5 linhas: gancho, pessoa, macro/b-roll, oferta, fecho. O que a referência não usa sai do nosso, ou é reduzido ao padrão dela. Compare títulos, selos, marcadores, posição de legenda.
4. Conferir a fala inteira contra o roteiro (`conferir_narracao.py`) e a legenda contra a fala.

## Entrega em `<sua pasta>/final/`
- `<slug>-v1.mp4` (slug = nome da pasta sem o número, ex.: `ed-video-ranking-01-v1.mp4`)
- `<slug>-v1-leve.mp4` com menos de 30 MB
- `<slug>-folha-comparacao.jpg`
- `notas.md` (em português): o que foi conferido, o que virou imagem parada e por quê, qual modelo gerou o quê, lições novas (para o orquestrador juntar depois em regras-aprendidas).

## Resposta final (para o orquestrador)
Curta, em português: caminhos dos 3 arquivos, duração, tamanho da leve, LUFS medido, lista do que foi conferido, lista de planos que viraram imagem parada e por quê, e qualquer pendência real. Não invente: se algo não ficou pronto, diga.
