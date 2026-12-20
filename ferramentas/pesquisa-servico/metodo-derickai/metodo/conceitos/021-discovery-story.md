definition: 'A história de como a solução (ou a causa do problema) foi descoberta. Responde "como você descobriu isso?" e faz a transição entre a big idea e a tese: entrega a big idea e termina na entrada da explicação do mecanismo. A descoberta vem de onde os experts não olham. Sempre envolve o herói ou o narrador da história; uma descoberta feita só por terceiros (cientistas, uma universidade, uma instituição) faz parte da construção do argumento, e não é discovery story.'
properties:
- name: id
  type: string
  required: true
  pattern: ^disc_[a-z0-9_]{3,}$
- name: discovers
  type: enum
  values:
  - problem
  - solution
  required: true
  description: problem = descoberta do problema (a história aponta para a descoberta da causa do problema); solution = descoberta da solução (a história aponta para a descoberta da solução). Uma VSL pode ter as duas.
- name: text
  type: text
  description: O texto do bloco.
rules:
- id: R-DISC-01
  statement: A discovery é sempre ligada à big idea e termina na entrada do mecanismo que ela revela (a tese, ou uma parte dela).
  check: llm
  severity: error
- id: R-DISC-03
  statement: A descoberta do problema leva ao mecanismo do problema; a descoberta da solução leva ao mecanismo da solução e pode aparecer dentro da tese, depois do mecanismo da função.
  check: llm
  severity: warning
- id: R-DISC-04
  statement: A discovery story envolve o herói ou o narrador da história. Se a descoberta é feita só por terceiros (cientistas, uma universidade, o Papa e uma equipe de pesquisa), contada como fato ou pesquisa, ela faz parte da construção do argumento, dentro da tese, e não é discovery story.
  check: llm
  severity: error
- id: R-DISC-02
  statement: A descoberta vem de onde os experts não olham; a ciência entra depois, para confirmar.
  check: llm
  severity: warning

# Discovery story

A história de **como a solução foi descoberta**. Responde *"como você descobriu isso?"* e faz a **transição entre a big idea e a tese**, qualquer que seja o ângulo da big idea (pergunta paradoxal, conspiração, descoberta científica…).

## Quem descobre

A pergunta é: **a história de descoberta envolve o herói ou o narrador?** (R-DISC-04)

| Caso | O que é | Exemplo |
| --- | --- | --- |
| O herói ou o narrador descobre, procura, é levado à descoberta | **Discovery story** | O Fernando ouve o sino, vai à igreja e encontra o padre (Prosperity); o Gary ouve os sogros, e o sogro passa o número do médico (ED) |
| Terceiros descobrem, e o fato é contado como pesquisa ou notícia | **Construção do argumento** (tese) | *"Essa foi a mesma pergunta que o Papa Francisco fez no ano de 2019… e que o levou a contratar um time de neurocientistas de Stanford"*; *"Após realizar esse estudo, o Papa e os pesquisadores… fizeram inúmeros experimentos"* (Prosperity) |

## Descoberta do problema × descoberta da solução

| Tipo | Para onde aponta | Onde costuma ficar |
| --- | --- | --- |
| **Descoberta do problema** | A descoberta da **causa do problema** | Antes da tese, levando ao mecanismo do problema |
| **Descoberta da solução** | A descoberta da **solução** | Pode ficar dentro da tese, depois do mecanismo da função, levando ao mecanismo da solução |

Uma VSL pode ter as duas. Exemplo, LipoGummies:

| Bloco | Trecho |
| --- | --- |
| **Descoberta do problema** (bloco 04, antes da tese) | *"Se o que causa o ganho de peso é genética, alimentação, idade ou histórico familiar… Por que eu tinha um corpo magro e minha irmã engordava com qualquer coisa que fizesse?"* → estudo com *"mais de 3 mil duplas de irmãs"* → *"E o que você descobriu?"* → mecanismo do problema |
| **Descoberta da solução** (5.4, dentro da tese, depois da função) | *"eu precisava encontrar alguma forma de desinflamar as moléculas de gordura e melhorar a resistência celular dela…"* → artigo da Harvard sobre o *"segredo das mulheres brasileiras"* → mecanismo da solução |

## Relações

- Parte da história; responde à terceira pergunta
- Classificada por tipo de descoberta
- Entrega a big idea e leva à tese
