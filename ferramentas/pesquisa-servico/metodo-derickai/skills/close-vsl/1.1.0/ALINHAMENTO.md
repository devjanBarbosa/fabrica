# close-vsl 1.1.0 — o que mudou e por quê (14/10/2026)

**Base:** a close-vsl 1.0.0, o padrão ouro escrito num case aprovado (28 e 29/09/2026; "ficou excelente"), que não tinha chegado aos membros. A 1.1.0 é a primeira versão para os membros. A sequência (antes: "12 blocos"), os movimentos aprovados, as perguntas ao usuário e a entrega são os mesmos.
**Fontes da fusão:** o padrão ouro (a sequência, os moldes, a matemática, o passe de congruência); a ontologia do método (conceitos 013 a 016, 025, 047, 049 a 056, 067; técnicas 015 retirada de bônus, 016 downsell do close, 017 Samurai Q&A); as correções do copy chief (K03, K10, K35, K38 a K42, K45, K47, K49, K52, K54, K55); o guia de estilo do método.

## Arquivos

| Arquivo | O que aconteceu |
| --- | --- |
| `SKILL.md` | Ajustado (itens abaixo) |
| `referencias/sequencia-e-moldes-do-close.md` | Ajustada: a função de cada bloco, dois nomes de bloco, a garantia, o Q&A, as regras de cada elemento; os moldes de terceiros viram "Referência A, C, D", "molde das duas escolhas", "molde da garantia tripla" |
| `referencias/estilo-e-checagens.md` | Novo: as checagens antes de mostrar e o resumo do guia de estilo |
| `contexto-derick/`, a cópia da ontologia de setembro, `exemplos-ouro/` e `referencias/moldes/` | Não vão: as regras vêm de `app/contexto/…`; a ontologia, de `conceitos/…` e `app/escrita/close`; os exemplos, do servidor, anonimizados (`app/exemplos/close-vsl/…`); os moldes, quando o servidor servir (`…/moldes/…`), ou do repertório do usuário |
| `manifest.json` | Novo |

## Ajustes

| # | Era | Ficou | Regra | Efeito no texto, com exemplo |
| --- | --- | --- | --- | --- |
| 1 | Antes: "A sequência de 12 blocos" sem as funções | Cada bloco diz a que função serve (F1 a F5); a seção 2 da skill exige as cinco; os 12 blocos e a ordem ficam | 025 (definição; R-CLOSE-06: a ordem é da skill) | F1: 1 e 4; F2: 2; F3: 5 e 6; F4: 7; F5: 3, 8 a 12. Nenhuma fica de fora |
| 2 | Bloco 2 "Justificativa do preço" | "Reforço do preço" (o nome antigo entre parênteses) | 025 (`price_reinforcement`); a justificativa é da âncora, na Big Offer | O bloco é "menos de 1 real por dia… menos que a caixa do remédio", e não um novo reason why |
| 3 | Bloco 3 "Urgência" ("depois das 150 vagas, sobe") | "Escassez", com número e motivo | 051 (distinct_from urgency), R-SCARCITY-01 e 02 | "150 vagas, porque o aplicativo precisa de mais servidor e mais equipe" |
| 4 | Bloco 5, bônus: nome, valor, promessa, detalhe | Mais: função, consumo fácil, origem no que o mercado já compra, soma maior que o produto | R-BONUS-01 a 05 (014) | Sai "100 horas de gravação das mentorias"; entra "uma aula de 15 minutos, direto ao ponto" |
| 5 | Bloco 6, empilhamento | O produto entra pelo valor da âncora | R-STACK-01 a 03 (015) | "[Produto]: R$ 597" (a âncora), e não "R$ 297" (o preço) |
| 6 | Bloco 7, garantia escalonada | Mais: os dois caminhos e um CTA de compra no fim; prazo total longo | R-GUAR-01 e 02 (013), R-CTA-02 | "ou dá certo, ou eu devolvo cada centavo… o risco é todo meu. Clique no botão…" |
| 7 | Bloco 9, urgência | Com o motivo dito na copy | R-URGENCY-01 (052) | "O preço vai subir assim que as vagas forem preenchidas, porque…" |
| 8 | Bloco 11: "a última pergunta é a objeção mais pesada e retoma a garantia" | Saiu; a ordem segue o tema dos bônus que saem | a regra saiu do método em 08/10/2026 (056); R-BW-01 | A 5ª pergunta não precisa ser "e se não funcionar comigo?" |
| 9 | Título `# 08. Samurai Q&A` (ou `Q&A`) | `Q&A` sempre; a forma (tradicional, Samurai, misto) vai no anexo | 056, R-SQA-01; K10 | `# **08\. Q\&A**` |
| 10 | "Respostas mais longas que as da referência (10–13 linhas)" | Do tamanho das respostas do molde escolhido | K39 | O Q&A não infla quando o molde tem respostas curtas |
| 11 | Passe de congruência | Mais: as 5 funções; o CTA depois de cada argumento; motivo de toda escassez e urgência; os benefícios dos anúncios reencontrados; nada de caridoso; as checagens e o estilo | R-CTA-02, R-CLOSE-04, R-CLOSE-05; K35, K38 a K42, K45, K47, K49 | A garantia não repete as dores da Big Offer |
| 12 | Elemento opcional não previsto | Presente surpresa, só quando o briefing pedir | 050, R-GIFT-01 e 02 | "Não é um livro… não é um curso…" |
| 13 | Recursos com a pasta `referencias/moldes/` entre crases | Os moldes listados um a um (e hoje fora do pacote) | — (a conferência de recursos do app leria a pasta como arquivo e falharia) | — |
| 14 | Entrega `06-close.md` | O mesmo texto, no formato da VSL escrita (Metadados, Copy, Pendências, Próximo passo) e o anexo, com o efeito na oferta | contrato "VSL escrita"; 025 (`offer_effect`) | A revisão e a montagem leem o Close como os outros blocos |
| 15 | Linguagem do pacote | "O usuário escolhe o molde"; nenhum nome de cliente, de especialista de terceiros, de empresa ou de plataforma | FUSAO, regras comuns | "na [plataforma de pagamento]" |

## Contradições do pacote resolvidas pela ontologia

- O exemplo de briefing tem trechos antigos (por exemplo, "5 presentes"); o exemplo aprovado tem 6. Vale o exemplo aprovado.
- O molde da retirada de bônus, nas regras de setembro, manda a última pergunta ser a mais pesada; a regra saiu do método (item 8).

## As decisões do Derick (14/10/2026)

Fonte: `system/releases/derickai-1.0.50/analise/decisoes-respostas-derick.md`. Valem acima do que a versão fazia até aqui.

- **14. Nome chiclete depois dos 30% da lead:** "Não é necessário. Geralmente tem, mas não precisa. Se as VSLs principais do nicho não têm, então não precisa." Nem aviso. **Onde:** Não toca o Close.
- **15. Outros rótulos da VSL:** "Isso aí a gente tem definido que é prévia do mecanismo da solução." Seguem o loop do tipo solução (`017-lead`, `003-loop`). **Onde:** Não toca o Close.
- **16. Onde começa o Close:** "O close é só depois do primeiro CTA de compra. Se uma VSL analisada tem garantia ou bônus antes do primeiro CTA, o close continua sendo depois do primeiro CTA. Se a VSL não tem CTA, o close vale a partir do primeiro momento em que o preço real (não ancorado) é revelado." **Onde:** `SKILL.md`, seção 1; `referencias/estilo-e-checagens.md`, K03: a fronteira é sempre o 1º CTA de compra; sem CTA, o 1º preço real.
- **17. Garantia e bônus antes do CTA:** "A gente nunca escreve VSL com garantia ou bônus antes, a menos que o usuário peça. Mas a VSL analisada pode ter antes, porque nem todo mundo escreve seguindo as nossas regras." **Onde:** `SKILL.md`, seção 1; K03: na escrita, garantia e bônus só depois do 1º CTA, salvo pedido do usuário.
- **18. "Decidi colocar num formato que qualquer pessoa possa acessar…" (A):** fica no PBU; a Big Offer começa na apresentação do produto, em geral no nome. Desfaz o que a 1.1.0 tinha feito a partir da K02/K03. **Onde:** Não toca o Close.
- **19. Ingrediente que não está no produto:** "Depende. Pergunta pro usuário: se tem liberdade pra propor os ingredientes, ou se quer seguir fixo." Com liberdade, pode propor (vai para as Pendências); sem, só o que o produto tem. **Onde:** Não toca o Close (os bônus são do material, já na regra de "detalhes de bônus que precisam existir").
- **21. Credencial dita na lead (B):** "Entra na storyline apenas, mas não é background story." Na storyline, como `Apresentação (no Lead)`. **Onde:** Não toca o Close.
- **22. Marcas do ACTIVE (A):** "Não é pra ser obrigatório. É pra ter quando se encaixa." **Onde:** `referencias/estilo-e-checagens.md`, "Três regras antigas".
- **24. Listas na lead:** "Do meu jeito." Listas curtas e variadas (4 a 9 itens, G-14). **Onde:** idem (G-14).
- **27. Título do bloco de perguntas (A):** sempre "Q&A", com a forma Samurai no anexo. **Onde:** `SKILL.md`, seção 1 e Entrega (já era assim, K10); confirmado.
- **40. Frase inteira (item 23, rodada 2):** frase inteira e ligada, que se lê num fôlego (G-03). **Onde:** `referencias/estilo-e-checagens.md` (G-03).
