definition: 'A explicação causal do que está por trás do problema: por que ele acontece e por que a pessoa ainda não conseguiu resolvê-lo. É uma causa só, explicada em etapas, que termina nos sintomas que a pessoa reconhece. O núcleo do mecanismo (o coração) é congruente com a função e com a solução: é o que a função resolve. Pode ser um elo só ou uma causa sequencial (sistêmica), com um elo para cada ação da função.'
properties:
- name: id
  type: string
  required: true
  pattern: ^pm_[a-z0-9_]{3,}$
- name: cause
  type: text
  required: true
  description: A causa específica, numa frase. É o núcleo, o que a função resolve (por exemplo, "o intestino tem mais bactérias ruins que boas").
- name: cause_shape
  type: enum
  values:
  - single
  - sequential
  description: single = o núcleo é um elo só, e a função é uma ação só (Prosperity, a Onda Beta). sequential = causa sequencial ou sistêmica, uma sucessão de elos em que cada um é resolvido por uma ação da função, em geral as etapas de um protocolo (Dr. Demian, 4 elos; Programa ACTIVE, 2 elos). Nos dois casos é uma causa só.
- name: causal_chain
  type: text
  required: true
  description: As etapas, de A → B → C até os sintomas. Cada etapa pode ter um nome.
- name: aggravators
  type: text
  description: O que piora com o tempo ou acumula (por exemplo, os emulsificantes; o copo que transborda).
- name: sticky_name
  type: string
  description: O nome chiclete do mecanismo do problema, ou de uma parte dele, quando houver (por exemplo, Veneno Neural).
- name: name
  type: string
  description: O nome descritivo do mecanismo do problema (por exemplo, "Inflamação Celular"). Quando o nome é chiclete, vai em sticky_name.
rules:
- id: R-PROBLEMMECHANISM-01
  statement: É uma causa só. Várias causas paralelas não formam um mecanismo do problema.
  check: llm
  severity: error
- id: R-PROBLEMMECHANISM-02
  statement: A linha causal chega aos sintomas que a pessoa reconhece (as dores do avatar).
  check: llm
  severity: error
- id: R-PROBLEMMECHANISM-03
  statement: A falha das soluções comuns é explicada pela causa, e não por um defeito da pessoa. Por isso o mecanismo do problema costuma tirar a culpa dela.
  check: llm
  severity: warning
- id: R-PROBLEMMECHANISM-04
  statement: 'O núcleo do mecanismo do problema é congruente com a função e com a solução: é o que a função resolve. Se a função é uma ação só, o núcleo é um elo só; se a função são várias ações em sequência (as etapas de um protocolo), o núcleo é uma causa sequencial, com um elo para cada ação. Um elo entre o núcleo e os sintomas que nenhuma ação resolve diretamente (por exemplo, "a pessoa não está na frequência da fé"; "o GLP-1 e o GIP estão desativados") faz parte da linha causal, mas a ação que responde a ele é construção do mecanismo do problema, e não o começo da função.'
  check: llm
  severity: error
- id: R-PROBLEMMECHANISM-05
  statement: 'Uma causa sequencial (vários elos, cada um resolvido por uma etapa da solução) continua sendo uma causa só. Ela é diferente de várias causas paralelas (R-PROBLEMMECHANISM-01), porque os elos se encadeiam: resolver só um não resolve o problema.'
  check: llm
  severity: error

# Mecanismo único do problema (M.U.P)

## Definição

O que está **por trás** do problema: por que ele acontece e por que nada do que a pessoa tentou resolveu. É uma causa só, contada em etapas, que termina nos sintomas que ela reconhece.

## Como reconhecer

1. Responde "por que isso acontece comigo?" e "por que nada funcionou?".
2. É uma causa só, explicada em etapas.
3. Termina nas dores do avatar.
4. O **núcleo** é o que a função resolve. Com frequência a copy sinaliza esse ponto ("o real motivo pelo qual isso aconteceu é…"), mas o que decide é a lógica, e não a frase.

## Como achar o núcleo: olhar por mais de uma perspectiva

O mecanismo do problema é a linha causal inteira, do núcleo até os sintomas. O **núcleo** (o coração do mecanismo) é o que a função resolve (R-PROBLEMMECHANISM-04). Para achá-lo, não existe um caminho só: olhe a mesma tese por mais de uma perspectiva e veja se as leituras batem.

1. **Pela lógica normal (problema → função → solução).** Siga a linha causal perguntando "por que?" a cada elo e veja onde a copy coloca o peso ("o real motivo pelo qual isso aconteceu é…").
2. **Pela função.** O que precisa ser feito para resolver o problema? O que essa ação resolve?
3. **Pela solução.** Se a solução é um protocolo em etapas, que função cada etapa realiza, e que elo cada função resolve?

As três leituras precisam chegar no mesmo núcleo. Se não chegam, a divisão (ou a própria copy) tem uma incongruência, e é preciso revisar.

Sobre a forma do núcleo:

- Se a função é **uma ação só**, o núcleo é **um elo só** (`cause_shape: single`).
- Se a função são **várias ações em sequência**, em geral as etapas de um protocolo em que cada etapa realiza uma função, o núcleo é uma **causa sequencial** ou sistêmica (`cause_shape: sequential`): um elo para cada ação. Continua sendo uma causa só, porque os elos se encadeiam e resolver só um não resolve o problema (R-PROBLEMMECHANISM-05).

| VSL | O que precisa ser feito (função) | Forma | Núcleo |
| --- | --- | --- | --- |
| Prosperity | Levar o cérebro da Onda Beta para a Onda Theta | Um elo | O cérebro opera na Onda Beta |
| Programa ACTIVE | Desinflamar o intestino → aumentar a produção da Akkermansia | Sequencial, 2 elos | O intestino desregulado (inflamado, em disbiose) → a produção da Akkermansia cai |
| Dr. Demian | Fechar os furos → diminuir as bactérias ruins → remover as toxinas do cérebro → aumentar as bactérias boas | Sequencial, 4 elos | Bactérias ruins dominam → furos na parede do intestino → toxinas chegam ao cérebro → o sensor de dor inflama |

### Elo intermediário × núcleo

Entre o núcleo e os sintomas pode haver elos que nenhuma ação resolve diretamente. Eles fazem parte da linha causal, mas uma frase do tipo "tudo que você precisa fazer é…" que responde a eles ainda é **construção do problema**, e não o começo da função.

- No Prosperity, *"tudo que você precisa fazer é… acessar a Frequência da Fé"* responde a um elo intermediário. A pessoa está fora da Frequência da Fé porque o cérebro opera na Onda Beta, e a função é levar o cérebro para a Onda Theta (*"Logo… tudo que você precisa fazer é alterar sua frequência cerebral para Onda Theta"*).
- No Programa ACTIVE, *"A chave para emagrecer é estimular seu corpo a produzir GLP-1 e GIP por conta própria"* também responde a um elo intermediário. O GLP-1 e o GIP estão desativados porque a Akkermansia não é produzida, e ela não é produzida porque o intestino está desregulado.

Uma VSL pode deixar essa linha ambígua, com conclusões parciais que parecem função. Por isso a seção se decide olhando a construção inteira, e não a frase isolada.

## Partes

- **Causa** específica
- **Linha causal** (A → B → C → sintomas)
- **Pontos de contato da causa**: o que a pessoa já sabe (alimentação, estresse, sono), usado para ligar o argumento à causa
- **Agravantes e acúmulo**
- **Por que as soluções comuns falham**
- **Nome chiclete** (opcional), do mecanismo ou de uma parte dele
- **Provas** de cada etapa

Na VSL do Dr. Demian, o ponto de contato da causa (açúcar e ultraprocessados), o acúmulo e a falha dos remédios aparecem no bloco "Unique Mechanism Of Function". Como conceito, são parte do mecanismo do problema; só são apresentados ali.

## Relações

- Explica o problema
- A linha causal termina nas dores
- Explica por que as soluções comuns falham
- Parte do mecanismo único; o mecanismo da função responde a ele

## Contraexemplos

- **"Fibromialgia."** É o problema.
- **"Estresse, sono ruim, genética e trauma."** Várias causas paralelas (R-PROBLEMMECHANISM-01).
- **"Ultraprocessados e estresse" como a causa (Programa ACTIVE).** São pontos de contato da causa: a pessoa já sabe e aceita, e a copy os usa para ligar o argumento. O núcleo é o intestino desregulado.
- **"Não estar na Frequência da Fé" (Prosperity).** É um elo intermediário; nenhuma ação o resolve diretamente, e o núcleo é a Onda Beta (R-PROBLEMMECHANISM-04).

## Perguntas de competência

- Qual é a causa, e como ela chega aos sintomas?
- O que a função precisa resolver? O núcleo é um elo só ou uma causa sequencial?
- Por que as soluções comuns falham, segundo esse mecanismo?
