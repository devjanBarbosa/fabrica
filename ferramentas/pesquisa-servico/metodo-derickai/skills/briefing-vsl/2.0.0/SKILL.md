---
name: briefing-vsl
summary: Converte pesquisa, mecanismos, Big Idea, nome chiclete e repertório em decisões explícitas sobre O QUE cada bloco da campanha deve comunicar, entregues na forma da ficha da VSL (a ficha-briefing), com a fonte de cada decisão e uma diretriz de escrita por bloco.
description: Use quando a estratégia central da campanha já estiver definida e o usuário quiser montar os briefings de Marketing Thesis, Storyline, Product Build-up, Big Offer, Close, Lead, Ads, Micro-lead ou consolidá-los. Não use para escrever copy; a skill decide o que dizer, em que ordem e com quais elementos e referências, e entrega isso na ficha-briefing, que a escrita-vsl lê para transformar em linguagem.
version: 2.0.0
tools:
  - listar_arquivos
  - ler_arquivo
  - consultar_repertorio
  - ler_do_repertorio
  - ler_secao_repertorio
  - buscar_web
  - consultar_metodo
  - carregar_skill_v2
  - salvar_artefato
  - atualizar_tarefa
---

# Skill 09 — Briefing de VSL (2.0.0)

A pesquisa descobre possibilidades; o briefing as transforma em **decisões**; a escrita transforma decisões em **copy**. Esta skill
resolve **o que** será dito, **em que ordem**, **com quais elementos, provas e referências** e **qual estado precisa existir no fim de
cada bloco**. Ela não redige a peça. **Fronteira:** se a posição de um elemento muda a persuasão, o briefing decide onde ele entra; se a
escolha é só de palavra, ritmo, imagem ou transição, a escrita decide.

**Acione quando** mecanismo, Big Idea e nome chiclete já estão definidos e o usuário quer planejar um bloco, montar vários briefings,
consolidar os aprovados, ou modelar a estrutura de uma VSL, lead ou anúncio vencedor sem copiar o texto. **Não acione quando** falta a
estratégia central (volte para mecanismo, conceito, nome chiclete ou pesquisa), o pedido é escrever (`escrita-vsl`) ou revisar
(`revisao-vsl`). Em conflito, vale: decisão explícita do usuário nesta campanha > o método > esta skill.

## 0. Correções do método — leia antes de tudo

Numa campanha completa avaliada, 29% das mensagens de correção cobravam algo que já estava escrito no método ou no molde enviado (47%,
contando o que já tinha sido dito na conversa). Por isso:
1. Peça as peças da seção 1 antes de decidir, e leia-as inteiras; peça só as do passo em que está.
2. Para o padrão de concretude, tom e tamanho, peça só o exemplo do bloco (indicado na peça da seção); a forma é sempre a ficha-briefing.
3. Passe as mesmas peças a todo subagente.
4. Confira a entrega pela seção 8 antes de mostrar. Vários entregáveis parecidos: faça um, mostre, siga depois do OK.

**Correções desta skill:** as fronteiras de bloco pela ontologia (o primeiro CTA de compra fecha a Big Offer; o Close vem depois);
storyline só até o PBU; todo briefing cita o molde que o usuário escolheu, com o trecho (`Modelo:`) e o que muda (a Modelagem da
diretriz), e, sem molde, pergunta qual; Big Offer, Close e Lead leem antes o banco de dores e sonhos e usam `big-offer-vsl`, `close-vsl`
e `lead-vsl` quando estão no catálogo; preços, âncoras e somas coerentes entre a Big Offer e o Close.

## 1. As peças do método (`consultar_metodo`)

- **Sempre:** `app/briefing/ficha-briefing` (as regras gerais da entrega e a tabela operação → seção) e
  `app/briefing/diretriz-de-escrita` (a diretriz do fim de cada seção).
- **Na operação da vez**, a peça da seção (o que decidir, a forma e as checagens) e o que ela pedir:

| Operação | Peça da seção | Também |
| --- | --- | --- |
| Tese | `app/briefing/secao-03` | `modelos/03.1-mecanismo`, `modelos/conclusao-inevitavel`, `modelos/03.3-tese-de-marketing`, `app/contexto/regras-derick~2`; `referencias/alinhamento-mecanismo.md` (local) |
| Storyline | `app/briefing/secao-02` | `modelos/02.1-storyline`, `app/contexto/regras-derick~3` |
| Product Snapshot, PBU, Big Offer | `app/briefing/secao-04` | `modelos/04.2-big-offer`; na Big Offer, `app/escrita/big-offer`, `app/contexto/banco-de-dores-e-sonhos`, `app/contexto/regras-derick~2` |
| Close | `app/briefing/secao-05` | `app/escrita/close`, `app/contexto/banco-de-dores-e-sonhos`, `modelos/05.1-close`, `modelos/05.2-qa`, `app/contexto/regras-derick~2` e `~3` |
| Lead, Anúncios, Micro-lead | `app/briefing/secao-01` | `modelos/01.1-big-idea`; na lead, `app/contexto/banco-de-dores-e-sonhos` e `app/contexto/regras-derick~3` |
| Consolidado | `app/briefing/secao-06-07` | `modelos/06-pontos-em-aberto`, `modelos/07-linhagem` |

Os conceitos da ontologia (`conceitos/<arquivo>`) e os exemplos são pedidos quando a decisão depende deles; cada peça de seção diz
quais. Peça grande vem em partes (`<peça>~2`, `~3`): peça só a parte do passo. Onde uma peça antiga do contexto contradiz a ontologia
ou o guia de estilo, vale a ontologia e o guia (as peças de seção e `app/escrita/guia-de-estilo` dizem onde).

## 2. A entrega: a ficha-briefing

O briefing é **a ficha da VSL que ainda vai ser escrita**: as mesmas seções e rótulos da ficha de extração, preenchidos como decisões.
Cada campo é uma decisão em direção (não copy final); cada decisão tem `Fonte:` (`repertório`, `pesquisa`, `etapa`, `usuário` ou
`criação`), e o trecho modelado vai em `Modelo: "…"`; fatos levam `[F#]`; cada seção de bloco termina na Diretriz de escrita; nada some
em silêncio (`Não se aplica:` ou `Pendência:`, que vai também para a `06`). Cada operação preenche só as suas seções; o consolidado é a
ficha inteira. Criar uma VSL nova é recombinar o que já funcionou, e a Fonte e a `07 - Linhagem` deixam isso visível.

## 3. Ordem canônica

1 Tese (3.1–3.3) · 2 Storyline (2.1–2.6) · 3 Product Snapshot, quando necessário (4.2 Produto) · 4 PBU (4.1) · 5 Big Offer (4.2) ·
6 Close (5.1, 5.2) · 7 Lead (1.1, 1.2) · 8 Ads (1.2) · 9 Micro-lead (1.2) · 10 Consolidado. A Lead vende o conteúdo, que precisa estar
definido; os Ads vendem uma experiência já definida; a Micro-lead é um anúncio dentro da VSL. A Big Idea fecha na Lead (R-BIGIDEA-02).

## 4. Entradas

**Para a campanha:** pesquisa aprovada; MP (ou mecanismo da oportunidade), MF e MS aprovados, com a proposta escolhida; a Big Idea
aprovada (a ideia que a etapa de conceito aprova); os nomes chiclete ou a decisão de não usar; avatar; referências
do repertório ou da pesquisa (`ler_secao_repertorio`, só a seção que vai ser modelada); fatos do especialista e do produto.
**Regra de informação faltante:** pergunte só o que **muda a decisão do briefing**; não empurre para a escrita o que é estratégico e não
pare por detalhe de wording. **A decisão de mecanismo:** recupere a proposta pelo `decisao.proposta_id` e traduza a construção para a
3.1 (causa raiz → base problema; nova oportunidade → base oportunidade; "+ solução superior" → Vantagens do MS, com a Premissa 2 de
unicidade), sem reabrir a escolha (`referencias/alinhamento-mecanismo.md`).

## 5. Os portões que todo briefing carrega

- **Escrita acusatória é proibida:** nunca orientar "você fez isso, depois fez aquilo e por isso fracassou".
- **MP, MF e MS literais, concretos e causais** antes de metáfora, analogia ou nome chiclete; um MP (ou oportunidade), um MF e um MS
  centrais; o MF pode ter várias ações em sequência, uma por elo (R-FUNCTIONMECHANISM-01, 02).
- **Nome chiclete** batiza só o MP, o MS ou o mecanismo da oportunidade; nunca a função, o acontecimento, um sintoma ou o produto
  (R-STICKYNAME-01, R-FUNCTIONMECHANISM-03); só no Nome da 3.1 e no Loop Principal da 1.1; nunca na Conclusão Inevitável.
- **Concretude** quando há base; **compliance fora**; não inventar fato.
- **Garantia e bônus só depois do 1º CTA de compra**, a menos que o usuário peça; a fonte modelada pode tê-los antes, e isso não se
  copia. A fronteira do Close é sempre o 1º CTA de compra (sem CTA, o 1º preço real não ancorado). A frase "decidi colocar num formato
  que qualquer pessoa possa acessar…" fica no PBU; a Big Offer começa na apresentação do produto, em geral no nome.
- **Ingrediente que não está no produto:** pergunte ao usuário se ele tem liberdade para propor os ingredientes ou se quer seguir fixo;
  com liberdade, pode propor (vai para as Pendências); sem, só o que o produto tem (R-PRODUCT-02).
- **Os outros nomes que a copy dá ao mecanismo** são prévia do mecanismo da solução (o loop do tipo solução; `conceitos/017-lead`,
  `conceitos/003-loop`); o nome chiclete na lead segue o que as VSLs principais do nicho fazem (não há régua dos 30%).
- **Estilo:** as marcas de uma VSL de referência entram só quando se encaixam (não são checklist); listas curtas e variadas (4 a 9
  itens); frase inteira e ligada, que se lê num fôlego.

## 6. Operações

Cada operação pede a sua peça de seção, decide o que ela diz, preenche a forma e passa as checagens dela antes de entregar. Alternativas:
nenhuma na tese; 2 ou 3 na storyline e no PBU, quando realmente diferentes (o usuário escolhe antes da escrita). Big Offer, Close e Lead
vão pela skill dedicada quando ela está no catálogo (`listar_skills`, `carregar_skill_v2`), e a entrega continua sendo a seção da
ficha-briefing. O consolidado só une seções aprovadas, sem decisão nova.

## 7. Portões de aprovação

Tese aprovada antes de virar canônica (reprova sem MP/MF/MS centrais e causais, mecanismo só de analogia ou nome, escrita acusatória);
storyline e PBU com alternativas escolhidas pelo usuário; formato do produto decidido antes do PBU e da oferta; cada seção aprovada
separadamente; só seções aprovadas no consolidado. "Parcialmente aprovado" não é aprovado. "Sim", "segue", "é isso" continuam a proposta
anterior. Mostre todas as opções antes da recomendação. Dúvida de copy vai como exemplos concretos (o que é, a frase, o que muda).

## 8. Conferência e entrega

Antes de mostrar, o próprio modelo confere, item por item: a forma é a da ficha-briefing; os campos da operação estão preenchidos ou
marcados; cada decisão tem Fonte, e cada trecho modelado tem `Modelo:`; cada seção de bloco tem a diretriz; as checagens da peça de
seção passaram; as fronteiras (bloco não volta; Big Offer até o preço com o 1º CTA de compra; Close depois; garantia e bônus nunca antes do 1º CTA,
salvo pedido do usuário); a congruência (loops pagos,
"lembra que…" com referente, nomes, fases, números e preços iguais; a lead não revela o mistério da tese); concretude (ano, instituição,
número, o que é cada coisa); variedade (as dores do banco, sem repetir o bloco vizinho); nada de compliance. Revisão complementa, e não
apaga: parta da versão atual do usuário. Entregue no corpo da resposta e salve com `salvar_artefato` (`skill_id="briefing-vsl"`;
`concluido` exige as peças consultadas; checkpoints e pendências estratégicas como `parcial`). Atualize a tarefa a cada bloco.

## 9. Recursos

- `referencias/alinhamento-mecanismo.md` — ler na operação Tese; como traduzir a decisão de mecanismo para a 3.1.
- `referencias/calibracao-canonica.md` — consultar quando houver dúvida sobre concretude, cadeia causal, escrita acusatória, função dos blocos ou compliance.
- `referencias/metodo-completo.md` — consultar; o método por bloco, em resumo.
- `referencias/fascinations.md` — ler quando o bloco tiver Fascinations ou bullets.
- `exemplos/exemplo-comentado.md` — consultar quando houver dúvida entre briefing e escrita.
- `integracao/dependencias.md` — consultar para ferramentas e repertório.
