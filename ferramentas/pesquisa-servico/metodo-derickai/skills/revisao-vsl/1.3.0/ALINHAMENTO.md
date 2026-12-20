# revisao-vsl 1.3.0: o que mudou da 1.2.0

**Base:** a 1.2.0 que os membros receberam. As 11 passagens, a severidade, o portão ("revisar não é reescrever"), a saída e o esquema
continuam; o esquema só ganhou campos opcionais.
**Do padrão ouro (1.2.1):** o passe de congruência de 11 itens, reescrito: o "classificador externo confere item a item e o modelo valida" virou "o
próprio modelo confere item a item, com o trecho", e a conferência por código dá a evidência. Não entraram: a pasta de contexto (a
ontologia de 25/09 e as regras lidas inteiras), o classificador externo e o "~60%" (o certo é 29%, ou 47% contando o que já tinha sido dito).
**Fontes:** `correcoes-case002.md` (K03, K35 a K47 e K49; a K48 foi retirada e não entrou), `guia-de-estilo-para-skills.md` (G-01 a
G-22 e os alvos medidos), a ontologia atual e os pontos de quebra (Q09).

| # | O que mudou (onde) | Por quê (regra) | Efeito esperado |
| --- | --- | --- | --- |
| A1 | Passe de congruência obrigatório em todo bloco e na VSL montada (`passe-de-congruencia.md`; SKILL seção 0, Etapa 1, seção 7 item 11, saída, checklist; `templates/entrega.md`) | R-LOOP-01, R-LOOP-02, R-LEAD-03 a 05, R-THESIS-04, R-STICKYNAME-09, R-CLOSE-03, R-BIGOFFER-01, R-CLOSE-01; K43 a K45, K49 | O loop "dois ajustes antes de ir ao banheiro", que saiu sem pagamento na VSL final do caso, vira blocker |
| A2 | Item 10 do passe ("número com fonte") lido como **origem no briefing**, e não como verdade | R-THESIS-10 (não julgar se o fato é verdadeiro ou tem fonte); contrato `vsl-escrita`, regra 1 (a escrita não cria fato novo); o ouro dizia "fatos e números reais com fonte no anexo" | O fato inventado pela escrita vira `VALIDAR`, sem corte e sem ressalva |
| A3 | Anáfora: até 2 linhas seguidas com a mesma abertura (K41 e o passe); conectivos e itens de lista anunciada, até 4 (guia G-14) | K41; guia G-14 | Pega "Até que… ×3"; não pega a lista "O protocolo… O bônus 1… O bônus 2…" (a decisão entre 2 e 4 fica com o dono do método) |
| A4 | Estilo medível (`referencias/estilo-medivel.md`): as 22 regras com teste de sim ou não e os alvos (12 a 16 palavras por frase, até 7% de linhas curtas, até 1 bordão por bloco, nome chiclete até 2 por mil palavras…) | guia de estilo 1.0 (75 pares medidos); R-STICKYNAME-09 | A revisão mede, em vez de "parece picado" |
| A5 | Conferência por código de referência (`scripts/conferir_congruencia.py`) e `medir_escrita` como ferramenta opcional | FUSAO 4 (as checagens de código viram verificação em ferramenta ou script) | Loops listados, somas, bônus, "lembra que", anáfora e nome chiclete por mil palavras contados sem modelo, quando a ferramenta existir |
| A6 | O briefing nos dois formatos: a ficha-briefing (seção pelo `Briefing-fonte`, Diretriz, `# 06`, `[F#]`) e o da 1.2.0 | Ponto de quebra Q09; contrato `vsl-escrita` | A revisão funciona com a `escrita-vsl` 2.0.0 e com a 1.2.0 |
| A7 | Big Offer pelas 11 partes e Close pelas funções (peças `app/escrita/big-offer` e `close`); a Big Offer termina no preço com o 1º CTA | R-BIGOFFER-01, R-BIGOFFER-04, R-CLOSE-01, R-CTA-01; K03 | Escassez e garantia antes do 1º CTA viram falha de fronteira |
| A8 | A VSL montada na ordem em que a pessoa assiste, com micro-lead e Q&A (seção 7, item 2) | `001-vsl` R-VSL-03; contrato `vsl-escrita`, regra 5 | A costura micro-lead → lead e close → Q&A entra na revisão |
| A9 | "Conceito principal" virou a Big Idea (elemento-chave + ângulo) (seção 7, item 8) | `026-big-idea`; verificador de vocabulário | Sem o termo antigo |
| A10 | Checagens da tese, da lead, das histórias e do Q&A do caso (pesquisa com quando e quem, termo explicado, preparar o que a pessoa reconhece, mini-cena que o público vive, sonho em cena, contraste da lead, tamanho do Q&A, `[X]` procurado nos insumos) | K35 a K39, K42, K46, K47; R-PAIN-02, R-FP-02, R-BIGIDEA-03, R-SQA-01, R-QA-02 | O que o copy chief corrigiu à mão passa a ser conferido |
| A11 | "Revisão complementa, e não apaga" (seção 0, item 6) | K17 (o mesmo princípio na revisão do avatar); o ouro ("não apagar o que foi escrito") | A orientação de correção não tira trecho aprovado |
| A12 | Texto para o membro: o título da paragrafação com nome de pessoa virou "Paragrafação do método"; o rótulo antigo da tese de oportunidade virou "a tese cuja base é a oportunidade" | CONTRATO 9.2; `033-opportunity-mechanism` | `verificar_vocabulario.py` sem erro na pasta |
| A13 | `manifest.json` novo (a 1.2.0 não tinha): `state: candidate`, as leituras obrigatórias, `consultar_metodo` (`conceitos/024-big-offer` e `025-close`; a tabela das fronteiras fica no próprio passe) e as peças por bloco em `metodo_quando_aplicavel` | CONTRATO 7 e 8; FUSAO ("Pronto quando") | A versão aparece só com `skills_alinhadas` e não perde ferramenta com a dieta |

## As decisões do Derick (14/10/2026)

Fonte: `system/releases/derickai-1.0.50/analise/decisoes-respostas-derick.md` (a rodada 2 foi respondida pelo que está validado na ontologia, a pedido do Derick: "responde todas com base no que está validado na ontologia nova").

- **16, 17 e 18 (fronteiras):** o item 9 do passe confere: o Close sempre depois do 1º CTA de compra (sem CTA, o 1º preço real); garantia ou bônus antes do 1º CTA de compra na VSL escrita é falha, salvo pedido do usuário registrado no briefing; "decidi colocar num formato que qualquer pessoa possa acessar…" fica no PBU; a credencial dita na lead fica na lead. Onde: `passe-de-congruencia.md` (tabela "As fronteiras" e o parágrafo das decisões); `SKILL.md`, §0 item 4.
- **27. Título do bloco de perguntas (A):** sempre "Q&A"; a forma Samurai vai no anexo. `passe-de-congruencia.md`, tabela das fronteiras.
- **37. Anáfora (A):** no máximo 2 linhas seguidas com a mesma abertura; conectivo e itens de lista anunciada até 4. Já era assim (A3, item 8 do passe); fecha a decisão que estava "com o dono do método".
- **38. Número com fonte (A):** a revisão confere se está no briefing e marca VALIDAR, sem julgar se é verdade (R-THESIS-10). Já era assim (A2, item 10 do passe); nada mudou.
- **40. Frase inteira (A):** `referencias/estilo-medivel.md`, G-03: frase inteira e ligada, que se lê num fôlego.
