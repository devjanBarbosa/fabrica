---
name: analise-de-anuncios
description: Disseca os anúncios que apontam para uma VSL pelos 8 trabalhos do método (Formato, Visual Hook, Copy Hook, Body Script em 3 partes, CTA Script em 2) e identifica os elementos repetidos, aplicando a régua de validação por repetição. Use quando o usuário pedir para analisar anúncios, dissecar criativos, entender o que está validado num funil, descobrir ganchos que funcionam, ou analisar uma biblioteca de anúncios. Requer um funil já anexado com os criativos.
modo: ambos
---

# Skill · Análise de Anúncios para Funis de VSL

## Onde ficam os arquivos
O método está no seu contexto: `02-etapas/analise-de-anuncios.md` (fonte desta skill).
Use `listar_arquivos` + `ler_arquivo` para o resto.

## O princípio
**Todo anúncio precisa fazer 3 vendas** — Atenção, Interesse e Clique. Elas acontecem através de **8 trabalhos**, cada um realizado por **um elemento diferente**.

| # | Trabalho | Elemento | Venda |
|---|---|---|---|
| 1 | Parecer conteúdo que a pessoa consumiria organicamente | **Formato** | Atenção |
| 2 | Atributos visuais que façam pensar *"o que é isso?"* | **Visual Hook** | Atenção |
| 3 | Ideia/tópico/benefício por uma **perspectiva nunca vista** | **Copy Hook** | Atenção |
| 4 | Associar a ideia a um **mecanismo, critério ou fato** ligado ao conteúdo da VSL (nome chiclete/mecanismo; 1.1.0: pelo mecanismo quando a VSL não tem nome chiclete) | **Body Script (Introdução)** | Interesse |
| 5 | **Gradualizar** a partir desse mecanismo até estar pronto para a ideia da VSL | **Body Script (Explicação)** | Interesse |
| 6 | Promessa associada ao conteúdo da VSL | **Body Script (Conclusão)** | Clique |
| 7 | Pedir o clique + **reforçar a promessa** do vídeo | **CTA Script (Introdução)** | Clique |
| 8 | Motivos para clicar e assistir **agora** | **CTA Script (Conclusão)** | Clique |

**Variáveis:** Visual Hook → *Spokesperson*. Copy Hook → *Trend Topic*, *Core Benefit*, *Angle*. Body e CTA → blocos da estrutura.

### TREND TOPIC — definição da variável `[CANÔNICO — Derick, 07/08/2026]`

**Trend Topic = o tópico de interesse do espectador que é DITO no gancho** ("renda extra real na internet", "IA pra ganhar dinheiro", "canetinha emagrecedora", "lipedema", "influenciadora anônima"). Cinco regras:

1. **Registrar AS PALAVRAS DITAS, nunca o rótulo/mecanismo por trás.** Gancho diz "começa a trabalhar como influenciadora anônima" → trend topic = *"influenciadora anônima"* (o nome chiclete como dito), NUNCA "UGC" — ela não menciona UGC; rótulo nosso não entra em variável de dissecação. Erro-origem: a IA marcou "UGC / Influenciadora Anônima" num anúncio cujo gancho era "Dia 3 da série te mostrando rendas extras reais na internet" — o trend topic ali é *"mostrando rendas extras reais na internet"*; "UGC/Influenciadora Anônima" é o MECANISMO da peça, que nem foi dito.
2. **Trend Topic ≠ PROMESSA.** Promessa é o desejo explícito ("ganhar dinheiro na internet", "fazer R$X por dia") — variável própria (Core Benefit). O benefício pode estar EMBUTIDO implícito no trend topic (por ser tópico de interesse, o benefício costuma estar ali — mas não explícito). "Dia 1 de como eu fiz pra perder o bucho sem parar de comer doce" → SEM trend topic: isso é benefício/promessa.
3. **O que interessa segue o nível de consciência:** o SINTOMA interessa o inconsciente do problema · o PROBLEMA nomeado interessa o consciente do problema ("Se você sofre de lipedema, precisa ver esse vídeo" → trend topic = *lipedema* — chama pela dor, não pelo benefício) · a SOLUÇÃO, as soluções e a INVIABILIZAÇÃO delas interessam o consciente da solução ("essa canetinha emagrecedora… seu corpo te cobra" → trend topic = *canetinha emagrecedora*).
4. **Gancho pode NÃO TER trend topic — registrar "sem trend topic" + o que faz o trabalho no lugar:** promessa explícita · promessa implícita/transformação mostrada ("saiu desse corpo pra esse em 9 dias") · ou o próprio FORMATO viral (anúncio-humor do tipo "trocaria seu celular por 10 mil no Pix?" — o trend é o MOLDE herdado do orgânico, não um tópico dito).
5. Quando o gancho diz o nome chiclete, o trend topic é o nome chiclete **como dito** — e nada além do que foi dito.

## Regras que não podem ser violadas

000. **DISFARCE DA AULA `[CANÔNICO — Derick, 05/08/2026]`:** toda VSL é venda direta com preço revelado no FINAL do vídeo; o anúncio chama para "aula/vídeo gratuito" porque esse é o disfarce padrão da venda — não porque o destino seja outro modelo. Ao dissecar CTAs (#7/#8) e comparar funis, trate "chamar para aula gratuita" como a embalagem canônica da MESMA venda direta: precedentes entre funis valem para todos os trabalhos, e o CTA dos nossos anúncios deve usar o mesmo disfarce.

00. **NOMENCLATURA E PESO `[CANÔNICO — Derick, 05/08/2026]`: "copy" é o SCRIPT.** A **copy do criativo** (o que é falado/mostrado no vídeo do anúncio) e a **copy da VSL** pesam em ABSOLUTAMENTE TUDO — são o que estamos procurando: os 8 trabalhos, a repetição, a régua, os padrões. O que é **LIXO — totalmente irrelevante** são os **textos secundários do anúncio**: o texto principal do feed, título e descrição (no dado do sistema, o campo `copy` dos anúncios minerados é o texto principal do feed — trate como metadado de catálogo). Texto de feed NUNCA é evidência, NUNCA agrupa peças (criativos diferentes com o mesmo texto de feed são peças distintas — é o padrão dominante), NUNCA entra na dissecação nem no relatório como sinal. Texto de feed idêntico em N peças não significa "peça repetida N vezes"; significa que a operação não perde tempo com o que não importa.

0a. **O NICHO determina os elementos `[CANÔNICO — Derick, 05/08/2026]`.** Formato, tipo de prova, estilo de gancho, ângulo, nome chiclete, avatar — o que é coerente e o que está fora do lugar num anúncio é definido pelo **NICHO** (renda extra, emagrecimento, relacionamento, finanças…), **NÃO** pela modalidade do produto (info × físico) **nem** pelo país. Exemplo real: um funil de **renda extra** não traz prova científica — e isso é COERENTE COM O NICHO, não uma lacuna; já um funil de **emagrecimento** (info OU físico, BR OU EUA) TRARIA prova científica, porque é o nicho que pede. Ao julgar "isto faz sentido / está faltando", compare sempre com **outros funis do MESMO nicho** — nunca com "é info" ou "é BR". Anotar "coerente com info/BR" é **erro de enquadramento**: o certo é "coerente com o nicho _renda extra_". A modalidade e o país mudam plataforma, checkout e regulação — não mudam a gramática dos 8 trabalhos, que é do nicho.

0. **Fala suspeita não é evidência.** Peça marcada com `fala_suspeita` (confiança baixa da transcrição — música alta, fala rápida, idioma difícil) NÃO pode ter trechos da transcrição usados como evidência de dissecação sem aviso explícito ao usuário. Disseque pelo visual e pelo texto na tela, declare a limitação da fala, e recomende refazer (`analisar_anuncios_visual` com `refazer: true`) ou conferir o vídeo. O Estado do funil lista quantas peças estão suspeitas.

1. **Ler TODOS os anúncios que apontam para aquela VSL.** O método é explícito: o segredo está em ler todos e dissecar todos. Amostra não revela repetição — e repetição é o sinal.
2. **Formato e Visual Hook exigem ver o vídeo.** Se a análise visual não estiver disponível, declare esses dois como **não avaliados** — nunca deduza pela fala.
3. **Aplique a régua de repetição literalmente**, sem arredondar para cima:

| Repetições | Leitura |
|---|---|
| **2×** | ficar de olho |
| **3× a 5×** | **50-70%** de chance de ser validado |
| **5× a 10×** | **80-100%** de chance de ser validado |

4. **Distinga os dois níveis.** Repetição **dentro do mesmo funil** valida para aquele funil. Repetição **entre funis diferentes do mesmo nicho** valida para o nicho — e vale mais, porque deixa de ser característica de uma operação e passa a ser da audiência.
5. **Nunca afirme que um elemento "funciona".** A régua fala em *chance de estar validado*. Repetição é indício de aposta do anunciante, não prova de resultado.
6. **Todo o output em português do Brasil.**
7. Nenhum framework externo de copywriting.

## Passo a passo

**1 · Garantir o material.** O funil precisa estar anexado com os criativos (`lista_anuncios` com URLs de vídeo). Se faltar, rode a busca com `com_video: true` e reanexe.

**2 · Analisar imagem e fala.** `analisar_anuncios_visual` (a análise de vídeo do app) resolve tudo numa passada: baixa os criativos, devolve FALA transcrita, VISUAL cronológico, ABERTURA dos 3 primeiros segundos, FORMATO, SPOKESPERSON e TEXTO NA TELA, gera miniaturas e agrupa duplicatas e variações de gancho.

**Não rode `indexar_anuncios` antes** — ela transcreve só a fala e seria trabalho repetido.

**Só as peças distintas são analisadas** — duplicatas herdam a análise da original, porque são o mesmo criativo. Isso corta custo e tempo sem perder informação. Avise que leva alguns minutos por peça.

*Atenção à contagem:* a análise cobre as peças; a **régua de repetição conta exibições**. Dez anúncios do mesmo criativo são uma peça, mas dez ocorrências daquele elemento.

**2b · Conferir ruído de transcrição ANTES de dissecar.** O modelo de fala erra em três lugares previsíveis e caros: **números/anos** (2028 vira "2080"), **preços** (R$297 vira "R$2.97" — ponto de centavo fantasma) e **nomes próprios do nicho** (um nome como "Alynne" vira "Aline"). Um preço ou ano errado contamina a dissecação e o relatório. Fluxo `[CANÔNICO — Derick, 05/08/2026]`:

1. Rode `revisar_transcricao` (funil, ou `alvo` = 'vsl'/'anuncios'/id). Ele levanta o que o modelo INTERPRETOU + o palpite do termo certo, com o trecho ao redor. **Não corrige nada.**
2. **Mostre a lista ao usuário** e pergunte o que é ruído de verdade e o que não é — só ele sabe o preço/ano/nome corretos.
3. Com o que ele confirmar, rode `corrigir_transcricao` (`correcoes` = lista `de`→`para`, `pedido_do_usuario` = a frase dele). Corrige fala, segmentos com tempo, blocos e dissecação de uma vez.

Nunca corrija por conta própria: corrigir errado é pior que o ruído. Se o usuário não pedir a conferência, ainda assim rode `revisar_transcricao` e ofereça a lista — preço errado no acervo custa caro.

**3 · Conhecer a VSL de destino.** Os trabalhos #4, #5 e #6 dependem do **nome chiclete / mecanismo da VSL**: o anúncio precisa se conectar a ele. Leia a dissecação da VSL no funil antes de julgar esses trabalhos. Se a VSL não estiver dissecada, diga isso e trate esses três como avaliação parcial.

**3b · O rótulo do FORMATO é SEU, não do modelo de vídeo.** A análise visual devolve `estrutura_visual` (fatos observáveis) e `formato_bruto` (uma leitura ingênua do modelo de vídeo — matéria-prima). O trabalho #1 pergunta: *com que conteúdo orgânico este anúncio se parece?* — e isso exige repertório de mercado que o modelo de vídeo não tem. Decida você, cruzando os fatos visuais com a fala e com os formatos nativos que a audiência consome. Exemplos de rótulos reais: **caixinha de perguntas** (pergunta de seguidor na tela + resposta à câmera), **especialista no contexto** (fala direta no ambiente do nicho — academia, consultório, cozinha), **react**, **clipe de podcast**, **UGC selfie**, **depoimento**, **aula/quadro**, **demonstração de tela**, **vlog**, **meme narrado**. Se os fatos indicarem "texto de pergunta no início + resposta à câmera", o formato é caixinha de perguntas — mesmo que o modelo de vídeo tenha escrito outra coisa. Grave o seu rótulo no campo `formato` da dissecação.

**4 · Dissecar cada anúncio pelos 8 elementos.** Para cada peça, preencha:
- **Formato** (#1) · **Visual Hook** (#2) + *Spokesperson* · **Copy Hook** (#3) + *Trend Topic*, *Core Benefit*, *Angle*
- **Body Script**: Introdução (#4), Explicação (#5), Conclusão (#6)
- **CTA Script**: Introdução (#7), Conclusão (#8)

Onde um trabalho **não for cumprido**, registre a ausência — anúncio que pula o #5 ou o #8 é informação, não lacuna da análise. Além do texto da avaliação, registre no campo `faltou` daquela peça (chave = o trabalho) o que faltou em 1-2 frases: é isso que marca o trabalho como não cumprido na galeria.

**4b · Ancorar cada trabalho no tempo e na evidência.** O retorno de `analisar_anuncios_visual` traz a **FALA COM TEMPO** (janelas `[MM:SS–MM:SS]` da transcrição) e o VISUAL cronológico. Use-os para preencher, por peça:
- `janelas` — a janela de tempo de cada trabalho (`visual_hook`, `copy_hook`, `body_introducao`, `body_explicacao`, `body_conclusao`, `cta_introducao`, `cta_conclusao`), no formato `"MM:SS–MM:SS"`. **Só o que os dados sustentam** — sem FALA COM TEMPO, deixe de fora; nunca estime de memória.
- `evidencias` — a citação **exata** (da fala ou da descrição visual) que sustenta a avaliação de cada trabalho, copiada literalmente.

Esses campos alimentam a anatomia interativa da galeria (clicar num trabalho pula o vídeo para o trecho). São opcionais: a dissecação continua válida sem eles.

**5 · Identificar os padrões.** Agrupe por elemento e por variável, conte as repetições e aplique a régua. Vale reproduzir o raciocínio do método: se três anúncios abrem com *"Você está usando [X] do jeito errado"* variando apenas o Trend Topic, **o ângulo e a estrutura de gancho estão validados**, não o tópico.

**6 · Gravar EM LOTES.** `salvar_dissecacao_anuncios` com `pecas` (os 8 elementos de cada anúncio) e, na última chamada, o `relatorio` (markdown dos padrões). **Grave no máximo ~10 peças por chamada** — a ferramenta FUNDE por id, então várias chamadas dão no mesmo resultado, e uma chamada gigante (30+ peças com janelas e evidências) estoura o limite de saída no meio e obriga a regravar. Funil grande = 3-4 chamadas de gravação, na sequência, sem parar entre elas. Aparece na aba **Análise dos Anúncios** do funil.

## Saída no chat
**Abra pelos padrões**, não pela lista de peças: os 3-5 elementos mais repetidos, com a contagem e a leitura da régua. Depois salve o relatório completo.

## Checklist antes de entregar
- [ ] Li todos os anúncios disponíveis, não uma amostra?
- [ ] Formato e Visual Hook vieram da análise visual (ou foram declarados não avaliados)?
- [ ] Conheço o nome chiclete/mecanismo da VSL antes de julgar os trabalhos #4-#6?
- [ ] Registrei os trabalhos **não cumpridos** em cada peça?
- [ ] A régua foi aplicada com os números exatos, sem arredondar?
- [ ] Separei repetição dentro do funil × entre funis do nicho?
- [ ] Evitei dizer que algo "funciona" — falei em chance de estar validado?

## Depois de dissecar — o repertório trabalha

A dissecação gravada alimenta o second-brain: formatos, hooks, trend topics e ângulos
passam a aparecer no índice de `consultar_repertorio` do nicho, lidos pela linha do
tempo. Para DECIDIR o que replicar em novas peças (regras R1-R6, composição 90/10,
alavancagem das variáveis), carregue a skill `repertorio`.

## Lacunas conhecidas
- **Entre funis:** a comparação entre funis diferentes do mesmo nicho exige mais de um funil anexado naquele nicho. Com um só, a análise fica limitada ao primeiro nível da régua.
- **Anúncios estáticos:** o método foi escrito para vídeo. Imagem e texto ainda não têm procedimento próprio.
