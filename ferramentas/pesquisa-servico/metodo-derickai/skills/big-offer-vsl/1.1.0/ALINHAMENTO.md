# big-offer-vsl 1.1.0 — o que mudou e por quê (14/10/2026)

**Base:** a big-offer-vsl 1.0.0, o padrão ouro escrito num case aprovado (28 e 29/09/2026), que não tinha chegado aos membros. A 1.1.0 é a primeira versão para os membros. O processo (briefing → banco de dores e sonhos → escrita em 15 passos → matemática → passe final), as perguntas ao usuário e a estrutura da Big Offer são os mesmos.
**Fontes da fusão:** o padrão ouro (o processo, os 15 passos, a fronteira, a matemática, os exemplos); a ontologia do método (conceitos 010, 012, 016, 022, 023, 024, 025, 041 a 051, 057, 067; a técnica 013, matriz de benefícios); as correções do copy chief no case (K02, K03, K35, K38, K40 a K42, K45, K47, K49, K52, K54, K55); o guia de estilo do método (G-01 a G-22 e a lista de conferência).

## Arquivos

| Arquivo | O que aconteceu |
| --- | --- |
| `SKILL.md` | Ajustado (itens abaixo) |
| `referencias/estilo-e-checagens.md` | Novo: as checagens antes de mostrar e o resumo do guia de estilo, com teste de sim ou não e alvos medíveis |
| `referencias/explicacao-big-offer-derick.md` | Copiado; tirado um link para um documento interno; passou de obrigatório a "consultar" (peso) |
| `referencias/fascinations-makepeace.md` | Copiado; tirados os caminhos de arquivo locais e o nome do case |
| `contexto-derick/` e a cópia da ontologia de setembro | Não vão: as regras vêm de `app/contexto/…` e a ontologia, de `conceitos/…` e `app/escrita/big-offer` |
| `exemplos-ouro/` e as 3 Big Offers de referência | Não vão: os exemplos vêm do servidor, anonimizados (`app/exemplos/big-offer-vsl/…`); as 3 referências, quando o servidor servir (`…/moldes/…`) |
| `manifest.json` | Novo |

## Ajustes

| # | Era | Ficou | Regra | Efeito no texto, com exemplo |
| --- | --- | --- | --- | --- |
| 1 | Antes: "O processo de 8 passos do Derick" (a explicação tem 9) | Os 9 passos mapeados às 11 partes; o 8 (bônus) e o 9 (garantia) são do Close | R-BIGOFFER-02, R-OFFER-02 (024, 010) | "E garantindo hoje, ainda leva o livro de bônus" não aparece antes do preço |
| 2 | 15 passos sem ligação com as partes da oferta | Cada passo diz a parte que cumpre; o passe confere as 11; o anexo diz onde está cada uma | R-BIGOFFER-04, R-OFFER-04 (024, 010) | A parte mais fraca do corpus, a 8 (comparar com algo que a pessoa já paga), deixa de faltar: "o remédio de todo mês: R$ 2.160 por ano" antes da âncora |
| 3 | "A sensação de Big Offer" | A mesma meta, e a oferta se sustenta sem bônus e sem garantia; o anexo traz a percepção e os 3 critérios | R-OFFER-01, R-OFFER-03, R-CRITERION-01 (010, 046, 049) | O valor vem da âncora, do esforço e do prazo, e não de "ainda leva 6 presentes" |
| 4 | Começo: "o nome dito pela 1ª vez; 'decidi colocar num formato…'" (o exemplo de briefing começava depois da frase do nome) | A frase que apresenta o produto no formato em que vai ser vendido, inclusive a do nome, mesmo fechando o PBU | R-BIGOFFER-01, R-THESIS-02 (024, 022); K02 | "Eu finalmente consegui criar o que eu chamo de [Produto]." abre a Big Offer |
| 5 | Fim: "o preço real + o primeiro CTA colado nele" | O mesmo, e depois da linha do preço só a frase do CTA | R-CLOSE-01, R-CTA-01; K03 | "…menos de 1 real por dia… vai receber um e-mail… clique" sai da Big Offer e vai para o Close |
| 6 | Passo 1 "apresentação + credencial real" | Mais: o nome do produto não é o nome chiclete; daqui em diante, as objeções são as do formato do produto; nada de "X anos" quando o número está nos insumos | 041; K47 | "não é mais um curso de internet"; "[N] anos de profissão" com o número do material |
| 7 | Passo 3 "o que é e como funciona" | A definição "O [Nome] é o primeiro [Formato] que [USP]" | 041, R-UVP-01 (044) | "O [produto] é o primeiro aplicativo que monta o [método] sob medida pra você." |
| 8 | Passo 4 "cada componente → valor" | A matriz: ação → funcional → emocional → na vida; ingrediente que quebra objeção é componente | R-COMPONENT-01, R-OBM-02, 043 | "a fase do sono → dorme a noite inteira → volta a querer ficar perto do marido" |
| 9 | Passos 5 e 8 | Uma frase com o esforço que sobra; a promessa com resultado + prazo + sem esforço, negando 2 soluções comuns | 049, R-BIGPROMISE-01 (045); G-12 | "basta tomar 2 cápsulas pela manhã"; "em 6 semanas, sem dieta e sem academia" |
| 10 | Passos 6 e 7 | Listas de 4 a 9 itens, sem mais de 2 linhas com a mesma abertura; o sonho em cena, e não só o alívio | G-14, K41, K42 (R-FP-02) | Sai a lista de 12 dores com "Se você…" em todas |
| 11 | Passos 10, 12 a 14 | Fascination só do produto e paga; o "quanto vale" termina num número; referência ≠ âncora; nunca o argumento do caridoso | R-FASCINATION-02, R-ANCHOR-01 a 03, R-PRICE-02, R-CLOSE-05; K45 | "Esse é o mínimo que eu posso cobrar por causa dos custos do site" não entra |
| 12 | Passo 15 "condição especial (vagas)" | Dentro da frase do preço; com kits, todos e o porquê do recomendado | R-OPTION-01 (067), R-OFFER-01; K03 | "Kit de 6 (paga 3, leva 6)… porque o tratamento completo é de 6 meses" |
| 13 | Passe "de congruência e checklist" | As checagens e a lista de conferência do estilo, refazer antes de mostrar; piloto; mostrar todas as opções de molde antes de recomendar | K40 a K42, K45, K47, K49, K52, K54, K55; G-01 a G-22 | A Big Offer chega já sem bordão de fecho e sem dor repetida da tese |
| 14 | Entrega `05-big-offer.md` (speaker, texto) | O mesmo texto, no formato da VSL escrita (Metadados, Copy com o título do bloco, Pendências, Próximo passo) e o anexo | contrato "VSL escrita" | A revisão e a montagem leem a Big Offer como os outros blocos |
| 15 | Linguagem do pacote | "O usuário escolhe o molde"; sem nome de cliente, de especialista de terceiros nem de ferramenta; regras de saúde como exemplo, e não como regra | FUSAO, regras comuns | — |

## Contradições do pacote resolvidas pela ontologia

- O exemplo antigo de briefing diz "tudo o que vem depois do preço é Close" e começa a Big Offer depois da frase do nome. Vale: a Big Offer começa na frase do nome e vai até o preço + o 1º CTA de compra (R-BIGOFFER-01, R-THESIS-02). O exemplo está marcado "em revisão" no cabeçalho dele.
- A explicação do processo diz que se pode citar um ingrediente que o produto não tem. Vale R-PRODUCT-02: todo componente prometido existe no produto; o que não está confirmado vai para as Pendências.

## As decisões do Derick (14/10/2026)

Fonte: `system/releases/derickai-1.0.50/analise/decisoes-respostas-derick.md`. Valem acima do que a versão fazia até aqui.

- **14. Nome chiclete depois dos 30% da lead:** "Não é necessário. Geralmente tem, mas não precisa. Se as VSLs principais do nicho não têm, então não precisa." Nem aviso. **Onde:** Não toca a Big Offer (o nome chiclete não é medido nela).
- **15. Outros rótulos da VSL:** "Isso aí a gente tem definido que é prévia do mecanismo da solução." Seguem o loop do tipo solução (`017-lead`, `003-loop`). **Onde:** Não toca a Big Offer.
- **16. Onde começa o Close:** "O close é só depois do primeiro CTA de compra. Se uma VSL analisada tem garantia ou bônus antes do primeiro CTA, o close continua sendo depois do primeiro CTA. Se a VSL não tem CTA, o close vale a partir do primeiro momento em que o preço real (não ancorado) é revelado." **Onde:** A Big Offer termina no 1º CTA de compra (já era assim); nada mudou além da nota do 17.
- **17. Garantia e bônus antes do CTA:** "A gente nunca escreve VSL com garantia ou bônus antes, a menos que o usuário peça. Mas a VSL analisada pode ter antes, porque nem todo mundo escreve seguindo as nossas regras." **Onde:** `SKILL.md`, seção 1: nada de garantia, bônus ou CTA de compra antes do preço e do 1º CTA, a menos que o usuário peça.
- **18. "Decidi colocar num formato que qualquer pessoa possa acessar…" (A):** fica no PBU; a Big Offer começa na apresentação do produto, em geral no nome. Desfaz o que a 1.1.0 tinha feito a partir da K02/K03. **Onde:** `SKILL.md`, seção 1 (a frase saiu do começo da Big Offer e virou regra de PBU) e passo 1 do processo; `referencias/estilo-e-checagens.md`, K02. A linha 4 da tabela "Ajustes" acima fica desfeita nesse ponto.
- **19. Ingrediente que não está no produto:** "Depende. Pergunta pro usuário: se tem liberdade pra propor os ingredientes, ou se quer seguir fixo." Com liberdade, pode propor (vai para as Pendências); sem, só o que o produto tem. **Onde:** `SKILL.md`, Recursos (a explicação do Derick): a skill pergunta antes de citar ingrediente que o produto não tem. Ajusta a 2ª "contradição resolvida" acima.
- **21. Credencial dita na lead (B):** "Entra na storyline apenas, mas não é background story." Na storyline, como `Apresentação (no Lead)`. **Onde:** Não toca a Big Offer.
- **22. Marcas do ACTIVE (A):** "Não é pra ser obrigatório. É pra ter quando se encaixa." **Onde:** `referencias/estilo-e-checagens.md`, "Três regras antigas": as marcas entram só quando se encaixam.
- **24. Listas na lead:** "Do meu jeito." Listas curtas e variadas (4 a 9 itens, G-14). **Onde:** `referencias/estilo-e-checagens.md` (G-14, já era assim; confirmado).
- **27. Título do bloco de perguntas (A):** sempre "Q&A", com a forma Samurai no anexo. **Onde:** Não toca a Big Offer.
- **40. Frase inteira (item 23, rodada 2):** frase inteira e ligada, que se lê num fôlego (G-03). **Onde:** `referencias/estilo-e-checagens.md` (G-03).
