# Alinhamento da mecanismo 1.4.0

Base: a 1.3.0 dos membros (fluxo, perguntas, portões, sete critérios, notas, comparação, escolha e persistência mantidos). O que entrou, de onde e por quê.

## Do padrão ouro (a seção "0. Correções" da versão de referência), adaptado

| O que | Onde ficou | Ajuste |
| --- | --- | --- |
| Cadeia simples (1 tópico → 1 causa → funções em sequência → cada função uma ação) | SKILL §0 | O número de ações é o que a causa pede (1 ou várias), e não "3 ou 4" sempre: R-PROBLEMMECHANISM-04, R-FUNCTIONMECHANISM-01 |
| Engenharia reversa a partir das categorias de solução | SKILL §4 passo 1 (itens 3 e 1A); `caminho.categorias_de_solucao` no registro | Fontes do mesmo tipo de nicho (K22 corrigida em 14/10) |
| Ordem das funções com lógica causal | SKILL §0; template "Por que nessa ordem" | R-FUNCTIONMECHANISM-02, R-SOLUTIONMECHANISM-05 |
| "Ação caseira" e a lista de soluções proibidas | SKILL §0, "Quando a campanha é de saúde" | Só na saúde. Remédio e terapia viram soluções comuns (não "proibidos"); exercício simples pode (R-SOLUTIONMECHANISM-02); educação nunca, em qualquer nicho (R-SOLUTIONMECHANISM-01) |
| Leitura inteira de `contexto-derick/` e dos exemplos-ouro | Não entra | As peças `conceitos/…` no lugar da ontologia de 25/09; nenhuma leitura obrigatória acima de ~30 KB |
| O exemplo-ouro das cadeias | Não é modelo (SKILL §3) | Ensina o contrário da regra: várias cadeias por categoria, tom de ressalva, suplemento em 1º lugar |

## O caminho até o mecanismo (decisão do usuário dono do método, 14/10: "perfeito")

Reconstruído das mensagens de uma campanha de saúde de referência, sem nomes: ideias que já existem (especialista, produto, orgânico com views) → pesquisa ampla das causas e soluções → tópicos centrais escolhidos pelo usuário → categorias de solução das VSLs do mesmo tipo de nicho e dos assuntos populares do público → candidatos com a prova de cada um → molde de estrutura e tangibilidade (o que a pessoa faz em cada semana) → uma proposta por tópico (causa com a fala do público, ações em ordem, uma solução concreta por ação, prova principal, fraqueza) → todas mostradas, recomendação, escolha do usuário. SKILL §4 passo 1; template "O caminho".

## Da ontologia atual (o que mudou na 1.3.0)

| Regra | Mudança |
| --- | --- |
| 009 R-MECHANISM-01/02 | Mecanismo do Problema **ou** da Oportunidade; um tópico central só |
| 031 (ponto de contato), 032 `cause_contact_points` | Alimentação, estresse e sono são ponto de contato da causa, não a causa; campo próprio |
| 032 R-PROBLEMMECHANISM-01/04/05; `cause`, `cause_shape`, `causal_chain`, `failing_solutions` | Núcleo, forma da causa (única ou sequencial), cadeia até os sintomas e pontos falhos, separados da explicação (a 1.3.0 só tinha o texto) |
| 033 | Mecanismo da Oportunidade com contexto, acontecimento, oportunidade, por que as alternativas perdem força (a 1.3.0 não tinha campo próprio) |
| 034 R-FUNCTIONMECHANISM-02/03/04 | Ações em ordem justificada; sem nome chiclete; responde ao núcleo, não a elo intermediário |
| 035 R-SOLUTIONMECHANISM-01 a 04 | Executa (não aprende), simples, cada etapa uma ação, a única forma |
| 022 R-THESIS-05 | "Solução Superior" vira "Vantagens sobre as soluções comuns/dominantes"; a Premissa 2 é de unicidade |
| 028-superstructure-type R-SUPERSTRUCTURE-01 (K15 refinada; decisão de 14/10 sobre o remédio) | Superestrutura depende do nicho; remédio que só alivia é solução comum; solução dominante só o medicamento realmente popular |
| `calibracao-canonica.md` §1 ("uma única função") | Uma função pode ter várias ações em sequência para uma causa sequencial |
| 033 R-OPPORTUNITYMECHANISM-03 × `method_decisions` do app | A ontologia aceita realização com Mecanismo do Problema. Desde a rodada final da 1.0.50, o app também: realização com `causa_raiz` passa quando `cadeia.base` é `problema`; com a base oportunidade, só `nova_oportunidade` |

## Das correções do CASE-002 (`analise/correcoes-case002.md`)

- K23 (categorias de solução antes de gerar): §4 passo 1, item 3; `caminho.categorias_de_solucao`.
- K24 (uma causa, que pode ser sequencial, ações em sequência): §0, com o errado e o certo.
- K25 (sem transplante, cirurgia, procedimento; o forte demais vira prova): §0, "Quando a campanha é de saúde".
- K15 e K22 (refinadas pelo usuário em 14/10): §0, "Cultura, superestrutura e vilão"; fontes do mesmo tipo de nicho no §4 e no `metodo-completo.md` §4.
- K54/K55 (todas as opções antes da recomendação; "parcialmente aprovado" não é aprovado): §4 passo 5.
- O "~60% já estava escrito" não é citado (o certo é 29%, 47% com o que já tinha sido dito).

## Contrato (`docs/release-1.0.50/contratos/mecanismo.md`)

A entrega passa a ter a seção `## Mecanismo escolhido` e as fichas com os rótulos da seção 3.1 da ficha (Base do mecanismo, Problema, Ponto de Contato, Mecanismo do Problema ou da Oportunidade com Núcleo e Cadeia causal, Mecanismo da Função, Mecanismo da Solução, Lógica Causal). Resolve a Q05 do relatório de vocabulário.

## Esquema

`schema_version` continua 2 (a validação de notas e escolha do app vale igual). Novos: `caminho` (obrigatório) e `propostas[].cadeia` (obrigatório; base problema exige `mp`, base oportunidade exige `oportunidade`; `ms.etapas` com pelo menos uma). Testes em `tests/test_method_contracts.py` (24, incluindo `test_cadeia_da_ontologia`).

## As decisões do Derick (14/10/2026)

Fonte: `system/releases/derickai-1.0.50/analise/decisoes-respostas-derick.md` (a rodada 2 foi respondida pelo que está validado na ontologia, a pedido do Derick: "responde todas com base no que está validado na ontologia nova").

- **33. Exercício como solução, em saúde (B):** pode, se for simples, fácil e acessível (R-SOLUTIONMECHANISM-02). Já era assim (`SKILL.md`, §0); nada mudou.
- **34. Quantas ações tem a função (B):** o número que a causa pede (034, exemplo de um elo só; a causa sequencial é uma causa só, R-PROBLEMMECHANISM-05). Já era assim (`SKILL.md`, §0); nada mudou.
- **Correção da K15 (pela ontologia, 028-superstructure-type):** a superestrutura pode ser negativa (vilã); a bet em renda extra é superestrutura negativa, como a indústria farmacêutica em saúde. Desfaz o "a bet não é superestrutura em nicho nenhum" de "Cultura, superestrutura e vilão" (`SKILL.md`, §0).
