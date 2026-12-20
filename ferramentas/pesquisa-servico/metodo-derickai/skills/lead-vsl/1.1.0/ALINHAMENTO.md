# lead-vsl 1.1.0 — o que mudou e por quê (14/10/2026)

**Base:** a lead-vsl 1.0.0, o padrão ouro escrito num case aprovado (28/09/2026), que não tinha chegado aos membros. A 1.1.0 é a primeira versão para os membros. As entradas, os 8 passos (ler a VSL, transcrever, separar, estrutura invisível, tabela de troca, escrever, congruência, piloto) e a entrega são os mesmos.
**Fontes da fusão:** o padrão ouro (o processo, as regras de lead, o molde de fechamento, os exemplos); a ontologia do método (`017-lead`, `018-microlead`, `027-sticky-name` R-STICKYNAME-09, `028-invisible-structure`); as correções do copy chief (K35, K38, K40, K41, K43, K45 a K47, K52, K53, K55); o guia de estilo do método (G-11, G-12, G-14, G-22 e a lista de conferência); as lições de adaptação do vault (a lead fica no problema do nicho; a lead não pode parecer venda).

## Arquivos

| Arquivo | O que aconteceu |
| --- | --- |
| `SKILL.md` | Ajustado (itens abaixo) |
| `referencias/regras-de-lead.md` | Ajustado (itens 3 a 7) |
| `referencias/estilo-e-checagens.md` | Novo: as checagens antes de mostrar e o resumo do guia de estilo |
| `contexto-derick/`, a cópia da ontologia de setembro e `exemplos-ouro/` | Não vão: as regras vêm de `app/contexto/…`; a ontologia, de `conceitos/…`; os exemplos, do servidor, anonimizados (`app/exemplos/lead-vsl/…`) |
| `manifest.json` | Novo |

## Ajustes

| # | Era | Ficou | Regra | Efeito no texto, com exemplo |
| --- | --- | --- | --- | --- |
| 1 | "Transcrever a referência" com um serviço de transcrição externo | `preparar_vsl(fonte=…)`, que baixa, transcreve, organiza e traduz; antes, conferir se já foi transcrita | ferramentas do app; K53 | O membro não precisa de outra ferramenta; a referência em inglês chega em português |
| 2 | "A classificação passa primeiro por um classificador externo; o Claude confere" | Separar pela função do trecho inteiro; numa VSL inteira, a divisão do `preparar_vsl` diz onde a lead termina | 001-vsl (R-VSL-02); ferramentas do app | — |
| 3 | Objetivo sem os elementos | Os 5 elementos obrigatórios (gancho, promessa do vídeo, inviabilização das soluções comuns, prévia da solução, qualificadores) e nunca o preço; o anexo diz onde está cada um | 017, R-LEAD-01 a 03 | A lead sem a inviabilização ("sem remédio, sem dieta…") é refeita antes de mostrar |
| 4 | Regra 3 "Nomes variados para o mecanismo" | Variar como a lead chama o mecanismo: o nome chiclete pode aparecer, com a grafia aprovada e colado ao que é, e o resto vai por pistas variadas | decisão do Derick de 14/10/2026 (seção 7 das correções); R-STICKYNAME-09 (027); G-11 | "um pequeno vazamento", "uma toxina que inflama o cérebro"; o nome, no máximo 2 vezes por 1.000 palavras |
| 5 | Regra 5 "Listas longas e variadas" | Listas enxutas, de 4 a 9 itens, diferentes das da Big Offer e do Close | G-14 (os pares aprovados); K40 | Sai a lista de 13 dores; ficam as 6 mais fortes e diferentes |
| 6 | Sem regra de nicho | A lead fica no problema do nicho; não parece venda; de outro nicho, só a estrutura | lições de adaptação do vault (13/10/2026); K22 | Numa VSL de saúde, "você vende o quê?" de uma lead de renda extra não entra |
| 7 | Fatos: o exemplo de uma celebridade no lugar de uma figura de uma VSL de terceiro | O mesmo princípio, sem o nome do terceiro | regras comuns da fusão | — |
| 8 | Micro-lead não prevista | Quando o usuário pedir, as regras da micro-lead | 018, R-ML-01 a 05 | A micro-lead abre num formato nativo e não vende o produto |
| 9 | Passe de congruência | Mais: a lista do que a tese revela, procurada na lead; cada loop com o lugar onde a VSL paga; o contraste é o paradoxo da VSL; as checagens e o estilo | K43, K45, K46; G-22 | "O seu intestino. Eu chamo ele de [nome]." vira "Há um vazamento tóxico acontecendo agora no seu organismo." |
| 10 | Entrega `01-leads.md` e a dissecação salva numa pasta local | A lead no formato da VSL escrita (`# **01\. Leads**`, `## **1.N. Lead**`), a dissecação num documento próprio, o anexo com os 5 elementos | contrato "VSL escrita" | A revisão e a montagem leem a lead como os outros blocos |
| 11 | Linguagem do pacote | Sem nome de cliente, de especialista de terceiros, de ferramenta nem caminho local | FUSAO, regras comuns | — |

## As decisões do Derick (14/10/2026)

Fonte: `system/releases/derickai-1.0.50/analise/decisoes-respostas-derick.md`. Valem acima do que a versão fazia até aqui.

- **14. Nome chiclete depois dos 30% da lead:** "Não é necessário. Geralmente tem, mas não precisa. Se as VSLs principais do nicho não têm, então não precisa." Nem aviso. **Onde:** `referencias/regras-de-lead.md`, regra 3: o nome chiclete não é obrigatório na lead nem tem posição fixa; segue as VSLs principais do nicho.
- **15. Outros rótulos da VSL:** "Isso aí a gente tem definido que é prévia do mecanismo da solução." Seguem o loop do tipo solução (`017-lead`, `003-loop`). **Onde:** `referencias/regras-de-lead.md`, regra 3: os outros nomes do mecanismo são prévia do mecanismo da solução.
- **16. Onde começa o Close:** "O close é só depois do primeiro CTA de compra. Se uma VSL analisada tem garantia ou bônus antes do primeiro CTA, o close continua sendo depois do primeiro CTA. Se a VSL não tem CTA, o close vale a partir do primeiro momento em que o preço real (não ancorado) é revelado." **Onde:** Não toca a lead.
- **17. Garantia e bônus antes do CTA:** "A gente nunca escreve VSL com garantia ou bônus antes, a menos que o usuário peça. Mas a VSL analisada pode ter antes, porque nem todo mundo escreve seguindo as nossas regras." **Onde:** Não toca a lead.
- **18. "Decidi colocar num formato que qualquer pessoa possa acessar…" (A):** fica no PBU; a Big Offer começa na apresentação do produto, em geral no nome. Desfaz o que a 1.1.0 tinha feito a partir da K02/K03. **Onde:** Não toca a lead.
- **19. Ingrediente que não está no produto:** "Depende. Pergunta pro usuário: se tem liberdade pra propor os ingredientes, ou se quer seguir fixo." Com liberdade, pode propor (vai para as Pendências); sem, só o que o produto tem. **Onde:** Não toca a lead.
- **21. Credencial dita na lead (B):** "Entra na storyline apenas, mas não é background story." Na storyline, como `Apresentação (no Lead)`. **Onde:** `referencias/regras-de-lead.md`, regra 9: a credencial dita na lead é parte da lead e, na storyline, `Apresentação (no Lead)`.
- **22. Marcas do ACTIVE (A):** "Não é pra ser obrigatório. É pra ter quando se encaixa." **Onde:** `referencias/estilo-e-checagens.md`, "Três regras antigas".
- **24. Listas na lead:** "Do meu jeito." Listas curtas e variadas (4 a 9 itens, G-14). **Onde:** `referencias/regras-de-lead.md`, regra 5 (já era assim; confirmado).
- **27. Título do bloco de perguntas (A):** sempre "Q&A", com a forma Samurai no anexo. **Onde:** Não toca a lead.
- **40. Frase inteira (item 23, rodada 2):** frase inteira e ligada, que se lê num fôlego (G-03). **Onde:** `referencias/estilo-e-checagens.md` (G-03).
