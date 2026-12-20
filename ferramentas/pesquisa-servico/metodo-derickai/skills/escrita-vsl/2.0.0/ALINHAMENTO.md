# escrita-vsl 2.0.0: o que mudou da 1.2.0 e por quê

Base: `client/skills/escrita-vsl/1.2.0` (a versão dos membros). Pedido de 14/10/2026: a escrita lê o briefing na forma da ficha da
VSL (a ficha-briefing). As regras de escrita da 1.2.0 que não dependem da forma do briefing ficaram: a batida mental, o encadeamento, a
linguagem concreta, a oralidade, a paragrafação, a costura entre blocos, a execução por bloco, os fatos e a persistência.

## O que mudou

| Na 1.2.0 | Na 2.0.0 | Por quê |
| --- | --- | --- |
| "briefing aprovado do bloco" | a seção do bloco na ficha-briefing, a Diretriz de escrita e as fontes citadas (peça `app/escrita/como-ler-o-briefing`) | a forma nova do briefing |
| o Writing Packet montado do briefing livre | o pacote montado dos campos da ficha-briefing (tabela em `como-ler-o-briefing`) | idem |
| paragrafação | a mesma, e o formato de copy explícito: uma frase por linha, linha em branco, reticências, "… " na continuação, títulos de bloco e falas como nas VSLs do repertório | a VSL escrita pode ser dissecada e comparada com o briefing |
| as regras de estilo do método | as mesmas, mais as regras de escrita E01 a E25 (peça `app/briefing/diretriz-de-escrita`) | as lições das reescritas às cegas (10 a 13/10/2026) |
| "conceito principal" | a Big Idea; na lead e nos anúncios, "executa a Big Idea / ideia própria / nenhuma" | `026-big-idea` R-BIGIDEA-01 a 04 |
| Big Offer "até o primeiro CTA" | as 11 partes que o briefing decidiu, até o preço real com o primeiro CTA de compra colado nele (peça `app/escrita/big-offer`) | `024-big-offer` R-BIGOFFER-01 a 04 |
| Close "depois do primeiro CTA" | os elementos das 5 funções, na ordem da diretriz (peça `app/escrita/close`) | `025-close` R-CLOSE-01 a 06 |
| 11.4: "Preço só entra depois da lógica… quando essa é a ordem do briefing" | o preço só depois da âncora, com o porquê de ser tão baixo | `047-price` R-PRICE-01 e 02 |
| calibração: "MF: uma única função" | o MF pode ter várias ações em sequência, uma por elo | `034` R-FUNCTIONMECHANISM-01 e 02 |
| `schemas/saida.schema.json` | sem esquema: a entrega é documento | contrato da 1.0.50, 5.4 |

## O que entrou da 1.2.1 (o padrão ouro), adaptado ao membro

| Na 1.2.1 | Na 2.0.0 |
| --- | --- |
| Antes: "0. Correções do Derick", com `contexto-derick/` lido inteiro | "0. Correções do método", falando com o membro; o conteúdo vem do servidor (`app/contexto/regras-derick`, `checklist-entrega`, `guia-de-estilo-derick`, `fronteiras-de-bloco`; o banco de dores e sonhos na Lead, na Big Offer e no Close) |
| o guia de estilo obrigatório | o mesmo (`app/contexto/guia-de-estilo-derick`) |
| Lead, Big Offer e Close pelas skills dedicadas | o mesmo, quando `lead-vsl`, `big-offer-vsl` e `close-vsl` estão no catálogo; sem elas, a seção 8 e as peças `app/escrita/big-offer` e `close` |
| fatos do especialista com fonte, nunca "X anos" | o mesmo; sem fonte, é pendência |
| `exemplos-ouro/` na pasta | anonimizados no servidor (`app/exemplos/escrita-vsl/…`), pedidos só no bloco, como "exemplo em revisão"; o do PBU deixa o nome do produto no PBU, e vale a ontologia (R-THESIS-02: o nome dito pela 1ª vez já é Big Offer) |
| `contexto-derick/ontologia-derick.md` | não entra: os conceitos da ontologia atual, pedidos por bloco |

## Rodada B2 (fusão, 14/10/2026)

- **O estilo:** o guia medido (`app/escrita/guia-de-estilo`, G-01 a G-22, com a lista de conferência) substitui o guia de estilo antigo
  como peça obrigatória. Onde as peças antigas contradizem os pares, vale o guia: "frases curtas" → frase inteira, com sujeito e verbo,
  ligada à de cima (12 a 16 palavras em média em história e tese); as marcas de uma tese de referência ("Resumindo?", "Simples assim!")
  não são lista (no máximo uma por bloco, onde trabalha); as listas longas da lead → de 4 a 9 itens.
- **Peso:** a leitura obrigatória caiu de ~100 KB para ~30 KB (o SKILL.md, o modelo da entrega, `como-ler-o-briefing` e o guia). As regras
  E01 a E25 (`app/escrita/regras-de-escrita`) são pedidas quando o bloco adapta uma fonte (as três mais firmes ficam escritas no SKILL.md);
  `referencias/metodo-completo.md` e a calibração passaram a consulta.
- **As checagens do caso de referência** entraram na seção 6 do SKILL.md: a mini-cena, a pesquisa com quando e quem, a novidade preparada,
  as dores que o público vive, a mesma expressão de abertura em no máximo 2 linhas, o banco de dores, o sonho em cena, o "lembra que…"
  com referente, os loops pagos, a lead sem o que a tese guarda, o "[X]" procurado nos insumos, os preços iguais.
- **O número das correções:** "cerca de 60%" virou 29% (47% contando o que já tinha sido dito na conversa).
- `referencias/calibracao-canonica.md` ("Decisão do método"; a base oportunidade) e `referencias/metodo-completo.md` ("Paragrafação").

## As decisões do Derick (14/10/2026)

Fonte: `system/releases/derickai-1.0.50/analise/decisoes-respostas-derick.md`. Valem acima do que a versão fazia até aqui.

- **14. Nome chiclete depois dos 30% da lead:** "Não é necessário. Geralmente tem, mas não precisa. Se as VSLs principais do nicho não têm, então não precisa." Nem aviso. **Onde:** idem.
- **15. Outros rótulos da VSL:** "Isso aí a gente tem definido que é prévia do mecanismo da solução." Seguem o loop do tipo solução (`017-lead`, `003-loop`). **Onde:** `SKILL.md`, seção 4 ("Como a VSL chama o mecanismo").
- **16. Onde começa o Close:** "O close é só depois do primeiro CTA de compra. Se uma VSL analisada tem garantia ou bônus antes do primeiro CTA, o close continua sendo depois do primeiro CTA. Se a VSL não tem CTA, o close vale a partir do primeiro momento em que o preço real (não ancorado) é revelado." **Onde:** `SKILL.md`, seção 6 (checagem).
- **17. Garantia e bônus antes do CTA:** "A gente nunca escreve VSL com garantia ou bônus antes, a menos que o usuário peça. Mas a VSL analisada pode ter antes, porque nem todo mundo escreve seguindo as nossas regras." **Onde:** `SKILL.md`, seções 4 e 6; peça `app/escrita/regras-de-escrita` (E26).
- **18. "Decidi colocar num formato que qualquer pessoa possa acessar…" (A):** fica no PBU; a Big Offer começa na apresentação do produto, em geral no nome. Desfaz o que a 1.1.0 tinha feito a partir da K02/K03. **Onde:** `SKILL.md`, seção 4 (o exemplo do PBU); peça `app/escrita/big-offer` (fronteiras).
- **19. Ingrediente que não está no produto:** "Depende. Pergunta pro usuário: se tem liberdade pra propor os ingredientes, ou se quer seguir fixo." Com liberdade, pode propor (vai para as Pendências); sem, só o que o produto tem. **Onde:** `SKILL.md`, seção 4; peças `app/escrita/regras-de-escrita` (E27) e `app/escrita/big-offer` (parte 3).
- **22. Marcas do ACTIVE (A):** "Não é pra ser obrigatório. É pra ter quando se encaixa." **Onde:** `SKILL.md`, seção 4; `app/escrita/regras-de-escrita` (E28).
- **24. Listas na lead:** "Do meu jeito." Listas curtas e variadas (4 a 9 itens, G-14). **Onde:** idem.
- **27. Título do bloco de perguntas (A):** sempre "Q&A", com a forma Samurai no anexo. **Onde:** `SKILL.md`, seção 4; `app/escrita/close`.
- **40. Frase inteira (item 23, rodada 2):** frase inteira e ligada, que se lê num fôlego (G-03). **Onde:** `SKILL.md`, seção 4; `app/escrita/regras-de-escrita` (E28).
