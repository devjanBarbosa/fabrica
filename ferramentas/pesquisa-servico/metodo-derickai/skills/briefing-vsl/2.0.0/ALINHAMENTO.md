# briefing-vsl 2.0.0: o que mudou da 1.2.0 e por quê

Base: `client/skills/briefing-vsl/1.2.0` (a versão dos membros). Pedido de 14/10/2026: o briefing passa a ser entregue na forma da
ficha da VSL; a execução (as perguntas, a ordem canônica, as entradas, as regras de informação faltante, as alternativas, as fronteiras
e a modelagem de lead) continua a mesma. O que contrariava a ontologia foi ajustado com a mesma lógica; cada ajuste aponta a regra.

## A forma da entrega

| Antes (1.2.0) | Agora (2.0.0) |
| --- | --- |
| `templates/entrega.md` (envelope comum + campos por operação) | a ficha-briefing, servida pelo método (`app/briefing/ficha-briefing`): as seções e os rótulos da ficha da VSL, cada decisão com a Fonte, e a Diretriz de escrita (`app/briefing/diretriz-de-escrita`) no fim de cada seção de bloco |
| `schemas/saida.schema.json` | sem esquema: a entrega é documento (contrato da 1.0.50, 5.4) |
| o SKILL.md com os campos de cada operação | o SKILL.md com os passos e as regras; os campos ficam na ficha-briefing |

O mapa campo a campo (envelope e campos da 1.2.0 → seção da ficha-briefing) está no `docs/release-1.0.50/DIARIO.md`, seção K2.

## Os ajustes à ontologia

| # | Na 1.2.0 | Na 2.0.0 | Regra |
| --- | --- | --- | --- |
| 1 | "tipo de Marketing Thesis" (entradas) e "tipo de Thesis herdado: Causa Raiz / Nova Oportunidade / Causa Raiz + Solução Superior / Nova Oportunidade + Solução Superior" (6.1) | a **Base do mecanismo** na 3.1: problema (Mecanismo do Problema) ou oportunidade (Mecanismo da Oportunidade, no lugar do MP); a "solução superior" vira as `Vantagens sobre as soluções comuns/dominantes` do MS; a construção da ficha de mecanismo fica registrada ("Na ficha de mecanismo: …"). A lógica é a mesma: resolução pede a base problema; a oportunidade aparece sobretudo na realização; a superioridade é complemento, nunca tese isolada | `009-unique-mechanism` R-MECHANISM-01; `033-opportunity-mechanism` (definição, R-OPPORTUNITYMECHANISM-03); `035-solution-mechanism` (propriedade `advantages`) |
| 2 | "o MS defendido é a solução/oportunidade adequada para exercê-lo" (6.1, Função) | o MS é a **única** forma de realizar o MF; a oportunidade fica no lugar do MP, e não do MS | `022-marketing-thesis` R-THESIS-05; `035` R-SOLUTIONMECHANISM-04; R-MECHANISM-01 |
| 3 | "conceito principal aprovado" (entradas); na Lead e nos Ads, "conceito: principal da VSL / próprio / nenhum" | a **Big Idea** (elemento-chave + ângulo = posicionamento; o que a etapa de conceito entrega como "conceito principal"); na Lead e nos Ads, "ligação com a Big Idea: executa a Big Idea / ideia própria / nenhuma"; a Big Idea fecha na operação Lead | `026-big-idea` R-BIGIDEA-01 a 04 |
| 4 | "Nome chiclete é nome curioso atribuído ao mecanismo do problema ou da solução" (6.8) | batiza só o MP, o MS ou o mecanismo da oportunidade, ou uma parte deles; nunca a função, o acontecimento da oportunidade, um sintoma ou o produto; na ficha-briefing, só no Nome da 3.1 e no Loop Principal da 1.1, nunca na Conclusão Inevitável | `027-sticky-name` definição (linha 10) e R-STICKYNAME-01 (linha 80); `034` R-FUNCTIONMECHANISM-03; `modelos/conclusao-inevitavel` regra 1 |
| 5 | "um MF central" e, na calibração, "MF: uma única função" | um MF central, que pode ter várias ações em sequência quando a causa é sequencial (uma ação por elo, a ordem justificada) | `034` R-FUNCTIONMECHANISM-01 e 02; `032` R-PROBLEMMECHANISM-04 e 05 |
| 6 | Big Offer: "produto/nome/posicionamento; para quem; entregáveis; benefícios; diferenciais; provas; valor; ancoragem; preço; opções; primeiro CTA" | as **11 partes** da oferta (e o Produto), até o preço real **com o primeiro CTA de compra**; bônus e garantia nunca antes do preço; o preço só depois da âncora (R-PRICE-01); CTA depois da ancoragem; a oferta se sustenta sem bônus e sem garantia. Os itens antigos cabem todos nas 11 partes | `024-big-offer` R-BIGOFFER-01 a 04; peça `app/escrita/big-offer` |
| 7 | Close: "garantia; objeções finais; bônus; razão para agir; urgência; redução de risco; custo da inação; future pacing; dois caminhos; argumentos finais; CTAs; FAQ" | as **5 funções** (tirar a fricção da compra, encolher o preço, aumentar o valor, tirar o risco, empurrar a decisão); começa depois do preço e do 1º CTA de compra; o custo da inação vira duas escolhas e future pacing negativo; o FAQ vira a 5.2 (Q&A); cobre os benefícios dos anúncios; sem "argumento do caridoso" | `025-close` R-CLOSE-01 a 06; `056-qa`; peça `app/escrita/close` |
| 8 | PBU: "termina na véspera da apresentação comercial" | o mesmo, explícito: o nome do produto dito pela primeira vez já é Big Offer; sem preço e sem bônus; a missão é ajudar, nunca o lucro | `022` R-THESIS-02; `023` R-PBU-01 a 03 |
| 9 | Discovery: "o que começou a investigar…" | o mesmo, com a fronteira: a discovery envolve o herói ou o narrador; descoberta só de terceiros é argumento da tese | `021` R-DISC-04 |
| 10 | "premissas de partida" e "conclusão inevitável" | a Conclusão Inevitável na forma fixa (Desejo Primário, Desejo Necessário = núcleo do MF, Premissa 1, Premissa 2 de unicidade com o núcleo do MS, Conclusão), o desejo primário nas palavras do nicho | `modelos/conclusao-inevitavel`; `022` R-THESIS-05 e 07 |
| 11 | provas e afirmações na lead | fora da tese, o que a copy declara é declaração, e não afirmação | `001-claim` R-CLAIM-07; `064-statement` |

## O que entrou da 1.2.1 (o padrão ouro), adaptado ao membro

| Na 1.2.1 | Na 2.0.0 |
| --- | --- |
| Antes: "0. Correções do Derick", com a leitura inteira de `contexto-derick/` | "0. Correções do método": as mesmas quatro regras e as correções da skill, falando com o membro ("decisão explícita do usuário > o método > a skill"); o conteúdo vem do servidor (`app/contexto/regras-derick`, `checklist-entrega`, `fronteiras-de-bloco`, `banco-de-dores-e-sonhos`) |
| `contexto-derick/ontologia-derick.md` (25/09) | não entra: no lugar, os conceitos da ontologia atual (`conceitos/…`) e os modelos (`modelos/…`), pedidos por operação |
| "Todo briefing cita o molde que o Derick escolheu… Sem molde, pergunte qual." | o molde que o usuário escolheu, com o trecho (`Modelo:`) e o que muda (a tabela Modelagem da diretriz); sem molde, pergunte qual |
| Big Offer, Close e Leads com o banco de dores e sonhos e as skills dedicadas | o mesmo: o banco antes desses blocos; `big-offer-vsl`, `close-vsl` e `lead-vsl` quando estão no catálogo |
| matemática coerente; storyline até o PBU; fronteiras de bloco | o mesmo, com as regras da ontologia (R-CLOSE-03, R-BIGOFFER-01, R-CLOSE-01) |
| `exemplos-ouro/brief-*-case002.md` na pasta | anonimizados no servidor (`app/exemplos/briefing-vsl/…`), pedidos só no bloco; tratados como "exemplo em revisão", com as contradições à ontologia apontadas no SKILL.md (a Big Offer vai até o preço **com** o 1º CTA de compra; a Premissa 2 sem o nome chiclete) |
| Antes: passar ontologia, regras e exemplos "para todo subagente, modelo externo e para o Jev" | "passe as mesmas peças a todo subagente" (sem ferramenta que o membro não tem) |

## Peso

A 1.2.1 lia cerca de 250 KB a cada execução (a ontologia de 25/09, as regras, os exemplos). A 2.0.0 lê sempre o SKILL.md, a calibração,
o alinhamento, a ficha-briefing, a diretriz e as peças de contexto (regras, checklist, fronteiras), e pede o resto por operação. Os
conceitos e os exemplos são pedidos quando a decisão depende deles. `referencias/metodo-completo.md` passou a consulta.

## O que não mudou

As perguntas, a ordem canônica (tese primeiro; lead, anúncios e micro-lead por último), as entradas, a regra de informação faltante,
o Product Snapshot, as alternativas (nenhuma na tese; 2 ou 3 na storyline e no PBU), as fronteiras, a modelagem de lead, o princípio e
a ordem de decisão dos anúncios, a regra preferencial da micro-lead, o consolidado sem decisão nova, os portões e a persistência.
`referencias/fascinations.md` é a mesma; `referencias/calibracao-canonica.md` e `referencias/metodo-completo.md` têm só os ajustes 3 e 5.

## Rodada B2 (fusão, 14/10/2026)

- **Peso:** a leitura obrigatória caiu de ~125 KB para ~24 KB (o SKILL.md, a `app/briefing/ficha-briefing` só com as regras gerais e a
  `app/briefing/diretriz-de-escrita`). A forma de cada seção, o que a operação decide e as checagens foram para peças de seção
  (`app/briefing/secao-01` a `secao-06-07`), pedidas só na operação; o `regras-derick` é pedido por parte (`~2` na tese, na Big Offer e no
  close; `~3` na storyline, na lead e no close); os conceitos e os exemplos, quando a decisão depende deles. As referências locais
  passaram a consulta.
- **As checagens do caso de referência** entraram nas peças de seção, com o exemplo errado e o certo: fronteiras (o bloco não volta; onde
  começam o PBU e a Big Offer; o close depois do preço e do 1º CTA de compra), a forma fixa das premissas, os A# com afirmação, objetivo e
  justificativa, a tese no ponto de contato, a novidade preparada pelo que a pessoa já reconhece, a pesquisa com quando e quem, a
  solução feita em casa, a storyline só com as histórias, o fato do especialista com fonte, a lead sem o que a tese guarda, os loops
  pagos, o contraste como paradoxo da própria VSL, o banco de dores, o sonho em cena, os preços iguais, "parcialmente aprovado não é
  aprovado", a revisão que só acrescenta, todas as opções antes da recomendação. A checagem "a IA não decide o que a VSL diz" foi
  retirada pelo Derick e não entrou. A da superestrutura entrou refinada: é a entidade que o público **deste nicho** liga ao problema,
  ao desejo ou à solução.
- **O checklist do contexto** (que manda conferir com ferramentas que o membro não tem) foi trocado pela conferência da seção 8 do
  SKILL.md, feita pelo próprio modelo, item por item.
- **O número das correções:** "cerca de 60%" virou 29% das mensagens (47% contando o que já tinha sido dito na conversa).
- **O pacote da tese** (`app/briefing/pacote-da-tese`): os rótulos que a `escrita-marketing-thesis` 1.1.0 confere, apontando para os
  campos da ficha-briefing (ponto de quebra Q10).
- `referencias/calibracao-canonica.md`: "Decisão do Derick" → "Decisão do método"; "Nova Oportunidade" como tipo de tese → a base
  oportunidade (R-MECHANISM-01).

## As decisões do Derick (14/10/2026)

Fonte: `system/releases/derickai-1.0.50/analise/decisoes-respostas-derick.md`. Valem acima do que a versão fazia até aqui.

- **14. Nome chiclete depois dos 30% da lead:** "Não é necessário. Geralmente tem, mas não precisa. Se as VSLs principais do nicho não têm, então não precisa." Nem aviso. **Onde:** `SKILL.md`, seção 5.
- **15. Outros rótulos da VSL:** "Isso aí a gente tem definido que é prévia do mecanismo da solução." Seguem o loop do tipo solução (`017-lead`, `003-loop`). **Onde:** `SKILL.md`, seção 5.
- **16. Onde começa o Close:** "O close é só depois do primeiro CTA de compra. Se uma VSL analisada tem garantia ou bônus antes do primeiro CTA, o close continua sendo depois do primeiro CTA. Se a VSL não tem CTA, o close vale a partir do primeiro momento em que o preço real (não ancorado) é revelado." **Onde:** `SKILL.md`, seções 5 e 8; peças `app/briefing/secao-05` (checagens).
- **17. Garantia e bônus antes do CTA:** "A gente nunca escreve VSL com garantia ou bônus antes, a menos que o usuário peça. Mas a VSL analisada pode ter antes, porque nem todo mundo escreve seguindo as nossas regras." **Onde:** `SKILL.md`, seções 5 e 8; `referencias/metodo-completo.md` (Close); `app/briefing/secao-04` e `secao-05`.
- **18. "Decidi colocar num formato que qualquer pessoa possa acessar…" (A):** fica no PBU; a Big Offer começa na apresentação do produto, em geral no nome. Desfaz o que a 1.1.0 tinha feito a partir da K02/K03. **Onde:** `SKILL.md`, seção 5; `app/briefing/secao-04` (checagem de onde começa a Big Offer).
- **19. Ingrediente que não está no produto:** "Depende. Pergunta pro usuário: se tem liberdade pra propor os ingredientes, ou se quer seguir fixo." Com liberdade, pode propor (vai para as Pendências); sem, só o que o produto tem. **Onde:** `SKILL.md`, seção 5; `app/briefing/secao-04` (Product Snapshot).
- **21. Credencial dita na lead (B):** "Entra na storyline apenas, mas não é background story." Na storyline, como `Apresentação (no Lead)`. **Onde:** `app/briefing/secao-02` (checagem da storyline).
- **22. Marcas do ACTIVE (A):** "Não é pra ser obrigatório. É pra ter quando se encaixa." **Onde:** `SKILL.md`, seção 5.
- **24. Listas na lead:** "Do meu jeito." Listas curtas e variadas (4 a 9 itens, G-14). **Onde:** `SKILL.md`, seção 5.
- **27. Título do bloco de perguntas (A):** sempre "Q&A", com a forma Samurai no anexo. **Onde:** `app/briefing/secao-05`.
- **40. Frase inteira (item 23, rodada 2):** frase inteira e ligada, que se lê num fôlego (G-03). **Onde:** `SKILL.md`, seção 5.
