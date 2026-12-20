---
name: escrever-native-ads
description: Escreve anúncios estáticos de native long form para marcas DTC (primary text longo estilo advertorial-dentro-do-anúncio, mercado tipo US saúde/beleza/pet). Use quando o usuário pedir para escrever native ad, long form ad, copy longa de estático, primary text, anúncio de aquisição/retargeting DTC, ou um lote de copies para criativos estáticos. NÃO é para vídeo (roteiro de vídeo tem skills próprias) nem para funil de VSL (essa é a escrever-anuncios).
modo: dtc
---

# Escrever Native Long Form Ads (DTC)

Executa a ESCRITA da peça. O método inteiro vive no documento-mãe desta pasta — a skill é a
ficha de execução; **o documento manda**.

## Onde ficam os arquivos

- `skills/escrever-native-ads/escrita-long-form-native-ads.md` — o documento-mãe
  `[CANÔNICO — Derick, 12/08/2026]`: 3 decisões, famílias de gancho, etapas E1–E17,
  partitura da frase, lista negra, checklist. **Ler INTEIRO antes de escrever a primeira
  linha, em toda execução.** Ele é grande de propósito; não resumir de memória.
- Repertório DTC: `consultar_dtc` (por marca e **por tag de nicho** — o corte por tag
  atravessa marcas e é o insumo de escrita) · dissecações completas dentro de cada peça.
- Peças prontas: `salvar_artefato` (projeto quando houver).

## Conhecimento obrigatório (ler antes de executar)

1. O documento-mãe desta pasta — SEMPRE, inteiro.
2. `consultar_dtc(nicho=<tag>)` da tag da campanha + ler as **dissecações** das peças da tag
   (elas contêm micro-esqueleto frase a frase). Sem peça na tag → declarar a lacuna e
   escrever pelos moldes gerais do documento, SINALIZANDO que os moldes do nicho não foram
   lidos. Nunca fingir que leu.
3. `conhecimento/03-dtc/00-regras-dtc.md` já está no contexto (NUCLEO_DTC) — LEI MÁXIMA do
   DTC (o produto É o assunto), NICHO ≠ ÂNGULO, estrelas = longevidade e nunca performance.

## Regras que não podem ser violadas

1. **REGIME PRIMEIRO.** Nenhuma linha antes das 3 decisões da Parte I (regime · distância ·
   voz), declaradas na entrega. Comprimento é consequência do regime, nunca escolha solta.
2. **Gancho de FATO, nunca de promessa** (0/73 no corpus). Uma família de gancho por peça,
   com os critérios da família cumpridos; famílias diferentes entre peças do mesmo lote.
3. **CORPO CONGELADO PROIBIDO vale aqui também** (padrão P37.3): num lote, cada peça é uma
   combinação própria de família de gancho × voz × vilão/analogia — nunca 1 corpo × N
   ganchos. Exceção DELIBERADA e declarada: variar UM slot com o corpo travado para teste
   (padrão do mercado: mesma copy, criativo/avatar/número trocado) — só quando o usuário
   pedir variações de teste, com o slot variado nomeado.
4. **No regime vende-dentro, a Parte V é obrigatória inteira**: especificação antes da marca
   → demolição do genérico → marca aos 60–90% pela boca de terceiro → diário com semana 1
   fraca → subpromessa → costura (uma das 3 saídas) → garantia ancorada → CTA curto. Peça
   que para na história = entrega incompleta.
5. **Preço segue a regra dos 70%**: por padrão a peça NÃO diz preço; se o usuário quiser
   preço, ele entra ancorado na contabilidade do ato II.
6. **A lista negra (Parte VII) é eliminatória.** Um item violado = reescrever antes de
   entregar.
7. **Idioma:** a peça no idioma do mercado-alvo (US = inglês). Análise, decisões, matriz e
   relatório em PT-BR.
8. **Medição:** `medir_escrita` e `auditar_lead` são calibrados para VSL em PT — os
   vereditos deles NÃO se aplicam à peça em inglês. A régua desta skill é a Parte VI
   (partitura) + checklist da Parte VIII. `medir_escrita` pode ser usado só como contagem
   informativa de linhas, sem veredito.
9. **Fatos inventados** (provas, números, estudos, personagens) → NOTA ÚNICA no fim da
   entrega, nunca etiqueta por item, nunca disclaimer na peça (Liberdade Criativa + regra
   canônica da nota única). Mecanismo REAL do produto vem do insumo — mecanismo de produto
   não se inventa.
10. **Dupla passada (P34) + revisão contra o documento-mãe**: a passada de revisão audita a
    peça contra o checklist da Parte VIII, item a item, antes da entrega.

## Passo a passo

**F0 · Intake (portão).** Confirmar os insumos: nicho/tag, produto e mecanismo real,
avatar/ângulo (se vierem do processo), quantidade de peças, e se o usuário quer peças de
AQUISIÇÃO (long form) ou variações de teste de um corpo travado. Insumo essencial faltando →
perguntar antes de escrever.

**F1 · Ler o cânone.** O documento-mãe inteiro + `consultar_dtc` na tag + dissecações das
peças da tag (mínimo: as 3 de maior longevidade da tag, com o AVISO das estrelas em mente).

**F2 · As 3 decisões (Parte I).** Regime · distância · voz — declaradas por peça. Em lote,
montar a MATRIZ: cada peça com família de gancho, voz, vilão batizado e analogia-mestre
próprios (regra 3).

**F3 · Escrever.** Na ordem da peça: gancho (Parte II) → zona de confirmação → demolição
(Parte III) → virada (Parte IV) → compra (Parte V, se vende-dentro) → registro da Parte VI
aplicado durante a escrita, não depois. As primeiras ~125 palavras carregam o gancho inteiro
(corte do "See more").

**F4 · Auditar.** Checklist da Parte VIII item a item + lista negra da Parte VII. Violação →
reescrever o bloco, não remendar a frase.

**F5 · Entregar.** Peça(s) + por peça: as 3 decisões, a família de gancho, o vilão batizado,
a analogia-mestre e o esqueleto em uma linha (movimentos com setas). Em lote: a matriz de
composição. + Relatório do portão (P33) + nota única de inventados. Gravar via
`salvar_artefato`; se a campanha tiver marca no repertório DTC, sugerir anexar a peça final
com `anexar_peca_dtc` (galeria + tag + dissecação própria).

## Saída

- A(s) peça(s) em inglês (ou idioma do mercado), prontas para colar no Ads Manager.
- Bloco de decisões por peça (regime · distância · voz · família · vilão · analogia ·
  esqueleto em uma linha).
- Matriz de composição (lotes).
- Relatório do portão + nota única de inventados.

## Checklist antes de entregar

- [ ] Documento-mãe lido INTEIRO nesta execução (não de memória).
- [ ] Repertório DTC consultado pela tag; dissecações lidas ou lacuna declarada.
- [ ] 3 decisões declaradas por peça; comprimento coerente com o regime.
- [ ] Checklist da Parte VIII passado item a item (é o portão fino — não repetir aqui).
- [ ] Lista negra da Parte VII: zero violações.
- [ ] Lote sem corpo congelado (ou slot de teste declarado); famílias de gancho variadas.
- [ ] Relatório do portão + nota única de inventados na entrega.
- [ ] Nenhum veredito de `medir_escrita`/`auditar_lead` aplicado à peça em inglês.

## Lacunas conhecidas

- Zero dado de conversão no corpus-fonte (longevidade ≠ performance) — o documento é sistema
  de decisão, não prova de eficácia.
- Páginas de destino ainda não dissecadas: no regime entrega-clique, a continuidade
  anúncio→advertorial fica fora do alcance desta skill por enquanto.
- Alocação percentual por bloco (à la MD) ainda não medida nas 73 peças.
- Corpus concentrado em saúde/beleza/pet US; noutros nichos DTC, os moldes são hipótese
  transportada — declarar quando for o caso.
