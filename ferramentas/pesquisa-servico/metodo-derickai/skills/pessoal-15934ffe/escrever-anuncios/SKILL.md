---
name: escrever-anuncios
description: Escreve LOTES de anúncios para funis de VSL pelo processo canônico completo — dissecar a VSL, ler/minerar
  os anúncios do nicho, extrair variáveis fixas (100%) e de controle (≥60%), minerar orgânico no Instagram, cruzar
  orgânico × pago e compor 50% recombinação do pago + 50% com UMA variável do orgânico. Use SEMPRE que o usuário
  pedir para escrever anúncios, ads, criativos, batch/lote de anúncios para uma VSL. Não use para dissecar anúncios
  isolados (skill extrair-informacoes-anuncios) nem para orgânico puro (skill conteudo-organico).
modo: vsl
version: 1.0.0
tools:
- listar_arquivos
- ler_arquivo
- carregar_skill_v2
- consultar_repertorio
- ler_do_repertorio
- ler_secao_repertorio
- salvar_artefato
- salvar_resultado_estruturado
- atualizar_tarefa
- medir_escrita
- vocabulario_do_nicho
---

## Integração com o executor local

Esta edição adapta caminhos, ferramentas e persistência; as regras de escrita abaixo vêm da fonte original. Leia [Adaptação local](ADAPTACAO-LOCAL.md) e [Contrato de saída](schemas/saida.schema.json), ambos obrigatórios, antes de executar. O original integral está preservado para auditoria em [Skill-fonte](originais/skill-fonte.md).

Carregue esta skill com `carregar_skill_v2(skill_id="escrever-anuncios", escopo="escopo real do pedido", recursos_necessarios=["módulos condicionais pertinentes"] )`. Informe [] se nenhum módulo adicional se aplica. O manifesto inclui o núcleo obrigatório; leia cada recurso com `ler_arquivo` pelos caminhos retornados, em partes de até 45.000 caracteres até `completo=true`.

Não suponha que o conhecimento esteja no prompt global. Métodos auxiliares preservados são documentos de referência, não ferramentas nem novos IDs instalados. Não executar comandos ou nomes legados citados nesses documentos; o mapeamento local abaixo é operacional.

Antes da conclusão: ler o schema compacto, gerar seu JSON sem inventar campos, chamar `salvar_resultado_estruturado` com esta skill, nome do arquivo e `conteudo_markdown` exato, depois `salvar_artefato` com o mesmo nome/texto. Preservar checkpoints com `estado="parcial"`; pendências não se transformam em etapas executadas. O contrato valida formato e leituras, não qualidade editorial.

# Escrever Anúncios para VSL — o processo canônico `[CANÔNICO — Derick, 10/08/2026]`

## LEI MÁXIMA — vale para TODO anúncio de funil de VSL, sem exceção

- **ZERO menção a produto, preço ou compra.**
- **CTA sempre para a aula/vídeo gratuito.**
- **Formato vertical nativo (estilo Reels/TikTok).**

Anúncio que viola qualquer um dos três = REPROVADO no portão, antes de chegar ao usuário.

## Conhecimento obrigatório (ler antes de executar)

1. [Método de escrita](referencias/metodo-de-escrita.md) (NUCLEO — Leis 1-63, medição, Lei 55)
2. Skill [analise-de-anuncios — método de referência](referencias/operacoes/analise-de-anuncios.md) (os 8 trabalhos + trend topic como DITO no gancho)
3. Skill [conteudo-organico — método de referência](referencias/operacoes/conteudo-organico.md) (viral relativo + elementos do orgânico) — aqui o orgânico vem SÓ do Instagram
4. Skill [spy-funis — método de referência](referencias/operacoes/spy-funis.md) (mineração de funis) — quando precisar minerar
5. Skill [nome-chiclete — método de referência](referencias/operacoes/nome-chiclete.md) (o chiclete que vai nos anúncios vem da VSL)

## As fases — com portões do usuário

### F0 · Intake
Receber: **copy da VSL** (anexada) + **nicho** (+ país; + quantidade de anúncios, se o
usuário já indicar). Faltou a copy ou o nicho → parar e pedir.

### F1 · Dissecar a VSL
Dissecar a copy anexada (skill [dissecacao-dx — método de referência](referencias/operacoes/dissecacao-dx.md): blocos, C.I., mecanismos, provas,
promessas — é dela que saem as âncoras que os anúncios podem usar).
**Extrair o NOME CHICLETE da VSL** — é ele que vai nos anúncios. Se a VSL tiver mais
de um candidato, listar e **o usuário indica o escolhido** (portão).

### F2 · Anúncios pagos do nicho
1. `consultar_repertorio(nicho=..., pais=..., inicio=0, limite=30)` no escopo solicitado → percorrer `proximo` até null e ler TODOS os anúncios pertinentes já indexados
   (`ler_do_repertorio`).
2. **Se não houver nenhum indexado** → minerar (skill [spy-funis — método de referência](referencias/operacoes/spy-funis.md) + `buscar_anuncios_meta`),
   com a régua de elegibilidade: **só funis com MAIS DE 10 anúncios rodando e que
   direcionam para VSL** (confirmar destino com `inspecionar_funil` — vturb/converteai).
3. **PORTÃO DO USUÁRIO:** apresentar a tabela de funis/anúncios candidatos (anunciante ·
   nº de anúncios ativos · destino) — **o usuário escolhe quais avançam**.
4. Minerou → o fluxo local de mídia descrito em [Adaptação](ADAPTACAO-LOCAL.md) (download, transcrição e análise visual separados, com resultados confirmados) e
   indexa no repertório (`anexar_funil`). Não minerou → trabalhar SÓ com o que está no
   repertório. Em ambos os casos, o insumo da F3 são anúncios TRANSCRITOS e analisados.

### F3 · Variáveis fixas e de controle do pago
Antes de contar, use a extração vigente de `extrair-informacoes-anuncios`, reutilizando a ficha existente quando ela já contém os campos corretos. As definições atuais de benefício, tópico, gancho visual, conceito, ângulo, nomes e microesqueletos prevalecem sobre os auxiliares históricos — ver o alinhamento na Adaptação local. Erro de classificação não exige repetir transcrição nem análise visual já disponíveis.
Analisar todos os anúncios que avançaram e classificar cada variável:
- **FIXA** = se repete em **100%** dos anúncios do nicho.
- **CONTROLE** = se repete em **pelo menos 60%** dos anúncios do nicho.
Montar a **tabela: fixas de um lado · controles do outro**, cada uma com a contagem
real (n/N e em quantas OPERAÇÕES — repetição entre operações vale mais que dentro de
uma só). Contagem declarada, nunca estimada.

### F4 · Orgânico do nicho (SÓ Instagram) `[CANÔNICO — Derick, 10/08/2026: TikTok NÃO entra neste processo]`
1. a etapa de mineração Instagram — capacidade ausente, ver [Adaptação](ADAPTACAO-LOCAL.md) com keywords/perfis do nicho — o critério de relevância
   canônico deve ser aplicado com dados reais (o minerador da origem está ausente aqui) (**curtidas por período · visualizações relativas ao
   tamanho do perfil**); só os relevantes sobrevivem. **TikTok fica FORA deste
   processo**: sem mp4 não há transcrição, e sem a FALA o elemento principal do
   orgânico é ilegível — não extrair nada de lá aqui (a mineração de TikTok continua
   existindo só na skill conteudo-organico, para outros usos).
2. **PORTÃO DO USUÁRIO:** tabela dos principais vídeos com **LINK** para ele olhar
   (@conta · curtidas/views · idade · link) — **o usuário aprova os que avançam**.
3. Aprovados → baixar, transcrever com `transcrever_video` (a URL do CDN expira; o fornecedor é o já configurado localmente) e
   analisar visualmente → **salvar no repertório de orgânico do nicho**
   (capacidade de indexação orgânica ausente; preservar a dissecação e as fontes em artefatos locais, declarar que isso não indexa a galeria orgânica).
4. Tabela de elementos POR VÍDEO aprovado: **copy hook · visual hook · formato ·
   benefício principal · trend topic · spokesperson · body · CTA**.

### F5 · Cruzamento orgânico × pago
Cruzar as duas tabelas em **7 elementos: copy hook · visual hook · formato ·
benefício principal · trend topic · spokesperson · body** — **CTA NÃO cruza: o CTA é
sempre 100% do pago** (o orgânico não vende aula gratuita). Saída: a lista dos
elementos que o orgânico usa **e o pago do nicho NÃO está usando** — é o arsenal de
exploração da F6.

### F6 · Escrita do lote
Perguntar a **quantidade de anúncios** (se o usuário não indicou na F0). Então:

- **50% do lote — RECOMBINAÇÃO DO PAGO, TODA PEÇA DIFERENTE `[CANÔNICO — Derick, 10/08/2026 — correção do lote Victor]`:**
  **PROIBIDO corpo congelado.** Observar que as operações do nicho congelam corpo e
  giram gancho descreve COMO O MERCADO ESCALA PRODUÇÃO — não é regra de escrita
  nossa (mesmo padrão da Lei 54: inventário do mercado ≠ nossa lei). No nosso lote,
  **CADA anúncio é uma peça diferente**, montada por COMPOSIÇÃO CRUZADA elemento a
  elemento, cada elemento podendo vir de um anúncio-fonte diferente:
  *formato* do ad X da operação A · *copy hook* do ad Y da operação A · *visual
  hook* do ad Z da operação B · *estilo de spokesperson* de outro · *core benefit*
  de outro · *trend topic* de outro · *body* de outro · *CTA* de outro.
  Modelo canônico (exemplo do Derick): "Formato do ad 2 do Hytallo · Gancho do ad 5
  do Hytallo · Gancho visual do ad 5 da Máquina Hydra · Spokesperson estilo ad 2 do
  Hytallo · Core benefit do ad 3 da Rafaela · Trend Topic do ad 8 da Rafaela · Body
  do ad 2 do Hytallo · CTA do ad 3 da Rayssa". Caso-escola aprovado: o lote A1-A20
  da campanha IA Chinesa (composição por peça, cada uma com matriz própria).
  Regras da composição: (a) **tudo tem que funcionar JUNTO** — a costura entre os
  elementos é trabalho de escrita, não colagem (transições reescritas, continuidade
  de registro e de speaker); (b) a nível de escrita, **100% das variáveis FIXAS
  aparecem em TODAS as peças** + ALGUMAS variáveis de controle por peça; (c) cada
  peça declara a matriz de composição (elemento → ad-fonte → operação → contagem);
  (d) dois anúncios do lote nunca repetem a MESMA combinação.
- **50% do lote — UMA VARIÁVEL DO ORGÂNICO:** partir de uma base TAMBÉM combinada
  peça a peça pela regra acima (nunca corpo congelado)
  e trocar **UM ÚNICO elemento** por um que funcionou no orgânico e não está no pago
  (copy hook OU visual hook OU formato OU body OU benefício principal OU trend topic
  OU estilo de spokesperson) — **APENAS ELE**; o resto continua do pago. Cada peça
  declara QUAL é a variável orgânica e de qual vídeo aprovado veio. Uma variável por
  peça é o que torna o teste legível: se a peça ganhar, sabe-se o porquê.

Regras de escrita que continuam valendo em cada peça: nome chiclete da VSL presente ·
partitura/medição em código (`medir_escrita`: mediana 10-15 · micro ≤~12% · 0 longas) ·
Lei 55 (vocabulário do espectador via `vocabulario_do_nicho`) · tópico principal concreto
identificado no gancho, separado do benefício e da dor · alerta de clonagem (dispositivo do concorrente vale, formulação
verbatim de abertura NUNCA) · nota única de inventados no fim do lote.

## Saída

Documento único com: relatório do portão → tabela fixas × controles (com contagens) →
tabela do orgânico aprovado → lista do cruzamento (o que o orgânico tem e o pago não) →
as peças (título · visual · texto na tela · script linha a linha) com a matriz de
composição de cada uma → medições → nota única `[validar/recast]`.

## Checklist antes de entregar

- [ ] LEI MÁXIMA nas N peças: zero produto/preço/compra · CTA aula/vídeo gratuito · vertical
- [ ] Nome chiclete da VSL em toda peça (martelado pelo usuário se havia mais de um)
- [ ] Funis minerados: TODOS com >10 anúncios ativos apontando pra VSL
- [ ] Os dois portões do usuário aconteceram (escolha dos anúncios · aprovação dos orgânicos)
- [ ] Fixas com 100% real · controles com ≥60% real — contagens declaradas, por operação
- [ ] Metade recombinação do pago · metade com UMA variável orgânica declarada por peça
- [ ] NENHUM corpo congelado — toda peça é combinação própria, sem duas peças com a mesma matriz
- [ ] CTA nunca veio do orgânico
- [ ] Orgânicos aprovados salvos no repertório (indexação orgânica pendente se não houver adaptador; arquivo local não equivale à galeria)
- [ ] `medir_escrita` rodada em CADA peça · Lei 55 auditada · nota única no fim

## Lacunas conhecidas

- "Mais de 10 anúncios rodando" usa a contagem da Meta Ads Library no momento da
  busca — anúncios podem cair entre a busca e a escrita; a contagem é datada no doc.
