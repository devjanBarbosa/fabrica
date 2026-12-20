---
name: escrever-native-ads
description: Escreve anúncios estáticos de native long form para marcas DTC (primary text longo estilo advertorial-dentro-do-anúncio,
  mercado tipo US saúde/beleza/pet). Use quando o usuário pedir para escrever native ad, long form ad, copy longa
  de estático, primary text, anúncio de aquisição/retargeting DTC, ou um lote de copies para criativos estáticos.
  NÃO é para vídeo (roteiro de vídeo tem skills próprias) nem para funil de VSL (essa é a escrever-anuncios).
modo: dtc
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
---

## Integração com o executor local

Esta edição adapta caminhos, ferramentas e persistência; as regras de escrita abaixo vêm da fonte original. Leia [Adaptação local](ADAPTACAO-LOCAL.md) e [Contrato de saída](schemas/saida.schema.json), ambos obrigatórios, antes de executar. O original integral está preservado para auditoria em [Skill-fonte](originais/skill-fonte.md).

Carregue esta skill com `carregar_skill_v2(skill_id="escrever-native-ads", escopo="escopo real do pedido", recursos_necessarios=["módulos condicionais pertinentes"] )`. Informe [] se nenhum módulo adicional se aplica. O manifesto inclui o núcleo obrigatório; leia cada recurso com `ler_arquivo` pelos caminhos retornados, em partes de até 45.000 caracteres até `completo=true`.

Não suponha que o conhecimento esteja no prompt global. Métodos auxiliares preservados são documentos de referência, não ferramentas nem novos IDs instalados. Não executar comandos ou nomes legados citados nesses documentos; o mapeamento local abaixo é operacional.

Antes da conclusão: ler o schema compacto, gerar seu JSON sem inventar campos, chamar `salvar_resultado_estruturado` com esta skill, nome do arquivo e `conteudo_markdown` exato, depois `salvar_artefato` com o mesmo nome/texto. Preservar checkpoints com `estado="parcial"`; pendências não se transformam em etapas executadas. O contrato valida formato e leituras, não qualidade editorial.

# Escrever Native Long Form Ads (DTC)

Executa a ESCRITA da peça. O método inteiro vive no documento-mãe desta pasta — a skill é a
ficha de execução; **o documento manda**.

## Onde ficam os arquivos

- [Documento-mãe](referencias/escrita-long-form-native-ads.md) — o documento-mãe
  `[CANÔNICO — Derick, 12/08/2026]`: 3 decisões, famílias de gancho, etapas E1–E17,
  partitura da frase, lista negra, checklist. **Ler INTEIRO antes de escrever a primeira
  linha, em toda execução.** Ele é grande de propósito; não resumir de memória.
- Repertório DTC: a recuperação DTC descrita em [Adaptação](ADAPTACAO-LOCAL.md) (por marca e **por tag de nicho** — o corte por tag
  atravessa marcas e é o insumo de escrita) · dissecações completas dentro de cada peça.
- Peças prontas: `salvar_artefato` (projeto quando houver).

## Conhecimento obrigatório (ler antes de executar)

1. O documento-mãe desta pasta — SEMPRE, inteiro.
2. a recuperação DTC autorizada por tag descrita em [Adaptação](ADAPTACAO-LOCAL.md) da tag da campanha + ler as **dissecações** das peças da tag
   (elas contêm micro-esqueleto frase a frase). Sem peça na tag → declarar a lacuna e
   escrever pelos moldes gerais do documento, SINALIZANDO que os moldes do nicho não foram
   lidos. Nunca fingir que leu.
3. [Regras DTC](referencias/regras-dtc.md) deve ser lido nesta execução (o executor local não injeta NUCLEO_DTC automaticamente) — LEI MÁXIMA do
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
   (partitura) + checklist da Parte VIII. `medir_escrita(texto=..., informativo=True)` pode ser usado só como contagem
   informativa de linhas, sem veredito.
9. **Fatos inventados** (provas, números, estudos, personagens) → NOTA ÚNICA no fim da
   entrega, nunca etiqueta por item, nunca disclaimer na peça (Liberdade Criativa + regra
   canônica da nota única). Mecanismo REAL do produto vem do insumo — mecanismo de produto
   não se inventa.
10. **Dupla passada (P34) + revisão contra o documento-mãe**: a passada de revisão audita a
    peça contra o checklist da Parte VIII, item a item, antes da entrega. Aplique cada
    item ao regime e à família escolhidos, conforme a adaptação abaixo; uma exceção
    expressa do documento não é uma falha a ser corrigida inventando outro bloco.

**Escopo da revisão:** no regime entrega-clique, a oferta fica na página de destino;
não exigir a Parte V nem uma virada completa de mecanismo só para preencher checklist.
Na família G5 (depoimento curto), o documento dispensa vilão e mecanismo. Registre
`não se aplica — G5` nesses itens e na analogia-mestre quando ausente. Preserve produto,
experiência/resultado e CTA próprios do depoimento, sem forçar demolição ou aula técnica.
A exceção G5 não dispensa os blocos obrigatórios das peças longas de outras famílias.

## Passo a passo

**F0 · Intake (portão).** Confirmar os insumos: nicho/tag, produto e mecanismo real,
avatar/ângulo (se vierem do processo), quantidade de peças, e se o usuário quer peças de
AQUISIÇÃO (long form) ou variações de teste de um corpo travado. Insumo essencial faltando →
perguntar antes de escrever.

**F1 · Ler o cânone.** O documento-mãe inteiro + a recuperação DTC descrita em [Adaptação](ADAPTACAO-LOCAL.md) na tag + dissecações das
peças da tag (mínimo: as 3 de maior longevidade da tag, com o AVISO das estrelas em mente).

**F2 · As 3 decisões (Parte I).** Regime · distância · voz — declaradas por peça. Em lote,
montar a MATRIZ: cada peça com família de gancho, voz, vilão batizado e analogia-mestre
próprios (regra 3).

**F3 · Escrever.** No vende-dentro longo: gancho (Parte II) → zona de confirmação → demolição
(Parte III) → virada (Parte IV) → compra (Parte V). No entrega-clique, cumprir a função
de história/curiosidade e CTA de leitura da Parte I, sem antecipar a oferta. Na família
G5, aplicar a exceção de depoimento curto descrita acima. Registro da Parte VI
aplicado durante a escrita, não depois. As primeiras ~125 palavras carregam o gancho inteiro
(corte do "See more").

**F4 · Auditar.** Checklist da Parte VIII item a item + lista negra da Parte VII. Violação →
reescrever o bloco, não remendar a frase.

**F5 · Entregar.** Peça(s) + por peça: as 3 decisões, a família de gancho, o vilão batizado,
a analogia-mestre e o esqueleto em uma linha (movimentos com setas). Em lote: a matriz de
composição. + Relatório do portão (P33) + nota única de inventados. Gravar via
`salvar_artefato`; se a campanha tiver marca no repertório DTC, sugerir anexar a peça final
na galeria DTC quando existir esse adaptador; no executor atual, salvar a peça localmente e declarar a galeria indisponível.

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
