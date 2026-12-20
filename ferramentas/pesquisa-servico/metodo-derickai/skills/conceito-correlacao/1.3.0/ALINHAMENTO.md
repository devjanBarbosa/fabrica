# Alinhamento da conceito-correlacao 1.3.0

Base: a 1.1.0 dos membros (`client/skills/pessoal-58deff70/DerickAI-Skills06-11-v1.1.0/07-conceito-correlacao/`). Mantidos: o objetivo
(a ideia que faz querer ouvir sobre o mecanismo), o teste de remoção, uma ideia por VSL, 2 ou 3 candidatas por rodada com o portão do
usuário, a nova rodada que aprende com o retorno, a zona de comunicação, o status de fato/hipótese, a continuidade e as ferramentas.
O que mudou, com a fonte e a regra:

| # | Ajuste | Fonte | Regra | Onde |
| --- | --- | --- | --- | --- |
| A1 | "Conceito principal" passa a ser a **Big Idea**: elemento-chave + ângulo = posicionamento ("posicionar que…") | RUMO FINAL; ontologia | 026-big-idea (definição, `key_element`, `positioning`) | `SKILL.md` §0, §1; referência §2 |
| A2 | A ordem: depois do mecanismo, da tese e da história (a 1.1.0 rodava logo depois do mecanismo); sem tese e história, só "provisória", por decisão explícita do usuário | ontologia; correções (K26) | R-BIGIDEA-02 | Etapa 0; portão A |
| A3 | O elemento-chave sai só do MP (ou do mecanismo da oportunidade), do MS ou de uma discovery story; a pesquisa de fora entra como ângulo ou prova, nunca como elemento | ontologia; correções (7.5, K27) | R-BIGIDEA-02, R-BIGIDEA-04, R-DISC-04, 033 (a oportunidade no lugar do MP) | Etapa 1; referência §3 e §5 |
| A4 | O ângulo é escolha obrigatória (um dos sete) | ontologia; correções (COR-040, 7.4) | 004-angle, R-ANGLE-01 | Etapa 2; referência §4 |
| A5 | **Caminho mais simples** (decisão do Derick de 14/10: a correlação "foi muito complicado"): a correlação deixa de ser etapa e banco de matéria-prima e vira uma das formas de achar o ângulo; os 7 critérios viram 4 perguntas de sim ou não, mais o desempate | decisão de 14/10 | — (processo) | Etapas 1 a 3; referência §6 e §8 |
| A6 | O que vem de fora é do universo do nicho, escrito para todos os nichos (saúde, renda extra, relacionamento), pelo mesmo teste da superestrutura | padrão ouro (1.2.0: "correlação dentro do nicho"), correções (K28, K15) | R-CULTURE-03 | Etapa 2; referência §5 |
| A7 | Todas as direções numa tabela antes de recomendar | padrão ouro (1.2.0), correções (K54) | — | Etapa 3 |
| A8 | Linha concreta e causal, com ano, lugar e o que se achou; termo certo do mecanismo | padrão ouro (1.2.0), correções (K29, COR-037/038/039/042) | — | Etapa 3; referência §7 |
| A9 | Prova forte não vira Big Idea | correções (COR-033) | R-PROOF-03 | Etapa 2; referência §5 |
| A10 | Execuções de teste (2 ganchos e uma abertura de lead só com prévias), para julgar pelo resultado | correções (7.5, item 5) | R-BIGIDEA-03, R-LEAD-03, R-LEAD-04 | Etapa 3; referência §9 |
| A11 | Aprovação só com "aprovado"; ajuste pedido muda a mesma Big Idea | correções (K55, COR-041) | — | Etapa 4 |
| A12 | A entrega na forma da seção 1.1 da ficha (Núcleo, Entidades da Ideia, Crenças sobre as entidades, Ângulo, Linha da Ideia) | contrato `big-idea.md`; modelo `modelos/01.1-big-idea` | 026 (`source`, `entities`, `angle`) | `templates/entrega.md`; Etapa 6 |
| A13 | Esquema: `elemento_chave`, `fonte`, `angulo`, `posicionamento`, `aprovado` na forma da 1.1; `mo` aceito no lugar de `mp`; os campos da 1.1.0 continuam aceitos | contrato; 033 | 026, 033 | `schemas/saida.schema.json` |
| A14 | Nome de fornecedor fora do texto (a chave do serviço de tendências) | FUSAO | — | `integracao/dependencias.md` |

## Da 1.2.0 do Mac, o que não entrou

- O exemplo ouro `conceito-case002-linha` (ensina o caminho que o Derick reprovou) e a "ontologia do Derick (00 a 14)" de 25/09.
- O texto falando com o Derick e o número "~60%" (o certo é 29%; a skill não cita número).
- A regra "correlação só em saúde, corpo, comida, remédio" como regra de todos os nichos: virou o teste do nicho (A6).

## Contradição resolvida

A ordem do fluxo de contratos (conceito antes do briefing) contra R-BIGIDEA-02: vale a ontologia. A `briefing-vsl` 2.0.0 já fecha a
Big Idea na operação Lead, depois da tese e da história; esta skill roda entre a Storyline e a Lead.

## Para o Derick decidir

Veja o DIARIO, seção B6 (C1 a C3).

## As decisões do Derick (14/10/2026)

Fonte: `system/releases/derickai-1.0.50/analise/decisoes-respostas-derick.md` (a rodada 2 foi respondida pelo que está validado na ontologia, a pedido do Derick: "responde todas com base no que está validado na ontologia nova").

- **30. Big Idea antes da tese (A):** portão firme: "a big idea vem depois dos mecanismos, da tese e da história; nunca o contrário" (R-BIGIDEA-02). Já era assim (Etapa 0, passo 3: sem tese e história, a skill diz o que falta e oferece fazer antes; a provisória só se o usuário insistir); nada mudou.
- **31. Execuções de teste (A):** ganchos e abertura da lead; o nome chiclete fica na skill dele, com os vetos do 027. Já era assim (Etapa 3); nada mudou.
- **32. Tamanho da rodada (A):** tabela com todas as direções e só 2 ou 3 desenvolvidas. Já era assim (Etapa 3); nada mudou.
- **28 e 29 (avatar):** comunidade e linguagem do público como campos separados e o nome "Assunto em alta" chegam desta skill pela ficha do avatar; a entrega já usa esses nomes (`templates/entrega.md`, "Crenças sobre as entidades"); nada mudou.
