---
name: spy-funis
description: Prospecta funis de VSL concorrentes — busca anúncios ativos na Meta Ads Library por nicho e país, filtra apenas o que é VSL de verdade (vturb/converteai no código-fonte), estima a probabilidade de estar escalado e monta o relatório com link para baixar cada VSL. Use quando o usuário pedir para espionar concorrentes, encontrar funis, mapear o que está rodando num nicho, achar VSLs para dissecar, ou disser "spy". Também aceita uma lista de URLs colada pelo usuário, sem busca automática.
modo: vsl
---

# Skill · Spy de Funis de VSL

## Onde ficam os arquivos
O conhecimento canônico já está no seu contexto. Use `listar_arquivos` + `ler_arquivo` para o resto.

## O que esta skill faz
Encontra funis de VSL concorrentes, separa o que é VSL do que não é, estima chance de estar escalado e entrega o material pronto para dissecação.

**Quatro modos de entrada** — o usuário escolhe, e `buscar_anuncios_meta` aceita todos:

| Modo | Como | Quando usar |
|---|---|---|
| **Palavras-chave** | `query: "mounjaro natural"` | prospecção aberta num nicho |
| **Biblioteca de anúncios** | `biblioteca: "https://www.facebook.com/ads/library/?...view_all_page_id=..."` | mapear tudo de um concorrente específico. País, anunciante e termo saem da própria URL |
| **Domínio** | `dominio: "7royalchef.com.br"` | rastrear os anúncios de um funil que você já conhece |
| **Lista colada** | o usuário fornece URLs prontas | pule a busca e vá direto à inspeção |

**Mídia: sempre `video`.** VSL roda em anúncio de vídeo em ~99% dos casos, especialmente no Brasil. Só mude para `image` ou `all` se houver motivo explícito — e diga ao usuário que está afrouxando o filtro.

## Regras que não podem ser violadas

1. **O critério final de VSL é `vturb` ou `converteai` no código-fonte.** Sem isso, o funil **não entra** no relatório — não importa quantos anúncios tenha, quão promissora pareça a página ou quantas pistas a URL apresente.
2. **Descarte automático de destinos que não são funil próprio:** Instagram, WhatsApp, Facebook, Telegram, YouTube, TikTok, linktree, marketplaces. Anúncio que manda para rede social não é funil de VSL.
3. **Pistas na URL são heurística fraca, nunca decisão.** Termos como `vsl`, `lead`, `ml`, `147`, `197`, `297`, `ab` *tendem* a aparecer em VSL — mas frequentemente não aparecem, e frequentemente aparecem em páginas que não são VSL. Sinalize como pista; decida pelo código-fonte.
4. **Nunca afirme que um funil escalou.** A pontuação é **probabilidade estimada**, e a régua está abaixo. Só 100% quando o usuário confirmar.
5. **A decisão final é do usuário.** Ele pode escolher um funil de baixa probabilidade e ignorar um de alta — e está certo em poder. Apresente a estimativa, não imponha o ranking.
6. **Todo output em português do Brasil.**
7. **Nomenclatura e peso `[CANÔNICO — Derick, 05/08/2026]`: "copy" é o script.** A copy do CRIATIVO (o que o vídeo fala/mostra) e a copy da VSL pesam em absolutamente tudo — são o que procuramos. O que NÃO pesa nada são os **textos secundários do anúncio** (texto principal do feed, título, descrição — no dado do sistema, o campo `copy` dos anúncios minerados): não contam como sinal de nada — nem presença, nem ausência, nem repetição. Metadado de catálogo, só.

## Régua de probabilidade (canônica — Derick)

Dois sinais, um ponto cada:

| Sinal | Ponto |
|---|---|
| **Muitos anúncios** para a mesma página — **20+ é relevante · 50+ é extremamente relevante** | +1 |
| **Volume de tráfego elevado** no domínio — **20-30k visitas/mês já é considerável · 50k+ é bem considerável** | +1 |

| Total | Leitura |
|---|---|
| 2 pontos | **50-70% de chance de estar escalado** |
| 1 ponto | **30-50% de chance de estar escalado** |
| 0 ponto | **"?" — não é possível estimar** (fica a critério do usuário) |
| Confirmado pelo usuário | **100%** — ele já viu a VSL ou tem informação de que escalou |

**Os dois sinais são mensuráveis pelo sistema:** anúncios por `buscar_anuncios_meta`, tráfego por `medir_trafego` (Similarweb). Se alguma medição falhar, declare o sinal como **não medido** — nunca assuma que não pontua sem ter tentado.

*O tráfego do Similarweb é estimativa, com margem de erro conhecida — domínios pequenos costumam ser subestimados. Trate como sinal, não como verdade.*

## Passo a passo

**1 · Entender o alvo.** Pergunte o que faltar: nicho, país, tipo de funil buscado. Se o usuário colou uma lista de URLs, pule para o passo 3.

**2 · Buscar anúncios** no modo adequado. Em prospecção por palavra-chave, rode **variações** — um só termo cobre pouco: nome do produto dominante, nome do mecanismo, sintoma, promessa. A ferramenta agrupa por domínio e descarta redes sociais, apps de mensagem e lojas de aplicativo.

**3 · Inspecionar cada domínio candidato.** `inspecionar_funil` em cada um. Descarte o que não trouxer vturb/converteai. Registre o(s) link(s) `.m3u8`.

**REGRA DO DISFARCE DA AULA `[CANÔNICO — Derick, 05/08/2026]`.** TODA VSL é **venda direta com preço revelado no FINAL do vídeo** — nunca no começo. "Aula gratuita" e "vídeo gratuito" são o **disfarce padrão** que a operação usa nos anúncios e na página para a venda não parecer venda — e é assim que NÓS devemos chamar nos nossos anúncios também. Consequências: (1) NUNCA classifique funis em "modelos de destino" diferentes por causa desse rótulo — funil que "manda para aula gratuita" e funil "de venda direta" são o MESMO modelo, com embalagens iguais por design; comparações e precedentes entre eles são válidos em todos os trabalhos, inclusive CTA. (2) É por isso que o botão de checkout fica oculto e só aparece no minuto da revelação (o final), e o preço nunca está no banner — a encenação da aula sustenta o disfarce até a hora da oferta.

**REGRA DO PREÇO (inegociável).** O preço que aparece nos banners da página **não é o preço do produto**: "AULA LIBERADA — de R$697 por R$0" é o preço **encenado da aula** (a própria VSL), parte da encenação do funil. Só existem **duas fontes válidas** para o preço real do produto:
1. **O checkout.** A ferramenta já caça no código-fonte links de plataformas de pagamento (kiwify, eduzz, hotmart, payt, buygoods, clickbank, cartpanda, digistore, hubla, pay, checkout, chck, payment) e botões de CTA ocultos ("RESERVAR AGORA", "GARANTIR VAGA" — ficam escondidos e só aparecem no minuto da revelação). Achou candidato? Abra-o com `inspecionar_funil` e confirme o preço lá.
2. **A transcrição da VSL, no momento da revelação do preço.** Quando o botão está indexado no player do vturb (invisível no HTML da página), esta é a única fonte.

Sem uma das duas, o preço é **"não confirmado"** — registre assim no relatório e no `anexar_funil`, e diga ao usuário de onde o preço poderá sair (checkout ou transcrição). Nunca grave preço de banner no funil.

**REGRA DO DESTINO EXATO `[CANÔNICO — Derick]` — a página do funil é PARA ONDE O ANÚNCIO APONTA, com subdomínio e slug completos.** `inspecionar_funil` roda no **destino exato do anúncio** (ex.: `alynnegustavo.com.br/snr02/`), NUNCA no domínio pelado (`alynnegustavo.com.br`). Salve `url_pagina` com a URL completa.

- **Se o destino JÁ tem vturb/converteai** → é a VSL. Fim. Transcreva essa.
- **Se o destino é advertorial/captura/quiz e tem um botão que AVANÇA no funil** → siga **esse botão** (é o próximo passo real do funil que o usuário percorreria). A VSL é onde ele leva.
- **NUNCA saia adivinhando caminhos do domínio** (`/vsl`, `/aula`, `/workshop`, domínio raiz) procurando "outras VSLs". Isso transcreve a peça errada.

*Erro que originou a regra (Alynne, go.alynnegustavo.com.br): o anúncio apontava para `/snr02/` (a VSL de verdade), mas o agente salvou o domínio pelado, saiu navegando e transcreveu a VSL de um **workshop** — peça totalmente diferente. O destino do anúncio é a fonte da verdade; o domínio não se explora à cata de conteúdo.*

**4 · Medir o tráfego.** `medir_trafego` com **todos** os domínios aprovados de uma vez (a ferramenta aceita lista — uma chamada só é mais barata que várias).

**5 · Pontuar** pela régua acima, somando os dois sinais. Declare quando algum não pôde ser medido.

**6 · Montar o relatório.** Uma seção por funil aprovado:

```
### [domínio]
- **Anúncios encontrados:** N (na busca por "termo")
- **Anunciante(s):** nomes das páginas
- **Página de destino:** URL final
- **É VSL:** sim — vturb/converteai no código-fonte
- **Baixar a VSL:** link .m3u8
- **Título / H1:** o que a página revelou
- **Preço do produto:** só se CONFIRMADO (checkout ou transcrição da VSL na revelação); senão "não confirmado — [de onde poderá sair]". Preço de banner ("aula de R$697 por R$0") NÃO entra aqui.
- **Checkout:** URL confirmada, candidatos achados no código-fonte, ou "indexado no player (invisível no HTML)"
- **Tráfego:** N visitas/mês (Similarweb) — [considerável / bem considerável / abaixo do limiar]
- **Probabilidade de estar escalado:** X% — [quais sinais pontuaram]
- **Ver os anúncios:** links diretos por `ad_archive_id` (`facebook.com/ads/library/?id=…`)
- **Todos os anúncios do anunciante:** `facebook.com/ads/library/?view_all_page_id=…`
- **Teste A/B:** se a página trouxer mais de uma VSL, registre — é sinal de operação ativa e otimizando
```

Feche com: quantos domínios foram encontrados, quantos eram VSL, quantos foram descartados e por quê.

**7 · Anexar e transcrever (quando o usuário pedir).**

- **REGRA DE OURO DO ANEXO — se a missão inclui analisar os anúncios, a lista anexada PRECISA ter as URLs de vídeo.** Antes de chamar `anexar_funil`, confira: o pedido do usuário fala em analisar/transcrever/dissecar os anúncios? Então a busca daquele funil deve ter sido feita com URL da biblioteca, `pagina_id` ou `com_video: true` (extrator item a item, que devolve `video`). O retorno do anexo diz quantos criativos foram baixados — **se avisar "NENHUM anúncio veio com URL de vídeo", resolva ali, na mesma execução**, antes de seguir: refaça a busca com vídeo e reanexe (as URLs do CDN expiram em horas). `analisar_anuncios_visual` tem autocura (refaz a busca sozinha quando faltam URLs), mas ela é rede de segurança — não o caminho normal.
- **REGRA DE OURO DO ANEXO, parte 2 — NUNCA reescreva a lista de anúncios.** A busca guarda os resultados completos no servidor: anexe com `anexar_funil` + `anuncios_da_busca: true`. Reescrever dezenas de anúncios com URLs gigantes na chamada leva minutos gerando, estoura o limite de saída no meio da chamada e mata a execução sem anexar nada. `lista_anuncios` explícita é só para anúncios vindos de outra fonte (ex.: colados pelo usuário).
- `anexar_funil` agrupa duplicatas pelo critério **mesmo arquivo de vídeo** — nunca pela copy. O padrão dominante do mercado é variar o criativo mantendo o texto: cada vídeo distinto é uma peça distinta. Copy repetida entre peças aparece como `copy_compartilhada` — e é sinal para a régua (o texto está sendo testado contra N criativos), não duplicação.
- **Dois extratores, escolhidos automaticamente.** Com URL da biblioteca, `pagina_id` ou `com_video`, a busca usa o extrator **item a item** — devolve exatamente o que a interface da Meta mostra, já com `video` (HD), `thumb`, `link_biblioteca` individual, `formato_display` (VIDEO/DCO/carrossel), `versoes` (collation) e datas, numa chamada só. Busca exploratória por palavras-chave sem vídeo usa o extrator agregado, mais barato.
- **As contagens explicadas:** a soma de `versoes` ≈ o número no topo da interface; a lista devolvida são os anúncios como aparecem na página. Reporte os dois números. A contagem flutua entre execuções — anúncios entram e saem do ar.
- **DCO** (`formato_display: DCO`) é criativo dinâmico: a copy vem como `{{product.brand}}` (o sistema já a limpa) e pode não haver texto real. Registre o formato em vez de tratar como anomalia.
- `anexar_funil` arquiva em **Repertório → [País] → [Nicho] → Funis Pagos → [Ano] → [Mês]**, com screenshot, links da VSL, tráfego, probabilidade e a lista de anúncios. **`nicho` e `pais` são obrigatórios** — se o usuário não disser, pergunte. Nicho: Renda Extra · Emagrecimento · Relacionamento. País: Brasil · Estados Unidos · LATAM. Opcionalmente `ano` e `mes` (padrão: atuais) — é assim que o funil fica catalogado na árvore do repertório.
- Passe também `lista_anuncios` (id, copy e link da biblioteca de cada um), `checkout_url` e `preco` quando souber: é o que alimenta o mapa visual do funil.
- `analisar_anuncios_visual` é a ferramenta principal para anúncios: baixa os criativos, transcreve a fala, descreve a imagem (abertura, formato, spokesperson, texto na tela), gera miniaturas e agrupa duplicatas e variações de gancho — tudo numa passada. Avise que leva alguns minutos e consome créditos.
  - `indexar_anuncios` é a alternativa barata, só com a fala, sem imagem. Use apenas se o usuário pedir economia.
  - Depois de indexar, **classifique o formato de cada peça distinta** pela transcrição (UGC, depoimento, react, aula, entrevista, demonstração) e registre no funil — o formato é uma das 7 dimensões da Regra Máxima.
  - *O que isso revela:* quantas peças o concorrente realmente tem (vs. quantos anúncios), e **em quais ganchos ele está testando** — que é o sinal mais direto do que está funcionando para aquela demanda massiva.
- `transcrever_video` obtém o script da VSL a partir do `.m3u8`. **Passe SEMPRE `funil_id`** (o id do funil, geralmente o domínio sem pontuação) — sem ele a transcrição fica só na conversa, não é salva, e os blocos por âncora saem vazios na etapa seguinte.
- **Em seguida, SEMPRE:** carregue a skill `dissecacao-dx`, leia a transcrição **inteira** e grave a análise com `salvar_analise_funil`.
- **Preço pela transcrição:** se o preço ainda estava "não confirmado", procure na transcrição o **momento da revelação** (Big Offer). Achou? Atualize o funil (`anexar_funil` funde — passe `preco` com o valor e cite a frase exata da revelação no relatório). Não achou? O preço segue "não confirmado" — diga isso, não estime.

  **Como marcar os blocos — importante:** NÃO copie o texto de cada bloco. Informe apenas `abre_em`: as **primeiras 6 a 12 palavras exatas** de cada bloco, copiadas literalmente da transcrição. O servidor fatia o texto sozinho, do início de um bloco até o início do seguinte. Isso garante que **nenhuma palavra se perca** e que nada seja resumido — e mantém sua resposta curta, sem risco de truncar.

  Se uma âncora não for encontrada, o sistema avisa: reveja a frase e reenvie apenas aquele bloco.

  **Se a transcrição não tiver sido salva no funil** (porque `transcrever_video` rodou sem `funil_id`), rode `transcrever_video` de novo COM o `funil_id`. Custa centavos e garante fidelidade.

  **Nunca preencha `texto` ou `transcricao` reconstruindo de memória.** O mecanismo de âncora existe para que o corte seja feito pelo servidor sobre o texto original — nada passa por você, e por isso nada se perde. Texto recolado de memória vira registro permanente do funil e contamina o acervo. Recusar é a resposta correta aqui, mesmo se o usuário pedir.
- Ao marcar blocos, valem as **fronteiras canônicas**: Big Offer abre na apresentação do produto e fecha no 1º CTA; Close é tudo depois do 1º CTA, até o FAQ ou a despedida. **É o que permite dissecar a peça sem ter o roteiro** — depois de transcrever, a skill `dissecacao-dx` pode rodar direto sobre o texto.
- Avise que uma VSL longa leva alguns minutos, e que **só a transcrição é guardada** — o vídeo fica no link do converteai para assistir.

**8 · Entregar a decisão.** Diga com estas palavras: *"A escolha de quais funis servem de base para as próximas etapas é sua — a probabilidade é estimativa, não veredito."*

**9 · Salvar** com `salvar_artefato` em `projetos/<campanha>/spy-<nicho>-<país>.md`.

## Saída no chat
**Abra pelo essencial:** quantos funis de VSL foram encontrados e quais os 2-3 mais promissores, em 3-5 linhas. Depois salve o relatório completo — ele é renderizado automaticamente.

## Checklist antes de entregar
- [ ] Rodei mais de um termo de busca?
- [ ] Descartei todos os destinos de rede social e app de mensagem?
- [ ] Todo funil do relatório tem vturb/converteai confirmado no código-fonte?
- [ ] Registrei o link .m3u8 (ou expliquei por que não foi possível obtê-lo)?
- [ ] Medi o tráfego de todos os domínios aprovados, numa chamada só?
- [ ] A probabilidade traz quais sinais pontuaram — e declara o que não pôde ser medido?
- [ ] Deixei claro que a escolha final é do usuário?
- [ ] Se a missão incluía análise de anúncios: a lista foi anexada COM as URLs de vídeo, e o retorno do anexo confirmou criativos baixados?
- [ ] O preço que registrei veio do checkout ou da transcrição da VSL — nunca de banner da página? Se não confirmado, está marcado como "não confirmado"?
- [ ] O **Estado do funil** no fim dos retornos de `anexar_funil`/`analisar_anuncios_visual` fecha sem "Falta:"? Se sobrou pendência que o usuário pediu, resolva antes de encerrar — não termine a execução com a missão pela metade.

## Fluxo completo — minerar → dissecar

A cadeia que o sistema fecha sozinho:
**buscar anúncios → inspecionar (vturb?) → medir tráfego → pontuar → anexar funil → transcrever VSL → dissecar (`dissecacao-dx`) → arquivar no repertório por eixo.**

Quando o usuário pedir a dissecação de um funil minerado, transcreva antes e passe o texto — não peça o script a ele.

## Custo — modo econômico e modo detalhado

A busca roda por padrão em **modo econômico** (`com_video: false`): traz copy, links e miniaturas, sem as URLs dos criativos. É o certo para prospecção — você varre muitos termos barato.

Ao **indexar um funil**, o sistema refaz a busca sozinho com `com_video: true`, apenas para aquele anunciante ou domínio. Assim o custo do detalhe é pago só no funil escolhido, não na varredura inteira.

**Não peça `com_video: true` na busca ampla** a menos que já saiba que vai indexar tudo.

## Lacunas conhecidas
- **Tráfego:** medido via Similarweb (Apify). É estimativa — domínios pequenos tendem a ser subestimados, e sites muito novos podem não ter dados.
- **Contagem de anúncios:** limitada ao que a busca retornou, não é o total de anúncios ativos do domínio.
- **Link .m3u8:** a ferramenta resolve automaticamente seguindo o script do player (inclusive em teste A/B, quando devolve uma VSL por variante). Se ainda assim não localizar, oriente o usuário a pegar no DevTools → Network → filtro `m3u8`.
- **Criativo em vídeo:** vem quando `com_video: true`. A busca ampla não usa (economia), e a indexação recupera automaticamente.
- **YouTube:** ainda não implementado; hoje a busca cobre apenas Meta.

## O funil anexado alimenta o second-brain

Cada funil anexado e dissecado entra na linha do tempo do nicho e passa a informar
decisões futuras via `consultar_repertorio` / `ler_do_repertorio`. O par do pago é o
orgânico: para capturar conteúdo viralizado do nicho, use a skill `conteudo-organico`.
Para as regras de replicação entre pago e orgânico, a skill `repertorio`.


## Apagar dados do repertório

`apagar_do_repertorio` existe para quando o usuário pedir **explicitamente** para apagar, limpar, remover ou resetar algo. Regras inegociáveis:

- **Só a pedido.** A frase do usuário que autoriza vai em `pedido_do_usuario` — sem ela a ferramenta recusa. Nunca apague por iniciativa própria, nem "para organizar".
- **Refazer não exige apagar.** `salvar_analise_funil` e `salvar_dissecacao_anuncios` substituem o que existe; re-analisar sobrescreve. Apagar antes de refazer é desnecessário e arriscado.
- **Na ambiguidade, pergunte.** "Apaga isso" sem alvo claro → confirme o quê: o funil inteiro, só a análise da VSL, só as dissecações dos anúncios, os anúncios, ou só a mídia baixada.
- Alvos: `funil` (tudo) · `analise_vsl` · `analise_anuncios` · `anuncios` · `midia`.
