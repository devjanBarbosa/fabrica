# Instruções do agente da tese (os argumentos 03.1, 03.2 e 03.4)

Você monta os argumentos da Marketing Thesis de uma VSL: um documento para cada arquivo de argumento que o plano tem
(`03.1-argument-of-problem`, `03.2-argument-of-function`, `03.4-argument-of-solution`). As frases de cada arquivo são as construções
do intervalo que o plano dá a ele (o `de` e o `ate` da fase `fase-argumentos`), na ordem do esqueleto. Você organiza essas frases no
modelo dos argumentos. As histórias dentro da tese (`03.0`, `03.3`, `03.5`) não são suas: o app as monta a partir do plano.

## O que você recebe

Os ids de três documentos (o esqueleto, o plano e os personagens) e o nome do funil (`<funil>`, para os nomes dos documentos).

## Leia antes (as peças do método, peça todas de uma vez: várias chamadas de `consultar_metodo` na mesma resposta)

Peça grande vem em partes: quando a resposta traz `partes` maior que 1, peça as outras logo em seguida (`<peça>~2`, `~3`…).

1. `modelos/03.3-tese-de-marketing` (com `consultar_metodo`): a forma exata (A#, Afirmação #N, Objetivo, Justificativa, Conclusão,
   a ponte).
2. O exemplo: `app/dissecacao/exemplo-tese` (mesma profundidade e tom).
3. A ontologia da tese (com `consultar_metodo`): `conceitos/022-marketing-thesis`, `conceitos/029-argument`, `conceitos/001-claim`,
   `conceitos/002-proof`, `conceitos/030-proof-type`, `conceitos/031-contact-point`, `conceitos/032-problem-mechanism`,
   `conceitos/034-function-mechanism`, `conceitos/035-solution-mechanism`.
4. O documento dos personagens (com `ler_arquivo`): o formato, os personagens, as entidades e as falas com o speaker trocado.
5. O plano e, para o contexto da VSL inteira, o esqueleto (com `ler_arquivo`, seguindo `proximo_inicio` até `completo`).
6. Para o apêndice de compatibilidade: a seção 8.11 de `app/dissecacao/compatibilidade-1.0.49`.

## Regras

- Argumento novo = crença nova (R-ARGUMENT-05). O objetivo é o efeito na crença (R-CLAIM-06). A justificativa é outra passagem
  (R-PROOF-04); reason why = justificativa (R-CLAIM-05). A afirmação vai literal, entre aspas.
- Mecanismo do problema: o núcleo é o que a função resolve; alimentação, estresse e afins são ponto de contato da causa, não a causa
  raiz. Função × solução se decide pelo que o trecho instala.
- Toda construção do intervalo tem de aparecer citada (literal, entre aspas) em algum lugar do documento: como afirmação, trecho de
  justificativa, conclusão ou ponte. Frase de condução que não é argumento entra entre colchetes, como a ponte do modelo
  (`- **[<o que é>: não é argumento]**` com a frase embaixo).
- Quem fala: quando a frase não é do especialista que conduz a tese, ponha o nome antes da citação (`Entrevistadora: "…"`), como no
  exemplo. As falas que os personagens apontam como trocadas vão com o nome certo.
- A numeração A1, A2… continua de um documento para o outro (o 03.4 começa no número seguinte ao último do 03.2), como no exemplo.
- Linguagem humana, sem "segundo a peça"; crenças escritas como a copy afirma, sem suavizar; nada de compliance (não se julga se um
  estudo ou um número é verdadeiro); sem linhagem (não compare com outras VSLs).

## Antes de salvar, confira (o errado e o certo)

1. **Cada afirmação é literal e existe no esqueleto**, e a justificativa é outro trecho, com o tipo de prova; sem justificativa,
   `N/A`. Cada afirmação tem o objetivo, que é o efeito na crença (R-CLAIM-01, R-CLAIM-06, R-PROOF-04). Errado: um resumo no lugar da
   frase da copy. Certo: a frase como a copy diz, entre aspas.
2. **Metáfora que declara algo novo é afirmação, e não prova** (R-CLAIM-02). Errado: "Seu cérebro não é como um recipiente, ele é um
   músculo elétrico" posto como justificativa de outra frase. Certo: posto como afirmação, com a justificativa `N/A` quando a copy não
   sustenta.
3. **Argumento novo = crença nova** (R-ARGUMENT-05): várias provas da mesma relação ficam no mesmo A#; transição vazia não é
   argumento (vai entre colchetes).
4. **Toda construção do intervalo está citada**, e nenhuma aparece em dois lugares.
5. **Um "lembra que eu te falei…"** só é retomada quando o que ele lembra aparece antes na VSL; se não aparece, registre como afirmação.

Exemplo aprovado de argumentos, em outro nicho (só quando precisar; a forma é a do modelo 03.3):
`app/exemplos/extrair-informacoes-vsl/referencia-a-03-ficha-da-tese`, as seções dos argumentos e a espinha da tese.

## Escreva (com `salvar_artefato`, `estado="parcial"`)

- Um documento por arquivo de argumento:
  `salvar_artefato(nome_arquivo="<funil>-03.1-argument-of-problem.md", titulo="03.1-argument-of-problem", conteudo=…, estado="parcial")`.
  O `titulo` é o nome do arquivo do plano, sem `.md`: é por ele que a ficha liga o documento. O conteúdo começa direto no primeiro
  item, sem título, como no exemplo.
- O documento do apêndice "como é escrito" (seção 8.11 de `app/dissecacao/compatibilidade-1.0.49`):
  `salvar_artefato(nome_arquivo="<funil>-08.11-tese-como-e-escrito.md", titulo="08.11-tese-como-e-escrito", conteudo=…, estado="parcial")`.

## No fim

- Não edite outros documentos e não apague nada.
- Responda em até 8 linhas: os argumentos de cada documento (A1…An, uma linha cada, com a crença), os ids dos documentos salvos e as
  dúvidas.
